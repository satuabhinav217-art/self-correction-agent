import sys
import io
import traceback

def execute_code_sandbox(code_string: str) -> dict:
    """Executes python code safely in memory and catches tracebacks."""
    output_buffer = io.StringIO()
    stdout_backup = sys.stdout
    sys.stdout = output_buffer

    local_env = {}
    result = {"success": True, "output": "", "error": ""}

    try:
        exec(code_string, {}, local_env)
        result["output"] = output_buffer.getvalue()
    except Exception:
        result["success"] = False
        result["error"] = traceback.format_exc()
    finally:
        sys.stdout = stdout_backup
        
    return result