"""FarmOrchestrator — coordinates analysis, trades, and content generation."""

import logging
from datetime import datetime, timedelta

from crewfarm.state import StateTracker
from fund.execution.base import TradeResult
from fund.execution.simulator import SimulatorExecutor
from fund.graph.builder import run_hedge_fund
from fund.signal_adapter import signals_to_summary

logger = logging.getLogger(__name__)

# Default portfolio for new runs
DEFAULT_PORTFOLIO = {
    "cash": 100000.0,
    "margin_requirement": 0.5,
    "margin_used": 0.0,
    "positions": {},
    "realized_gains": {},
}


class FarmOrchestrator:
    """Top-level coordinator: analysis → trades → content."""

    def __init__(self, db_path: str = "farmofquants.sqlite"):
        self.tracker = StateTracker(db_path)
        self.portfolio = dict(DEFAULT_PORTFOLIO)

    def run_analysis(
        self,
        tickers: list[str],
        selected_analysts: list[str] | None = None,
        model_name: str = "anthropic/claude-sonnet-4-6",
    ) -> dict:
        """Phase 1: Run LangGraph analyst pipeline."""
        from fund.agents.config import get_analyst_nodes

        end_date = datetime.now().strftime("%Y-%m-%d")
        start_date = (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d")

        run_id = self.tracker.create_run("analysis", f"Analyze {', '.join(tickers)}")
        logger.info("Starting analysis run %s for %s", run_id, tickers)

        result = run_hedge_fund(
            tickers=tickers,
            start_date=start_date,
            end_date=end_date,
            portfolio=self.portfolio,
            analyst_nodes=get_analyst_nodes(),
            selected_analysts=selected_analysts,
            model_name=model_name,
        )

        # Persist signals
        for agent_id, ticker_signals in result["analyst_signals"].items():
            if agent_id == "risk_management_agent":
                continue
            for ticker, signal_data in ticker_signals.items():
                if isinstance(signal_data, dict) and "signal" in signal_data:
                    self.tracker.log_signal(
                        run_id=run_id,
                        agent_id=agent_id,
                        ticker=ticker,
                        signal=signal_data["signal"],
                        confidence=float(signal_data.get("confidence", 0)),
                        reasoning=str(signal_data.get("reasoning", "")),
                    )

        self.tracker.complete_run(run_id, status="done")
        logger.info("Analysis run %s completed", run_id)

        result["run_id"] = run_id
        return result

    def run_trades(
        self,
        decisions: dict,
        current_prices: dict,
        mode: str = "simulate",
        run_id: str | None = None,
    ) -> list[TradeResult]:
        """Phase 2: Execute trade decisions."""
        if mode == "live":
            from fund.execution.alpaca import AlpacaExecutor

            executor = AlpacaExecutor()
        else:
            executor = SimulatorExecutor(self.portfolio)

        results = []
        for ticker, decision in decisions.items():
            action = (
                decision.get("action", "hold") if isinstance(decision, dict) else "hold"
            )
            quantity = decision.get("quantity", 0) if isinstance(decision, dict) else 0
            price = current_prices.get(ticker, 0.0)

            trade_result = executor.execute(ticker, action, quantity, price)
            results.append(trade_result)

            if run_id:
                self.tracker.log_trade(
                    run_id=run_id,
                    ticker=ticker,
                    action=action,
                    quantity=quantity,
                    price=price,
                    confidence=decision.get("confidence", 0)
                    if isinstance(decision, dict)
                    else 0,
                    reasoning=decision.get("reasoning", "")
                    if isinstance(decision, dict)
                    else "",
                    mode=mode,
                    broker_order_id=trade_result.broker_order_id,
                )

            status = "OK" if trade_result.success else f"FAILED: {trade_result.message}"
            logger.info(
                "Trade %s %d %s @ %.2f — %s", action, quantity, ticker, price, status
            )

        return results

    def run_content(
        self,
        analyst_signals: dict,
        content_types: list[str] | None = None,
        run_id: str | None = None,
    ) -> dict[str, str]:
        """Phase 3: Generate content from signals via CrewFarm."""
        if content_types is None:
            content_types = ["summary"]

        # Extract tickers from signals
        tickers = set()
        for agent_id, ticker_signals in analyst_signals.items():
            if agent_id != "risk_management_agent":
                tickers.update(ticker_signals.keys())
        tickers = sorted(tickers)

        summary = signals_to_summary(analyst_signals)
        results = {}

        for ct in content_types:
            try:
                if ct == "report":
                    from content.crews.research_report import run_research_report

                    results["report"] = run_research_report(
                        summary, tickers, self.tracker
                    )
                elif ct == "twitter":
                    from content.crews.social import run_twitter_thread

                    results["twitter"] = run_twitter_thread(
                        summary, tickers, self.tracker
                    )
                elif ct == "linkedin":
                    from content.crews.social import run_linkedin_post

                    results["linkedin"] = run_linkedin_post(
                        summary, tickers, self.tracker
                    )
                elif ct == "newsletter":
                    from content.crews.newsletter import run_newsletter

                    results["newsletter"] = run_newsletter(
                        summary, tickers, self.tracker
                    )
                elif ct == "summary":
                    results["summary"] = summary
                else:
                    logger.warning("Unknown content type: %s", ct)
            except Exception as e:
                logger.error("Content generation failed for %s: %s", ct, e)
                results[ct] = f"Error: {e}"

            # Log content to DB
            if run_id and ct in results:
                self.tracker.log_content(
                    run_id=run_id,
                    content_type=ct,
                    platform=ct,
                    content=results[ct],
                )

        return results

    def run_full(
        self,
        tickers: list[str],
        trade_mode: str = "simulate",
        content_types: list[str] | None = None,
        selected_analysts: list[str] | None = None,
    ) -> dict:
        """Run everything: analysis → trades → content."""
        # Phase 1
        analysis = self.run_analysis(tickers, selected_analysts)
        run_id = analysis["run_id"]

        # Phase 2
        decisions = analysis.get("decisions") or {}
        # Get current prices from risk manager data
        risk_data = analysis["analyst_signals"].get("risk_management_agent", {})
        prices = {
            ticker: float(data.get("current_price", 0))
            for ticker, data in risk_data.items()
        }
        trades = self.run_trades(decisions, prices, mode=trade_mode, run_id=run_id)

        # Phase 3
        content = self.run_content(
            analysis["analyst_signals"],
            content_types=content_types,
            run_id=run_id,
        )

        return {
            "run_id": run_id,
            "analyst_signals": analysis["analyst_signals"],
            "decisions": decisions,
            "trades": [
                {"ticker": t.ticker, "action": t.action, "success": t.success}
                for t in trades
            ],
            "content": content,
        }

    def close(self):
        self.tracker.close()
