from fastapi import FastAPI
from app.models.schemas import ExecuteRequest
from app.services.workflow_service import execute_workflow
from app.services.db_service import get_recent_workflows, get_tasks

app = FastAPI()

@app.post("/execute")
def execute(req: ExecuteRequest):
    return execute_workflow(req)

@app.get("/memory/{user_id}")
def get_memory(user_id: str):
    return {
        "recent_workflows": get_recent_workflows(user_id),
        "tasks": get_tasks(user_id)
    }