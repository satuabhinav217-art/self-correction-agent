from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableConfig
from src.state import AgentState
from src.nodes import generation_node, execution_node

def router_edge(state: AgentState, config: RunnableConfig):
    """Evaluates routing rules using dynamic runtime configuration values."""
    if state["is_successful"]:
        return "success"
    
    # Extract dynamic override configuration payload from network traffic, falling back to 3
    configurable_params = config.get("configurable", {})
    max_allowed_retries = configurable_params.get("max_retries", 3)
    
    if state["retry_count"] >= max_allowed_retries:
        return "max_retries"
        
    return "fix_code"

# Compile and export the workflow graph application instance
workflow = StateGraph(AgentState)

workflow.add_node("generate_code", generation_node)
workflow.add_node("execute_code", execution_node)

workflow.set_entry_point("generate_code")
workflow.add_edge("generate_code", "execute_code")

workflow.add_conditional_edges(
    "execute_code",
    router_edge,
    {
        "success": END,
        "max_retries": END,
        "fix_code": "generate_code"
    }
)

compiled_app = workflow.compile()