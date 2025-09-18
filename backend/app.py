from flask import Flask, render_template, request, jsonify
import google.generativeai as genai
from google.generativeai.protos import Part, FunctionResponse
import json
import requests
import re

# --- Project Imports ---
from backend.config import GEMINI_API_KEY
from backend.mcp.tool_registry import SCHEDULER_TOOLS
from backend.mcp.tools import find_common_free_slots, schedule_meeting

# --- Flask App Initialization ---
app = Flask(__name__,
            static_folder='../frontend/static',
            template_folder='../frontend')

# --- Gemini Model Configuration ---
genai.configure(api_key=GEMINI_API_KEY)

TOOL_FUNCTIONS = {
    "find_common_free_slots": find_common_free_slots,
    "schedule_meeting": schedule_meeting,
}

model = None
try:
    from google.generativeai.types import FunctionDeclaration, Tool

    sdk_tools = []
    for t in SCHEDULER_TOOLS:
        fd = FunctionDeclaration(
            name=t.get("name"),
            description=t.get("description", ""),
            parameters=t.get("parameters", {})
        )
        sdk_tools.append(Tool(function_declarations=[fd]))

    model = genai.GenerativeModel(
        model_name='gemini-1.5-flash-latest',
        tools=sdk_tools
    )
except Exception as e:
    print(f"Warning: could not convert tool definitions to SDK types: {e}\nStarting model without registered tools.")
    model = genai.GenerativeModel(
        model_name='gemini-1.5-flash-latest'
    )

chat = model.start_chat()

# --- API Routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat_handler():
    data = request.json
    user_message = data.get('message')

    if not user_message:
        return jsonify({"reply": "Invalid message."}), 400

    try:
        response = chat.send_message(user_message)
        candidate = response.candidates[0]

        if candidate.content.parts and candidate.content.parts[0].function_call:
            function_call = candidate.content.parts[0].function_call
            function_name = function_call.name

            # --- Serialize args ---
            args_obj = getattr(function_call, 'args', None)

            def _serialize_args(a):
                if a is None:
                    return {}
                try:
                    from google.protobuf.message import Message
                    from google.protobuf.json_format import MessageToDict
                    if isinstance(a, Message):
                        return MessageToDict(a, preserving_proto_field_name=True)
                except Exception:
                    pass
                try:
                    if hasattr(a, '__iter__') and not isinstance(a, (str, bytes, dict)):
                        return [_serialize_args(x) for x in a]
                except Exception:
                    pass
                try:
                    if hasattr(a, 'items'):
                        return {k: _serialize_args(v) for k, v in a.items()}
                except Exception:
                    pass
                try:
                    return json.loads(json.dumps(a, default=lambda o: str(o)))
                except Exception:
                    return {"_unserializable_args": str(a)}

            serialized_args = _serialize_args(args_obj)

            # --- Heuristic recovery ---
            if isinstance(serialized_args, list) and all(isinstance(x, str) for x in serialized_args):
                from backend.data.participants import PARTICIPANTS, NAME_TO_ID
                msg_text = (user_message or "").lower()
                found_names = []
                for name_lower in NAME_TO_ID.keys():
                    if name_lower in msg_text:
                        found_names.append(PARTICIPANTS[NAME_TO_ID[name_lower]]['name'])

                if function_name == 'schedule_meeting':
                    heur = {}

                    # participants
                    if found_names:
                        heur['participant_names'] = found_names

                    # time
                    time_match = re.search(r"(\d{1,2}(:\d{2})?\s?(AM|PM|am|pm))", user_message)
                    if time_match:
                        heur['start_time_str'] = time_match.group(1).replace(" ", "")

                    # duration
                    dur_match = re.search(r"(\d+)\s*(minutes?|mins?|min)", user_message, re.IGNORECASE)
                    if dur_match:
                        try:
                            heur['duration_minutes'] = int(dur_match.group(1))
                        except Exception:
                            pass

                    # --- improved title extraction ---
                    title_match = re.search(r'"([^"]+)"', user_message)  # "Project Kickoff"
                    if not title_match:
                        title_match = re.search(r"'([^']+)'", user_message)  # 'Project Kickoff'
                    if not title_match:
                        title_match = re.search(r"(?:title|called|named|about)\s+([A-Z][\w\s]{2,80})", user_message, re.IGNORECASE)

                    if title_match:
                        heur['title'] = title_match.group(1).strip()
                    else:
                        heur['title'] = "Team Meeting"

                    # ensure defaults
                    heur.setdefault('participant_names', [])
                    heur.setdefault('start_time_str', "12:00PM")
                    heur.setdefault('duration_minutes', 30)

                    serialized_args = heur
                    print(f"Heuristically extracted schedule_meeting args: {heur}")

                elif function_name == 'find_common_free_slots' and found_names:
                    serialized_args = {'participant_names': found_names}
                    print(f"Heuristically extracted participant_names: {found_names}")

            print(f"Serialized function args: {serialized_args}")

            # --- Build JSON-RPC payload ---
            rpc_payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": function_name,
                    "arguments": serialized_args
                }
            }

            print(f"Flask -> MCP payload: {json.dumps(rpc_payload, default=str)}")

            try:
                mcp_resp = requests.post("http://127.0.0.1:8001/mcp", json=rpc_payload, timeout=5)
                mcp_json = mcp_resp.json()
                print(f"MCP response to Flask: {json.dumps(mcp_json, default=str)}")
            except Exception as e:
                print(f"MCP server call failed: {e}. Fallback disabled.")
                mcp_json = {"jsonrpc": "2.0", "id": 1, "error": {"code": -32000, "message": str(e)}}

            # --- Wrap into FunctionResponse ---
            if 'result' in mcp_json:
                func_result = mcp_json['result']
            else:
                func_result = {"error": mcp_json.get('error')}

            response = chat.send_message(
                Part(function_response=FunctionResponse(
                    name=function_name,
                    response={"content": json.dumps(func_result)}
                ))
            )

        final_reply = response.candidates[0].content.parts[0].text
        return jsonify({"reply": final_reply})

    except Exception as e:
        print(f"An error occurred: {e}")
        return jsonify({"reply": "Sorry, an error occurred on my end."}), 500


# --- Run the Application ---
if __name__ == '__main__':
    app.run(debug=True, port=8000)
