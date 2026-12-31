from odoo import models, fields, api
from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = 'estate.property.offer'
    _description = 'Real Estate Property Offer'
    _order = 'price desc'

    price = fields.Float(string='Price', required=True)
    status = fields.Selection(
        selection=[
            ('accepted', 'Accepted'),
            ('refused', 'Refused')],
        string='Status', readonly=True, copy=False)
    partner_id = fields.Many2one('res.partner', string='Partner', required=True)
    property_id = fields.Many2one('estate.property', string='Property', required=True, ondelete='cascade')
    property_state = fields.Selection(related='property_id.state', string='Property Status')
    # 1.0 = teklif beklenen fiyata eşit. Arayüzde yüzde olarak gösterilir.
    expected_ratio = fields.Float(string='% of Expected', compute='_compute_expected_ratio')

    _sql_constraints = [
        ('price_positive', 'CHECK(price > 0)', 'The offer price must be greater than zero.'),
    ]

    @api.depends('price', 'property_id.expected_price')
    def _compute_expected_ratio(self):
        for offer in self:
            expected = offer.property_id.expected_price
            offer.expected_ratio = offer.price / expected if expected else 0.0

    @api.model_create_multi
    def create(self, vals_list):
        offers = super().create(vals_list)
        for estate in offers.property_id:
            if estate.state in ('offer_accepted', 'sold', 'cancelled'):
                raise UserError(self.env._("This property no longer accepts offers."))
            estate.state = 'offer_received'
        return offers

    def _check_property_is_open(self):
        if any(offer.property_id.state in ('sold', 'cancelled') for offer in self):
            raise UserError(self.env._("Offers of a sold or cancelled property cannot be changed."))

    def action_accept(self):
        self._check_property_is_open()
        for offer in self:
            if offer.property_id.state == 'offer_accepted':
                raise UserError(self.env._("Another offer has already been accepted."))
            offer.status = 'accepted'
            # Bir teklif kabul edilince diğerleri otomatik reddedilir.
            (offer.property_id.offer_ids - offer).status = 'refused'
            offer.property_id.write({
                'state': 'offer_accepted',
                'buyer_id': offer.partner_id.id,
                'selling_price': offer.price,
            })
        return True

    def action_refuse(self):
        self._check_property_is_open()
        for offer in self:
            if offer.status == 'accepted':
                # Kabul edilen teklif geri çekilirse satış bilgileri temizlenir.
                offer.property_id.write({
                    'state': 'offer_received',
                    'buyer_id': False,
                    'selling_price': 0.0,
                })
            offer.status = 'refused'
        return True
