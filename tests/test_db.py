from tests.harness import Suite
from src.db.db_manager import DBManager

t = Suite("DBManager", "SQLite save file: items, loans, constraints and transactions")
db = DBManager(":memory:")

t.check("a new database has no items", db.get_all_items(), [], "the schema was created empty")

a = db.add_item("Multimeter", "Meters", "Fluke", "117", "SN-001", 2, "Good", "Shelf A1", "2026-01-15")
b = db.add_item("Caliper", "Measuring", "Mitutoyo", "500", "SN-002", 1, "Good", "Shelf B2", "2026-02-01")
t.check("each item gets a different id", a != b, True, "AUTOINCREMENT assigns the id")
t.check("two items stored", len(db.get_all_items()), 2, "both inserts committed")
item = db.get_item(a)
t.check("stored name", item["name"], "Multimeter", "row_factory lets us read columns by name")
t.check("quantity and available start equal", (item["quantity"], item["available"]), (2, 2),
        "a new item has every unit on the shelf")
t.check("missing item returns None", db.get_item(999), None, "no row with that id")

t.raises("duplicate serial number", ValueError, db.add_item,
         "Other", "Meters", "X", "Y", "SN-001", 1, "Good", "A1", "2026-03-01",
         why="the UNIQUE rule on serial_no rejects it")
t.raises("blank name", ValueError, db.add_item,
         "", "Meters", "X", "Y", "SN-003", 1, "Good", "A1", "2026-03-01",
         why="required fields are validated before saving")

loan = db.create_loan(b, "2024-001", "Ana", "Student", "Lab 3", "2026-12-01")
t.check("borrowing lowers availability", db.get_item(b)["available"], 0, "UPDATE available - 1")
t.check("an active loan exists", len(db.get_active_loans()), 1, "returned_on is still empty")
t.raises("borrow with no units left", ValueError, db.create_loan,
         b, "2024-002", "Ben", "Student", "Lab 3", "2026-12-02",
         why="available cannot go below zero")
t.check("availability unchanged by the failed borrow", db.get_item(b)["available"], 0,
        "the transaction never started")

t.check("delete an item with no loans", db.delete_item(a), True, "no foreign key points at it")
t.check("delete it again", db.delete_item(a), False, "already gone")
t.check("one item left", len(db.get_all_items()), 1, "only the Caliper remains")

db.close()
t.done()
