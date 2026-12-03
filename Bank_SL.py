import json
import random
import string

import streamlit as st

DB_FILE = "data.json"
MAX_DEPOSIT = 10000


# ---------------------------------------------------------------
#  BACKEND
# ---------------------------------------------------------------
def load_data():
    try:
        with open(DB_FILE, "r") as fs:
            return json.load(fs)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_data(data):
    with open(DB_FILE, "w") as fs:
        json.dump(data, fs, indent=4)


def generate_account_no():
    digits = random.choices(string.digits, k=3)
    alpha = random.choices(string.ascii_letters, k=2)
    special = random.choices("!@#$%^&*()", k=2)
    acc = digits + alpha + special
    random.shuffle(acc)
    return "".join(acc)


def find_user(data, acc_no, pin):
    for user in data:
        if user["accountNo."] == acc_no.strip() and str(user["pin"]) == pin.strip():
            return user
    return None


def valid_pin(pin):
    return pin.strip().isdigit() and len(pin.strip()) == 4


# ---------------------------------------------------------------
#  PAGE SETUP
# ---------------------------------------------------------------
st.set_page_config(page_title="Bank Management System", page_icon="🏦", layout="centered")
st.title("🏦 Bank Management System")

menu = st.sidebar.radio(
    "Menu",
    [
        "🏠 Dashboard",
        "➕ Create Account",
        "💰 Deposit Money",
        "💸 Withdraw Money",
        "📄 Show Details",
        "✏️ Update Details",
        "🗑️ Delete Account",
    ],
)
st.sidebar.caption("Data is stored in data.json")


def login_fields(key):
    """Account number + PIN inputs (used inside forms)."""
    acc = st.text_input("Account Number", key=f"{key}_acc")
    pin = st.text_input("4-digit PIN", type="password", max_chars=4, key=f"{key}_pin")
    return acc, pin


# ---------------------------------------------------------------
#  DASHBOARD
# ---------------------------------------------------------------
if menu == "🏠 Dashboard":
    data = load_data()
    total = sum(u["balance"] for u in data)
    c1, c2 = st.columns(2)
    c1.metric("Total Accounts", len(data))
    c2.metric("Total Money in Bank", f"₹ {total:,}")

    st.subheader("Accounts overview")
    if data:
        st.dataframe(
            [{"Account No.": u["accountNo."], "Name": u["name"], "Balance": u["balance"]} for u in data],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No accounts yet. Create one from the sidebar.")

# ---------------------------------------------------------------
#  CREATE ACCOUNT
# ---------------------------------------------------------------
elif menu == "➕ Create Account":
    st.header("Create Account")
    with st.form("create_form", clear_on_submit=True):
        name = st.text_input("Name")
        age = st.number_input("Age", min_value=0, max_value=120, value=18, step=1)
        contact = st.text_input("Contact number")
        email = st.text_input("Email ID")
        pin = st.text_input("4-digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Create Account")

    if submitted:
        if not (name.strip() and contact.strip() and email.strip() and pin.strip()):
            st.warning("Please fill in all fields.")
        elif not contact.strip().isdigit():
            st.error("Contact must be numeric.")
        elif age < 18:
            st.error("You must be 18 or older to open an account.")
        elif not valid_pin(pin):
            st.error("PIN must be exactly 4 digits.")
        else:
            data = load_data()
            info = {
                "name": name.strip(),
                "age": int(age),
                "contact": int(contact),
                "email": email.strip(),
                "pin": int(pin),
                "accountNo.": generate_account_no(),
                "balance": 0,
            }
            data.append(info)
            save_data(data)
            st.success("Bank account created successfully!")
            st.write("Your account number (copy it using the icon):")
            st.code(info["accountNo."], language=None)
            st.balloons()

# ---------------------------------------------------------------
#  DEPOSIT
# ---------------------------------------------------------------
elif menu == "💰 Deposit Money":
    st.header("Deposit Money")
    with st.form("deposit_form", clear_on_submit=True):
        acc, pin = login_fields("dep")
        amount = st.number_input(f"Amount (max {MAX_DEPOSIT})", min_value=0, step=100)
        submitted = st.form_submit_button("Deposit")

    if submitted:
        data = load_data()
        user = find_user(data, acc, pin)
        if user is None:
            st.error("No such user exists.")
        elif amount <= 0:
            st.error("Enter an amount greater than 0.")
        elif amount > MAX_DEPOSIT:
            st.error(f"Sorry, too big an amount. Maximum is {MAX_DEPOSIT} per deposit.")
        else:
            user["balance"] += int(amount)
            save_data(data)
            st.success("Money deposited successfully.")
            st.metric("New balance", f"₹ {user['balance']:,}")

# ---------------------------------------------------------------
#  WITHDRAW
# ---------------------------------------------------------------
elif menu == "💸 Withdraw Money":
    st.header("Withdraw Money")
    with st.form("withdraw_form", clear_on_submit=True):
        acc, pin = login_fields("wd")
        amount = st.number_input("Amount", min_value=0, step=100)
        submitted = st.form_submit_button("Withdraw")

    if submitted:
        data = load_data()
        user = find_user(data, acc, pin)
        if user is None:
            st.error("No such user exists.")
        elif amount <= 0:
            st.error("Enter an amount greater than 0.")
        elif user["balance"] < amount:
            st.error("Insufficient funds.")
        else:
            user["balance"] -= int(amount)
            save_data(data)
            st.success("Money withdrawn successfully.")
            st.metric("New balance", f"₹ {user['balance']:,}")

# ---------------------------------------------------------------
#  SHOW DETAILS
# ---------------------------------------------------------------
elif menu == "📄 Show Details":
    st.header("Account Details")
    with st.form("details_form"):
        acc, pin = login_fields("det")
        submitted = st.form_submit_button("Show Details")

    if submitted:
        user = find_user(load_data(), acc, pin)
        if user is None:
            st.error("No such user exists.")
        else:
            st.metric("Balance", f"₹ {user['balance']:,}")
            st.table(
                {
                    "Field": ["Name", "Age", "Contact", "Email", "Account No."],
                    "Value": [
                        user["name"],
                        str(user["age"]),
                        str(user["contact"]),
                        user["email"],
                        user["accountNo."],
                    ],
                }
            )

# ---------------------------------------------------------------
#  UPDATE DETAILS
# ---------------------------------------------------------------
elif menu == "✏️ Update Details":
    st.header("Update Details")
    st.caption("Leave a field empty if there is no change. Account number and balance cannot be updated.")
    with st.form("update_form", clear_on_submit=True):
        acc, pin = login_fields("upd")
        st.divider()
        new_name = st.text_input("New name")
        new_pin = st.text_input("New PIN", type="password", max_chars=4)
        new_age = st.text_input("New age")
        new_email = st.text_input("New email")
        new_contact = st.text_input("New contact")
        submitted = st.form_submit_button("Update")

    if submitted:
        data = load_data()
        user = find_user(data, acc, pin)
        if user is None:
            st.error("No such user exists.")
        elif new_pin.strip() and not valid_pin(new_pin):
            st.error("PIN must be exactly 4 digits.")
        elif new_age.strip() and (not new_age.strip().isdigit() or int(new_age) < 18):
            st.error("Age must be a number, 18 or above.")
        elif new_contact.strip() and not new_contact.strip().isdigit():
            st.error("Contact must be numeric.")
        else:
            if new_name.strip():
                user["name"] = new_name.strip()
            if new_pin.strip():
                user["pin"] = int(new_pin)
            if new_age.strip():
                user["age"] = int(new_age)
            if new_email.strip():
                user["email"] = new_email.strip()
            if new_contact.strip():
                user["contact"] = int(new_contact)
            save_data(data)
            st.success("Details updated successfully.")

# ---------------------------------------------------------------
#  DELETE ACCOUNT
# ---------------------------------------------------------------
elif menu == "🗑️ Delete Account":
    st.header("Delete Account")
    with st.form("delete_form"):
        acc, pin = login_fields("del")
        confirm = st.checkbox("I really want to delete my account")
        submitted = st.form_submit_button("Delete Account")

    if submitted:
        data = load_data()
        user = find_user(data, acc, pin)
        if user is None:
            st.error("No such user exists.")
        elif not confirm:
            st.warning("Please tick the confirmation box to delete.")
        else:
            data.remove(user)
            save_data(data)
            st.success("User deleted successfully.")