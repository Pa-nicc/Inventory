import tempfile
import zipfile
from pathlib import Path

from PIL import Image

from tests.harness import Suite
from src.db.db_manager import DBManager
from src.service.auth_service import AuthService
from src.service.backup_service import create_backup, restore_backup
from src.service.image_service import ImageService
from src.service.inventory_service import InventoryService

t = Suite("Auth, images, backup", "hashed passwords, photo handling and backup/restore")

# ---------------- auth ----------------
db = DBManager(":memory:")
auth = AuthService(db)
auth.register("admin", "secret1", "Admin", "Admin User")
user = auth.login("admin", "secret1")
t.check("login returns the user's role", (user["role"], user["username"]), ("Admin", "admin"),
        "a correct password gives the user record")
t.check("the hash never leaves AuthService", "password_hash" in user, False, "login returns no secrets")

row = db.get_user("admin")
t.check("the password is not stored as plain text", "secret1" in row["password_hash"], False,
        "only a PBKDF2 hash is saved")
t.check("the salt is 16 random bytes in hex", len(row["salt"]), 32, "16 bytes = 32 hex characters")

t.raises("wrong password", ValueError, auth.login, "admin", "wrong-password", why="the hashes differ")
t.raises("unknown username", ValueError, auth.login, "nobody", "secret1", why="same message as a wrong password")
t.raises("duplicate username", ValueError, auth.register, "admin", "another1", "Student", "Dup",
         why="the UNIQUE rule on username")
t.raises("password too short", ValueError, auth.register, "bob", "123", "Student", "Bob", why="minimum is 6")
t.raises("invalid role", ValueError, auth.register, "bob", "secret1", "Visitor", "Bob", why="only 3 roles exist")
t.raises("blank username", ValueError, auth.register, "  ", "secret1", "Student", "Bob", why="a name is required")

auth.register("u1", "samepass", "Student", "One")
auth.register("u2", "samepass", "Student", "Two")
t.check("same password, different hashes", db.get_user("u1")["password_hash"] != db.get_user("u2")["password_hash"],
        True, "each user gets a random salt")
db.close()

# ---------------- images and backup ----------------
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
    tmp = Path(tmpdir)
    db2 = DBManager(str(tmp / "inventory.db"))
    images = ImageService(tmp)
    svc = InventoryService(db2, images)
    a = svc.add_item("Multimeter", "Meters", "Fluke", "117", "SN-001", 2, "Good", "A1", "2026-01-15")

    Image.new("RGB", (400, 300), "red").save(tmp / "photo.png")
    Image.new("RGB", (200, 200), "blue").save(tmp / "photo2.jpg")

    name = svc.set_item_image(a, tmp / "photo.png")
    t.check("the stored name follows {item_id}_{random8}.png", name.startswith(f"{a}_") and name.endswith(".png"),
            True, "this prevents name collisions")
    t.check("the item record holds the filename", svc.get_by_id(a)["image_file"], name, "memory copy updated")
    t.check("the database holds only the filename", db2.get_item(a)["image_file"], name, "no image data in SQLite")
    t.check("the image file was copied", (tmp / "images" / name).exists(), True, "stored in images/")
    t.check("the thumbnail was created", (tmp / "thumbnails" / name).exists(), True, "stored in thumbnails/")
    with Image.open(tmp / "thumbnails" / name) as th:
        t.check("the thumbnail is at most 96 pixels", max(th.size) <= 96, True, "it was shrunk")

    name2 = svc.set_item_image(a, tmp / "photo2.jpg")
    t.check("replacing gives a new name", name2 != name, True, "a new random suffix")
    t.check("the old image file was deleted", (tmp / "images" / name).exists(), False, "no orphan files")
    t.check("the old thumbnail was deleted", (tmp / "thumbnails" / name).exists(), False, "no orphan files")

    (tmp / "notes.txt").write_text("hello")
    (tmp / "fake.png").write_bytes(b"this is not an image")
    (tmp / "big.png").write_bytes(b"0" * (3 * 1024 * 1024))
    t.raises("a .txt file", ValueError, svc.set_item_image, a, tmp / "notes.txt", why="only JPG or PNG")
    t.raises("a fake .png", ValueError, svc.set_item_image, a, tmp / "fake.png", why="Image.verify() rejects it")
    t.raises("a file over 2 MB", ValueError, svc.set_item_image, a, tmp / "big.png", why="2 MB limit")
    t.raises("a missing file", ValueError, svc.set_item_image, a, tmp / "nope.png", why="the file does not exist")
    t.raises("an unknown item", ValueError, svc.set_item_image, 999, tmp / "photo.png", why="no such item")
    t.check("failed uploads change nothing", svc.get_by_id(a)["image_file"], name2,
            "the new image is validated before anything is replaced")

    zip_path = create_backup(db2, tmp)
    t.check("the backup zip exists", zip_path.exists(), True, "created in backups/")
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
    t.check("the backup holds the database", "inventory.db" in names, True, "a consistent SQLite copy")
    t.check("the backup holds the image and thumbnail",
            f"images/{name2}" in names and f"thumbnails/{name2}" in names, True, "photos are backed up too")

    t.check("deleting an item", svc.delete_item(a), True, "no loan records")
    t.check("deleting an item removes its image file", (tmp / "images" / name2).exists(), False, "no orphan files")

    restore_backup(db2, tmp, zip_path)
    svc2 = InventoryService(db2, images)
    t.check("restore brings the item back", svc2.get_by_id(a)["name"], "Multimeter", "data comes from the zip")
    t.check("restore brings the image back", (tmp / "images" / name2).exists(), True, "files come from the zip")
    t.check("restore brings the thumbnail back", (tmp / "thumbnails" / name2).exists(), True, "files come from the zip")

    (tmp / "bad.zip").write_text("not a zip")
    t.raises("restore from a file that is not a zip", ValueError, restore_backup, db2, tmp, tmp / "bad.zip",
             why="rejected before anything is replaced")
    with zipfile.ZipFile(tmp / "empty.zip", "w") as z:
        z.writestr("readme.txt", "no database here")
    t.raises("restore from a zip without a database", ValueError, restore_backup, db2, tmp, tmp / "empty.zip",
             why="not one of our backups")
    t.check("failed restores leave the data untouched", svc2.get_by_id(a) is not None, True,
            "validation happens before replacing anything")
    db2.close()

t.done()
