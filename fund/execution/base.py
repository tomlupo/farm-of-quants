"""Trade executor interface."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class TradeResult:
    success: bool
    ticker: str
    action: str
    quantity: int
    price: float
    message: str = ""
    broker_order_id: str | None = None


class TradeExecutor(ABC):
    @abstractmethod
    def execute(
        self, ticker: str, action: str, quantity: int, price: float
    ) -> TradeResult: ...
