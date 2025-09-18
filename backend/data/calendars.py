from datetime import datetime

# This file acts as a mock database for participant calendars.
# We are hardcoding busy slots for a specific day: September 18, 2025.
# With Microsoft Graph API, we would fetch this data from Teams Calendar

# Each key is an employee ID from participants.py.
# The value is a list of dictionaries, where each dictionary represents a busy slot.

CALENDARS = {
    "EMP001": [  # Dev's Calendar
        {"start": datetime(2025, 9, 18, 9, 0), "end": datetime(2025, 9, 18, 10, 0)},
        {"start": datetime(2025, 9, 18, 11, 0), "end": datetime(2025, 9, 18, 12, 30)},
        {"start": datetime(2025, 9, 18, 15, 0), "end": datetime(2025, 9, 18, 16, 0)},
    ],
    "EMP002": [  # Gaurav's Calendar
        {"start": datetime(2025, 9, 18, 10, 0), "end": datetime(2025, 9, 18, 11, 30)},
        {"start": datetime(2025, 9, 18, 14, 0), "end": datetime(2025, 9, 18, 15, 30)},
    ],
    "EMP003": [  # Shashwat's Calendar
        {"start": datetime(2025, 9, 18, 9, 30), "end": datetime(2025, 9, 18, 10, 30)},
        {"start": datetime(2025, 9, 18, 12, 0), "end": datetime(2025, 9, 18, 13, 0)},
        {"start": datetime(2025, 9, 18, 16, 0), "end": datetime(2025, 9, 18, 17, 0)},
    ],
    "EMP004": [  # Agatsya's Calendar is empty for this day
    ],
}