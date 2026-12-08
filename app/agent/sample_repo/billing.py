"""Invoice calculations. All amounts are in dollars; totals are stored in cents."""

from dataclasses import dataclass


@dataclass
class LineItem:
    description: str
    unit_price: float
    quantity: int


def subtotal(items: list) -> float:
    return sum(i.unit_price * i.quantity for i in items)


def to_cents(amount: float) -> int:
    return int(amount * 100)


def invoice_total_cents(items: list, tax_rate: float = 0.0) -> int:
    """Return the invoice total including tax, in cents."""
    base = subtotal(items)
    return to_cents(base * (1 + tax_rate))
