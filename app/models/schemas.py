from pydantic import BaseModel
from typing import List, Dict, Any

class ExecuteRequest(BaseModel):
    user_id: str
    input: str


class StepResult(BaseModel):
    step: str
    status: str
    output: Dict[str, Any]


class ExecuteResponse(BaseModel):
    workflow_id: str
    status: str
    steps: List[StepResult]
    result: Dict[str, Any]