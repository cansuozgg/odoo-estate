from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError
from odoo.tools import float_compare, float_is_zero

# Satış fiyatı, beklenen fiyatın en az bu oranı kadar olmalıdır.
MIN_SELLING_RATIO = 0.9


class EstateProperty(models.Model):
    _name = 'estate.property'
    _description = 'Real Estate Properties'
    _order = 'id desc'

    name = fields.Char(string='Title', required=True)
    description = fields.Text(string='Description')
    postcode = fields.Char(string='Postcode')
    bedrooms = fields.Integer(string='Bedrooms')
    living_area = fields.Integer(string='Living Area (m²)')
    expected_price = fields.Float(string='Expected Price', required=True)
    selling_price = fields.Float(string='Selling Price', readonly=True, copy=False)
    date_availability = fields.Date(string='Available From')

    state = fields.Selection(
        selection=[
            ('new', 'New'),
            ('offer_received', 'Offer Received'),
            ('offer_accepted', 'Offer Accepted'),
            ('sold', 'Sold'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status', required=True, readonly=True, copy=False, default='new',
    )

    property_type_id = fields.Many2one('estate.property.type', string='Property Type')
    buyer_id = fields.Many2one('res.partner', string='Buyer', readonly=True, copy=False)
    salesperson_id = fields.Many2one('res.users', string='Salesperson', default=lambda self: self.env.user)

    total_area = fields.Integer(string='Total Area (m²)', compute='_compute_total_area')
    price_per_sqm = fields.Float(string='Price per m²', compute='_compute_price_per_sqm')

    garden = fields.Boolean(string='Garden')
    garden_area = fields.Integer(string='Garden Area (m²)')
    garden_orientation = fields.Selection(
        selection=[
            ('north', 'North'),
            ('south', 'South'),
            ('east', 'East'),
            ('west', 'West')
        ],
        string='Garden Orientation'
    )

    best_offer = fields.Float(string='Best Offer', compute='_compute_best_offer')
    offer_ids = fields.One2many('estate.property.offer', 'property_id', string='Offers')

    _sql_constraints = [
        ('expected_price_positive', 'CHECK(expected_price > 0)', 'The expected price must be greater than zero.'),
        ('selling_price_positive', 'CHECK(selling_price >= 0)', 'The selling price cannot be negative.'),
    ]

    @api.depends('living_area', 'garden_area')
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.living_area + record.garden_area

    @api.depends('expected_price', 'living_area')
    def _compute_price_per_sqm(self):
        for record in self:
            record.price_per_sqm = record.expected_price / record.living_area if record.living_area else 0.0

    @api.depends('offer_ids.price', 'offer_ids.status')
    def _compute_best_offer(self):
        for record in self:
            # Reddedilen teklifler en iyi teklif sayılmaz.
            open_offers = record.offer_ids.filtered(lambda offer: offer.status != 'refused')
            record.best_offer = max(open_offers.mapped('price'), default=0.0)

    @api.onchange('garden')
    def _onchange_garden(self):
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = 'north'
        else:
            self.garden_area = 0
            self.garden_orientation = False

    @api.constrains('selling_price', 'expected_price')
    def _check_selling_price(self):
        for record in self:
            if float_is_zero(record.selling_price, precision_digits=2):
                continue  # Henüz kabul edilmiş teklif yok.
            minimum = record.expected_price * MIN_SELLING_RATIO
            if float_compare(record.selling_price, minimum, precision_digits=2) < 0:
                raise ValidationError(self.env._(
                    "The selling price cannot be lower than 90% of the expected price."
                ))

    @api.ondelete(at_uninstall=False)
    def _unlink_only_new_or_cancelled(self):
        if any(record.state not in ('new', 'cancelled') for record in self):
            raise UserError(self.env._("Only new or cancelled properties can be deleted."))

    def action_sold(self):
        for record in self:
            if record.state != 'offer_accepted':
                raise UserError(self.env._("Accept an offer before marking the property as sold."))
            record.state = 'sold'
        return True

    def action_cancel(self):
        for record in self:
            if record.state == 'sold':
                raise UserError(self.env._("A sold property cannot be cancelled."))
            record.state = 'cancelled'
        return True
