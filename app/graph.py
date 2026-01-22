from typing import TypedDict, Optional, Dict, Any
from langgraph.graph import StateGraph, END
import json

from llm import llm
from crm_tools import get_all_leads, get_lead_by_id, update_lead_fields
from crm_schema import LEAD_SCHEMA
from rag_store import db

class CRMState(TypedDict):
    user_query: str
    intent: Optional[str]
    entities: Optional[Dict[str, Any]]
    data: Optional[Any]
    response: Optional[str]
    last_lead_id: Optional[str]
    confirmed: Optional[bool]
    requires_confirmation: Optional[bool]

# -------- NLP AGENT --------
def nlp_agent(state: CRMState) -> CRMState:
    prompt = f"""
    Convert the CRM query into JSON:
    keys: intent, lead_id (optional), filters (optional)

    Query: {state['user_query']}
    """
    out = llm.invoke(prompt)

    try:
        parsed = json.loads(out)
        state["intent"] = parsed.get("intent")
        state["entities"] = parsed
    except:
        state["intent"] = "UNKNOWN"
        state["entities"] = {}

    return state

# -------- ACTION AGENT --------
def action_agent(state: CRMState) -> CRMState:
    intent = state.get("intent")
    entities = state.get("entities", {})
    lead_id = entities.get("lead_id")

    if intent == "GET_ALL":
        state["data"] = get_all_leads()

    elif intent == "GET_ONE":
        state["data"] = get_lead_by_id(lead_id)
        state["last_lead_id"] = lead_id

    elif intent == "UPDATE":
        if not state.get("confirmed"):
            state["requires_confirmation"] = True
            state["response"] = "Please confirm update"
            return state

        state["data"] = update_lead_fields(lead_id, {})
        state["last_lead_id"] = lead_id

    return state

# -------- ANALYTICS --------
def analytics_agent(state: CRMState) -> CRMState:
    data = state.get("data")
    if isinstance(data, list):
        state["response"] = f"Found {len(data)} leads."
    return state

# -------- SCHEMA AGENT --------
def schema_agent(state: CRMState) -> CRMState:
    q = state["user_query"].lower()
    for field, values in LEAD_SCHEMA.items():
        for k, v in values.items():
            if k.lower() in q:
                state["response"] = v
    return state

# -------- RAG AGENT --------
def rag_agent(state: CRMState) -> CRMState:
    q = state["user_query"].lower()
    if "why" in q or "explain" in q:
        docs = db.similarity_search(q, k=1)
        state["response"] = docs[0].page_content
    return state

def build_graph():
    g = StateGraph(CRMState)

    g.add_node("nlp", nlp_agent)
    g.add_node("action", action_agent)
    g.add_node("analytics", analytics_agent)
    g.add_node("schema", schema_agent)
    g.add_node("rag", rag_agent)

    g.set_entry_point("nlp")
    g.add_edge("nlp", "action")
    g.add_edge("action", "analytics")
    g.add_edge("analytics", "schema")
    g.add_edge("schema", "rag")
    g.add_edge("rag", END)

    return g.compile()
