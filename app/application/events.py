from typing import Protocol

from app.application.ports import EventPort
from app.domain.models import OrderEvent


class Observer(Protocol):
    def update(self, event: OrderEvent) -> None: ...


class EventPublisher:
    def __init__(self):
        self.observers: list[Observer] = []

    def subscribe(self, observer: Observer) -> None:
        self.observers.append(observer)

    def publish(self, event: OrderEvent) -> None:
        for observer in self.observers:
            observer.update(event)


class AuditObserver:
    def __init__(self, store: EventPort):
        self.store = store

    def update(self, event: OrderEvent) -> None:
        self.store.audit(event)


class NotificationObserver:
    def __init__(self, store: EventPort):
        self.store = store

    def update(self, event: OrderEvent) -> None:
        self.store.notify(event)
