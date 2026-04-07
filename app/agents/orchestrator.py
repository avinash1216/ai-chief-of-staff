from app.agents.planner import plan_tasks
from app.agents.calendar_agent import handle_calendar
from app.agents.task_agent import handle_task
from app.agents.notes_agent import handle_notes

AGENT_MAP = {
    "calendar_agent": handle_calendar,
    "task_agent": handle_task,
    "notes_agent": handle_notes
}

def run_orchestrator(user_input: str, user_id: str = "default"):
    plan = plan_tasks(user_input)

    results = []

    for step in plan:
        agent_name = step["agent"]
        handler = AGENT_MAP.get(agent_name)

        if not handler:
            continue

        output = handler({**step, "user_id": user_id})

        results.append({
            "step": agent_name,
            "status": output.get("status"),
            "output": output,
            "reasoning": step  # 👈 ADD THIS
        })
    return results