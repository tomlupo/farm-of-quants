"""Autoevals scorer adapter — wraps autoevals scorers as CrewFarm custom_checks.

Usage:
    from crewfarm.scorers import check_factuality

    runner.run_step(
        ...,
        custom_checks=[check_factuality(source_text=research_output, threshold=0.7)],
    )
"""

from typing import Callable


def wrap_scorer(
    scorer: Callable,
    threshold: float,
    source_text: str,
    content_key: str = "content",
) -> Callable[[dict], str | None]:
    """Wrap any autoevals scorer as a CrewFarm custom_check.

    Args:
        scorer: An autoevals scorer function (output, expected, input) -> Score.
        threshold: Minimum score to pass (0.0-1.0).
        source_text: The reference text to compare against.
        content_key: Which parsed output key to evaluate.

    Returns:
        A custom_check function: (parsed: dict) -> str | None.
        Returns None on pass, error message on fail.
    """

    def _check(parsed: dict) -> str | None:
        content = parsed.get(content_key, "")
        if not content:
            return f"Missing '{content_key}' in output"
        result = scorer(output=content, expected=source_text, input="Evaluate quality")
        if result.score < threshold:
            rationale = ""
            if hasattr(result, "metadata") and result.metadata:
                rationale = f" Reason: {result.metadata.get('rationale', '')}"
            return f"Score {result.score:.2f} below threshold {threshold}.{rationale}"
        return None

    return _check


def check_factuality(
    source_text: str,
    threshold: float = 0.7,
    content_key: str = "content",
) -> Callable[[dict], str | None]:
    """Check if content is factually consistent with source material."""
    from autoevals.llm import Factuality

    evaluator = Factuality()
    return wrap_scorer(evaluator, threshold, source_text, content_key)


def check_closed_qa(
    question: str,
    expected_answer: str,
    threshold: float = 0.7,
    content_key: str = "content",
) -> Callable[[dict], str | None]:
    """Check if content answers a specific question correctly."""
    from autoevals.llm import ClosedQA

    evaluator = ClosedQA()

    def _check(parsed: dict) -> str | None:
        content = parsed.get(content_key, "")
        if not content:
            return f"Missing '{content_key}' in output"
        result = evaluator(output=content, expected=expected_answer, input=question)
        if result.score < threshold:
            return f"ClosedQA score {result.score:.2f} below threshold {threshold}."
        return None

    return _check


def check_signal_coherence(
    data_summary: str,
    threshold: float = 0.6,
) -> Callable[[dict], str | None]:
    """Check if an analyst signal's reasoning is coherent with its data."""
    from autoevals import LLMClassifier

    evaluator = LLMClassifier(
        name="SignalCoherence",
        prompt_template=(
            "You are a senior financial analyst reviewing an AI-generated trading signal.\n\n"
            "Financial data provided to the analyst:\n{{input}}\n\n"
            "Signal reasoning produced by the analyst:\n{{output}}\n\n"
            "Signal direction: {{expected}}\n\n"
            "Rate whether the reasoning is supported by the data:\n"
            "(A) Reasoning fully supported by provided data\n"
            "(B) Reasoning mostly supported, minor gaps\n"
            "(C) Reasoning contradicts or ignores key data points"
        ),
        choice_scores={"A": 1.0, "B": 0.6, "C": 0.0},
        use_cot=True,
    )

    def _check(parsed: dict) -> str | None:
        reasoning = parsed.get("reasoning", "")
        signal = parsed.get("signal", "")
        if not reasoning:
            return "Missing 'reasoning' in signal output"
        result = evaluator(
            output=reasoning,
            expected=signal,
            input=data_summary,
        )
        if result.score < threshold:
            return f"Signal coherence {result.score:.2f} below threshold {threshold}."
        return None

    return _check
