# This file acts as a mock database for our participants.
# The keys are employee IDs, and the values are dictionaries
# containing the participant's name and email address.

PARTICIPANTS = {
    "EMP001": {
        "name": "Dev",
        "email": "dev@prodapt.com"
    },
    "EMP002": {
        "name": "Gaurav",
        "email": "gaurav@prodapt.com"
    },
    "EMP003": {
        "name": "Shashwat",
        "email": "shashwat@prodapt.com"
    },
    "EMP004": {
        "name": "Agatsya",
        "email": "agatsya@prodapt.com"
    }
}

# A reverse mapping to easily find an employee ID by their name (case-insensitive).
# This will be useful when the tool needs to look up a user from the chat input.
NAME_TO_ID = {p["name"].lower(): id for id, p in PARTICIPANTS.items()}