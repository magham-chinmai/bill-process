import streamlit as st
import pandas as pd
import os

# Admin Access Only
if st.session_state.get("role") != "Admin":
    st.error("Access Denied")
    st.stop()

st.title("Master Data Management")

# Create data folder if missing
if not os.path.exists("data"):
    os.makedirs("data")

# Create master files if not existing
masters = {
    "data/company_master.xlsx":
    ["Company Code", "Company Name", "Status"],

    "data/vendor_master.xlsx":
    [
        "Vendor Code",
        "Vendor Name",
        "GSTIN",
        "MSME",
        "PAN",
        "Status"
    ],

    "data/project_master.xlsx":
    [
        "Project Code",
        "Project Name",
        "Company Name",
        "Status"
    ],

    "data/expense_master.xlsx":
    [
        "Expense Nature",
        "Status"
    ]
}

for file, cols in masters.items():

    if not os.path.exists(file):
        pd.DataFrame(columns=cols).to_excel(
            file,
            index=False
        )

master_type = st.selectbox(
    "Select Master",
    [
        "Company",
        "Vendor",
        "Project",
        "Expense Nature"
    ]
)

# ==========================================
# COMPANY MASTER
# ==========================================

if master_type == "Company":

    file = "data/company_master.xlsx"

    df = pd.read_excel(file)

    st.subheader("Add Company")

    code = st.text_input("Company Code")

    name = st.text_input("Company Name")

    status = st.selectbox(
        "Status",
        ["Active", "Inactive"]
    )

    if st.button("Add Company"):

        new_row = pd.DataFrame([{
            "Company Code": code,
            "Company Name": name,
            "Status": status
        }])

        df = pd.concat(
            [df, new_row],
            ignore_index=True
        )

        df.to_excel(file, index=False)

        st.success("Company Added")
        st.rerun()

    st.subheader("Existing Companies")
    st.dataframe(df)

# ==========================================
# VENDOR MASTER
# ==========================================

elif master_type == "Vendor":

    file = "data/vendor_master.xlsx"

    df = pd.read_excel(file)

    st.subheader("Add Vendor")

    vendor_code = st.text_input("Vendor Code")

    vendor_name = st.text_input("Vendor Name")

    gstin = st.text_input("GSTIN")

    msme = st.selectbox(
        "MSME",
        ["Yes", "No"]
    )

    pan = st.text_input("PAN")

    status = st.selectbox(
        "Vendor Status",
        ["Active", "Inactive"]
    )

    if st.button("Add Vendor"):

        new_row = pd.DataFrame([{
            "Vendor Code": vendor_code,
            "Vendor Name": vendor_name,
            "GSTIN": gstin,
            "MSME": msme,
            "PAN": pan,
            "Status": status
        }])

        df = pd.concat(
            [df, new_row],
            ignore_index=True
        )

        df.to_excel(file, index=False)

        st.success("Vendor Added")
        st.rerun()

    st.subheader("Existing Vendors")
    st.dataframe(df)

# ==========================================
# PROJECT MASTER
# ==========================================

elif master_type == "Project":

    file = "data/project_master.xlsx"

    df = pd.read_excel(file)

    company_file = "data/company_master.xlsx"

    company_df = pd.read_excel(company_file)

    companies = company_df["Company Name"].tolist()

    st.subheader("Add Project")

    project_code = st.text_input("Project Code")

    project_name = st.text_input("Project Name")

    company = st.selectbox(
        "Company",
        companies if companies else ["No Company Added"]
    )

    status = st.selectbox(
        "Project Status",
        ["Active", "Inactive"]
    )

    if st.button("Add Project"):

        new_row = pd.DataFrame([{
            "Project Code": project_code,
            "Project Name": project_name,
            "Company Name": company,
            "Status": status
        }])

        df = pd.concat(
            [df, new_row],
            ignore_index=True
        )

        df.to_excel(file, index=False)

        st.success("Project Added")
        st.rerun()

    st.subheader("Existing Projects")
    st.dataframe(df)

# ==========================================
# EXPENSE MASTER
# ==========================================

elif master_type == "Expense Nature":

    file = "data/expense_master.xlsx"

    df = pd.read_excel(file)

    st.subheader("Add Expense Nature")

    expense = st.text_input(
        "Expense Nature"
    )

    status = st.selectbox(
        "Expense Status",
        ["Active", "Inactive"]
    )

    if st.button("Add Expense"):

        new_row = pd.DataFrame([{
            "Expense Nature": expense,
            "Status": status
        }])

        df = pd.concat(
            [df, new_row],
            ignore_index=True
        )

        df.to_excel(file, index=False)

        st.success("Expense Added")
        st.rerun()

    st.subheader("Existing Expense Natures")
    st.dataframe(df)