import unittest

from app.application.service import CreateOrder
from app.bootstrap import build_service
from app.domain.models import BusinessError
from app.domain.shipping import EconomyShipping, ExpressShipping, ShippingCalculator
from app.infrastructure.database import SQLiteStore


class FailingObserver:
    def update(self, event):
        raise RuntimeError("Falha simulada")


class OrderTests(unittest.TestCase):
    def setUp(self):
        self.store = SQLiteStore(":memory:")
        self.addCleanup(self.store.close)
        self.store.initialize()
        self.store.add_stock("A", 10)
        self.service = build_service(self.store)

    def create(self, quantity=3):
        return self.service.create(CreateOrder("A", quantity, "economy", 20))

    def test_shipping_strategies(self):
        calculator = ShippingCalculator(
            {"economy": EconomyShipping(), "express": ExpressShipping()}
        )
        self.assertEqual(calculator.quote("economy", 3, 20), 1100)
        self.assertEqual(calculator.quote("express", 3, 20), 2500)

    def test_create_reserves_stock_and_notifies(self):
        order = self.create()
        self.assertEqual(order.status, "PENDING")
        self.assertEqual(self.store.list_stock()[0]["quantity"], 7)
        history = self.store.history(order.id)
        self.assertEqual(history["audit"][0]["status"], "PENDING")
        self.assertEqual(len(history["notifications"]), 1)

    def test_insufficient_stock(self):
        with self.assertRaises(BusinessError):
            self.create(11)
        self.assertEqual(self.store.list_orders(), [])
        self.assertEqual(self.store.list_stock()[0]["quantity"], 10)

    def test_cancel_restores_stock_once(self):
        order = self.create()
        self.assertEqual(self.service.change(order.id, "cancel").status, "CANCELLED")
        with self.assertRaises(BusinessError):
            self.service.change(order.id, "cancel")
        self.assertEqual(self.store.list_stock()[0]["quantity"], 10)

    def test_dispatch_and_deliver(self):
        order = self.create()
        self.assertEqual(self.service.change(order.id, "dispatch").status, "DISPATCHED")
        with self.assertRaises(BusinessError):
            self.service.change(order.id, "cancel")
        self.assertEqual(self.service.change(order.id, "deliver").status, "DELIVERED")
        self.assertEqual(len(self.store.history(order.id)["audit"]), 3)

    def test_cannot_deliver_pending(self):
        order = self.create()
        with self.assertRaises(BusinessError):
            self.service.change(order.id, "deliver")
        self.assertEqual(self.store.get(order.id).status, "PENDING")

    def test_observer_failure_rolls_back(self):
        self.service.events.subscribe(FailingObserver())
        with self.assertRaises(RuntimeError):
            self.create()
        self.assertEqual(self.store.list_stock()[0]["quantity"], 10)
        self.assertEqual(self.store.list_orders(), [])
        self.assertEqual(
            self.store.connection.execute("SELECT COUNT(*) FROM audit").fetchone()[0], 0
        )
        self.assertEqual(
            self.store.connection.execute("SELECT COUNT(*) FROM notifications").fetchone()[0], 0
        )

    def test_invalid_quantity(self):
        with self.assertRaises(BusinessError):
            self.create(0)
        self.assertTrue(self.store.health())

    def test_unknown_shipping(self):
        with self.assertRaises(BusinessError):
            self.service.create(CreateOrder("A", 2, "unknown", 20))

    def test_missing_order(self):
        with self.assertRaises(BusinessError):
            self.service.change(123, "cancel")
