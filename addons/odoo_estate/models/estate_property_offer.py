from datetime import timedelta
from odoo import api, fields, models
from odoo.exceptions import UserError

class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Real Estate Property Offer"
    _order = "price desc"

    price = fields.Float(string="Price")
    status = fields.Selection(
        [("accepted", "Accepted"), ("refused", "Refused")],
        string="Status",
        copy=False,
    )
    partner_id = fields.Many2one("res.partner", string="Partner", required=True)
    property_id = fields.Many2one("estate.property", string="Property", required=True)

    validity = fields.Integer(string="Validity (days)", default=7)
    date_deadline = fields.Date(
        string="Deadline",
        compute="_compute_date_deadline",
        inverse="_inverse_date_deadline",
    )

    property_type_id = fields.Many2one(
        "estate.property.type",
        related="property_id.property_type_id",
        string="Property Type",
        store=True,
    )


    _check_price = models.Constraint(
        'CHECK(price > 0)', 
        'The offer price must be strictly positive.'
    )

    @api.depends("create_date", "validity")
    def _compute_date_deadline(self):
        for record in self:
            start_date = record.create_date.date() if record.create_date else fields.Date.today()
            record.date_deadline = start_date + timedelta(days=record.validity)

    def _inverse_date_deadline(self):
        for record in self:
            if not record.date_deadline:
                continue
            start_date = record.create_date.date() if record.create_date else fields.Date.today()
            record.validity = (record.date_deadline - start_date).days

    def action_accept(self):
        if "accepted" in self.mapped("property_id.offer_ids.status"):
            raise UserError("An offer has already been accepted for this property.")
        self.write({"status": "accepted"})
        return self.mapped("property_id").write({
            "state": "offer_accepted",
            "selling_price": self.price,
            "buyer_id": self.partner_id.id,
        })

    def action_refuse(self):
        return self.write({"status": "refused"})

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            property_id = vals.get("property_id")
            price = vals.get("price")
            if property_id:
                prop = self.env["estate.property"].browse(property_id)
                existing_prices = prop.offer_ids.mapped("price")
                if existing_prices and price is not None and price < max(existing_prices):
                    raise UserError(
                        f"The offer amount ({price}) must be higher than existing offers "
                        f"({max(existing_prices)})."
                    )
                if prop.state == "new":
                    prop.write({"state": "offer_received"})
        return super().create(vals_list)