"""Live trade execution via Alpaca API."""

import logging
import os

from fund.execution.base import TradeExecutor, TradeResult

logger = logging.getLogger(__name__)


class AlpacaExecutor(TradeExecutor):
    def __init__(self):
        from alpaca.trading.client import TradingClient

        api_key = os.environ["ALPACA_API_KEY"]
        secret_key = os.environ["ALPACA_SECRET_KEY"]
        live_enabled = os.environ.get("LIVE_TRADING_ENABLED", "false").lower() == "true"

        self.client = TradingClient(
            api_key=api_key,
            secret_key=secret_key,
            paper=not live_enabled,
        )
        self.is_paper = not live_enabled
        mode = "LIVE" if live_enabled else "PAPER"
        logger.info("Alpaca executor initialized in %s mode", mode)

    def execute(
        self, ticker: str, action: str, quantity: int, price: float
    ) -> TradeResult:
        from alpaca.trading.enums import OrderSide, TimeInForce
        from alpaca.trading.requests import MarketOrderRequest

        if action == "hold" or quantity == 0:
            return TradeResult(True, ticker, "hold", 0, price, "No action")

        if action in ("buy", "cover"):
            side = OrderSide.BUY
        elif action in ("sell", "short"):
            side = OrderSide.SELL
        else:
            return TradeResult(
                False, ticker, action, quantity, price, f"Unknown action: {action}"
            )

        logger.info(
            "ALPACA %s %d %s @ market (action=%s, paper=%s)",
            side.value,
            quantity,
            ticker,
            action,
            self.is_paper,
        )

        try:
            order = self.client.submit_order(
                MarketOrderRequest(
                    symbol=ticker,
                    qty=quantity,
                    side=side,
                    time_in_force=TimeInForce.DAY,
                )
            )
            return TradeResult(
                success=True,
                ticker=ticker,
                action=action,
                quantity=quantity,
                price=price,
                broker_order_id=str(order.id),
                message=f"Order {order.status}",
            )
        except Exception as e:
            logger.error("Alpaca order failed: %s", e)
            return TradeResult(False, ticker, action, quantity, price, str(e))
