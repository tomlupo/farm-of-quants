"""Tests for autoevals scorer adapter."""

from crewfarm.scorers import wrap_scorer


def test_wrap_scorer_passes_on_high_score():
    """A custom scorer that always returns 1.0 should pass."""
    from autoevals import Score

    def always_pass(output, expected, input):
        return Score(name="test", score=1.0)

    checker = wrap_scorer(always_pass, threshold=0.5, source_text="test")
    result = checker({"content": "anything"})
    assert result is None  # None = passed


def test_wrap_scorer_fails_on_low_score():
    """A custom scorer that always returns 0.0 should fail."""
    from autoevals import Score

    def always_fail(output, expected, input):
        return Score(name="test", score=0.0)

    checker = wrap_scorer(always_fail, threshold=0.5, source_text="test")
    result = checker({"content": "anything"})
    assert result is not None  # error message = failed
    assert "0.00" in result
    assert "0.5" in result
