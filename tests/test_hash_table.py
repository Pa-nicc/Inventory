from tests.harness import Suite
from src.dsa.hash_table import HashTable

t = Suite("HashTable (D1)", "O(1) average lookup by Item ID or serial number, with chaining")
h = HashTable()

t.check("new table has length 0", len(h), 0, "nothing inserted yet")
t.check("contains on empty table", h.contains(1), False, "key 1 was never inserted")

h.insert(1, "Multimeter")
h.insert("SN-204", "Oscilloscope")
t.check("get by int key", h.get(1), "Multimeter", "int keys hash to themselves")
t.check("get by string key", h.get("SN-204"), "Oscilloscope", "string keys use the polynomial hash")
t.check("contains for both keys", h.contains(1) and h.contains("SN-204"), True, "both were inserted")
t.check("size after 2 inserts", len(h), 2, "two distinct keys")

h.insert(1, "Digital Multimeter")
t.check("inserting an existing key updates it", h.get(1), "Digital Multimeter",
        "insert doubles as update, which the service layer relies on")
t.check("update does not add a duplicate", len(h), 2, "size must stay 2")

h2 = HashTable(capacity=8)
h2.insert(1, "a")
h2.insert(9, "b")
h2.insert(17, "c")
t.check("collisions: keys 1, 9, 17 share one slot", [h2.get(1), h2.get(9), h2.get(17)], ["a", "b", "c"],
        "all three map to slot 1 (n % 8), so chaining must keep every one findable")
t.check("delete the head of a chain", h2.delete(17), True, "17 was inserted last, so it is the head")
t.check("deleted key is gone", h2.contains(17), False, "17 was removed")
t.check("others in the chain survive", [h2.get(1), h2.get(9)], ["a", "b"], "relinking must not lose entries")
t.check("delete the tail of a chain", h2.delete(1), True, "1 is now the last entry")
t.check("delete the last entry", h2.delete(9), True, "chain becomes empty")
t.check("table is empty after deletes", len(h2), 0, "all 3 were removed")
t.check("delete a key that is already gone", h2.delete(9), False, "not found, so False")

big = HashTable(capacity=2)
for n in range(1000):
    big.insert(n, n * 2)
t.check("size after 1000 inserts into a tiny table", len(big), 1000, "resizing must not lose entries")
t.check("every key still findable after many resizes", all(big.get(n) == n * 2 for n in range(1000)), True,
        "resize rehashes every entry into the larger array")
t.check("keys() returns every key", sorted(big.keys()), list(range(1000)), "iteration visits all chains")

s = HashTable()
for n in range(200):
    s.insert(f"SN-{n}", n)
t.check("200 string keys: lookup", s.get("SN-150"), 150, "string hashing works at volume")
t.check("200 string keys: missing key", s.contains("SN-999"), False, "never inserted")

t.raises("get on a missing key", KeyError, h.get, "missing", why="missing keys must raise, not return None")
t.raises("float key", TypeError, h.insert, 3.5, "bad", why="only int and str keys are supported")

t.done()
