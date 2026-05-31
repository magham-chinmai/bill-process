import streamlit as st

st.set_page_config(
    page_title="Bill Process",
    layout="wide"
)

if "logged_in" not in st.session_state:

    st.session_state.logged_in = False

st.title("Bill Process Management System")

if not st.session_state.logged_in:

    st.info(
        "Use Pages menu on left side."
    )

else:

    st.success(
        f"Logged in as "
        f"{st.session_state.username}"
    )

    st.write(
        f"Role : "
        f"{st.session_state.role}"
    )

    if st.button("Logout"):

        st.session_state.clear()

        st.rerun()