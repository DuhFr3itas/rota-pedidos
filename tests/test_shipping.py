import unittest

from app.domain.models import BusinessError
from app.domain.shipping import EconomyShipping, ExpressShipping, ShippingCalculator


class ShippingTests(unittest.TestCase):
    def setUp(self):
        self.calculator = ShippingCalculator(
            {"economy": EconomyShipping(), "express": ExpressShipping()}
        )

    def test_economy_shipping_in_cents(self):
        self.assertEqual(self.calculator.quote("economy", 3, 20), 1100)

    def test_express_shipping_in_cents(self):
        self.assertEqual(self.calculator.quote("express", 3, 20), 2500)

    def test_quantity_and_distance_affect_freight(self):
        for mode, expected in (("economy", 1450), ("express", 3250)):
            with self.subTest(mode=mode):
                self.assertEqual(self.calculator.quote(mode, 5, 30), expected)

    def test_rejects_nonpositive_quantity_or_distance(self):
        for mode in ("economy", "express"):
            for quantity, distance in ((0, 20), (-1, 20), (3, 0), (3, -1)):
                with self.subTest(mode=mode, quantity=quantity, distance=distance):
                    with self.assertRaises(BusinessError):
                        self.calculator.quote(mode, quantity, distance)

    def test_rejects_unknown_shipping_mode(self):
        with self.assertRaises(BusinessError):
            self.calculator.quote("unknown", 3, 20)


if __name__ == "__main__":
    unittest.main()
