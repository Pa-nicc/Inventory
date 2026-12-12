import csv
import tempfile
from datetime import date, timedelta
from pathlib import Path

from tests.harness import Suite
from src.db.db_manager import DBManager
from src.service.inventory_service import InventoryService
from src.service.report_service import _safe, export_history, export_inventory


def days(n):
    return (date.today() + timedelta(days=n)).isoformat()


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.reader(f))


t = Suite("CSV reports (F10)", "inventory and history exports, sorted with our own merge sort")

t.check("a leading = is neutralised", _safe("=1+1"), "'=1+1", "Excel would run it as a formula (CSV injection)")
t.check("a leading @ is neutralised", _safe("@x"), "'@x", "same protection")
t.check("a leading - is neutralised", _safe("-x"), "'-x", "same protection")
t.check("normal text is unchanged", _safe("abc"), "abc", "only dangerous prefixes change")
t.check("None becomes an empty cell", _safe(None), "", "no 'None' text in the file")
t.check("numbers become text", _safe(5), "5", "csv cells are text")

db = DBManager(":memory:")
svc = InventoryService(db)

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
    tmp = Path(tmpdir)

    t.check("exporting an empty inventory", export_inventory(svc, tmp / "empty.csv"), 0, "zero data rows")
    rows = read(tmp / "empty.csv")
    t.check("an empty export still has its header", (len(rows), rows[0][:2]), (1, ["Item ID", "Name"]),
            "the file must stay valid")

    a = svc.add_item("Multimeter", "Meters", "Fluke", "117", "SN-001", 3, "Good", "A1", "2026-01-15")
    b = svc.add_item("Caliper", "Measuring", "Mitutoyo", "500", "SN-002", 1, "Good", "B1", "2026-02-01")
    c = svc.add_item("Oscilloscope", "Meters", "Rigol", "DS1", "SN-003", 3, "Good", "C1", "2026-03-01")
    d = svc.add_item("=SUM(1+1)", "Tools", "X", "Y", "SN-004", 1, "Good", "D1", "2026-04-01")

    l1 = svc.borrow(a, "2024-001", "Ben", "Student", "Lab", days(5))
    l2 = svc.borrow(a, "2024-002", "Ana", "Student", "Lab", days(-3))
    l3 = svc.borrow(b, "2024-003", "Cy", "Faculty", "Demo", days(7))
    svc.return_item(l1, "Good", "ok")

    t.check("inventory export row count", export_inventory(svc, tmp / "inv.csv"), 4, "four items")
    rows = read(tmp / "inv.csv")
    t.check("sorted by name, with the formula text defused", [r[1] for r in rows[1:]],
            ["'=SUM(1+1)", "Caliper", "Multimeter", "Oscilloscope"], "merge_sort by (name, id)")
    t.check("a full inventory row", rows[3], [str(a), "Multimeter", "Meters", "Fluke", "117", "SN-001",
                                              "3", "2", "Good", "A1", "2026-01-15"],
            "available is 2 because one unit is still out")
    export_inventory(svc, tmp / "cat.csv", "category")
    t.check("sorted by category", [r[1] for r in read(tmp / "cat.csv")[1:]],
            ["Caliper", "Multimeter", "Oscilloscope", "'=SUM(1+1)"], "category, then name")
    export_inventory(svc, tmp / "avail.csv", "available")
    t.check("sorted by availability, fewest first", [r[1] for r in read(tmp / "avail.csv")[1:]],
            ["Caliper", "'=SUM(1+1)", "Multimeter", "Oscilloscope"], "available, then name")

    t.check("history export row count", export_history(svc, db, tmp / "hist.csv"), 3, "three loans in total")
    rows = read(tmp / "hist.csv")
    t.check("history header ends with Status", (rows[0][0], rows[0][-1]), ("Loan ID", "Status"), "column layout")
    t.check("default order is by loan id", [r[0] for r in rows[1:]], [str(l1), str(l2), str(l3)], "stable sort")
    t.check("statuses are computed", [r[12] for r in rows[1:]], ["Returned", "Overdue", "Active"],
            "returned_on set, due date passed, otherwise active")
    t.check("the remark and item name are exported", (rows[1][2], rows[1][11]), ("Multimeter", "ok"),
            "item name comes from the hash table")
    export_history(svc, db, tmp / "by_borrower.csv", "borrower")
    t.check("sorted by borrower name", [r[4] for r in read(tmp / "by_borrower.csv")[1:]], ["Ana", "Ben", "Cy"],
            "alphabetical")
    export_history(svc, db, tmp / "by_due.csv", "due_date")
    t.check("sorted by due date", [r[0] for r in read(tmp / "by_due.csv")[1:]], [str(l2), str(l1), str(l3)],
            "earliest due date first")

    t.raises("unknown inventory sort", ValueError, export_inventory, svc, tmp / "x.csv", "bogus",
             why="only the listed sort options exist")
    t.raises("unknown history sort", ValueError, export_history, svc, db, tmp / "x.csv", "bogus",
             why="only the listed sort options exist")
    t.raises("an unwritable path", ValueError, export_inventory, svc, tmp / "missing_folder" / "x.csv",
             why="the folder does not exist, and the error is reported clearly")

t.done()
