from typing import Protocol

from app.domain.models import BusinessError


class ShippingStrategy(Protocol):
    def calculate(self, quantity: int, distance_km: int) -> int: ...


class EconomyShipping:
    def calculate(self, quantity: int, distance_km: int) -> int:
        return 500 + 100 * quantity + 15 * distance_km


class ExpressShipping:
    def calculate(self, quantity: int, distance_km: int) -> int:
        return 1200 + 200 * quantity + 35 * distance_km


class ShippingCalculator:
    def __init__(self, strategies: dict[str, ShippingStrategy]):
        self.strategies = strategies

    def quote(self, mode: str, quantity: int, distance_km: int) -> int:
        if quantity <= 0 or distance_km <= 0:
            raise BusinessError("Quantidade e distância devem ser positivas.")
        strategy = self.strategies.get(mode)
        if strategy is None:
            raise BusinessError(f"Modalidade de frete desconhecida: {mode}.")
        return strategy.calculate(quantity, distance_km)
