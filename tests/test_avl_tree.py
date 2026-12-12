import random

from tests.harness import Suite
from src.dsa.avl_tree import AVLTree

t = Suite("AVLTree (D2)", "self-balancing sorted tree for the browse list and range queries")
tree = AVLTree()

t.check("new tree has length 0", len(tree), 0, "nothing inserted yet")
t.check("height of an empty tree", tree.height(), 0, "an empty spot has height 0")
t.check("traversal of an empty tree", tree.in_order_traversal(), [], "nothing to list")
t.check("contains on an empty tree", tree.contains(1), False, "nothing stored")
t.check("delete from an empty tree", tree.delete(1), False, "nothing to delete")

for order, case in [([3, 2, 1], "left-left"), ([1, 2, 3], "right-right"),
                    ([3, 1, 2], "left-right"), ([1, 3, 2], "right-left")]:
    r = AVLTree()
    for k in order:
        r.insert(k)
    t.check(f"rotation case {case}: inserting {order}", (r._root.key, r.height()), (2, 2),
            "every imbalance case must end with 2 on top and height 2")
    t.check(f"rotation case {case}: order kept",
            [k for k, _ in r.in_order_traversal()], [1, 2, 3], "rotations must not break the sorted order")

tree.insert(50, "a")
tree.insert(30, "b")
tree.insert(70, "c")
t.check("search for an existing key", tree.search(30), "b", "follow left or right at each node")
t.check("inserting an existing key", tree.insert(30, "B"), False, "returns False because nothing new was added")
t.check("the value was updated", tree.search(30), "B", "existing keys are updated in place")
t.check("size after an update", len(tree), 3, "no duplicate was added")
t.check("contains: present and absent", (tree.contains(70), tree.contains(99)), (True, False),
        "70 was inserted, 99 was not")

big = AVLTree()
for k in range(1, 1001):
    big.insert(k, k * 10)
t.check("1000 ascending inserts", len(big), 1000, "ascending order is the worst case for a plain BST")
t.check("tree is balanced", big.is_balanced(), True, "every balance factor must be -1, 0 or 1")
t.check("height stays small", big.height() <= 14, True,
        "a balanced tree is about 1.44 x log2(1000), roughly 14, not 1000")
t.check("traversal is sorted", [k for k, _ in big.in_order_traversal()], list(range(1, 1001)),
        "in-order traversal gives the browse list")

rq = big.range_query(10, 20)
t.check("range query 10 to 20", [k for k, _ in rq], list(range(10, 21)), "both ends are inclusive")
t.check("range query returns the stored values", rq[0], (10, 100), "values travel with their keys")
t.check("range outside the data", big.range_query(2000, 3000), [], "nothing in range")
t.check("range overlapping the start", big.range_query(-5, 2), [(1, 10), (2, 20)], "only existing keys appear")
t.check("range covering everything", len(big.range_query(1, 1000)), 1000, "full range returns all keys")

d = AVLTree()
for k in [50, 30, 70, 20, 40, 60, 80]:
    d.insert(k)
t.check("delete a leaf (20)", d.delete(20), True, "no children, so simply removed")
t.check("order after leaf delete", [k for k, _ in d.in_order_traversal()], [30, 40, 50, 60, 70, 80], "sorted")
t.check("delete a node with one child (30)", d.delete(30), True, "its child takes its place")
t.check("order after one-child delete", [k for k, _ in d.in_order_traversal()], [40, 50, 60, 70, 80], "sorted")
t.check("delete the root with two children (50)", d.delete(50), True,
        "the in-order successor (60) replaces it")
t.check("order after root delete", [k for k, _ in d.in_order_traversal()], [40, 60, 70, 80], "sorted")
t.check("still balanced after deletes", d.is_balanced(), True, "deletes also rebalance")
t.check("delete a key that is already gone", d.delete(50), False, "not found, so False")
t.check("size after deletes", len(d), 4, "7 inserted, 3 removed")

e = AVLTree()
for k in [2, 1, 4, 3, 5]:
    e.insert(k)
t.check("root before the delete", e._root.key, 2, "2 is on top after these inserts")
e.delete(1)
t.check("a delete that forces a rotation", e._root.key, 4, "removing 1 unbalances 2, so a left rotation promotes 4")
t.check("balanced after that rotation", e.is_balanced(), True, "rotation restored the balance")

random.seed(1)
keys = random.sample(range(10000), 2000)
rnd = AVLTree()
for k in keys:
    rnd.insert(k)
t.check("2000 random inserts", (len(rnd), rnd.is_balanced()), (2000, True), "random order, still balanced")
t.check("delete 1000 of them", all(rnd.delete(k) for k in keys[:1000]), True, "every delete finds its key")
t.check("size and balance after random deletes", (len(rnd), rnd.is_balanced()), (1000, True), "still valid")
t.check("remaining keys are exactly the undeleted ones",
        [k for k, _ in rnd.in_order_traversal()], sorted(keys[1000:]), "nothing lost, nothing extra")

b = AVLTree()
b.insert(("multimeter", 2), "Multimeter")
b.insert(("caliper", 1), "Caliper")
b.insert(("multimeter", 1), "Multimeter (old)")
t.check("tuple keys sort by name, then id", [v for _, v in b.in_order_traversal()],
        ["Caliper", "Multimeter (old)", "Multimeter"],
        "this is how the app keeps two items with the same name unique")

t.raises("search for a missing key", KeyError, tree.search, 999, why="missing keys must raise")
t.raises("insert a None key", ValueError, tree.insert, None, why="None cannot be compared or sorted")

t.done()
