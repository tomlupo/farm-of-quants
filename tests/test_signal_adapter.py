"""Tests for signal adapter — converts LangGraph signals to CrewFarm KEY:value."""

from fund.signal_adapter import signals_to_context, signals_to_summary


def test_signals_to_context():
    signals = {
        "warren_buffett_agent": {
            "NVDA": {"signal": "bullish", "confidence": 85, "reasoning": "Strong moat"},
        },
        "technical_analyst_agent": {
            "NVDA": {
                "signal": "neutral",
                "confidence": 60,
                "reasoning": "Mixed signals",
            },
        },
    }
    context = signals_to_context(signals)
    assert "WARREN_BUFFETT_AGENT_NVDA_SIGNAL: bullish" in context
    assert "WARREN_BUFFETT_AGENT_NVDA_CONFIDENCE: 85" in context
    assert "TECHNICAL_ANALYST_AGENT_NVDA_SIGNAL: neutral" in context


def test_signals_to_summary():
    signals = {
        "warren_buffett_agent": {
            "NVDA": {"signal": "bullish", "confidence": 85, "reasoning": "Strong moat"},
            "AAPL": {"signal": "neutral", "confidence": 50, "reasoning": "Fair value"},
        },
        "technical_analyst_agent": {
            "NVDA": {"signal": "bullish", "confidence": 70, "reasoning": "Uptrend"},
            "AAPL": {"signal": "bearish", "confidence": 65, "reasoning": "Downtrend"},
        },
    }
    summary = signals_to_summary(signals)
    assert "NVDA" in summary
    assert "AAPL" in summary
    assert "bullish" in summary.lower()
