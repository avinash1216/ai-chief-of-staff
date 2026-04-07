from app.tools.task_tool import create_task

def handle_task(step):
    return create_task(
        title=step["params"]["title"],
        user_id=step.get("user_id", "default")
    )