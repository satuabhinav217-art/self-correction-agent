from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from config.settings import get_gemini_api_key
from src.state import AgentState
from src.sandbox import execute_code_sandbox

# Initialize the LLM once using the validated configuration key
api_key = get_gemini_api_key()
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.0, google_api_key=api_key)

def generation_node(state: AgentState) -> dict:
    """Generates code or rewrites failing code based on traceback context using Gemini."""
    retry = state.get("retry_count", 0)
    
    if retry == 0:
        # Initial code generation prompt
        prompt = f"Write full executable Python code to accomplish this task: {state['task_description']}. Return ONLY raw Python code inside a markdown block."
    else:
        # Self-correction rewrite prompt
        prompt = f"""Your previous code execution failed. Fix the code to achieve the goal.
Goal: {state['task_description']}
Failing Code:
{state['generated_code']}

Traceback Error:
{state['traceback']}

Analyze the exception and return ONLY the completely corrected Python code block."""

    response = llm.invoke([HumanMessage(content=prompt)])
    
    # Simple markdown block parser extraction
    raw_content = response.content
    code = raw_content.split("```python")[-1].split("```")[0].strip() if "```" in raw_content else raw_content.strip()
    
    return {"generated_code": code}

def execution_node(state: AgentState) -> dict:
    """Runs the code inside our custom python memory sandbox."""
    res = execute_code_sandbox(state["generated_code"])
    
    return {
        "stdout": res["output"],
        "traceback": res["error"],
        "is_successful": res["success"],
        "retry_count": state.get("retry_count", 0) + 1
    }