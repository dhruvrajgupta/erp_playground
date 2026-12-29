from odoo import Command, models
from odoo.exceptions import UserError


class EstateProperty(models.Model):
    _inherit = "estate.property"

    def action_sold(self):
        print("odoo_estate_account: action_sold triggered for", self, flush=True)
        for prop in self:
            buyer = prop.buyer_id
            if not buyer:
                raise UserError("Please set a buyer before creating the customer invoice.")
            self.env["account.move"].create({
                "partner_id": buyer.id,
                "move_type": "out_invoice",
                "invoice_line_ids": [
                    Command.create({
                        "name": prop.name,
                        "quantity": 1,
                        "price_unit": prop.selling_price * 0.06,
                    }),
                    Command.create({
                        "name": "Administrative fees",
                        "quantity": 1,
                        "price_unit": 100.0,
                    }),
                ],
            })
        return super().action_sold()
