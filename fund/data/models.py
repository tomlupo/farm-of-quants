"""Pydantic models for analyst signals and portfolio decisions."""

from pydantic import BaseModel, Field
from typing import Literal


class AnalystSignal(BaseModel):
    signal: Literal["bullish", "bearish", "neutral"]
    confidence: float = Field(ge=0, le=100)
    reasoning: str


class PortfolioDecision(BaseModel):
    action: Literal["buy", "sell", "short", "cover", "hold"]
    quantity: int = Field(ge=0)
    confidence: int = Field(ge=0, le=100)
    reasoning: str


class PortfolioManagerOutput(BaseModel):
    decisions: dict[str, PortfolioDecision]
