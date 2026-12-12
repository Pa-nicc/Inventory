from tests.harness import Suite
from src.db.db_manager import DBManager
from src.service.inventory_service import InventoryService

t = Suite("Return remarks", "admin remarks saved with a return and cleared by undo")
db = DBManager(":memory:")
svc = InventoryService(db)
a = svc.add_item("Multimeter", "Meters", "Fluke", "117", "SN-001", 2, "Good", "A1", "2026-01-15")

l1 = svc.borrow(a, "2024-001", "Ana", "Student", "Lab", "2026-12-31")
svc.return_item(l1, "Damaged", "  Screen cracked  ")
t.check("the remark is saved and trimmed", db.get_loan(l1)["return_remarks"], "Screen cracked",
        "spaces at both ends are removed")
history = db.get_returned_loans()
t.check("the history query returns the loan", (len(history), history[0]["return_condition"]), (1, "Damaged"),
        "this is what the History tab shows")

svc.undo_last_return()
t.check("undo clears the remark", db.get_loan(l1)["return_remarks"], None, "the loan is active again")
t.check("undo removes it from history", db.get_returned_loans(), [], "only returned loans appear")

svc.return_item(l1, "Good")
t.check("a return without a remark stores nothing", db.get_loan(l1)["return_remarks"], None,
        "an empty remark is saved as NULL")

l2 = svc.borrow(a, "2024-002", "Ben", "Student", "Lab", "2026-12-31")
t.raises("a remark over 500 characters", ValueError, svc.return_item, l2, "Good", "x" * 501,
         why="the length limit protects the database and the table")
t.check("a rejected return changes nothing", db.get_loan(l2)["returned_on"], None, "the loan is still active")

t.done()
