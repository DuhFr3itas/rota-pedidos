from app.application.events import AuditObserver, EventPublisher, NotificationObserver
from app.application.service import OrderService
from app.domain.shipping import EconomyShipping, ExpressShipping, ShippingCalculator
from app.domain.states import OrderLifecycle
from app.infrastructure.database import SQLiteStore


def build_service(store: SQLiteStore) -> OrderService:
    events = EventPublisher()
    events.subscribe(AuditObserver(store))
    events.subscribe(NotificationObserver(store))
    shipping = ShippingCalculator({"economy": EconomyShipping(), "express": ExpressShipping()})
    return OrderService(store, store, store, shipping, OrderLifecycle(), events)
