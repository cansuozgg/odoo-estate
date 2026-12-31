from psycopg2 import IntegrityError

from odoo.exceptions import UserError, ValidationError
from odoo.tests import Form, TransactionCase, tagged
from odoo.tools import mute_logger


@tagged('post_install', '-at_install')
class TestEstateProperty(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.buyer = cls.env['res.partner'].create({'name': 'Test Buyer'})
        cls.estate = cls.env['estate.property'].create({
            'name': 'Test Property',
            'expected_price': 100000,
            'living_area': 80,
            'garden_area': 20,
        })

    def _offer(self, price):
        return self.env['estate.property.offer'].create({
            'property_id': self.estate.id,
            'partner_id': self.buyer.id,
            'price': price,
        })

    def test_computed_fields(self):
        self.assertEqual(self.estate.total_area, 100)
        self.assertEqual(self.estate.price_per_sqm, 1250)
        self.assertEqual(self.estate.best_offer, 0)
        self._offer(90000)
        high = self._offer(95000)
        self.assertEqual(self.estate.best_offer, 95000)
        self.assertAlmostEqual(high.expected_ratio, 0.95)
        high.action_refuse()
        self.assertEqual(self.estate.best_offer, 90000)

    def test_garden_onchange(self):
        with Form(self.env['estate.property']) as form:
            form.name = 'Garden'
            form.expected_price = 1000
            form.garden = True
            self.assertEqual(form.garden_area, 10)
            self.assertEqual(form.garden_orientation, 'north')
            form.garden = False
            self.assertEqual(form.garden_area, 0)

    def test_sale_flow(self):
        low, high = self._offer(91000), self._offer(98000)
        self.assertEqual(self.estate.state, 'offer_received')
        high.action_accept()
        self.assertEqual(low.status, 'refused')
        self.assertEqual(self.estate.state, 'offer_accepted')
        self.assertEqual(self.estate.selling_price, 98000)
        self.assertEqual(self.estate.buyer_id, self.buyer)
        self.estate.action_sold()
        self.assertEqual(self.estate.state, 'sold')
        with self.assertRaises(UserError):
            self.estate.action_cancel()
        with self.assertRaises(UserError):
            self._offer(99000)

    def test_low_offer_cannot_be_accepted(self):
        offer = self._offer(89000)
        with self.assertRaises(ValidationError):
            offer.action_accept()

    def test_refusing_accepted_offer_resets_sale(self):
        offer = self._offer(95000)
        offer.action_accept()
        offer.action_refuse()
        self.assertEqual(self.estate.state, 'offer_received')
        self.assertFalse(self.estate.buyer_id)
        self.assertEqual(self.estate.selling_price, 0)

    def test_cannot_sell_without_accepted_offer(self):
        with self.assertRaises(UserError):
            self.estate.action_sold()

    def test_delete_rules(self):
        self._offer(95000)
        with self.assertRaises(UserError):
            self.estate.unlink()
        self.estate.action_cancel()
        self.estate.unlink()

    def test_prices_must_be_positive(self):
        with mute_logger('odoo.sql_db'), self.assertRaises(IntegrityError), self.cr.savepoint():
            self._offer(0)
