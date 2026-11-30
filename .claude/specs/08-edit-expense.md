# Spec: Edit Expense

## Overview
Step 8 lets a logged-in user edit an existing expense they own. Clicking an "Edit" button on the profile page opens a pre-filled form identical in structure to the Add Expense form. On submit, the expense row is updated in SQLite and the user is redirected back to their profile with a success flash message. This completes the update half of CRUD and pairs naturally with Step 9 (delete).

## Depends on
- Step 01 — Database setup (`expenses` table must exist)
- Step 02 — Registration (user accounts)
- Step 03 — Login / logout (session)
- Step 04/05 — Profile page (where the Edit button lives)
- Step 07 — Add expense (same form structure, same `CATEGORIES` list)

## Routes
- `GET  /expenses/<int:id>/edit` — render the edit form pre-filled with the expense's current values — logged-in only
- `POST /expenses/<int:id>/edit` — validate and save changes, redirect to `/profile` — logged-in only

## Database changes
No database changes. The existing `expenses` table (id, user_id, amount, category, date, description) is sufficient. The route performs an `UPDATE` using parameterised queries.

## Templates
- **Create:** `templates/edit_expense.html` — form page extending `base.html`; mirrors `add_expense.html` layout but pre-populates all fields with the existing expense values and uses a "Save Changes" submit button
- **Modify:** `templates/profile.html` — add an "Edit" link/button next to each transaction row that points to `url_for('edit_expense', id=expense.id)`

## Files to change
- `app.py` — replace the stub `edit_expense` route with a full GET/POST implementation
- `templates/profile.html` — add Edit button per transaction row

## Files to create
- `templates/edit_expense.html`

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs — raw `sqlite3` via `get_db()` only
- Parameterised queries only — never string-format values into SQL
- Passwords hashed with werkzeug (not relevant here but keep the pattern)
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- **Ownership check** — after fetching the expense by id, verify `expense["user_id"] == session["user_id"]`; if not, return a 403 or redirect with a flash "Not authorised"
- **Not-found check** — if no expense with that id exists, flash an error and redirect to profile
- Amount validation: must be a positive number (same rules as add)
- Category validation: must be one of the `CATEGORIES` list defined in `app.py`
- Date validation: use the existing `_valid_date()` helper
- Description is optional (store `None` if blank)
- On GET, re-use `today` for the date `max` attribute but pre-fill the input with the stored date
- Currency is INR (₹); display amounts accordingly

## Definition of done
- [ ] Visiting `/expenses/<id>/edit` while logged out redirects to `/login`
- [ ] Visiting `/expenses/<id>/edit` for another user's expense shows a "Not authorised" flash and redirects to `/profile`
- [ ] Visiting `/expenses/<id>/edit` for a non-existent id flashes an error and redirects to `/profile`
- [ ] The edit form loads pre-filled with the expense's current amount, category, date, and description
- [ ] Submitting the form with an invalid amount shows a validation error and re-renders the form
- [ ] Submitting the form with an invalid category shows a validation error
- [ ] Submitting the form with an invalid date shows a validation error
- [ ] A valid submission updates the row in the database and redirects to `/profile` with a "Expense updated successfully." flash
- [ ] The updated values are visible in the transaction list on the profile page
- [ ] Each expense row on the profile page has a working Edit link
