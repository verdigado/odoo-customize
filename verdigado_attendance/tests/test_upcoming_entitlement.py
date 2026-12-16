# Copyright 2026 verdigado eG
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from dateutil.relativedelta import relativedelta

from odoo import fields
from odoo.tests.common import TransactionCase


class TestUpcomingEntitlement(TransactionCase):
    """The entitlement announced before it starts.

    All dates are relative to today on purpose: what is being tested is that
    an allocation lies in the future, and a fixed date stops doing that.
    """

    def setUp(self):
        super().setUp()
        self.today = fields.Date.context_today(self.env["hr.leave.type"])
        self.next_january = self.today + relativedelta(years=1, month=1, day=1)
        self.employee = self.env["hr.employee"].create({"name": "Upcoming Tester"})
        self.leave_type = self.env["hr.leave.type"].create(
            {
                "name": "Upcoming test vacation",
                "requires_allocation": "yes",
                "allocation_validation_type": "no",
                "leave_validation_type": "hr",
                "request_unit": "day",
            }
        )

    def _allocate(self, days, date_from, date_to=False, state="validate"):
        return self.env["hr.leave.allocation"].create(
            {
                "name": "Allocation %s" % date_from,
                "holiday_status_id": self.leave_type.id,
                "employee_id": self.employee.id,
                "holiday_type": "employee",
                "allocation_type": "regular",
                "number_of_days": days,
                "date_from": date_from,
                "date_to": date_to,
                "state": state,
            }
        )

    def _upcoming(self):
        return self.leave_type.with_context(
            employee_id=self.employee.id
        )._get_upcoming_entitlement()

    def test_nothing_to_announce_without_an_allocation(self):
        self.assertEqual(self._upcoming(), {})

    def test_a_running_allocation_is_not_upcoming(self):
        """The balance on the card already covers what is valid today"""
        self._allocate(24.0, self.today - relativedelta(months=1))
        self.assertEqual(self._upcoming(), {})

    def test_a_future_allocation_is_announced(self):
        self._allocate(24.0, self.next_january)
        upcoming = self._upcoming()
        self.assertEqual(upcoming["year"], self.next_january.year)
        self.assertEqual(upcoming["days"], 24.0)
        # formatted for display, the exact pattern follows the language
        self.assertIn(str(self.next_january.year), upcoming["date_from"])

    def test_allocations_of_the_same_year_are_added_up(self):
        """Additional leave for a disability arrives as its own allocation.

        Reporting only one of them would announce less than the person gets.
        """
        self._allocate(24.0, self.next_january)
        self._allocate(4.0, self.next_january)
        self.assertEqual(self._upcoming()["days"], 28.0)

    def test_only_the_nearest_year_is_announced(self):
        """A year further out answers a question nobody is asking yet"""
        self._allocate(24.0, self.next_january)
        self._allocate(30.0, self.next_january + relativedelta(years=1))
        upcoming = self._upcoming()
        self.assertEqual(upcoming["year"], self.next_january.year)
        self.assertEqual(upcoming["days"], 24.0)

    def test_an_unapproved_allocation_is_not_announced(self):
        """Only approved days are a promise worth putting on the dashboard"""
        allocation = self._allocate(24.0, self.next_january, state="confirm")
        self.assertEqual(allocation.state, "confirm")
        self.assertEqual(self._upcoming(), {})
