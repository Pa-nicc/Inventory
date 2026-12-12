from tests.harness import Suite
from src.dsa.wait_queue import WaitQueue

t = Suite("WaitQueue (D4)", "FIFO waitlist: the person who waited longest is served first")
q = WaitQueue()

t.check("new queue is empty", q.is_empty(), True, "nothing has been enqueued yet")
for name in ["A", "B", "C"]:
    q.enqueue(name)
t.check("size after 3 enqueues", len(q), 3, "each enqueue adds one person at the back")
t.check("front is the first person added", q.front(), "A", "FIFO: first in is first out")
t.check("front does not remove anyone", len(q), 3, "front only looks at the head")
t.check("first dequeue", q.dequeue(), "A", "the longest-waiting person leaves first")
t.check("second dequeue", q.dequeue(), "B", "order must be kept")
t.check("third dequeue", q.dequeue(), "C", "last person leaves last")
t.check("queue is empty after all leave", q.is_empty(), True, "all 3 were removed")
t.raises("dequeue from an empty queue", IndexError, q.dequeue,
         why="removing from nobody must be an error")
t.raises("front of an empty queue", IndexError, q.front,
         why="there is no front to show")

q.enqueue("X")
t.check("reuse after emptying", q.dequeue(), "X",
        "the tail pointer must be reset when the queue empties, or this item would be lost")
t.check("empty again after reuse", q.is_empty(), True, "one item in, one item out")
q.enqueue("Y")
q.enqueue("Z")
t.check("order kept after reuse", [q.dequeue(), q.dequeue()], ["Y", "Z"],
        "a second round must also be first come, first served")

t.done()
