# -*- coding: utf-8 -*-

from dateutil.relativedelta import relativedelta
from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_is_zero, float_compare

class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property Specifications"
    _order = "id desc"

    name = fields.Char('Title', required=True, default='Unknown')
    description = fields.Text('Description')
    postcode = fields.Char('PostCode', size=10)
    date_availability = fields.Date(
        'Available From', copy=False, 
        default=lambda self: fields.Date.today() + relativedelta(months=3))
    expected_price = fields.Float('Expected Price', required=True)
    selling_price = fields.Float('Selling Price', readonly=True, copy=False)
    best_price = fields.Float(string="Best Offer", compute="_compute_best_price")
    bedrooms = fields.Integer('No. of bedrooms', default=2)
    living_area = fields.Integer('Living area (sqm)')
    facades = fields.Integer('Facades')
    garage = fields.Boolean('Garage')
    garden = fields.Boolean('Garden')
    garden_area = fields.Integer('Garden Area (sqm)')
    total_area = fields.Float(string="Total Area (sqm)", compute="_compute_total_area")
    garden_orientation = fields.Selection(
        selection=[
            ('north', 'North'), 
            ('south', 'South'),
            ('east', 'East'), 
            ('west', 'West')
        ],
        string='Garden Orientation'
    )
    last_seen = fields.Datetime('Last seen', default=fields.Datetime.now)
    active = fields.Boolean('Active', default=True)
    state = fields.Selection(
        selection=[
            ("new", "New"),
            ("offer_received", "Offer Received"),
            ("offer_accepted", "Offer Accepted"),
            ("sold", "Sold"),
            ("canceled", "Canceled"),
        ],
        string="Status",
        required=True,
        copy=False,
        default="new",
    )

    property_type_id = fields.Many2one(
        "estate.property.type", 
        string="Property Type")

    salesperson_id = fields.Many2one(
        "res.users",
        string="Salesperson",
        default=lambda self: self.env.user,
    )
    buyer_id = fields.Many2one(
        "res.partner",
        string="Buyer",
        copy=False,
    )
    tag_ids = fields.Many2many(
        "estate.property.tag",
        string="Property Tags",
    )
    offer_ids = fields.One2many(
        "estate.property.offer", 
        "property_id",
        string="Offers",
    )

    # Constraints
    _check_expected_price = models.Constraint(
        'CHECK(expected_price > 0)', 
        'The expected price must be strictly positive.'
    )
    _check_selling_price = models.Constraint(
        'CHECK(selling_price >= 0)', 
        'The selling price must be positive.'
    )


    @api.depends('living_area', 'garden_area')
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.living_area + record.garden_area

    @api.depends("offer_ids.price")
    def _compute_best_price(self):
        for record in self:
            if record.offer_ids:
                record.best_price = max(record.offer_ids.mapped("price"))
            else:
                record.best_price = 0.0

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = 'north'
        else:
            self.garden_area = False
            self.garden_orientation = False

    def action_sold(self):
        if "canceled" in self.mapped("state"):
            raise UserError("A canceled property cannot be set as sold")
        return self.write({"state": "sold"})

    def action_cancel(self):
        if "sold" in self.mapped("state"):
            raise UserError("A sold property cannot be canceled")
        return self.write({"state": "canceled"})

    @api.constrains("expected_price", "selling_price")
    def _check_selling_price_with_expected_price(self):
        for record in self:
            if not float_is_zero(record.selling_price, precision_rounding=0.01) and \
            float_compare(record.selling_price, record.expected_price * 0.9, precision_rounding=0.01) < 0:
                raise ValidationError("The selling price cannot be lower than 90% of the expected price!")

    @api.ondelete(at_uninstall=False)
    def _unlink_if_new_or_canceled(self):
        for prop in self:
            if prop.state not in ("new", "canceled"):
                raise UserError(
                    "You can only delete properties in 'New' or 'Canceled' state."
                )