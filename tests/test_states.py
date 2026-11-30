import unittest

from app.domain.models import BusinessError
from app.domain.states import OrderLifecycle, Transition


class StateTests(unittest.TestCase):
    def setUp(self):
        self.lifecycle = OrderLifecycle()

    def test_dispatch(self):
        self.assertEqual(self.lifecycle.transition("PENDING", "dispatch"), Transition("DISPATCHED"))

    def test_cancel(self):
        self.assertEqual(
            self.lifecycle.transition("PENDING", "cancel"), Transition("CANCELLED", True)
        )

    def test_deliver(self):
        self.assertEqual(
            self.lifecycle.transition("DISPATCHED", "deliver"), Transition("DELIVERED")
        )

    def test_invalid_transitions(self):
        for status, action in [
            ("PENDING", "deliver"),
            ("DISPATCHED", "cancel"),
            ("DELIVERED", "cancel"),
            ("CANCELLED", "dispatch"),
        ]:
            with self.subTest(status=status, action=action), self.assertRaises(BusinessError):
                self.lifecycle.transition(status, action)
