"""
users.py - everything about users, stored in the database.

Week 9: bcrypt password hashing, password and username rules(re),
        a User dataclass, and a lockout after too many failed logins.
Week 10: the SQL functions that add, read, update and delete users.

register_user and login_user return (True or False, message).
"""

import sqlite3

import bcrypt

import re

from dataclasses import dataclass

from datetime import datetime, timedelta

MAX_ATTEMPTS = 5
LOCK_MINUTES = 5

ROLES = ["user", "admin"]

# ---- passwords (Week 9) -----------------------------------------------------

def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""
    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))

def check_password(password):
    """Checks the password against the rules and returns a list of problems (if empty it's fine)"""
    problems = []

    #length
    if len(password) < 8:
        problems.append("at least 8 characters")
    if len(password) > 72:
        problems.append("at most 72 characters")

    #uppercase letter
    if not re.search(r"[A-Z]", password):
        problems.append("an uppercase letter")

    #lowercase letter
    if not re.search(r"[a-z]", password):
        problems.append("a lowercase letter")

    #a number
    if not re.search(r"[0-9]", password):
        problems.append("a number")

    #symbol
    if not re.search(r"[^A-Za-z0-9]", password):
        problems.append("a symbol")

    return problems

def check_username(username):
    """Checks the username against the rules and returns True or False"""
    return re.fullmatch(r"[A-Za-z0-9_]{3,20}", username) is not None #3-20 letters, numbers or _
    

@dataclass
class User:
    """Holds data about one row of the users table"""
    id: int
    username: str
    password_hash: str
    role: str
    failed_attempts: int
    locked_until: str | None

def is_locked(user):
    """Returns True if the user is locked right now"""
    return user.locked_until is not None and (datetime.fromisoformat(user.locked_until) > datetime.now())

# ---- SQL: create, read, update, delete -------------------------------------

def add_user(conn, username, password_hash, role="user"):
    """INSERT one user. Raises sqlite3.IntegrityError if the username is taken."""
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role),
    )
    conn.commit()


def get_user(conn, username):
    """SELECTS and returns a User object or None if that user does not exist."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    if row is not None:
        return User(*row)
    return None


def get_all_users(conn):
    """SELECT every user."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")
    return cur.fetchall()


def update_role(conn, username, new_role):
    """UPDATE one user's role."""
    if new_role not in ROLES:
        raise ValueError(f"{new_role} is invalid. Role should be either " + " or ".join(ROLES))
    cur = conn.cursor()
    cur.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
    conn.commit()


def delete_user(conn, username):
    """DELETE one user. (Without the WHERE it would delete everybody!)"""
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()

def reset_failed_logins(conn, username):
    """UPDATE failed attempts back to 0 and locked until to null after the user gets the password correctly  """
    cur = conn.cursor()
    cur.execute("UPDATE users SET failed_attempts = ?, locked_until = ?  WHERE username = ?", (0, None, username))
    conn.commit()

def record_failed_login(conn, username):
    """Add one failed attempt, gets user, if user exists and the user reached max attempts, updates locked until and resets failed attempt"""
    cur = conn.cursor()
    cur.execute("UPDATE users SET failed_attempts = failed_attempts + 1 WHERE username = ?", (username,))
    conn.commit()
    user = get_user(conn, username)
    if user is not None:
        if user.failed_attempts >= MAX_ATTEMPTS:
            locked_until = (datetime.now() + timedelta(minutes=LOCK_MINUTES)).isoformat()
            cur.execute("UPDATE users SET locked_until = ?, failed_attempts = ? WHERE username = ?", (locked_until, 0, username))
            conn.commit()

    
# ---- register and log in (Week 9, now using the database) --------------------

def register_user(conn, username, password):
    """Add a new user. Returns (True or False, a message)."""
    username = username.strip()
    if username == "":
        return False, "Username cannot be empty."
    if not check_username(username):
        return False, "Username must be 3-20 letters, numbers or _"
    problems =  check_password(password) #checking the password against rules
    if problems: 
        return False, "Missing: " + ", ".join(problems)
    try:
        add_user(conn, username, generate_hash(password))
    except sqlite3.IntegrityError:          # the UNIQUE rule on username
        return False, "That username is already taken."
    return True, "Registered. You can log in now."


def login_user(conn, username, password):
    """Gets username and checks if user exists, not locked, checks user's password and return True or False and a message."""
    username = username.strip()
    user = get_user(conn, username)
    if user is not None and is_locked(user): #user exists but too many tries
        return False, f"Too many failed attempts. Try again in {LOCK_MINUTES} minutes."
    
    elif user is not None and is_valid_hash(password, user.password_hash): #user exists and password correct
        reset_failed_logins(conn, username)
        return True, "Welcome back!"
    if user is not None:
        record_failed_login(conn, username)
    return False, "Wrong username or password" #user does not exist or wrong password but same message for both problems



def migrate_users_file(conn, path):
    """Copy the users from the Week 9 users.txt into the database. Returns how many were added."""
    if not path.exists():
        return 0
    added = 0
    with open(path, "r") as file:
        for line in file:
            name, password_hash = line.strip().split(",", 1)
            if get_user(conn, name) is None:
                add_user(conn, name, password_hash)
                added += 1
    return added