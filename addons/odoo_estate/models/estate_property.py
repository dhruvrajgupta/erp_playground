# -*- coding: utf-8 -*-

from odoo import fields, models
from dateutil.relativedelta import relativedelta


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property Specifications"

    name = fields.Char('Title', required=True, default='Unknown')
    description = fields.Text('Description')
    postcode = fields.Char('PostCode', size=10)
    date_availability = fields.Date(
        'Available From', copy=False, 
        default=lambda self: fields.Date.today() + relativedelta(months=3))
    expected_price = fields.Float('Expected Price', required=True)
    selling_price = fields.Float('Selling Price', readonly=True, copy=False)
    bedrooms = fields.Integer('No. of bedrooms', default=2)
    living_area = fields.Integer('Living area (sqm)')
    facades = fields.Integer('Facades')
    garage = fields.Boolean('Garage')
    garden = fields.Boolean('Garden')
    garden_area = fields.Integer('Garden Area (sqm)')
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
            ("canceled", "Cancelled"),
        ],
        string="Status",
        required=True,
        copy=False,
        default="new",
    )