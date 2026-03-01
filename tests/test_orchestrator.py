"""Tests for FarmOrchestrator — unit tests with mocked pipeline."""

import sys
import types
from unittest.mock import patch

# Stub out fund.agents.config before importing orchestrator so we don't
# trigger the heavy agent import chain during tests.
_stub_config = types.ModuleType("fund.agents.config")
_stub_config.get_analyst_nodes = lambda: {"test": ("test_agent", lambda s: s)}
sys.modules["fund.agents.config"] = _stub_config

from orchestrator import FarmOrchestrator


def test_run_analysis_returns_signals():
    """Verify run_analysis calls the LangGraph pipeline and returns signals."""
    mock_signals = {
        "warren_buffett_agent": {
            "NVDA": {"signal": "bullish", "confidence": 85, "reasoning": "test"},
        },
    }
    mock_decisions = {
        "NVDA": {
            "action": "buy",
            "quantity": 10,
            "confidence": 80,
            "reasoning": "test",
        },
    }

    with patch("orchestrator.run_hedge_fund") as mock_run:
        mock_run.return_value = {
            "decisions": mock_decisions,
            "analyst_signals": mock_signals,
        }
        orch = FarmOrchestrator(db_path=":memory:")
        result = orch.run_analysis(["NVDA"])

    assert "analyst_signals" in result
    assert "decisions" in result
    assert "NVDA" in result["analyst_signals"]["warren_buffett_agent"]


def test_run_trades_simulate():
    """Verify run_trades in simulate mode doesn't require Alpaca."""
    orch = FarmOrchestrator(db_path=":memory:")
    decisions = {
        "NVDA": {
            "action": "buy",
            "quantity": 10,
            "confidence": 80,
            "reasoning": "test",
        },
    }
    prices = {"NVDA": 142.30}
    trades = orch.run_trades(decisions, prices, mode="simulate")
    assert len(trades) == 1
    assert trades[0].success is True
