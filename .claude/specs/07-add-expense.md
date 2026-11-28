# Spec: Add Expense

## Overview
This step implements the ability for logged-in users to record a new expense via a form at `/expenses/add`. It is the first write operation in the expense CRUD flow and is the core action of Spendly — without it, the profile page stats and transaction list stay empty for real users (only seed data exists). The form collects amount, category, date, and an optional description, validates all inputs server-side, and inserts a row into the `expenses` table.

## Depends on
- Step 01: Database setup (`expenses` table must exist)
- Step 02: Registration (users must exist)
- Step 03: Login (session must be active to access the route)

## Routes
- `GET /expenses/add` — render the add-expense form — logged-in only
- `POST /expenses/add` — validate and insert a new expense row — logged-in only

## Database changes
No database changes. The `expenses` table already exists in `database/db.py`:
```
expenses(id, user_id, amount, category, date, description, created_at)
```

## Templates
- **Create:** `templates/add_expense.html` — form page extending `base.html`
- **Modify:** `templates/base.html` — add "+" nav link for logged-in users pointing to `/expenses/add`

## Files to change
- `app.py` — replace the placeholder `add_expense` route with GET/POST implementation
- `templates/base.html` — add nav link

## Files to create
- `templates/add_expense.html`

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs — raw `sqlite3` via `get_db()` only
- Parameterised queries only — never string-format SQL values
- Passwords hashed with werkzeug (not applicable here, but keep the rule)
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Redirect unauthenticated users to `/login` with a flash message
- Validate `amount` is a positive number, `category` is from the allowed list, `date` matches `YYYY-MM-DD`
- On validation failure, re-render the form with the user's input preserved and flash error messages
- On success, redirect to `/profile` with a success flash message
- Allowed categories: Food, Transport, Bills, Health, Entertainment, Shopping, Other
- Use existing `.auth-card`, `.form-group`, `.form-input`, `.btn-submit` CSS classes — no new styles needed

## Definition of done
- [ ] Visiting `/expenses/add` while logged out redirects to `/login`
- [ ] Visiting `/expenses/add` while logged in renders a form with Amount, Category, Date, and Description fields
- [ ] The date field defaults to today's date
- [ ] Submitting the form with all valid fields inserts a row and redirects to `/profile` with a success flash
- [ ] The new expense appears in the transactions list on the profile page
- [ ] Submitting with a negative or zero amount shows a validation error and preserves filled values
- [ ] Submitting with no category selected shows a validation error
- [ ] Submitting with an invalid date shows a validation error
- [ ] The navbar shows a "+ Add" link for logged-in users that leads to `/expenses/add`
