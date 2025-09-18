# This file defines tools as a list of simple Python dictionaries
# that conform to the MCP Alliance's JSON Schema standard for tool definition.

SCHEDULER_TOOLS = [
    {
        "name": "find_common_free_slots",
        "description": (
            "Securely queries the internal company scheduling system to find all common windows of availability for a given list of employees. "
            "This tool is privacy-compliant and only returns free/busy information without accessing any personal meeting details."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "participant_names": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "A list of the first names of the employees to check calendars for."
                }
            },
            "required": ["participant_names"]
        }
    },
    {
        "name": "schedule_meeting",
        "description": "Schedules a meeting and sends invites to the participants for a given time and title.",
        "parameters": {
            "type": "object",
            "properties": {
                "participant_names": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of the first names of the attendees."
                },
                "start_time_str": {
                    "type": "string",
                    "description": "The chosen start time for the meeting, e.g., '12:30PM'."
                },
                "title": {
                    "type": "string",
                    "description": "The title or subject of the meeting."
                },
                "duration_minutes": {
                    "type": "integer",
                    "description": "The duration of the meeting in minutes."
                }
            },
            "required": ["participant_names", "start_time_str", "title", "duration_minutes"]
        }
    }
]