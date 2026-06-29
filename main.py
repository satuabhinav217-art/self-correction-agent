import uvicorn
import logging
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from src.schemas import AuditRequest, AuditResponse
from src.agent_graph import compiled_app

# Configure production logging to track network-triggered graph passes
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("production_agent")

app = FastAPI(
    title="Self-Correcting LLM Coding Sandbox Agent",
    description="Production endpoint connecting network traffic to a LangGraph state machine.",
    version="1.0.0"
)

# Enable CORS for front-end dashboard connectivity
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    return {"status": "healthy"}

@app.post(
    "/v1/audit", 
    response_model=AuditResponse, 
    status_code=status.HTTP_200_OK,
    summary="Trigger the LangGraph workflow via HTTP network traffic.")
async def audit_code_task(payload: AuditRequest):
    logger.info(f"Incoming network request received. Task: '{payload.task_description[:50]}...'")
    
    try:
        initial_state = {
            "task_description": payload.task_description,
            "generated_code": None,
            "stdout": None,
            "traceback": None,
            "is_successful": False,
            "retry_count": 0
        }
        
        logger.info("Injecting state payload into LangGraph engine...")
        
        # Pass execution control to LangGraph along with dynamic network parameter overrides
        final_state = await compiled_app.ainvoke(
            initial_state,
            config={"configurable": {"max_retries": payload.max_retries}}
        )
        
        logger.info(f"Graph execution complete. Success status: {final_state['is_successful']}")
        
        return AuditResponse(
            success=final_state["is_successful"],
            attempts_used=final_state["retry_count"],
            stdout=final_state.get("stdout"),
            traceback=final_state.get("traceback"),
            generated_code=final_state.get("generated_code")
        )

    except Exception as e:
        logger.error(f"Uncaught exception in workflow router: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while processing your request through the workflow engine."
        )

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)