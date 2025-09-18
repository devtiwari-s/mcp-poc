import json
from aiohttp import web

# Import our tools and their MCP-compliant definitions
from backend.mcp.tools import find_common_free_slots, schedule_meeting
from backend.mcp.tool_registry import SCHEDULER_TOOLS

# Create a dictionary to map tool names to the actual Python functions
TOOLS = {
    "find_common_free_slots": find_common_free_slots,
    "schedule_meeting": schedule_meeting,
}

async def handle_rpc(request):
    """Handles incoming JSON-RPC 2.0 requests from an MCP client."""
    try:
        body = await request.json()
    except Exception:
        return web.json_response({
            "jsonrpc": "2.0", "id": None,
            "error": {"code": -32700, "message": "Parse error"}
        })

    # Log incoming request for debugging
    print(f"MCP received request: {json.dumps(body, default=str)}")

    method = body.get("method")
    params = body.get("params", {})
    request_id = body.get("id")

    result = None
    error = None

    if method == "initialize":
        result = {"protocolVersion": "2024-05-30"}
    elif method == "tools/list":
        result = {"tools": SCHEDULER_TOOLS}
    elif method == "tools/call":
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        
        print(f"MCP tools/call -> tool: {tool_name}, arguments: {json.dumps(arguments, default=str)}")
        
        if tool_name in TOOLS:
            # Basic validation against the tool registry's declared required params
            tool_def = next((t for t in SCHEDULER_TOOLS if t.get("name") == tool_name), None)
            if tool_def:
                required = tool_def.get("parameters", {}).get("required", [])
                missing = [r for r in required if r not in arguments]
                if missing:
                    error = {"code": -32602, "message": f"Missing required parameters: {missing}"}
                else:
                    try:
                        # Call the actual tool function with the provided arguments
                        result = TOOLS[tool_name](**arguments)
                    except Exception as e:
                        error = {"code": -32000, "message": f"Tool execution error: {e}"}
            else:
                error = {"code": -32602, "message": f"Tool metadata not found for: {tool_name}"}
        else:
            error = {"code": -32602, "message": f"Tool not found: {tool_name}"}
    else:
        error = {"code": -32601, "message": f"Method not found: {method}"}

    if error:
        response_data = {"jsonrpc": "2.0", "id": request_id, "error": error}
    else:
        response_data = {"jsonrpc": "2.0", "id": request_id, "result": result}

    # Log response to help debugging
    print(f"MCP response: {json.dumps(response_data, default=str)}")
    
    return web.json_response(response_data)

async def health(request):
    return web.json_response({"status": "ok"})

async def init_app():
    """Initializes the aiohttp web application."""
    app = web.Application()
    app.router.add_get("/health", health)
    app.router.add_post("/mcp", handle_rpc)
    print("MCP server started. Listening for JSON-RPC requests at http://127.0.0.1:8001/mcp")
    return app

if __name__ == "__main__":
    # Run the aiohttp server on port 8001 so it doesn't conflict with the Flask app on 8000
    web.run_app(init_app(), host="127.0.0.1", port=8001)