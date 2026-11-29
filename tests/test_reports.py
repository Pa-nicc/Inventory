import csv
import tempfile
from datetime import date, timedelta
from pathlib import Path

from src.db.db_manager import DBManager
from src.service.inventory_service import InventoryService
from src.service.report_service import _safe, export_history, export_inventory

def days(n):
    return (date.today() + timedelta(days=n)).isoformat()


def must_fail(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("expected ValueError")

def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.reader(f))

# ---- the cell cleaner ----
assert _safe("=1+1") == "'=1+1" and _safe("@x") == "'@x" and _safe("-x") == "'-x"
assert _safe("abc") == "abc" and _safe(None) == "" and _safe(5) == "5"

db = DBManager(":memory:")
svc = InventoryService(db)

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
    tmp = Path(t)

    # empty inventory: still a valid file with only the header row
    assert export_inventory(svc, tmp / "empty.csv") == 0
    rows = read(tmp / "empty.csv")
    assert len(rows) == 1 and rows[0][:2] == ["Item ID", "Name"]

    a = svc.add_item("Multimeter", "Meters", "Fluke", "117", "SN-001", 3, "Good", "A1", "2026-01-15")
    b = svc.add_item("Caliper", "Measuring", "Mitutoyo", "500", "SN-002", 1, "Good", "B1", "2026-02-01")
    c = svc.add_item("Oscilloscope", "Meters", "Rigol", "DS1", "SN-003", 3, "Good", "C1", "2026-03-01")
    d = svc.add_item("=SUM(1+1)", "Tools", "X", "Y", "SN-004", 1, "Good", "D1", "2026-04-01")

    l1 = svc.borrow(a, "2024-001", "Ben", "Student", "Lab", days(5))
    l2 = svc.borrow(a, "2024-002", "Ana", "Student", "Lab", days(-3))      # overdue
    l3 = svc.borrow(b, "2024-003", "Cy", "Faculty", "Demo", days(7))
    svc.return_item(l1, "Good", "ok")

    # ---- inventory export ----
    assert export_inventory(svc, tmp / "inv.csv") == 4
    rows = read(tmp / "inv.csv")
    assert [r[1] for r in rows[1:]] == ["'=SUM(1+1)", "Caliper", "Multimeter", "Oscilloscope"]
    assert rows[3] == [str(a), "Multimeter", "Meters", "Fluke", "117", "SN-001",
                       "3", "2", "Good", "A1", "2026-01-15"]
    export_inventory(svc, tmp / "cat.csv", "category")
    assert [r[1] for r in read(tmp / "cat.csv")[1:]] == \
        ["Caliper", "Multimeter", "Oscilloscope", "'=SUM(1+1)"]
    export_inventory(svc, tmp / "avail.csv", "available")
    assert [r[1] for r in read(tmp / "avail.csv")[1:]] == \
        ["Caliper", "'=SUM(1+1)", "Multimeter", "Oscilloscope"]

    # ---- history export ----
    assert export_history(svc, db, tmp / "hist.csv") == 3
    rows = read(tmp / "hist.csv")
    assert rows[0][0] == "Loan ID" and rows[0][-1] == "Status"
    assert [r[0] for r in rows[1:]] == [str(l1), str(l2), str(l3)]
    assert [r[12] for r in rows[1:]] == ["Returned", "Overdue", "Active"]
    assert rows[1][2] == "Multimeter" and rows[1][11] == "ok"
    export_history(svc, db, tmp / "by_borrower.csv", "borrower")
    assert [r[4] for r in read(tmp / "by_borrower.csv")[1:]] == ["Ana", "Ben", "Cy"]
    export_history(svc, db, tmp / "by_due.csv", "due_date")
    assert [r[0] for r in read(tmp / "by_due.csv")[1:]] == [str(l2), str(l1), str(l3)]

    # ---- errors ----
    must_fail(export_inventory, svc, tmp / "x.csv", "bogus")
    must_fail(export_history, svc, db, tmp / "x.csv", "bogus")
    must_fail(export_inventory, svc, tmp / "missing_folder" / "x.csv")   # cannot be written

print("reports tests passed")