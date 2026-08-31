# Expense Tracker — Streamlit version

This is the same app, with the Tkinter GUI replaced by a Streamlit web UI.
No business logic was changed.

## What changed vs. the original
- `home.py`, `menu.py`, `expense_insert.py` (its GUI part), `expense_summary.py`
  (its GUI part), `update.py` (its GUI part) — all Tkinter windows/widgets —
  were removed and replaced by `app.py`, a single Streamlit page that reuses
  the exact same logic.
- `expense_logic.py` is new. It contains the *exact* SQL queries and
  validation rules that used to live inside `expense_insert.py`,
  `expense_delete.py`, `update.py`, and `expense_summary.py` — only the
  `messagebox` popups were swapped for plain return values, since Streamlit
  displays its own success/error messages.
- `db.py`, `customer_login.py`, `customer_signup.py`, `initial.py` are
  completely unchanged.

## How to run
1. Make sure your Oracle DB is running and reachable with the credentials in
   `db.py` (same as before), and that the `customers` / `expenses` tables +
   sequences exist (see `initial.py`).
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Launch the app:
   ```
   streamlit run app.py
   ```

## App flow (same as the original Tkinter flow)
1. **Home page** — Login (Customer ID, Name, Phone) or Signup (Name, Phone).
2. **Menu page** — after login: "Add Expense" or "View Expense Summary".
3. **Add Expense** — enter category/amount/date. If the category already
   exists for that customer, the amount is added to it (respecting any
   existing limit). If it's a new category, you're asked for an optional
   limit before it's saved — exactly like the original "Expense Limit" popup.
4. **Expense Summary** — table of all expenses + total, with forms to update
   or delete an expense by category.
