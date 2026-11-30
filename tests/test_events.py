import unittest

from app.application.events import AuditObserver, EventPublisher, NotificationObserver
from app.domain.models import OrderEvent
from app.infrastructure.database import SQLiteStore


class EventTests(unittest.TestCase):
    def test_publish_to_both_observers(self):
        store = SQLiteStore(":memory:")
        self.addCleanup(store.close)
        store.initialize()
        store.add_stock("A", 5)
        order = store.create("A", 1, "economy", 800)
        publisher = EventPublisher()
        publisher.subscribe(AuditObserver(store))
        publisher.subscribe(NotificationObserver(store))
        publisher.publish(OrderEvent(order.id, order.status))
        history = store.history(order.id)
        self.assertEqual(len(history["audit"]), 1)
        self.assertEqual(len(history["notifications"]), 1)
