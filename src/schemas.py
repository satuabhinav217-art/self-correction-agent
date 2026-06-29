from pydantic import BaseModel
from typing import Optional

class AuditRequest(BaseModel):
    task_description: str
    max_retries: Optional[int] = 3

class AuditResponse(BaseModel):
    success: bool
    attempts_used: int
    stdout: Optional[str] = None
    traceback: Optional[str] = None
    generated_code: Optional[str] = None