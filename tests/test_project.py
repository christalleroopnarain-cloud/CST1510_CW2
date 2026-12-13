import pytest
from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.users import check_password, check_username, generate_hash, is_valid_hash, register_user, login_user


def test_strong_password_has_no_problems():
    """A password that meets every rule gives back an empty list of problems."""
    assert check_password("Python123!") == []

def test_password_missing_symbol():
    """A password with no symbol is reported as missing only a symbol."""
    assert check_password("Python123") == ["a symbol"]

def test_short_password_fails():
    """A password under 8 characters is reported as too short."""
    assert check_password("Ab1!") == ["at least 8 characters"]

def test_bad_usernames_rejected():
    """Usernames that are too short or contain spaces or symbols are rejected."""
    assert check_username("ab") == False
    assert check_username("bad name!") == False

def test_hash_is_not_the_password():
    """The stored hash is not the real password, but checking it with the right password works and a wrong one fails."""
    h = generate_hash("Python123!")
    assert h != "Python123!"
    assert is_valid_hash("Python123!", h) == True
    assert is_valid_hash("Python", h) == False

@pytest.fixture
def conn(tmp_path):
    """Opens a throwaway database in a temporary folder with the users table, so tests never touch the real app.db"""
    connection = connect_database(tmp_path / "test.db") 
    create_user_table(connection)
    yield connection #hands connection to the test and pauses until the test finishes
    connection.close()

def test_register_then_login(conn):
    """A newly registered user can log in with the same password"""
    ok, message = register_user(conn, "tester", "Python123!")
    assert ok == True
    ok, message = login_user(conn, "tester", "Python123!")
    assert ok == True

def test_duplicate_username_rejected(conn):
    """Registering a username that already exists, in any letter case, is refused"""
    register_user(conn, "tester", "Python123!")
    ok, message = register_user(conn, "TESTER", "Python123!")
    assert ok == False
    assert "already taken" in message

def test_wrong_password_fails(conn):
    """Logging in with the wrong password is refused with a message that doesn't say which part was wrong"""
    register_user(conn, "tester", "Python123!")
    ok, message = login_user(conn, "tester", "Abc123_")
    assert ok == False
    assert message == "Wrong username or password"

def test_lockout_after_5_failures(conn):
    """After 5 wrong passwords the account is locked, so even the correct password is refused"""
    register_user(conn, "tester", "Python123!")
    for _ in range(5):
        login_user(conn, "tester", "Abc123_")
    ok, message = login_user(conn, "tester", "Python123!")
    assert ok == False
    assert "Too many failed attempts" in message
