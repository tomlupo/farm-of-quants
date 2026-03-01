"""Convert LangGraph analyst_signals dict to CrewFarm KEY:value format.

This bridges the two frameworks: LangGraph produces structured dicts,
CrewFarm content crews expect KEY: value text in task descriptions.
"""


def signals_to_context(analyst_signals: dict) -> str:
    """Convert analyst_signals to CrewFarm KEY:value text block.

    Input format (from LangGraph):
        {"warren_buffett_agent": {"NVDA": {"signal": "bullish", "confidence": 85, ...}}}

    Output format (for CrewFarm task injection):
        WARREN_BUFFETT_AGENT_NVDA_SIGNAL: bullish
        WARREN_BUFFETT_AGENT_NVDA_CONFIDENCE: 85
        WARREN_BUFFETT_AGENT_NVDA_REASONING: Strong moat
    """
    lines = []
    for agent_id, ticker_signals in sorted(analyst_signals.items()):
        if agent_id == "risk_management_agent":
            continue  # Risk data is internal, not for content
        prefix = agent_id.upper()
        for ticker, signal_data in sorted(ticker_signals.items()):
            if isinstance(signal_data, dict):
                for key, value in signal_data.items():
                    lines.append(f"{prefix}_{ticker}_{key.upper()}: {value}")
    return "\n".join(lines)


def signals_to_summary(analyst_signals: dict) -> str:
    """Produce a human-readable summary of all analyst signals.

    Used as context for content crews to write about.
    """
    # Collect per-ticker consensus
    ticker_data: dict[str, list[dict]] = {}
    for agent_id, ticker_signals in analyst_signals.items():
        if agent_id == "risk_management_agent":
            continue
        for ticker, signal_data in ticker_signals.items():
            if not isinstance(signal_data, dict):
                continue
            if ticker not in ticker_data:
                ticker_data[ticker] = []
            ticker_data[ticker].append(
                {
                    "agent": agent_id.replace("_agent", "").replace("_", " ").title(),
                    "signal": signal_data.get("signal", "unknown"),
                    "confidence": signal_data.get("confidence", 0),
                    "reasoning": signal_data.get("reasoning", ""),
                }
            )

    lines = []
    for ticker in sorted(ticker_data):
        agents = ticker_data[ticker]
        bullish = sum(1 for a in agents if a["signal"] == "bullish")
        bearish = sum(1 for a in agents if a["signal"] == "bearish")
        neutral = sum(1 for a in agents if a["signal"] == "neutral")
        avg_conf = sum(a["confidence"] for a in agents) / len(agents) if agents else 0

        lines.append(f"## {ticker}")
        lines.append(
            f"Consensus: {bullish} bullish, {bearish} bearish, {neutral} neutral "
            f"(avg confidence: {avg_conf:.0f}%)"
        )
        lines.append("")
        for a in sorted(agents, key=lambda x: -x["confidence"]):
            lines.append(
                f"- **{a['agent']}**: {a['signal']} ({a['confidence']}%) — {a['reasoning'][:200]}"
            )
        lines.append("")

    return "\n".join(lines)
