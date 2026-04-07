import uuid
from app.services.db_service import save_task

def create_task(title: str, user_id: str = "default"):
    task_id = str(uuid.uuid4())

    task = {
        "task_id": task_id,
        "user_id": user_id,
        "title": title,
        "status": "pending"
    }

    save_task(task)

    return {
        "status": "success",
        "task_id": task_id,
        "title": title
    }