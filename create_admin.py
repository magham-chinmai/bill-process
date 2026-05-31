import pandas as pd
import os
import bcrypt

if not os.path.exists("data"):
    os.makedirs("data")

password = "admin123"

hashed_password = bcrypt.hashpw(
    password.encode(),
    bcrypt.gensalt()
).decode()

df = pd.DataFrame([{
    "Username": "admin",
    "Password": hashed_password,
    "Role": "Admin",
    "Status": "Approved"
}])

df.to_excel("data/users.xlsx", index=False)

print("Admin user created successfully")
print("Username: admin")
print("Password: admin123")