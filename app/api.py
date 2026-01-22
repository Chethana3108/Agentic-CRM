from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from uuid import uuid4
from typing import Dict, Any
import uvicorn

from app.graph import build_graph
from app.models import QueryRequest, QueryResponse

# =========================
# FASTAPI APP INIT
# =========================

app = FastAPI(
    title="Agentic CRM AI",
    description="LangGraph-based Agentic AI for Vtiger CRM Leads",
    version="2.0.0"
)

# =========================
# CORS (for UI / Postman / Frontend)
# =========================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # tighten later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# BUILD LANGGRAPH ON STARTUP
# =========================

crm_graph = build_graph()

# =========================
# MAIN QUERY ENDPOINT
# =========================

@app.post("/query", response_model=QueryResponse)
def query_crm(request: QueryRequest):
    """
    Main AI endpoint.
    Handles:
    - Natural language CRM queries
    - Conversational memory
    - Confirmation-based updates
    """

    try:
        # ---- THREAD / SESSION HANDLING ----
        thread_id = request.thread_id or str(uuid4())

        # ---- INITIAL STATE FOR LANGGRAPH ----
        initial_state: Dict[str, Any] = {
            "user_query": request.query,
            "intent": None,
            "entities": None,
            "data": None,
            "response": None,
            "last_lead_id": None,
            "confirmed": request.confirm,
            "requires_confirmation": None
        }

        # ---- RUN LANGGRAPH ----
        final_state = crm_graph.invoke(
            initial_state,
            config={
                "configurable": {
                    "thread_id": thread_id
                }
            }
        )

        # ---- SAFETY: CONFIRMATION REQUIRED ----
        if final_state.get("requires_confirmation"):
            return QueryResponse(
                success=False,
                thread_id=thread_id,
                message=final_state.get("response"),
                data=None
            )

        # ---- NORMAL SUCCESS RESPONSE ----
        return QueryResponse(
            success=True,
            thread_id=thread_id,
            message=final_state.get("response") or "Request processed successfully",
            data=final_state.get("data")
        )

    except Exception as e:
        # ---- HARD FAILURE ----
        raise HTTPException(
            status_code=500,
            detail=f"CRM AI error: {str(e)}"
        )


# =========================
# HEALTH CHECK
# =========================

@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "agentic-crm-ai",
        "version": "2.0.0"
    }

if __name__ == "__main__":

    uvicorn.run(
        "app.api:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
