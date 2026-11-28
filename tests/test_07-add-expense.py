"""
Tests for the Add Expense feature (Step 07).

Covers the feature contract defined in .claude/specs/07-add-expense.md.
Routes: GET /expenses/add, POST /expenses/add
"""

import datetime

import pytest
import database.db as db_module
from tests.conftest import TEST_USER


VALID_EXPENSE = {
    "amount": "250.00",
    "category": "Food",
    "date": "2024-06-15",
    "description": "Lunch at canteen",
}

ALLOWED_CATEGORIES = [
    "Food", "Transport", "Bills", "Health", "Entertainment", "Shopping", "Other"
]


# ---------------------------------------------------------------------------
# Auth guard
# ---------------------------------------------------------------------------

class TestAddExpenseAuthGuard:

    def test_get_add_expense_while_logged_out_redirects_to_login(self, client):
        response = client.get("/expenses/add", follow_redirects=False)
        assert response.status_code == 302, "Expected redirect for unauthenticated GET"
        assert "/login" in response.headers["Location"], "Should redirect to /login"

    def test_post_add_expense_while_logged_out_redirects_to_login(self, client):
        response = client.post(
            "/expenses/add",
            data=VALID_EXPENSE,
            follow_redirects=False,
        )
        assert response.status_code == 302, "Expected redirect for unauthenticated POST"
        assert "/login" in response.headers["Location"], "Should redirect to /login"


# ---------------------------------------------------------------------------
# Happy path — GET
# ---------------------------------------------------------------------------

class TestAddExpenseGet:

    def test_get_add_expense_returns_200_for_logged_in_user(self, logged_in_client):
        response = logged_in_client.get("/expenses/add")
        assert response.status_code == 200, "Logged-in user should see the form"

    def test_form_contains_amount_field(self, logged_in_client):
        response = logged_in_client.get("/expenses/add")
        assert b"amount" in response.data.lower(), "Form should contain an amount field"

    def test_form_contains_category_field(self, logged_in_client):
        response = logged_in_client.get("/expenses/add")
        assert b"category" in response.data.lower(), "Form should contain a category field"

    def test_form_contains_date_field(self, logged_in_client):
        response = logged_in_client.get("/expenses/add")
        assert b"date" in response.data.lower(), "Form should contain a date field"

    def test_form_contains_description_field(self, logged_in_client):
        response = logged_in_client.get("/expenses/add")
        assert b"description" in response.data.lower(), "Form should contain a description field"

    def test_date_field_defaults_to_today(self, logged_in_client):
        today = datetime.date.today().strftime("%Y-%m-%d")
        response = logged_in_client.get("/expenses/add")
        assert today.encode() in response.data, f"Date field should default to today ({today})"

    def test_form_lists_allowed_categories(self, logged_in_client):
        response = logged_in_client.get("/expenses/add")
        for category in ALLOWED_CATEGORIES:
            assert category.encode() in response.data, f"Form should list category: {category}"


# ---------------------------------------------------------------------------
# Happy path — POST
# ---------------------------------------------------------------------------

class TestAddExpensePost:

    def test_valid_submission_redirects_to_profile(self, logged_in_client):
        response = logged_in_client.post(
            "/expenses/add",
            data=VALID_EXPENSE,
            follow_redirects=False,
        )
        assert response.status_code == 302, "Valid submission should redirect"
        assert "/profile" in response.headers["Location"], "Should redirect to /profile"

    def test_valid_submission_shows_success_flash(self, logged_in_client):
        response = logged_in_client.post(
            "/expenses/add",
            data=VALID_EXPENSE,
            follow_redirects=True,
        )
        assert response.status_code == 200
        # Success flash should contain a positive confirmation word
        lower = response.data.lower()
        assert (
            b"success" in lower or b"added" in lower or b"saved" in lower
        ), "Should display a success flash message after adding expense"

    def test_valid_submission_inserts_row_in_db(self, logged_in_client, registered_user):
        logged_in_client.post(
            "/expenses/add",
            data=VALID_EXPENSE,
            follow_redirects=True,
        )
        conn = db_module.get_db()
        row = conn.execute(
            "SELECT * FROM expenses WHERE user_id = ? AND category = ? AND date = ?",
            (registered_user["id"], VALID_EXPENSE["category"], VALID_EXPENSE["date"]),
        ).fetchone()
        conn.close()
        assert row is not None, "Expense row should exist in the database after submission"

    def test_inserted_expense_belongs_to_correct_user(self, logged_in_client, registered_user):
        logged_in_client.post(
            "/expenses/add",
            data=VALID_EXPENSE,
            follow_redirects=True,
        )
        conn = db_module.get_db()
        row = conn.execute(
            "SELECT user_id FROM expenses WHERE user_id = ? AND description = ?",
            (registered_user["id"], VALID_EXPENSE["description"]),
        ).fetchone()
        conn.close()
        assert row is not None, "Expense should be linked to the logged-in user"
        assert row["user_id"] == registered_user["id"], "user_id should match logged-in user"

    def test_inserted_expense_amount_stored_correctly(self, logged_in_client, registered_user):
        logged_in_client.post(
            "/expenses/add",
            data=VALID_EXPENSE,
            follow_redirects=True,
        )
        conn = db_module.get_db()
        row = conn.execute(
            "SELECT amount FROM expenses WHERE user_id = ? AND description = ?",
            (registered_user["id"], VALID_EXPENSE["description"]),
        ).fetchone()
        conn.close()
        assert row is not None
        assert float(row["amount"]) == pytest.approx(float(VALID_EXPENSE["amount"])), \
            "Stored amount should match submitted amount"

    def test_description_is_optional(self, logged_in_client, registered_user):
        data = {**VALID_EXPENSE, "description": ""}
        response = logged_in_client.post(
            "/expenses/add",
            data=data,
            follow_redirects=False,
        )
        assert response.status_code == 302, "Submission without description should succeed"
        assert "/profile" in response.headers["Location"]


# ---------------------------------------------------------------------------
# Validation errors
# ---------------------------------------------------------------------------

class TestAddExpenseValidation:

    def test_amount_zero_returns_error(self, logged_in_client):
        data = {**VALID_EXPENSE, "amount": "0"}
        response = logged_in_client.post(
            "/expenses/add",
            data=data,
            follow_redirects=True,
        )
        assert response.status_code == 200, "Zero amount should re-render the form"
        lower = response.data.lower()
        assert (
            b"amount" in lower or b"positive" in lower or b"greater" in lower or b"invalid" in lower
        ), "Should show a validation error about the amount"

    def test_amount_zero_does_not_insert_row(self, logged_in_client, registered_user):
        data = {**VALID_EXPENSE, "amount": "0", "description": "zero-amount-test"}
        logged_in_client.post("/expenses/add", data=data, follow_redirects=True)
        conn = db_module.get_db()
        row = conn.execute(
            "SELECT id FROM expenses WHERE user_id = ? AND description = ?",
            (registered_user["id"], "zero-amount-test"),
        ).fetchone()
        conn.close()
        assert row is None, "Zero-amount expense should not be inserted into the DB"

    def test_negative_amount_returns_error(self, logged_in_client):
        data = {**VALID_EXPENSE, "amount": "-50"}
        response = logged_in_client.post(
            "/expenses/add",
            data=data,
            follow_redirects=True,
        )
        assert response.status_code == 200, "Negative amount should re-render the form"
        lower = response.data.lower()
        assert (
            b"amount" in lower or b"positive" in lower or b"greater" in lower or b"invalid" in lower
        ), "Should show a validation error about the amount"

    def test_negative_amount_does_not_insert_row(self, logged_in_client, registered_user):
        data = {**VALID_EXPENSE, "amount": "-50", "description": "negative-amount-test"}
        logged_in_client.post("/expenses/add", data=data, follow_redirects=True)
        conn = db_module.get_db()
        row = conn.execute(
            "SELECT id FROM expenses WHERE user_id = ? AND description = ?",
            (registered_user["id"], "negative-amount-test"),
        ).fetchone()
        conn.close()
        assert row is None, "Negative-amount expense should not be inserted into the DB"

    @pytest.mark.parametrize("bad_amount", ["0", "-1", "-999.99", "abc", "", "0.00"])
    def test_invalid_amounts_return_error(self, logged_in_client, bad_amount):
        data = {**VALID_EXPENSE, "amount": bad_amount}
        response = logged_in_client.post(
            "/expenses/add",
            data=data,
            follow_redirects=True,
        )
        assert response.status_code == 200, \
            f"Amount '{bad_amount}' should fail validation and re-render the form"

    def test_missing_category_returns_error(self, logged_in_client):
        data = {**VALID_EXPENSE, "category": ""}
        response = logged_in_client.post(
            "/expenses/add",
            data=data,
            follow_redirects=True,
        )
        assert response.status_code == 200, "Missing category should re-render the form"
        lower = response.data.lower()
        assert (
            b"category" in lower or b"select" in lower or b"required" in lower or b"invalid" in lower
        ), "Should show a validation error about category"

    def test_invalid_category_not_in_allowed_list_returns_error(self, logged_in_client):
        data = {**VALID_EXPENSE, "category": "Vacation"}
        response = logged_in_client.post(
            "/expenses/add",
            data=data,
            follow_redirects=True,
        )
        assert response.status_code == 200, "Invalid category should re-render the form"

    def test_invalid_date_string_returns_error(self, logged_in_client):
        data = {**VALID_EXPENSE, "date": "not-a-date"}
        response = logged_in_client.post(
            "/expenses/add",
            data=data,
            follow_redirects=True,
        )
        assert response.status_code == 200, "Invalid date should re-render the form"
        lower = response.data.lower()
        assert (
            b"date" in lower or b"invalid" in lower or b"format" in lower
        ), "Should show a validation error about the date"

    def test_invalid_date_does_not_insert_row(self, logged_in_client, registered_user):
        data = {**VALID_EXPENSE, "date": "not-a-date", "description": "bad-date-test"}
        logged_in_client.post("/expenses/add", data=data, follow_redirects=True)
        conn = db_module.get_db()
        row = conn.execute(
            "SELECT id FROM expenses WHERE user_id = ? AND description = ?",
            (registered_user["id"], "bad-date-test"),
        ).fetchone()
        conn.close()
        assert row is None, "Expense with invalid date should not be inserted into the DB"

    def test_validation_error_preserves_category_value(self, logged_in_client):
        data = {**VALID_EXPENSE, "amount": "0"}
        response = logged_in_client.post(
            "/expenses/add",
            data=data,
            follow_redirects=True,
        )
        assert VALID_EXPENSE["category"].encode() in response.data, \
            "Category value should be preserved in re-rendered form after validation error"

    def test_validation_error_preserves_description_value(self, logged_in_client):
        data = {**VALID_EXPENSE, "amount": "0"}
        response = logged_in_client.post(
            "/expenses/add",
            data=data,
            follow_redirects=True,
        )
        assert VALID_EXPENSE["description"].encode() in response.data, \
            "Description value should be preserved in re-rendered form after validation error"


# ---------------------------------------------------------------------------
# Navbar
# ---------------------------------------------------------------------------

class TestAddExpenseNavbar:

    def test_navbar_add_link_present_for_logged_in_user(self, logged_in_client):
        response = logged_in_client.get("/profile", follow_redirects=True)
        assert response.status_code == 200
        assert b"/expenses/add" in response.data, \
            "Navbar should contain a link to /expenses/add for logged-in users"

    def test_navbar_add_link_text_for_logged_in_user(self, logged_in_client):
        response = logged_in_client.get("/profile", follow_redirects=True)
        lower = response.data.lower()
        assert b"add" in lower or b"+" in response.data, \
            "Navbar should show '+ Add' link text for logged-in users"

    def test_navbar_add_link_visible_on_add_expense_page(self, logged_in_client):
        response = logged_in_client.get("/expenses/add")
        assert b"/expenses/add" in response.data, \
            "The add expense page itself should still show the navbar link"
