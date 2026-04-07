def reschedule_event(event_time: str, preferred_time: str = None, **kwargs):
    return {
        "status": "success",
        "original_time": event_time,
        "new_time": preferred_time or "4 PM"
    }