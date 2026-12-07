from src.db.db_manager import DBManager
from src.service.auth_service import AuthService


def must_fail(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("expected ValueError")


db = DBManager(":memory:")
auth = AuthService(db)
auth.register("admin", "admin123", "Admin", "Admin User")
before = db.get_user("admin")

auth.change_password("admin", "admin123", "newpass1")
must_fail(auth.login, "admin", "admin123")                    # the old password is dead
assert auth.login("admin", "newpass1")["role"] == "Admin"     # the new one works
after = db.get_user("admin")
assert after["password_hash"] != before["password_hash"]
assert after["salt"] != before["salt"]                        # a new salt was made

must_fail(auth.change_password, "admin", "wrong-pass", "another1")   # wrong current password
must_fail(auth.change_password, "nobody", "newpass1", "another1")    # unknown user
must_fail(auth.change_password, "admin", "newpass1", "123")          # too short
must_fail(auth.change_password, "admin", "newpass1", "newpass1")     # same as the old one
assert auth.login("admin", "newpass1")["username"] == "admin"        # nothing changed by the failures

print("password tests passed")