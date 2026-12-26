# Copyright 2026 Odoo Community Association (OCA)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

{
    "name": "Account Invoice Project Pole",
    "summary": "Carry project poles from quotations to invoices",
    "version": "16.0.1.0.0",
    "category": "Accounting",
    "website": "https://github.com/OCA/account-invoicing",
    "author": "Odoo Community Association (OCA)",
    "license": "AGPL-3",
    "application": False,
    "installable": True,
    "depends": [
        "account",
        "sale_crm_project_pole",
    ],
    "data": [
        "views/account_move_views.xml",
    ],
}
