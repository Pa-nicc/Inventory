from datetime import date, timedelta

from tests.harness import Suite
from src.db.db_manager import DBManager
from src.service.inventory_service import InventoryService


def days(n):
    """A date n days from today as YYYY-MM-DD, so the test works on any day."""
    return (date.today() + timedelta(days=n)).isoformat()


t = Suite("Return, waitlist, undo, overdue", "the borrow cycle using queue, stack, heap and linked list")
db = DBManager(":memory:")
svc = InventoryService(db)
a = svc.add_item("Multimeter", "Meters", "Fluke", "117", "SN-001", 2, "Good", "A1", "2026-01-15")
b = svc.add_item("Caliper", "Measuring", "Mitutoyo", "500", "SN-002", 1, "Good", "B1", "2026-02-01")

# ---- basic borrow and return ----
l1 = svc.borrow(a, "2024-001", "Ana", "Student", "Lab", days(7))
t.check("borrow lowers availability", svc.get_by_id(a)["available"], 1, "one of two units is out")
t.check("one active loan", len(svc.get_active_loans()), 1, "the linked list tracks it")
svc.return_item(l1, "Good")
t.check("return restores availability", svc.get_by_id(a)["available"], 2, "the unit is back on the shelf")
t.check("no active loans after the return", svc.get_active_loans(), [], "the loan was unlinked")
t.check("the condition is recorded", db.get_loan(l1)["return_condition"], "Good", "saved in SQLite")
t.raises("return the same loan twice", ValueError, svc.return_item, l1, "Good",
         why="a returned loan cannot be returned again")

l2 = svc.borrow(a, "2024-002", "Ben", "Student", "Lab", days(7))
t.raises("invalid condition", ValueError, svc.return_item, l2, "Broken", why="only Good, Damaged, Lost")
t.check("the loan is still active after the failed return", len(svc.get_active_loans()), 1,
        "a rejected return changes nothing")
svc.return_item(l2, "Damaged")
t.check("a damaged item goes back on the shelf", svc.get_by_id(a)["available"], 2, "it is returned, just damaged")
t.check("damaged condition recorded", db.get_loan(l2)["return_condition"], "Damaged", "saved in SQLite")
t.raises("return a loan that does not exist", ValueError, svc.return_item, 999, "Good", why="no such loan")

# ---- waitlist, promotion, undo ----
lb = svc.borrow(b, "2024-001", "Ana", "Student", "Lab", days(7))
t.check("no units left", svc.get_by_id(b)["available"], 0, "the only Caliper is out")
t.check("first request joins the waitlist", svc.request_item(b, "2024-002", "Ben", "Student", "Project", days(5))[0],
        "waitlist", "no units available, so the queue is used")
t.check("second request joins the waitlist", svc.request_item(b, "2024-003", "Cy", "Faculty", "Demo", days(5))[0],
        "waitlist", "second person in line")
t.raises("the same person joining twice", ValueError, svc.request_item,
         b, "2024-002", "Ben", "Student", "Project", days(5), why="duplicates are rejected")
t.check("two people waiting", svc.waitlist_size(b), 2, "the queue holds Ben and Cy")
t.check("next in line is the first to join", svc.next_in_line(b)["borrower_name"], "Ben", "FIFO fairness")

info = svc.return_item(lb, "Good")
t.check("a promotion happened", info["promoted_loan_id"] is not None, True, "Ben was first in line")
t.check("the unit goes straight to the next person", svc.get_by_id(b)["available"], 0,
        "available went +1 then -1 inside one transaction")
t.check("one person left waiting", svc.waitlist_size(b), 1, "Ben was dequeued")
t.check("next in line is now Cy", svc.next_in_line(b)["borrower_name"], "Cy", "the queue moved up")
t.check("the active loan belongs to Ben", [l["borrower_name"] for l in svc.get_active_loans()], ["Ben"],
        "the promoted loan replaced Ana's")
t.check("promoted loan is 7 days", svc.loans.get(info["promoted_loan_id"])["due_date"], days(7),
        "the promotion rule is a 7-day loan")

svc.undo_last_return()
t.check("undo: the unit is held by Ana again", svc.get_by_id(b)["available"], 0, "still none on the shelf")
t.check("undo: both people are waiting again", svc.waitlist_size(b), 2, "Ben was put back in the queue")
t.check("undo: Ben is first again", svc.next_in_line(b)["borrower_name"], "Ben",
        "his waitlist row kept its original wait_id, so the order is restored")
t.check("undo: Ana's loan is active again", [l["borrower_name"] for l in svc.get_active_loans()], ["Ana"],
        "the promoted loan was deleted")
t.check("undo: the loan has no return date", db.get_loan(lb)["returned_on"], None, "returned_on was cleared")

# ---- lost item ----
info = svc.return_item(lb, "Lost")
t.check("lost: nobody is promoted", info["promoted_loan_id"], None, "the unit no longer exists")
t.check("lost: total quantity drops", svc.get_by_id(b)["quantity"], 0, "the item is gone")
t.check("lost: the waitlist is untouched", svc.waitlist_size(b), 2, "nobody got a unit")
svc.undo_last_return()
t.check("undo of a lost return restores the quantity", svc.get_by_id(b)["quantity"], 1, "the unit reappears")

# ---- direct loan when stock is available ----
t.check("request_item lends directly when stock exists",
        svc.request_item(a, "2024-009", "Dee", "Student", "Lab", days(3))[0], "loan",
        "available > 0, so no waitlist")

# ---- overdue (heap) ----
d = svc.add_item("Oscilloscope", "Meters", "Rigol", "DS1", "SN-003", 3, "Good", "C1", "2026-03-01")
e = svc.add_item("Vernier", "Measuring", "X", "V1", "SN-004", 1, "Good", "B2", "2026-03-02")
svc.borrow(d, "2024-010", "Eli", "Student", "Lab", days(-3))
old = svc.borrow(d, "2024-011", "Fay", "Student", "Lab", days(-10))
svc.borrow(d, "2024-012", "Gus", "Faculty", "Lab", days(5))
svc.borrow(e, "2024-013", "Hal", "Student", "Lab", days(-1))
t.check("overdue list is most overdue first", [o["days_overdue"] for o in svc.overdue_loans()], [10, 3, 1],
        "the min-heap returns the earliest due date first; Gus is not overdue")
t.check("the most overdue borrower", svc.overdue_loans()[0]["borrower_name"], "Fay", "10 days late")
svc.return_item(old, "Good")
t.check("returning removes it from the overdue list", [o["days_overdue"] for o in svc.overdue_loans()], [3, 1],
        "only unreturned loans count")

# ---- validation ----
t.raises("bad date format", ValueError, svc.borrow, a, "2024-020", "Ivy", "Student", "Lab", "12/01/2026",
         why="dates must be YYYY-MM-DD so they sort correctly")
t.raises("invalid role", ValueError, svc.borrow, a, "2024-020", "Ivy", "Visitor", "Lab", days(5),
         why="only Student or Faculty may borrow")
t.raises("blank borrower name", ValueError, svc.borrow, a, "2024-020", "  ", "Student", "Lab", days(5),
         why="the borrower must be identified")
t.raises("request for an unknown item", ValueError, svc.request_item, 999, "2024-020", "Ivy", "Student", "Lab", days(5),
         why="the item does not exist")

# ---- persistence ----
svc2 = InventoryService(db)
t.check("a new service rebuilds the active loans",
        sorted(l["loan_id"] for l in svc2.get_active_loans()), sorted(l["loan_id"] for l in svc.get_active_loans()),
        "loans are reloaded from SQLite")
t.check("a new service rebuilds the waitlist", svc2.waitlist_size(b), 2, "queues are reloaded in order")
t.check("a new service knows who is next", svc2.next_in_line(b)["borrower_name"], "Ben", "order survives a restart")
t.check("a new service rebuilds the overdue list", [o["days_overdue"] for o in svc2.overdue_loans()], [3, 1],
        "the heap is rebuilt from the loans")

# ---- undo edge cases ----
fresh = InventoryService(DBManager(":memory:"))
t.raises("undo with nothing to undo", ValueError, fresh.undo_last_return, why="the stack is empty")

s = InventoryService(DBManager(":memory:"))
c = s.add_item("Probe", "Meters", "X", "Y", "SN-9", 1, "Good", "A1", "2026-01-01")
lc = s.borrow(c, "2024-001", "Ana", "Student", "Lab", days(7))
s.return_item(lc, "Good")
s.borrow(c, "2024-002", "Ben", "Student", "Lab", days(7))
t.raises("undo after the unit was lent out again", ValueError, s.undo_last_return,
         why="CHECK (available >= 0) makes the database refuse the undo")
t.check("a failed undo changes nothing", s.db.get_loan(lc)["returned_on"] is not None, True,
        "the transaction was rolled back and the record stayed on the stack")

t.done()
