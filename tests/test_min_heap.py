from tests.harness import Suite
from src.dsa.min_heap import MinHeap

t = Suite("MinHeap (D6)", "the smallest item (earliest due date) is always instantly available")
h = MinHeap()

t.check("new heap is empty", h.is_empty(), True, "nothing inserted yet")
t.check("new heap has length 0", len(h), 0, "size counter starts at 0")

for x in [5, 3, 8, 1, 9, 2]:
    h.insert(x)
t.check("size after 6 inserts", len(h), 6, "each insert adds one item")
t.check("peek_min returns the smallest", h.peek_min(), 1, "the smallest sits at index 0")
t.check("peek does not remove", len(h), 6, "peek only looks")
out = []
while not h.is_empty():
    out.append(h.extract_min())
t.check("extracting everything gives sorted order", out, [1, 2, 3, 5, 8, 9],
        "repeated extract_min is a heap sort; sift down must keep the parent rule")

h.insert(4)
h.insert(4)
h.insert(1)
t.check("duplicates: first extract", h.extract_min(), 1, "smallest first")
t.check("duplicates: second extract", h.extract_min(), 4, "equal values must both survive")
t.check("duplicates: third extract", h.extract_min(), 4, "equal values must both survive")
t.check("heap empty after duplicates", h.is_empty(), True, "all 3 items were removed")

h.insert(7)
t.check("single element extract", h.extract_min(), 7, "boundary case: one item")
t.check("empty after single element", h.is_empty(), True, "nothing left")

h.heapify([9, 4, 7, 1])
t.check("heapify puts the smallest on top", h.peek_min(), 1, "heapify rearranges a plain list into a heap")
t.check("heapify then extract all", [h.extract_min() for _ in range(4)], [1, 4, 7, 9],
        "all items must come out in order")

h.insert(("2026-11-20", "Oscilloscope"))
h.insert(("2026-11-05", "Multimeter"))
h.insert(("2026-11-12", "Caliper"))
t.check("tuples: earliest due date first", h.extract_min(), ("2026-11-05", "Multimeter"),
        "this is the overdue use case: (due_date, item) tuples compare by date first")
t.check("tuples: next earliest", h.extract_min(), ("2026-11-12", "Caliper"), "dates keep their order")

h2 = MinHeap()
t.raises("extract_min on an empty heap", IndexError, h2.extract_min, why="no smallest item exists")
t.raises("peek_min on an empty heap", IndexError, h2.peek_min, why="no smallest item exists")

t.done()
