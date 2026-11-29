from src.db.db_manager import DBManager
from src.service.inventory_service import InventoryService

db = DBManager(":memory:")
svc = InventoryService(db)
a = svc.add_item("Multimeter", "Meters", "Fluke", "117", "SN-001", 2, "Good", "A1", "2026-01-15")

l1 = svc.borrow(a, "2024-001", "Ana", "Student", "Lab", "2026-12-31")
svc.return_item(l1, "Damaged", "  Screen cracked  ")
assert db.get_loan(l1)["return_remarks"] == "Screen cracked"      # trimmed and saved
history = db.get_returned_loans()
assert len(history) == 1 and history[0]["return_condition"] == "Damaged"

svc.undo_last_return()                                            # undo clears the remark
assert db.get_loan(l1)["return_remarks"] is None
assert db.get_returned_loans() == []

svc.return_item(l1, "Good")                                       # no remark is fine
assert db.get_loan(l1)["return_remarks"] is None

l2 = svc.borrow(a, "2024-002", "Ben", "Student", "Lab", "2026-12-31")
try:
    svc.return_item(l2, "Good", "x" * 501)
    assert False, "remark over 500 characters should raise"
except ValueError:
    pass
assert db.get_loan(l2)["returned_on"] is None                     # nothing changed

print("remarks tests passed")