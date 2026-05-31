import streamlit as st

from utils.auth import verify_password
from utils.excel_manager import load_users

st.title("Login")

username = st.text_input("Username")

password = st.text_input(
    "Password",
    type="password"
)

if st.button("Login"):

    users = load_users()

    user = users[
        users["Username"] == username
    ]

    if len(user) == 0:

        st.error("User not found")

    else:

        row = user.iloc[0]

        if row["Status"] != "Approved":

            st.error(
                "User not approved by Admin"
            )

        elif verify_password(
                password,
                row["Password"]):

            st.session_state.logged_in = True

            st.session_state.username = username

            st.session_state.role = row["Role"]

            st.success("Login Successful")

        else:

            st.error("Invalid Password")