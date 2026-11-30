import unittest

from app.domain.models import BusinessError, OrderEvent
from app.infrastructure.database import SQLiteStore


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.store = SQLiteStore(":memory:")
        self.addCleanup(self.store.close)
        self.store.initialize()
        self.store.add_stock("A", 10)

    def test_reserve_and_restore(self):
        self.store.reserve("A", 3)
        self.assertEqual(self.store.list_stock()[0]["quantity"], 7)
        self.store.restore("A", 3)
        self.assertEqual(self.store.list_stock()[0]["quantity"], 10)

    def test_insufficient_stock(self):
        with self.assertRaises(BusinessError):
            self.store.reserve("A", 11)
        self.assertEqual(self.store.list_stock()[0]["quantity"], 10)

    def test_transaction_rollback(self):
        with self.assertRaises(RuntimeError), self.store.transaction():
            self.store.reserve("A", 3)
            order = self.store.create("A", 3, "economy", 1100)
            self.store.audit(OrderEvent(order.id, order.status))
            raise RuntimeError("Falha simulada")
        self.assertEqual(self.store.list_stock()[0]["quantity"], 10)
        self.assertEqual(self.store.list_orders(), [])

    def test_history(self):
        order = self.store.create("A", 1, "economy", 800)
        event = OrderEvent(order.id, order.status)
        self.store.audit(event)
        self.store.notify(event)
        history = self.store.history(order.id)
        self.assertEqual(history["audit"][0]["status"], "PENDING")
        self.assertEqual(len(history["notifications"]), 1)
        self.assertTrue(self.store.health())
