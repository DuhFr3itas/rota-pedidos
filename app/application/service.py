from dataclasses import dataclass

from app.application.events import EventPublisher
from app.application.ports import InventoryPort, OrderPort, TransactionPort
from app.domain.models import BusinessError, Order, OrderEvent
from app.domain.shipping import ShippingCalculator
from app.domain.states import OrderLifecycle


@dataclass(frozen=True)
class CreateOrder:
    sku: str
    quantity: int
    mode: str
    distance_km: int


class OrderService:
    def __init__(
        self,
        inventory: InventoryPort,
        orders: OrderPort,
        unit_of_work: TransactionPort,
        shipping: ShippingCalculator,
        lifecycle: OrderLifecycle,
        events: EventPublisher,
    ):
        self.inventory = inventory
        self.orders = orders
        self.unit_of_work = unit_of_work
        self.shipping = shipping
        self.lifecycle = lifecycle
        self.events = events

    def create(self, request: CreateOrder) -> Order:
        if not request.sku.strip():
            raise BusinessError("SKU obrigatório.")
        freight = self.shipping.quote(request.mode, request.quantity, request.distance_km)
        with self.unit_of_work.transaction():
            self.inventory.reserve(request.sku, request.quantity)
            order = self.orders.create(request.sku, request.quantity, request.mode, freight)
            self.events.publish(OrderEvent(order.id, order.status))
        return order

    def change(self, order_id: int, action: str) -> Order:
        with self.unit_of_work.transaction():
            order = self.orders.get(order_id)
            transition = self.lifecycle.transition(order.status, action)
            if transition.restore_stock:
                self.inventory.restore(order.sku, order.quantity)
            updated = self.orders.update_status(order_id, transition.status)
            self.events.publish(OrderEvent(updated.id, updated.status))
        return updated
