import streamlit as st

from customer_signup import signup_customer
from customer_login import login_customer
from expense_logic import (
    add_or_update_expense,
    save_new_expense,
    delete_expense,
    update_expense_amount,
    get_expenses,
)

st.set_page_config(page_title="Expense Tracker", page_icon="💰", layout="centered")

# ---------------------------------------------------------------------------
# Session state (replaces the "which Toplevel window is open" state that
# Tkinter kept implicitly)
# ---------------------------------------------------------------------------
if "page" not in st.session_state:
    st.session_state.page = "home"          # home -> menu
if "sub_page" not in st.session_state:
    st.session_state.sub_page = "menu"       # menu -> add_expense / summary
if "cust_id" not in st.session_state:
    st.session_state.cust_id = None
if "cust_name" not in st.session_state:
    st.session_state.cust_name = None
if "cust_ph" not in st.session_state:
    st.session_state.cust_ph = None
if "pending_new_category" not in st.session_state:
    # holds (category, amount, date) while we ask for an optional limit,
    # exactly like the original code's "Expense Limit" Toplevel popup
    st.session_state.pending_new_category = None


def go_to_menu(cust_id, cust_name, cust_ph):
    st.session_state.page = "menu"
    st.session_state.sub_page = "menu"
    st.session_state.cust_id = cust_id
    st.session_state.cust_name = cust_name
    st.session_state.cust_ph = cust_ph


def logout():
    st.session_state.page = "home"
    st.session_state.sub_page = "menu"
    st.session_state.cust_id = None
    st.session_state.cust_name = None
    st.session_state.cust_ph = None
    st.session_state.pending_new_category = None


# ---------------------------------------------------------------------------
# HOME PAGE  (was home.py)
# ---------------------------------------------------------------------------
def render_home():
    st.markdown(
        "<h1 style='text-align:center;color:#2563eb;'>💰 Expense Tracker</h1>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='text-align:center;color:gray;'>Track • Save • Manage Your Expenses</p>",
        unsafe_allow_html=True,
    )
    st.write("")

    login_col, signup_col = st.columns(2, gap="large")

    # ------------------------- Login -------------------------
    with login_col:
        st.subheader("👤 User Login")

        with st.form("login_form"):
            login_id = st.text_input("Customer ID")
            login_name = st.text_input("Customer Name")
            login_ph = st.text_input("Phone Number")
            login_submitted = st.form_submit_button("Login")

        if login_submitted:
            customer_id = login_id
            customer_name = login_name
            customer_phone = login_ph

            if customer_id and customer_name and customer_phone:
                try:
                    customer_id = int(customer_id)
                    customer_phone = int(customer_phone)
                except Exception:
                    st.error("Customer ID and Phone Number must be numbers.")
                    return

                result = login_customer(customer_id, customer_name, customer_phone)

                if result:
                    go_to_menu(customer_id, customer_name, customer_phone)
                    st.rerun()
                else:
                    st.error("User not found.\n\nPlease Sign Up.")
            else:
                st.error("All fields are required.")

    # ------------------------- Signup -------------------------
    with signup_col:
        st.subheader("📝 User Signup")

        with st.form("signup_form"):
            signup_name = st.text_input("Customer Name", key="signup_name")
            signup_phone = st.text_input("Phone Number", key="signup_phone")
            signup_submitted = st.form_submit_button("Signup")

        if signup_submitted:
            customer_name = signup_name.strip()
            customer_phone = signup_phone.strip()

            if customer_name == "" or customer_phone == "":
                st.error("All fields are required.")
                return

            try:
                customer_phone = int(customer_phone)
            except Exception:
                st.error("Phone number must be numeric.")
                return

            customer_new_id = signup_customer(customer_name, customer_phone)

            if customer_new_id:
                st.success(
                    f"Customer Created Successfully!\n\nYour Customer ID is {customer_new_id}"
                )
            else:
                st.error("User already exists.")


# ---------------------------------------------------------------------------
# MENU PAGE  (was menu.py)
# ---------------------------------------------------------------------------
def render_menu():
    cust_id = st.session_state.cust_id
    cust_name = st.session_state.cust_name

    top_left, top_right = st.columns([4, 1])
    with top_left:
        st.markdown(
            "<h1 style='color:#2563eb;'>💰 Expense Tracker</h1>", unsafe_allow_html=True
        )
        st.write(f"Welcome, {cust_name} 👋")
        st.caption("Choose an option below")
    with top_right:
        st.write("")
        if st.button("Logout"):
            logout()
            st.rerun()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("➕  Add Expense", use_container_width=True):
            st.session_state.sub_page = "add_expense"
            st.session_state.pending_new_category = None
            st.rerun()
    with col2:
        if st.button("📊  View Expense Summary", use_container_width=True):
            st.session_state.sub_page = "summary"
            st.rerun()

    st.divider()

    if st.session_state.sub_page == "add_expense":
        render_add_expense(cust_id)
    elif st.session_state.sub_page == "summary":
        render_summary(cust_id, cust_name, st.session_state.cust_ph)


# ---------------------------------------------------------------------------
# ADD EXPENSE  (was expense_insert.py)
# ---------------------------------------------------------------------------
def render_add_expense(cust_id):
    st.subheader("Add Expense")

    pending = st.session_state.pending_new_category

    if pending is None:
        with st.form("add_expense_form"):
            category_input = st.text_input("Category")
            amount_input = st.text_input("Amount")
            date_input = st.text_input("Date (DD-MM-YYYY)")
            submitted = st.form_submit_button("Add Expense")

        if submitted:
            category = category_input.strip().lower()
            date = date_input.strip()

            if category == "":
                st.warning("Enter category")
                return

            try:
                amount = int(amount_input)
                if amount <= 0:
                    raise ValueError
            except Exception:
                st.error("Enter a valid amount")
                return

            status, message = add_or_update_expense(cust_id, category, amount)

            if status == "updated":
                st.success(message)
            elif status == "limit_reached":
                st.warning(message)
            elif status == "new_category":
                # Same as the original code opening the "Expense Limit"
                # Toplevel popup after inserting a brand new category.
                st.session_state.pending_new_category = (category, amount, date)
                st.rerun()

    else:
        category, amount, date = pending
        st.info(f"New category '{category}' - set an optional expense limit.")

        with st.form("expense_limit_form"):
            limit_input = st.text_input("Expense Limit (Optional)")
            save_submitted = st.form_submit_button("Save Expense")

        if save_submitted:
            value = limit_input.strip()

            if value == "":
                value = None
            else:
                try:
                    value = int(value)
                except Exception:
                    st.error("Enter valid limit")
                    return

            message = save_new_expense(cust_id, category, amount, date, value)
            st.success(message)
            st.session_state.pending_new_category = None


# ---------------------------------------------------------------------------
# SUMMARY  (was expense_summary.py, expense_delete.py, update.py)
# ---------------------------------------------------------------------------
def render_summary(cust_id, cust_name, cust_ph):
    st.subheader("Expense Summary")

    rows = get_expenses(cust_id)

    if not rows:
        st.info("No expenses recorded yet.")
        return

    total_expense = 0
    categories = []

    table_rows = []
    for data in rows:
        total_expense += data[3]
        categories.append(data[2])
        table_rows.append(
            {
                "Expense ID": data[0],
                "Category": data[2],
                "Amount": f"₹ {data[3]}",
                "Limit": "-" if data[4] is None else data[4],
                "Date": data[5],
            }
        )

    st.dataframe(table_rows, use_container_width=True, hide_index=True)

    st.markdown(
        f"<h4 style='color:#16a34a;'>Total Expense : ₹ {total_expense}</h4>",
        unsafe_allow_html=True,
    )

    st.divider()

    # ---------------- Update ----------------
    st.markdown("#### Update Expense")
    with st.form("update_expense_form"):
        update_category = st.selectbox("Category", options=categories, key="update_cat")
        new_amount = st.text_input("New Amount")
        update_submitted = st.form_submit_button("Save Changes")

    if update_submitted:
        amount_text = new_amount.strip()

        if amount_text == "":
            st.error("Amount cannot be empty.")
        else:
            try:
                amount = int(amount_text)
                if amount <= 0:
                    raise ValueError
            except Exception:
                st.error("Enter a valid amount.")
            else:
                success, message = update_expense_amount(cust_id, update_category, amount)
                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

    st.divider()

    # ---------------- Delete ----------------
    st.markdown("#### Delete Expense")
    with st.form("delete_expense_form"):
        delete_category = st.selectbox("Category", options=categories, key="delete_cat")
        delete_submitted = st.form_submit_button("Delete")

    if delete_submitted:
        success, message = delete_expense(cust_id, delete_category)
        if success:
            st.success(message)
            st.rerun()
        else:
            st.error(message)


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------
if st.session_state.page == "home":
    render_home()
else:
    render_menu()
