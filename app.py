import streamlit as st
import sqlite3
import uuid
from datetime import datetime

# ---------------- DATABASE ---------------- #

conn = sqlite3.connect("bank.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    email TEXT UNIQUE,
    pin TEXT,
    account_no TEXT UNIQUE,
    balance REAL DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_no TEXT,
    type TEXT,
    amount REAL,
    date TEXT
)
""")

conn.commit()


# ---------------- FUNCTIONS ---------------- #

def create_account(name, age, email, pin):

    account_no = str(uuid.uuid4())[:8]

    try:
        cursor.execute("""
        INSERT INTO users(name,age,email,pin,account_no,balance)
        VALUES(?,?,?,?,?,?)
        """, (name, age, email, pin, account_no, 0))

        conn.commit()
        return account_no

    except:
        return None


def login(account_no, pin):

    cursor.execute("""
    SELECT * FROM users
    WHERE account_no=? AND pin=?
    """, (account_no, pin))

    return cursor.fetchone()


def deposit(account_no, amount):

    cursor.execute("""
    UPDATE users
    SET balance = balance + ?
    WHERE account_no=?
    """, (amount, account_no))

    cursor.execute("""
    INSERT INTO transactions(account_no,type,amount,date)
    VALUES(?,?,?,?)
    """,
    (
        account_no,
        "Deposit",
        amount,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()


def withdraw(account_no, amount):

    cursor.execute("""
    SELECT balance
    FROM users
    WHERE account_no=?
    """, (account_no,))

    balance = cursor.fetchone()[0]

    if balance >= amount:

        cursor.execute("""
        UPDATE users
        SET balance = balance - ?
        WHERE account_no=?
        """, (amount, account_no))

        cursor.execute("""
        INSERT INTO transactions(account_no,type,amount,date)
        VALUES(?,?,?,?)
        """,
        (
            account_no,
            "Withdraw",
            amount,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        conn.commit()
        return True

    return False


def get_details(account_no):

    cursor.execute("""
    SELECT name,email,age,account_no,balance
    FROM users
    WHERE account_no=?
    """, (account_no,))

    return cursor.fetchone()


def get_transactions(account_no):

    cursor.execute("""
    SELECT type,amount,date
    FROM transactions
    WHERE account_no=?
    ORDER BY id DESC
    """, (account_no,))

    return cursor.fetchall()


def delete_account(account_no):

    cursor.execute("""
    DELETE FROM users
    WHERE account_no=?
    """, (account_no,))

    cursor.execute("""
    DELETE FROM transactions
    WHERE account_no=?
    """, (account_no,))

    conn.commit()


# ---------------- STREAMLIT UI ---------------- #

st.set_page_config(
    page_title="Bank Management System",
    page_icon="🏦",
    layout="wide"
)

st.title("🏦 Bank Management System")

menu = st.sidebar.selectbox(
    "Choose Option",
    [
        "Create Account",
        "Deposit",
        "Withdraw",
        "View Details",
        "Transaction History",
        "Delete Account"
    ]
)

# ---------------- CREATE ACCOUNT ---------------- #

if menu == "Create Account":

    st.header("Create New Account")

    name = st.text_input("Name")
    age = st.number_input(
        "Age",
        min_value=18,
        step=1
    )

    email = st.text_input("Email")

    pin = st.text_input(
        "4 Digit PIN",
        type="password"
    )

    if st.button("Create Account"):

        if len(pin) != 4 or not pin.isdigit():
            st.error("PIN must be 4 digits")

        else:

            acc = create_account(
                name,
                age,
                email,
                pin
            )

            if acc:
                st.success("Account Created Successfully")
                st.info(f"Account Number: {acc}")

            else:
                st.error("Email already exists")


# ---------------- DEPOSIT ---------------- #

elif menu == "Deposit":

    st.header("Deposit Money")

    acc = st.text_input("Account Number")
    pin = st.text_input(
        "PIN",
        type="password"
    )

    amount = st.number_input(
        "Amount",
        min_value=1.0
    )

    if st.button("Deposit"):

        if login(acc, pin):

            deposit(acc, amount)

            st.success(
                f"₹{amount} deposited successfully"
            )

        else:
            st.error("Invalid Account Number or PIN")


# ---------------- WITHDRAW ---------------- #

elif menu == "Withdraw":

    st.header("Withdraw Money")

    acc = st.text_input("Account Number")
    pin = st.text_input(
        "PIN",
        type="password"
    )

    amount = st.number_input(
        "Amount",
        min_value=1.0
    )

    if st.button("Withdraw"):

        if login(acc, pin):

            if withdraw(acc, amount):

                st.success(
                    f"₹{amount} withdrawn successfully"
                )

            else:
                st.error("Insufficient Balance")

        else:
            st.error("Invalid Account Number or PIN")


# ---------------- VIEW DETAILS ---------------- #

elif menu == "View Details":

    st.header("Account Details")

    acc = st.text_input("Account Number")
    pin = st.text_input(
        "PIN",
        type="password"
    )

    if st.button("Show Details"):

        if login(acc, pin):

            data = get_details(acc)

            st.write("### Customer Information")
            st.write(f"Name: {data[0]}")
            st.write(f"Email: {data[1]}")
            st.write(f"Age: {data[2]}")
            st.write(f"Account Number: {data[3]}")
            st.write(f"Balance: ₹{data[4]}")

        else:
            st.error("Invalid Credentials")


# ---------------- TRANSACTION HISTORY ---------------- #

elif menu == "Transaction History":

    st.header("Transaction History")

    acc = st.text_input("Account Number")
    pin = st.text_input(
        "PIN",
        type="password"
    )

    if st.button("Show History"):

        if login(acc, pin):

            data = get_transactions(acc)

            if data:

                st.table(data)

            else:
                st.info("No Transactions Found")

        else:
            st.error("Invalid Credentials")


# ---------------- DELETE ACCOUNT ---------------- #

elif menu == "Delete Account":

    st.header("Delete Account")

    acc = st.text_input("Account Number")
    pin = st.text_input(
        "PIN",
        type="password"
    )

    confirm = st.checkbox(
        "I want to delete this account permanently"
    )

    if st.button("Delete"):

        if login(acc, pin):

            if confirm:

                delete_account(acc)

                st.success(
                    "Account Deleted Successfully"
                )

            else:
                st.warning(
                    "Please confirm deletion"
                )

        else:
            st.error("Invalid Credentials")