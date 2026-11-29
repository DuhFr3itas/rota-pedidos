from dataclasses import dataclass


class BusinessError(Exception):
    """Operação recusada por uma regra de negócio."""


@dataclass(frozen=True)
class Order:
    id: int
    sku: str
    quantity: int
    shipping: str
    freight_cents: int
    status: str


@dataclass(frozen=True)
class OrderEvent:
    order_id: int
    status: str
