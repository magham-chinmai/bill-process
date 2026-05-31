import pandas as pd
import os

USER_FILE = "data/users.xlsx"

def initialize_files():

    if not os.path.exists("data"):
        os.makedirs("data")

    if not os.path.exists(USER_FILE):

        df = pd.DataFrame(columns=[
            "Username",
            "Password",
            "Role",
            "Status"
        ])

        df.to_excel(USER_FILE, index=False)

def load_users():

    initialize_files()

    return pd.read_excel(USER_FILE)

def save_users(df):

    df.to_excel(USER_FILE, index=False)

MASTER_FILES = {
    "company": "data/company_master.xlsx",
    "vendor": "data/vendor_master.xlsx",
    "project": "data/project_master.xlsx",
    "expense": "data/expense_master.xlsx"
}

def initialize_master_files():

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

            pd.DataFrame(
                columns=cols
            ).to_excel(
                file,
                index=False
            )