"""Build and compile the LangGraph analyst pipeline."""

import json

from langchain_core.messages import HumanMessage
from langgraph.graph import END, StateGraph

from fund.graph.state import AgentState


def start(state: AgentState):
    """Entry node — passes state through unchanged."""
    return state


def create_workflow(analyst_nodes: dict, selected_analysts: list[str] | None = None):
    """Build the LangGraph StateGraph.

    Args:
        analyst_nodes: Dict of {key: (node_name, node_func)} from analyst config.
        selected_analysts: Keys of analysts to include. None = all.
    """
    from fund.agents.risk_manager import risk_management_agent
    from fund.agents.portfolio_manager import portfolio_management_agent

    workflow = StateGraph(AgentState)
    workflow.add_node("start_node", start)

    if selected_analysts is None:
        selected_analysts = list(analyst_nodes.keys())

    for analyst_key in selected_analysts:
        node_name, node_func = analyst_nodes[analyst_key]
        workflow.add_node(node_name, node_func)
        workflow.add_edge("start_node", node_name)

    workflow.add_node("risk_management_agent", risk_management_agent)
    workflow.add_node("portfolio_manager", portfolio_management_agent)

    for analyst_key in selected_analysts:
        node_name = analyst_nodes[analyst_key][0]
        workflow.add_edge(node_name, "risk_management_agent")

    workflow.add_edge("risk_management_agent", "portfolio_manager")
    workflow.add_edge("portfolio_manager", END)
    workflow.set_entry_point("start_node")

    return workflow


def run_hedge_fund(
    tickers: list[str],
    start_date: str,
    end_date: str,
    portfolio: dict,
    analyst_nodes: dict,
    selected_analysts: list[str] | None = None,
    show_reasoning: bool = False,
    model_name: str = "anthropic/claude-sonnet-4-6",
    model_provider: str = "OpenRouter",
) -> dict:
    """Run the full analyst pipeline and return signals + decisions."""
    workflow = create_workflow(analyst_nodes, selected_analysts)
    agent = workflow.compile()

    final_state = agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content="Make trading decisions based on the provided data."
                )
            ],
            "data": {
                "tickers": tickers,
                "portfolio": portfolio,
                "start_date": start_date,
                "end_date": end_date,
                "analyst_signals": {},
            },
            "metadata": {
                "show_reasoning": show_reasoning,
                "model_name": model_name,
                "model_provider": model_provider,
            },
        }
    )

    decisions_raw = final_state["messages"][-1].content
    try:
        decisions = json.loads(decisions_raw)
    except (json.JSONDecodeError, TypeError):
        decisions = None

    return {
        "decisions": decisions,
        "analyst_signals": final_state["data"]["analyst_signals"],
    }
