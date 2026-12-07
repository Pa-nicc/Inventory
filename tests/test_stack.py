from tests.harness import Suite
from src.dsa.stack import Stack

t = Suite("Stack (D5)", "LIFO structure used to undo the last return")
s = Stack()

t.check("new stack is empty", s.is_empty(), True, "a fresh stack must hold nothing")
s.push(5); s.push(8); s.push(2)
t.check("size after 3 pushes", len(s), 3, "each push adds exactly one item")
t.check("peek shows the top item", s.peek(), 2, "the last item pushed is on top")
t.check("size unchanged after peek", len(s), 3, "peek must look without removing")
t.check("first pop returns the last pushed", s.pop(), 2, "LIFO: last in, first out")
t.check("second pop", s.pop(), 8, "the next most recent comes out next")
t.check("third pop", s.pop(), 5, "the oldest comes out last")
t.check("stack is empty after popping everything", s.is_empty(), True, "all 3 items were removed")
t.raises("pop on an empty stack", IndexError, s.pop, why="popping nothing must be an error, not None")
t.raises("peek on an empty stack", IndexError, s.peek, why="peeking nothing must be an error")

t.done()