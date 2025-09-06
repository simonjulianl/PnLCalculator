from dataclasses import dataclass
from decimal import Decimal

from enum import Enum


class TradeSide(Enum):
    BUY = 'B'
    SELL = 'S'


@dataclass
class Trade:
    """Represents a single trade with timestamp, symbol, side, price, and quantity."""
    timestamp: int
    symbol: str  # Case-sensitive
    side: TradeSide
    price: Decimal
    quantity: Decimal
