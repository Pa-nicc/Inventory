from tests.harness import Suite
from src.db.db_manager import DBManager
from src.service.inventory_service import InventoryService

t = Suite("InventoryService", "connects SQLite to the in-memory structures (write-through)")
db = DBManager(":memory:")
svc = InventoryService(db)

a = svc.add_item("Multimeter", "Meters", "Fluke", "117", "SN-001", 2, "Good", "A1", "2026-01-15")
b = svc.add_item("Multiplier", "Meters", "X", "M1", "SN-002", 1, "Good", "A2", "2026-01-16")
c = svc.add_item("Caliper", "Measuring", "Mitutoyo", "500", "SN-003", 1, "Good", "B1", "2026-02-01")
d = svc.add_item("Multimeter", "Meters", "Fluke", "87V", "SN-004", 1, "Good", "A1", "2026-03-01")

t.check("browse is sorted by name, then id", [(i["name"], i["item_id"]) for i in svc.browse()],
        [("Caliper", c), ("Multimeter", a), ("Multimeter", d), ("Multiplier", b)],
        "the AVL tree keys are (name, id) tuples, so equal names stay unique and ordered")

t.check("lookup by id (hash table)", svc.get_by_id(a)["serial_no"], "SN-001", "O(1) lookup")
t.check("lookup by serial (hash table)", svc.get_by_serial("SN-002")["item_id"], b, "serial -> id -> item")
t.check("unknown id", svc.get_by_id(999), None, "missing items return None")
t.check("unknown serial", svc.get_by_serial("nope"), None, "missing serials return None")

t.check("prefix 'mult' (trie + AVL + hash table)", [i["item_id"] for i in svc.search_by_prefix("mult")],
        [a, d, b], "two items share the name Multimeter and both must appear")
t.check("prefix in capitals", [i["item_id"] for i in svc.search_by_prefix("CAL")], [c], "case-insensitive")
t.check("prefix with no match", svc.search_by_prefix("zzz"), [], "nothing starts with zzz")
t.check("empty prefix returns everything", len(svc.search_by_prefix("")), 4, "all items match")
t.check("category filter", len(svc.filter_by_category("meters")), 3, "three items are in Meters")

t.raises("add an item with a duplicate serial", ValueError, svc.add_item,
         "Dup", "Meters", "X", "Y", "SN-001", 1, "Good", "A1", "2026-04-01",
         why="the database rejects it")
t.check("a rejected add does not touch memory", len(svc.browse()), 4,
        "the exception stops the service before any structure is updated")
t.check("the original owner of SN-001 is unchanged", svc.get_by_serial("SN-001")["name"], "Multimeter",
        "the hash table was not overwritten")

svc.borrow(c, "2024-001", "Ana", "Student", "Lab 3", "2026-12-01")
t.check("borrow updates memory", svc.get_by_id(c)["available"], 0, "the item is refreshed after the database write")
t.check("borrow updates the database", db.get_item(c)["available"], 0, "both copies agree")
t.raises("borrow with no units left", ValueError, svc.borrow,
         c, "2024-002", "Ben", "Student", "Lab 3", "2026-12-02", why="nothing available")

svc2 = InventoryService(db)
t.check("a new service rebuilds the same browse list from SQLite",
        [i["item_id"] for i in svc2.browse()], [i["item_id"] for i in svc.browse()],
        "memory is only a fast copy; SQLite holds the truth")
t.check("the rebuilt service knows the loan", svc2.get_by_id(c)["available"], 0, "state survives a restart")

t.check("delete one of two Multimeters", svc.delete_item(d), True, "no loan records")
t.check("the trie keeps the name for the remaining item", [i["item_id"] for i in svc.search_by_prefix("multim")],
        [a], "the name is removed from the trie only when no item uses it")
t.check("delete the other Multimeter", svc.delete_item(a), True, "no loan records")
t.check("the name is now gone from the trie", svc.search_by_prefix("multim"), [], "last user of the name was deleted")
t.check("serial lookup is gone", svc.get_by_serial("SN-001"), None, "hash table entry removed")
t.check("delete an item that does not exist", svc.delete_item(a), False, "already gone")
t.raises("delete an item with loan history", ValueError, svc.delete_item, c,
         why="the foreign key protects the loan records")

t.done()
