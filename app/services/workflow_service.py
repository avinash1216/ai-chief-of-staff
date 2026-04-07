import uuid
from app.agents.orchestrator import run_orchestrator
from app.agents.verifier import verify
from app.services.db_service import save_workflow

def execute_workflow(req):
    workflow_id = str(uuid.uuid4())

    results = run_orchestrator(req.input)

    verification = verify(results)

    response = {
        "workflow_id": workflow_id,
        "status": verification["status"],
        "steps": results,
        "result": {
            "verification": verification
        }
    }

    # 🔥 STORE EVERYTHING
    save_workflow(
        workflow_id=workflow_id,
        user_id=req.user_id,
        input_text=req.input,
        steps=results,
        result=response["result"]
    )

    return response