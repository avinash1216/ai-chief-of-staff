from app.tools.calendar_tool import reschedule_event

def handle_calendar(step):
    return reschedule_event(**step["params"])