"""LangGraph agent state — shared state passed through all graph nodes."""

import json
import operator
from typing import Any

from langchain_core.messages import BaseMessage
from typing_extensions import Annotated, Sequence, TypedDict


def merge_dicts(a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any]:
    return {**a, **b}


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    data: Annotated[dict[str, Any], merge_dicts]
    metadata: Annotated[dict[str, Any], merge_dicts]


def show_agent_reasoning(output, agent_name: str):
    """Pretty-print agent reasoning to console."""
    print(f"\n{'=' * 10} {agent_name.center(28)} {'=' * 10}")
    if isinstance(output, dict):
        print(json.dumps(output, indent=2, default=str))
    else:
        print(output)
