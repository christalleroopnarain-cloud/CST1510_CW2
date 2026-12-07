"""
make_admin.py - turn an existing user into an admin.
Run it: python make_admin.py <username>
"""
import sys

from app_model.db import connect_database
from app_model.users import get_user, update_role

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python make_admin.py <username>")
    else:
        username = sys.argv[1]
        conn = connect_database()
        if get_user(conn, username) is None:
            print(f"No user called {username}. Register on the website first.")
        else:
            update_role(conn, username, "admin")
            print(f"{username} is now an admin.")
        conn.close()


