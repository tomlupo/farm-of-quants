"""Tests for trade executors."""

from fund.execution.simulator import SimulatorExecutor


def test_simulator_buy():
    portfolio = {
        "cash": 100000.0,
        "positions": {"NVDA": {"long": 0, "short": 0}},
    }
    executor = SimulatorExecutor(portfolio)
    result = executor.execute("NVDA", "buy", 10, 142.30)
    assert result.success is True
    assert portfolio["cash"] == 100000.0 - (10 * 142.30)
    assert portfolio["positions"]["NVDA"]["long"] == 10


def test_simulator_sell():
    portfolio = {
        "cash": 0.0,
        "positions": {"NVDA": {"long": 50, "short": 0}},
    }
    executor = SimulatorExecutor(portfolio)
    result = executor.execute("NVDA", "sell", 10, 150.0)
    assert result.success is True
    assert portfolio["cash"] == 1500.0
    assert portfolio["positions"]["NVDA"]["long"] == 40


def test_simulator_hold():
    portfolio = {"cash": 100000.0, "positions": {}}
    executor = SimulatorExecutor(portfolio)
    result = executor.execute("NVDA", "hold", 0, 142.30)
    assert result.success is True
    assert portfolio["cash"] == 100000.0


def test_simulator_insufficient_cash():
    portfolio = {"cash": 100.0, "positions": {}}
    executor = SimulatorExecutor(portfolio)
    result = executor.execute("NVDA", "buy", 100, 142.30)
    assert result.success is False
