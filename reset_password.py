"""Emergency password reset. Run from the top folder: python reset_password.py"""
import getpass
from pathlib import Path

from src.db.db_manager import DBManager, get_data_dir
from src.service.auth_service import hash_password

db = DBManager(str(Path(get_data_dir()) / "inventory.db"))   # same file the app uses

username = input("Username to reset: ").strip()
new_password = getpass.getpass("New password (at least 6 characters): ")
if len(new_password) < 6:
    raise SystemExit("Password too short. Nothing was changed.")

pw_hash, salt = hash_password(new_password)
if db.set_password(username, pw_hash, salt):
    print(f"Password for '{username}' was reset. You can log in now.")
else:
    print(f"No user named '{username}'. Nothing was changed.")