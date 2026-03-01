"""Tests for extended StateTracker tables (signals, trades, content)."""

import os
import tempfile

from crewfarm.state import StateTracker


def test_log_and_get_signals():
    with tempfile.NamedTemporaryFile(suffix=".sqlite", delete=False) as f:
        db_path = f.name
    try:
        tracker = StateTracker(db_path)
        run_id = tracker.create_run("test-workflow", "test task")

        tracker.log_signal(
            run_id=run_id,
            agent_id="warren_buffett_agent",
            ticker="NVDA",
            signal="bullish",
            confidence=85.0,
            reasoning="Strong fundamentals",
        )

        signals = tracker.get_signals(run_id)
        assert len(signals) == 1
        assert signals[0]["agent_id"] == "warren_buffett_agent"
        assert signals[0]["ticker"] == "NVDA"
        assert signals[0]["signal"] == "bullish"
        assert signals[0]["confidence"] == 85.0
        tracker.close()
    finally:
        os.unlink(db_path)


def test_log_and_get_trades():
    with tempfile.NamedTemporaryFile(suffix=".sqlite", delete=False) as f:
        db_path = f.name
    try:
        tracker = StateTracker(db_path)
        run_id = tracker.create_run("test-workflow", "test task")

        tracker.log_trade(
            run_id=run_id,
            ticker="NVDA",
            action="buy",
            quantity=50,
            price=142.30,
            confidence=82,
            reasoning="12/18 analysts bullish",
            mode="simulate",
        )

        trades = tracker.get_trades(run_id)
        assert len(trades) == 1
        assert trades[0]["ticker"] == "NVDA"
        assert trades[0]["action"] == "buy"
        assert trades[0]["quantity"] == 50
        tracker.close()
    finally:
        os.unlink(db_path)


def test_log_and_get_content():
    with tempfile.NamedTemporaryFile(suffix=".sqlite", delete=False) as f:
        db_path = f.name
    try:
        tracker = StateTracker(db_path)
        run_id = tracker.create_run("test-workflow", "test task")

        tracker.log_content(
            run_id=run_id,
            content_type="twitter",
            platform="twitter",
            content="1/ NVDA analysis thread...",
        )

        content = tracker.get_content(run_id)
        assert len(content) == 1
        assert content[0]["content_type"] == "twitter"
        assert "NVDA" in content[0]["content"]
        tracker.close()
    finally:
        os.unlink(db_path)
