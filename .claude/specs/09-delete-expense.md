# Spec: Delete Expense

## Overview
This step adds the ability for a logged-in user to delete one of their own expenses. A POST-based delete route confirms ownership, removes the record from the database, and redirects the user back to their profile with a success flash message. The existing stub route at `GET /expenses/<id>/delete` will be replaced with a proper `POST` route to avoid accidental deletion via link crawling or browser prefetch.

## Depends on
- Step 01: Database setup (`expenses` table must exist)
- Step 02: Registration (user accounts)
- Step 07: Add expense (expenses must exist to delete)
- Step 08: Edit expense (delete button lives on the same transaction list)

## Routes
- `POST /expenses/<int:id>/delete` — deletes the expense with the given id if it belongs to the logged-in user, then redirects to `/profile` — logged-in only

The existing `GET /expenses/<int:id>/delete` stub is removed and replaced.

## Database changes
No database changes. The route issues a `DELETE FROM expenses WHERE id = ? AND user_id = ?` parameterised query against the existing `expenses` table.

## Templates
- **Modify:** `templates/profile.html` — add a delete form (method POST) for each expense row in the transaction list; the form posts to `/expenses/<id>/delete`
- **Create:** none

## Files to change
- `app.py` — replace the stub `delete_expense` route with a real `POST` handler
- `templates/profile.html` — add a delete `<form>` button per transaction row

## Files to create
No new files.

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs — raw `sqlite3` via `get_db()` only
- Parameterised queries only — `WHERE id = ? AND user_id = ?` to prevent unauthorised deletes
- Passwords hashed with werkzeug (not relevant here but keep existing auth intact)
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Delete must use a `<form method="POST">` — not a plain `<a>` link — to prevent accidental GET-triggered deletes
- Verify ownership in the route: if `expense["user_id"] != session["user_id"]`, flash "Not authorised." and redirect to profile
- If the expense id does not exist, flash "Expense not found." and redirect to profile
- After a successful delete, flash "Expense deleted." with the `"success"` category and redirect to `url_for("profile")`

## Definition of done
- [ ] Visiting `/expenses/1/delete` via GET returns 405 Method Not Allowed (stub is gone)
- [ ] Submitting the delete form for an expense the logged-in user owns removes it from the database and redirects to `/profile` with a "Expense deleted." success flash
- [ ] The deleted expense no longer appears in the transaction list on `/profile`
- [ ] Submitting a delete form for an expense belonging to a different user shows "Not authorised." and does not delete the record
- [ ] Submitting a delete form for a non-existent expense id shows "Expense not found." and redirects to `/profile`
- [ ] The delete button is visible on each row of the transaction list in `profile.html`
- [ ] No unauthenticated user can reach the route — they are redirected to `/login`
