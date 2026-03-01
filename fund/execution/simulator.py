"""Paper trading executor — mutates in-memory portfolio."""

import logging

from fund.execution.base import TradeExecutor, TradeResult

logger = logging.getLogger(__name__)


class SimulatorExecutor(TradeExecutor):
    def __init__(self, portfolio: dict):
        self.portfolio = portfolio

    def execute(
        self, ticker: str, action: str, quantity: int, price: float
    ) -> TradeResult:
        if action == "hold" or quantity == 0:
            return TradeResult(True, ticker, "hold", 0, price, "No action")

        positions = self.portfolio.setdefault("positions", {})
        pos = positions.setdefault(ticker, {"long": 0, "short": 0})

        if action == "buy":
            cost = quantity * price
            if cost > self.portfolio["cash"]:
                return TradeResult(
                    False, ticker, action, quantity, price, "Insufficient cash"
                )
            self.portfolio["cash"] -= cost
            pos["long"] += quantity
            logger.info("SIM BUY %d %s @ %.2f", quantity, ticker, price)

        elif action == "sell":
            if quantity > pos["long"]:
                return TradeResult(
                    False, ticker, action, quantity, price, "Insufficient shares"
                )
            self.portfolio["cash"] += quantity * price
            pos["long"] -= quantity
            logger.info("SIM SELL %d %s @ %.2f", quantity, ticker, price)

        elif action == "short":
            self.portfolio["cash"] -= quantity * price * 0.5  # margin
            pos["short"] += quantity
            logger.info("SIM SHORT %d %s @ %.2f", quantity, ticker, price)

        elif action == "cover":
            if quantity > pos["short"]:
                return TradeResult(
                    False, ticker, action, quantity, price, "No short position"
                )
            self.portfolio["cash"] -= quantity * price
            pos["short"] -= quantity
            logger.info("SIM COVER %d %s @ %.2f", quantity, ticker, price)

        return TradeResult(True, ticker, action, quantity, price)
