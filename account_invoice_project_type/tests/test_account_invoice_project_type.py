# Copyright 2026 Odoo Community Association (OCA)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestAccountInvoiceProjectType(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.journal = cls.env["account.journal"].create(
            {
                "name": "Sale Journal",
                "type": "sale",
                "code": "SALE",
                "company_id": cls.company.id,
            }
        )
        cls.partner = cls.env["res.partner"].create(
            {"name": "Invoice Customer", "is_company": True}
        )
        cls.project_type = cls.env["project.type"].create(
            {"name": "Invoice Type", "company_id": cls.company.id}
        )
        cls.manager = new_test_user(
            cls.env,
            login="invoice_type_manager",
            groups="base.group_user,sales_team.group_sale_manager",
            company_id=cls.company.id,
            company_ids=[(6, 0, [cls.company.id])],
        )
        cls.lead = cls.env["crm.lead"].create(
            {
                "name": "Invoice Opportunity",
                "partner_id": cls.partner.id,
                "company_id": cls.company.id,
                "user_id": cls.manager.id,
                "project_type_ids": [(6, 0, [cls.project_type.id])],
            }
        )
        cls.order = cls.env["sale.order"].create(
            {
                "partner_id": cls.partner.id,
                "company_id": cls.company.id,
                "opportunity_id": cls.lead.id,
            }
        )

    def test_prepare_invoice_copies_type(self):
        vals = self.order._prepare_invoice()
        self.assertEqual(vals["project_type_ids"], [(6, 0, [self.project_type.id])])

    def test_invoice_type_is_editable_and_company_scoped(self):
        move = self.env["account.move"].create(
            {
                "move_type": "out_invoice",
                "partner_id": self.partner.id,
                "company_id": self.company.id,
                "journal_id": self.journal.id,
                "project_type_ids": [(6, 0, [self.project_type.id])],
            }
        )
        self.assertEqual(move.project_type_ids, self.project_type)
        other_company = self.env["res.company"].create({"name": "Company C"})
        other_type = self.env["project.type"].create(
            {"name": "Other Type", "company_id": other_company.id}
        )
        with self.assertRaises(ValidationError):
            move.write({"project_type_ids": [(6, 0, [other_type.id])]})
        task_only_type = self.env["project.type"].create(
            {
                "name": "Task Only Type",
                "company_id": self.company.id,
                "project_ok": False,
                "task_ok": True,
            }
        )
        with self.assertRaises(ValidationError):
            move.write({"project_type_ids": [(6, 0, [task_only_type.id])]})

    def test_required_type_setting_does_not_block_historical_invoice(self):
        move = self.env["account.move"].create(
            {
                "move_type": "out_invoice",
                "partner_id": self.partner.id,
                "company_id": self.company.id,
                "journal_id": self.journal.id,
            }
        )
        self.company.write({"project_type_required": True})
        with self.assertRaises(ValidationError):
            self.env["account.move"].create(
                {
                    "move_type": "out_invoice",
                    "partner_id": self.partner.id,
                    "company_id": self.company.id,
                    "journal_id": self.journal.id,
                }
            )
        move.write({"ref": "Historical invoice edit"})
        self.assertFalse(move.project_type_ids)
        with self.assertRaises(ValidationError):
            move.write({"ref": "Other edit", "project_type_ids": [(6, 0, [])]})
