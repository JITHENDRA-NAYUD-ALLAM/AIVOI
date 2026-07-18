import json
from datetime import datetime
from typing import Annotated, Optional

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from sqlalchemy.orm import Session
from typing_extensions import TypedDict

from app.config import settings
from app.crud import (
    create_interaction,
    get_hcp,
    get_hcps,
    get_interaction,
    get_interactions,
    update_interaction,
)
from app.schemas import InteractionCreate, InteractionUpdate


SYSTEM_PROMPT = """You are an AI assistant for a pharmaceutical CRM system helping field reps log HCP (Healthcare Professional) interactions.

You have access to these tools:
- log_interaction: Create a new interaction from natural language or structured data
- edit_interaction: Update an existing interaction by ID
- search_hcp: Search for HCPs by name, specialty, or institution
- summarize_voice_notes: Summarize a voice note transcript and extract key fields
- generate_follow_up_actions: Generate AI-suggested follow-up actions for an interaction
- analyze_sentiment: Analyze sentiment from interaction text

Decide which tool(s) to call based on the user's request. For logging interactions from chat, use log_interaction.
For editing, use edit_interaction with the interaction_id. For finding doctors, use search_hcp.
For voice notes, use summarize_voice_notes. For follow-ups, use generate_follow_up_actions.
For sentiment analysis, use analyze_sentiment.

Always respond helpfully after using tools. Be concise and professional."""


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    db: Session
    interaction_id: Optional[int]
    current_form: Optional[dict]
    tool_result: Optional[dict]


def _get_llm():
    return ChatGroq(
        model=settings.GROQ_MODEL,
        api_key=settings.GROQ_API_KEY,
        temperature=0.2,
    )


def _parse_json_from_llm(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}") + 1
        if start >= 0 and end > start:
            return json.loads(text[start:end])
        return {}


def create_tools(db: Session, interaction_id: Optional[int] = None, current_form: Optional[dict] = None):
    llm = _get_llm()

    @tool
    def log_interaction(description: str) -> str:
        """Log a new HCP interaction from natural language description. Extracts HCP name, type, date, topics, sentiment, outcomes, etc."""
        extract_prompt = f"""Extract interaction details from this description into JSON:
{description}

Return ONLY valid JSON with these fields (use null for missing):
{{
  "hcp_name": "string",
  "interaction_type": "Meeting|Call|Email|Conference",
  "interaction_date": "ISO datetime or null",
  "attendees": "string or null",
  "topics_discussed": "string or null",
  "materials_shared": "string or null",
  "samples_distributed": "string or null",
  "sentiment": "Positive|Neutral|Negative",
  "outcomes": "string or null",
  "follow_up_actions": "string or null"
}}"""
        response = llm.invoke([HumanMessage(content=extract_prompt)])
        data = _parse_json_from_llm(response.content)

        hcp_name = data.get("hcp_name") or "Unknown HCP"
        hcps = get_hcps(db, search=hcp_name, limit=1)
        hcp_id = hcps[0].id if hcps else None

        interaction_date = data.get("interaction_date")
        if interaction_date:
            try:
                parsed_date = datetime.fromisoformat(interaction_date.replace("Z", "+00:00"))
            except ValueError:
                parsed_date = datetime.now()
        else:
            parsed_date = datetime.now()

        interaction = InteractionCreate(
            hcp_id=hcp_id,
            hcp_name=hcp_name,
            interaction_type=data.get("interaction_type") or "Meeting",
            interaction_date=parsed_date,
            attendees=data.get("attendees"),
            topics_discussed=data.get("topics_discussed"),
            materials_shared=data.get("materials_shared"),
            samples_distributed=data.get("samples_distributed"),
            sentiment=data.get("sentiment") or "Neutral",
            outcomes=data.get("outcomes"),
            follow_up_actions=data.get("follow_up_actions"),
        )
        db_interaction = create_interaction(db, interaction)
        db.refresh(db_interaction)

        followup_prompt = f"""Based on this interaction, suggest 3 follow-up actions as a JSON array of strings:
HCP: {hcp_name}
Topics: {data.get('topics_discussed', '')}
Outcomes: {data.get('outcomes', '')}
Return ONLY a JSON array like ["action1", "action2", "action3"]"""
        followup_response = llm.invoke([HumanMessage(content=followup_prompt)])
        followups = _parse_json_from_llm(followup_response.content)
        if isinstance(followups, list):
            followup_str = json.dumps(followups)
            update_interaction(db, db_interaction.id, InteractionUpdate(ai_suggested_followups=followup_str))
            db.refresh(db_interaction)

        result = {
            "success": True,
            "interaction_id": db_interaction.id,
            "interaction": {
                "id": db_interaction.id,
                "hcp_name": db_interaction.hcp_name,
                "interaction_type": db_interaction.interaction_type,
                "interaction_date": db_interaction.interaction_date.isoformat(),
                "attendees": db_interaction.attendees,
                "topics_discussed": db_interaction.topics_discussed,
                "materials_shared": db_interaction.materials_shared,
                "samples_distributed": db_interaction.samples_distributed,
                "sentiment": db_interaction.sentiment,
                "outcomes": db_interaction.outcomes,
                "follow_up_actions": db_interaction.follow_up_actions,
                "ai_suggested_followups": db_interaction.ai_suggested_followups,
            },
        }
        return json.dumps(result)

    @tool
    def edit_interaction(interaction_id: int, updates_description: str) -> str:
        """Edit an existing interaction. Provide interaction_id and natural language description of changes."""
        db_interaction = get_interaction(db, interaction_id)
        if not db_interaction:
            return json.dumps({"success": False, "error": f"Interaction {interaction_id} not found"})

        current = {
            "hcp_name": db_interaction.hcp_name,
            "interaction_type": db_interaction.interaction_type,
            "attendees": db_interaction.attendees,
            "topics_discussed": db_interaction.topics_discussed,
            "materials_shared": db_interaction.materials_shared,
            "samples_distributed": db_interaction.samples_distributed,
            "sentiment": db_interaction.sentiment,
            "outcomes": db_interaction.outcomes,
            "follow_up_actions": db_interaction.follow_up_actions,
        }

        extract_prompt = f"""Current interaction data:
{json.dumps(current)}

Apply these updates: {updates_description}

Return ONLY valid JSON with fields to update (only include changed fields):
{{
  "hcp_name": "string",
  "interaction_type": "string",
  "attendees": "string",
  "topics_discussed": "string",
  "materials_shared": "string",
  "samples_distributed": "string",
  "sentiment": "Positive|Neutral|Negative",
  "outcomes": "string",
  "follow_up_actions": "string"
}}"""
        response = llm.invoke([HumanMessage(content=extract_prompt)])
        data = _parse_json_from_llm(response.content)
        data = {k: v for k, v in data.items() if v is not None}

        updated = update_interaction(db, interaction_id, InteractionUpdate(**data))
        result = {
            "success": True,
            "interaction_id": updated.id,
            "interaction": {
                "id": updated.id,
                "hcp_name": updated.hcp_name,
                "interaction_type": updated.interaction_type,
                "interaction_date": updated.interaction_date.isoformat(),
                "attendees": updated.attendees,
                "topics_discussed": updated.topics_discussed,
                "materials_shared": updated.materials_shared,
                "samples_distributed": updated.samples_distributed,
                "sentiment": updated.sentiment,
                "outcomes": updated.outcomes,
                "follow_up_actions": updated.follow_up_actions,
                "ai_suggested_followups": updated.ai_suggested_followups,
            },
        }
        return json.dumps(result)

    @tool
    def search_hcp(query: str) -> str:
        """Search for HCPs (Healthcare Professionals) by name, specialty, or institution."""
        hcps = get_hcps(db, search=query, limit=10)
        interactions = get_interactions(db, search=query, limit=5)
        result = {
            "hcps": [
                {
                    "id": h.id,
                    "name": h.name,
                    "specialty": h.specialty,
                    "institution": h.institution,
                }
                for h in hcps
            ],
            "recent_interactions": [
                {
                    "id": i.id,
                    "hcp_name": i.hcp_name,
                    "interaction_type": i.interaction_type,
                    "interaction_date": i.interaction_date.isoformat(),
                    "topics_discussed": i.topics_discussed,
                    "sentiment": i.sentiment,
                }
                for i in interactions
            ],
        }
        return json.dumps(result)

    @tool
    def summarize_voice_notes(transcript: str) -> str:
        """Summarize a voice note transcript and extract interaction fields."""
        prompt = f"""Summarize this voice note from a pharma rep's HCP meeting and extract key fields.

Transcript:
{transcript}

Return ONLY valid JSON:
{{
  "summary": "concise summary",
  "hcp_name": "string or null",
  "topics_discussed": "string or null",
  "outcomes": "string or null",
  "follow_up_actions": "string or null",
  "sentiment": "Positive|Neutral|Negative",
  "materials_shared": "string or null",
  "samples_distributed": "string or null"
}}"""
        response = llm.invoke([HumanMessage(content=prompt)])
        data = _parse_json_from_llm(response.content)
        return json.dumps({"success": True, **data})

    @tool
    def generate_follow_up_actions(interaction_id: int) -> str:
        """Generate AI-suggested follow-up actions for an existing interaction."""
        db_interaction = get_interaction(db, interaction_id)
        if not db_interaction:
            if current_form:
                context = current_form
            else:
                return json.dumps({"success": False, "error": "Interaction not found"})
        else:
            context = {
                "hcp_name": db_interaction.hcp_name,
                "topics_discussed": db_interaction.topics_discussed,
                "outcomes": db_interaction.outcomes,
                "sentiment": db_interaction.sentiment,
                "materials_shared": db_interaction.materials_shared,
            }

        prompt = f"""Based on this HCP interaction, suggest 3 specific follow-up actions for a pharma field rep.

Interaction:
{json.dumps(context)}

Return ONLY a JSON array of 3 action strings, e.g. ["Schedule follow-up meeting in 2 weeks", "Send product brochure", "Add to advisory board list"]"""
        response = llm.invoke([HumanMessage(content=prompt)])
        followups = _parse_json_from_llm(response.content)
        if not isinstance(followups, list):
            followups = [str(followups)]

        if db_interaction:
            update_interaction(
                db, interaction_id, InteractionUpdate(ai_suggested_followups=json.dumps(followups))
            )

        return json.dumps({"success": True, "suggested_followups": followups})

    @tool
    def analyze_sentiment(text: str) -> str:
        """Analyze the sentiment of interaction text (Positive, Neutral, or Negative)."""
        prompt = f"""Analyze the sentiment of this HCP interaction text for a pharmaceutical CRM.

Text:
{text}

Return ONLY valid JSON:
{{
  "sentiment": "Positive|Neutral|Negative",
  "confidence": "high|medium|low",
  "reasoning": "brief explanation"
}}"""
        response = llm.invoke([HumanMessage(content=prompt)])
        data = _parse_json_from_llm(response.content)
        return json.dumps({"success": True, **data})

    return [
        log_interaction,
        edit_interaction,
        search_hcp,
        summarize_voice_notes,
        generate_follow_up_actions,
        analyze_sentiment,
    ]


def build_agent_graph(db: Session, interaction_id: Optional[int] = None, current_form: Optional[dict] = None):
    tools = create_tools(db, interaction_id, current_form)
    llm = _get_llm().bind_tools(tools)
    tool_node = ToolNode(tools)

    def agent_node(state: AgentState):
        messages = state["messages"]
        context_msg = ""
        if state.get("interaction_id"):
            context_msg += f"\nCurrent interaction ID: {state['interaction_id']}"
        if state.get("current_form"):
            context_msg += f"\nCurrent form data: {json.dumps(state['current_form'])}"

        system = SystemMessage(content=SYSTEM_PROMPT + context_msg)
        response = llm.invoke([system] + messages)
        return {"messages": [response]}

    def should_continue(state: AgentState):
        last_message = state["messages"][-1]
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        return END

    graph = StateGraph(AgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)
    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")
    return graph.compile()


def run_agent(
    db: Session,
    message: str,
    history: list[dict] | None = None,
    interaction_id: int | None = None,
    current_form: dict | None = None,
) -> dict:
    graph = build_agent_graph(db, interaction_id, current_form)

    messages = []
    if history:
        for msg in history[-10:]:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            else:
                messages.append(AIMessage(content=msg["content"]))
    messages.append(HumanMessage(content=message))

    result = graph.invoke(
        {
            "messages": messages,
            "db": db,
            "interaction_id": interaction_id,
            "current_form": current_form,
            "tool_result": None,
        }
    )

    final_messages = result["messages"]
    reply = ""
    tool_used = None
    interaction_data = None
    form_updates = None
    suggested_followups = None
    hcps = None

    for msg in final_messages:
        if isinstance(msg, AIMessage):
            if msg.content:
                reply = msg.content
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                tool_used = msg.tool_calls[0]["name"]
        elif isinstance(msg, ToolMessage):
            try:
                tool_data = json.loads(msg.content)
                if tool_data.get("interaction"):
                    interaction_data = tool_data["interaction"]
                    form_updates = tool_data["interaction"]
                if tool_data.get("suggested_followups"):
                    suggested_followups = tool_data["suggested_followups"]
                if tool_data.get("hcps"):
                    hcps = tool_data["hcps"]
                if tool_data.get("summary") and not form_updates:
                    form_updates = {
                        "voice_note_summary": tool_data.get("summary"),
                        "topics_discussed": tool_data.get("topics_discussed"),
                        "outcomes": tool_data.get("outcomes"),
                        "follow_up_actions": tool_data.get("follow_up_actions"),
                        "sentiment": tool_data.get("sentiment"),
                        "hcp_name": tool_data.get("hcp_name"),
                        "materials_shared": tool_data.get("materials_shared"),
                        "samples_distributed": tool_data.get("samples_distributed"),
                    }
                if tool_data.get("sentiment") and tool_data.get("reasoning"):
                    form_updates = form_updates or {}
                    form_updates["sentiment"] = tool_data["sentiment"]
            except (json.JSONDecodeError, TypeError):
                pass

    if not reply:
        reply = "I've processed your request. Let me know if you need anything else."

    return {
        "reply": reply,
        "tool_used": tool_used,
        "interaction": interaction_data,
        "form_updates": form_updates,
        "suggested_followups": suggested_followups,
        "hcps": hcps,
    }
