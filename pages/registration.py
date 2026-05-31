import streamlit as st
import pandas as pd

from utils.auth import hash_password
from utils.excel_manager import load_users, save_users

st.title("User Registration")

username = st.text_input("Username")

password = st.text_input(
    "Password",
    type="password"
)

role = st.selectbox(
    "Requested Role",
    [
        "Employee",
        "Manager"
    ]
)

if st.button("Register"):

    users = load_users()

    if username in users["Username"].astype(str).values:

        st.error("User already exists")

    else:

        new_row = pd.DataFrame([{
            "Username": username,
            "Password": hash_password(password),
            "Role": role,
            "Status": "Pending"
        }])

        users = pd.concat(
            [users, new_row],
            ignore_index=True
        )

        save_users(users)

        st.success(
            "Registration submitted for Admin approval."
        )