"""LangGraph tool definitions for the HCP CRM AI agent.

Tools (6):
1. log_interaction       - Create interaction from natural language
2. edit_interaction      - Update existing interaction
3. search_hcp            - Search HCPs and past interactions
4. summarize_voice_notes - Summarize voice transcript
5. generate_follow_up_actions - AI follow-up suggestions
6. analyze_sentiment     - Sentiment analysis

Implementation lives in graph.py (create_tools + build_agent_graph).
"""

from app.agent.graph import build_agent_graph, run_agent

__all__ = ["build_agent_graph", "run_agent"]
