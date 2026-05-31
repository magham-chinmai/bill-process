import streamlit as st
from utils.excel_manager import load_users, save_users

st.title("User Management")

if st.session_state.get("role") != "Admin":
    st.error("Access Denied")
    st.stop()

users = load_users()

st.subheader("All Users")

for index, row in users.iterrows():

    with st.expander(f"{row['Username']}"):

        st.write(f"Current Role : {row['Role']}")
        st.write(f"Current Status : {row['Status']}")

        new_role = st.selectbox(
            f"Role_{index}",
            ["Employee", "Manager", "Admin"],
            index=["Employee", "Manager", "Admin"].index(row["Role"]),
            key=f"role_{index}"
        )

        new_status = st.selectbox(
            f"Status_{index}",
            ["Pending", "Approved", "Rejected", "Disabled"],
            index=["Pending", "Approved", "Rejected", "Disabled"].index(row["Status"]),
            key=f"status_{index}"
        )

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Update", key=f"update_{index}"):

                users.loc[index, "Role"] = new_role
                users.loc[index, "Status"] = new_status

                save_users(users)

                st.success("Updated Successfully")
                st.rerun()

        with col2:
            if st.button("Delete User", key=f"delete_{index}"):

                users = users.drop(index)

                save_users(users)

                st.warning("User Deleted")
                st.rerun()