from tests.harness import Suite
from src.db.db_manager import DBManager
from src.service.auth_service import AuthService

t = Suite("Change password", "a user must prove the current password before choosing a new one")
db = DBManager(":memory:")
auth = AuthService(db)
auth.register("admin", "admin123", "Admin", "Admin User")
before = db.get_user("admin")

auth.change_password("admin", "admin123", "newpass1")
t.raises("the old password no longer works", ValueError, auth.login, "admin", "admin123",
         why="the stored hash was replaced")
t.check("the new password works", auth.login("admin", "newpass1")["role"], "Admin", "login hashes with the new salt")
after = db.get_user("admin")
t.check("the hash changed", after["password_hash"] != before["password_hash"], True, "a new hash was stored")
t.check("a new salt was generated", after["salt"] != before["salt"], True, "never reuse the old salt")

t.raises("wrong current password", ValueError, auth.change_password, "admin", "wrong-pass", "another1",
         why="the current password must be proven first")
t.raises("unknown username", ValueError, auth.change_password, "nobody", "newpass1", "another1",
         why="same error as a wrong password")
t.raises("new password too short", ValueError, auth.change_password, "admin", "newpass1", "123",
         why="minimum is 6 characters")
t.raises("new password equal to the old one", ValueError, auth.change_password, "admin", "newpass1", "newpass1",
         why="a change must actually change it")
t.check("failed attempts changed nothing", auth.login("admin", "newpass1")["username"], "admin",
        "the password from the successful change still works")

t.done()
