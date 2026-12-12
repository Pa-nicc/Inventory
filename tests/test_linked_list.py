from tests.harness import Suite
from src.dsa.linked_list import LinkedList

t = Suite("LinkedList (D7)", "chain of nodes holding the IDs of active loans")
ll = LinkedList()

t.check("new list has length 0", len(ll), 0, "nothing added yet")
t.check("traverse of empty list", ll.traverse(), [], "an empty list has no values")
t.check("remove from empty list", ll.remove("x"), False, "nothing to remove, so False")

ll.add("A")
ll.add("B")
ll.add("C")
t.check("add puts new items at the root", ll.traverse(), ["C", "B", "A"],
        "adding at the head is O(1), so the newest item comes first")
t.check("length after 3 adds", len(ll), 3, "size counter follows each add")
t.check("find an existing value", ll.find("B"), True, "B is in the chain")
t.check("find a missing value", ll.find("Z"), False, "Z was never added")

t.check("remove from the middle", ll.remove("B"), True, "prev node must skip over B")
t.check("list after middle removal", ll.traverse(), ["C", "A"], "C now points straight at A")
t.check("remove the root", ll.remove("C"), True, "removing the head moves the root pointer")
t.check("list after root removal", ll.traverse(), ["A"], "only A is left")
t.check("remove the last remaining node", ll.remove("A"), True, "list becomes empty")
t.check("list is empty again", ll.traverse(), [], "nothing left")
t.check("remove a value that is already gone", ll.remove("A"), False, "not found, so False")
t.check("final length", len(ll), 0, "size counter matches the empty list")

t.done()
