# Copyright 2026 Odoo Community Association (OCA)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, models


class AccountMove(models.Model):
    _name = "account.move"
    _inherit = ["project.type.mixin", "account.move"]

    @api.model_create_multi
    def create(self, vals_list):
        moves = super().create(vals_list)
        moves._check_project_type_required()
        return moves

    def write(self, vals):
        res = super().write(vals)
        if {"project_type_ids", "company_id"} & set(vals):
            self._check_project_type_required()
        return res
