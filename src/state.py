from typing import TypedDict

class AgentState(TypedDict):
    task_description: str
    generated_code: str
    stdout: str
    traceback: str
    is_successful: bool
    retry_count: int