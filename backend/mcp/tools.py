from datetime import datetime, timedelta
from backend.data.participants import PARTICIPANTS, NAME_TO_ID
from backend.data.calendars import CALENDARS


def find_common_free_slots(participant_names: list[str]) -> dict:
    """
    Finds all common available time windows and returns a structured dictionary.
    """
    print(f"Finding all free windows for {participant_names}...")
    
    # --- 1. Identify Participants ---
    emp_ids = []
    unfound_names = []
    for name in participant_names:
        emp_id = NAME_TO_ID.get(name.lower())
        if emp_id:
            emp_ids.append(emp_id)
        else:
            unfound_names.append(name)
    
    if unfound_names:
        return {
            "status": "PARTICIPANTS_NOT_FOUND",
            "message": f"The following participants could not be found: {', '.join(unfound_names)}."
        }
    
    # --- 2. Define Search Range ---
    # Align the search date with the mock calendars (2025-09-18)
    search_date = datetime(2025, 9, 18).date()
    day_start = datetime.combine(search_date, datetime.min.time()).replace(hour=9)
    day_end = datetime.combine(search_date, datetime.min.time()).replace(hour=17)
    
    # --- 3. Aggregate and Sort All Busy Slots ---
    all_busy_slots = []
    for emp_id in emp_ids:
        all_busy_slots.extend(CALENDARS.get(emp_id, []))
    all_busy_slots.sort(key=lambda x: x["start"])

    # --- 4. Merge Overlapping Busy Slots ---
    if not all_busy_slots:
        merged_slots = []
    else:
        merged_slots = [all_busy_slots[0]]
        for current_slot in all_busy_slots[1:]:
            last_slot = merged_slots[-1]
            if current_slot["start"] < last_slot["end"]:
                last_slot["end"] = max(last_slot["end"], current_slot["end"])
            else:
                merged_slots.append(current_slot)
    
    # --- 5. Find Gaps ---
    free_slots = []
    search_start_time = day_start
    for busy_slot in merged_slots:
        free_end_time = busy_slot["start"]
       
        if (free_end_time - search_start_time) > timedelta(minutes=0):
            free_slots.append({"start": search_start_time, "end": free_end_time})
        search_start_time = busy_slot["end"]
        
    if (day_end - search_start_time) > timedelta(minutes=0):
        free_slots.append({"start": search_start_time, "end": day_end})
        
    # --- 6. Format Output ---
    if not free_slots:
        return {
            "status": "NO_SLOTS_FOUND",
            "message": "No common free windows were found for the requested participants."
        }
    
    formatted_windows = [f"{slot['start'].strftime('%I:%M%p')} - {slot['end'].strftime('%I:%M%p')}" for slot in free_slots]
    return {
        "status": "SUCCESS",
        "message": f"Found {len(formatted_windows)} availability window(s).",
        "availability_windows": formatted_windows
    }

# schedule_meeting function remains the same but aligned to 2025-09-18
def schedule_meeting(participant_names: list[str], start_time_str: str, title: str, duration_minutes: int) -> dict:
    print(f"Scheduling '{title}' for {participant_names} at {start_time_str} for {duration_minutes} mins...")
    emp_ids = [NAME_TO_ID.get(name.lower()) for name in participant_names]
    emp_ids = [pid for pid in emp_ids if pid]
    if not emp_ids:
        return {"status": "Error", "message": "Could not find participants to schedule."}
    try:
        search_date = datetime(2025, 9, 18).date()
        parsed_time = datetime.strptime(start_time_str, "%I:%M%p").time()
        start_time = datetime.combine(search_date, parsed_time)
        end_time = start_time + timedelta(minutes=duration_minutes)
    except ValueError:
        return {"status": "Error", "message": f"Could not understand the time: {start_time_str}"}
    new_event = {"start": start_time, "end": end_time}
    for emp_id in emp_ids:
        CALENDARS.get(emp_id, []).append(new_event)
    attendees = ", ".join(participant_names)
    return {
        "status": "Success",
        "message": f"I have successfully scheduled the meeting '{title}' at {start_time_str} with {attendees}. Their calendars have been updated."
    }