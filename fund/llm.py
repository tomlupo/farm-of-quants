"""LLM call utility — structured output via OpenRouter."""

import logging

from langchain_openai import ChatOpenAI
from pydantic import BaseModel

from fund.graph.state import AgentState

logger = logging.getLogger(__name__)


def get_model(model_name: str = "anthropic/claude-sonnet-4-6") -> ChatOpenAI:
    """Get a LangChain chat model via OpenRouter."""
    import os

    return ChatOpenAI(
        model=model_name,
        openai_api_key=os.environ["OPENROUTER_API_KEY"],
        openai_api_base="https://openrouter.ai/api/v1",
        temperature=0.3,
    )


def call_llm(
    prompt,
    pydantic_model: type[BaseModel],
    agent_name: str | None = None,
    state: AgentState | None = None,
    max_retries: int = 3,
    default_factory=None,
) -> BaseModel:
    """Call LLM with structured output, returning a Pydantic model instance."""
    model_name = "anthropic/claude-sonnet-4-6"
    if state:
        model_name = state.get("metadata", {}).get("model_name", model_name)

    llm = get_model(model_name)
    llm = llm.with_structured_output(pydantic_model, method="json_mode")

    for attempt in range(max_retries):
        try:
            return llm.invoke(prompt)
        except Exception as e:
            logger.warning(
                "LLM call attempt %d/%d failed: %s", attempt + 1, max_retries, e
            )
            if attempt == max_retries - 1:
                if default_factory:
                    return default_factory()
                return _create_default(pydantic_model)

    return _create_default(pydantic_model)


def _create_default(model_class: type[BaseModel]) -> BaseModel:
    """Create safe default response from Pydantic model field types."""
    defaults = {}
    for name, field in model_class.model_fields.items():
        ann = field.annotation
        if ann == str:
            defaults[name] = "Error in analysis"
        elif ann == float:
            defaults[name] = 0.0
        elif ann == int:
            defaults[name] = 0
        elif hasattr(ann, "__args__"):
            defaults[name] = ann.__args__[0]
        else:
            defaults[name] = None
    return model_class(**defaults)
