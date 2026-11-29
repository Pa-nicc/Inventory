"""CSV reports"""
import csv
import logging
from datetime import date
from pathlib import Path
from typing import Any

from src.db.db_manager import DBManager
from src.dsa.merge_sort import merge_sort
from src.service.inventory_service import InventoryService

log = logging.getLogger("audit")

INVENTORY_HEADERS = ["Item ID", "Name", "Category", "Manufacturer", "Model", "Serial No.",
                     "Quantity", "Available", "Condition", "Location", "Date Acquired"]
HISTORY_HEADERS = ["Loan ID", "Item ID", "Item", "Borrower ID", "Borrower", "Role", "Purpose",
                   "Borrowed", "Due", "Returned", "Condition", "Remarks", "Status"]

# Each sort option is a "key function": it says what merge_sort should compare.
# Tuples break ties: (category, name, id) means "by category, then name, then ID".
INVENTORY_SORTS = {
    "name": lambda i: (i["name"].lower(), i["item_id"]),
    "category": lambda i: (i["category"].lower(), i["name"].lower(), i["item_id"]),
    "available": lambda i: (i["available"], i["name"].lower()),
}
HISTORY_SORTS = {
    "loan_id": lambda l: l["loan_id"],
    "borrowed_on": lambda l: (l["borrowed_on"], l["loan_id"]),
    "due_date": lambda l: (l["due_date"], l["loan_id"]),
    "borrower": lambda l: (l["borrower_name"].lower(), l["loan_id"]),
}


def _safe(value: Any) -> str:
    """Turn a value into CSV text. Text starting with = + - @ would be run as a
    formula by Excel (CSV injection), so it gets a leading apostrophe."""
    text = "" if value is None else str(value)
    if text and text[0] in ("=", "+", "-", "@"):
        return "'" + text
    return text


def _write(dest: str | Path, headers: list[str], rows: list[list[Any]]) -> None:
    """Write one CSV file. Raises ValueError if the file cannot be written."""
    try:
        # newline="" stops Windows adding blank lines between rows.
        # utf-8-sig adds a marker so Excel shows accented letters correctly.
        with open(dest, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)       # handles commas and quotes inside cells for us
            writer.writerow(headers)
            for row in rows:
                writer.writerow([_safe(cell) for cell in row])
    except OSError as e:                 # folder missing, file open in Excel, no permission...
        raise ValueError(f"could not write the file: {e}")


def export_inventory(svc: InventoryService, dest: str | Path, sort_by: str = "name") -> int:
    """Save the current inventory. Returns the number of rows. O(n log n)."""
    if sort_by not in INVENTORY_SORTS:
        raise ValueError("unknown sort option")
    items = merge_sort(svc.browse(), key=INVENTORY_SORTS[sort_by])
    rows = [[i["item_id"], i["name"], i["category"], i["manufacturer"], i["model"],
             i["serial_no"], i["quantity"], i["available"], i["item_condition"],
             i["location"], i["date_acquired"]] for i in items]
    _write(dest, INVENTORY_HEADERS, rows)
    log.info("EXPORT inventory rows=%s file=%s user=%s", len(rows), dest, svc.current_user)
    return len(rows)


def export_history(svc: InventoryService, db: DBManager, dest: str | Path,
                   sort_by: str = "loan_id") -> int:
    """Save every loan, active and returned. Returns the number of rows. O(n log n)."""
    if sort_by not in HISTORY_SORTS:
        raise ValueError("unknown sort option")
    loans = merge_sort([dict(r) for r in db.get_all_loans()], key=HISTORY_SORTS[sort_by])
    today = date.today().isoformat()
    rows: list[list[Any]] = []
    for loan in loans:
        item = svc.get_by_id(loan["item_id"])            # HashTable lookup for the item's name
        if loan["returned_on"] is not None:
            status = "Returned"
        elif loan["due_date"] < today:
            status = "Overdue"
        else:
            status = "Active"
        rows.append([loan["loan_id"], loan["item_id"], item["name"] if item else "(deleted)",
                     loan["borrower_id"], loan["borrower_name"], loan["role"], loan["purpose"],
                     loan["borrowed_on"], loan["due_date"], loan["returned_on"],
                     loan["return_condition"], loan["return_remarks"], status])
    _write(dest, HISTORY_HEADERS, rows)
    log.info("EXPORT history rows=%s file=%s user=%s", len(rows), dest, svc.current_user)
    return len(rows)