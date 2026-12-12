from tests.harness import Suite
from src.dsa.merge_sort import merge_sort

t = Suite("Merge sort (D8)", "stable O(n log n) sort used for results and CSV exports")

t.check("empty list", merge_sort([]), [], "nothing to sort")
t.check("single element", merge_sort([1]), [1], "base case: already sorted")
t.check("three numbers", merge_sort([3, 1, 2]), [1, 2, 3], "smallest example of split and merge")
t.check("ten numbers", merge_sort([42, 17, 88, 5, 63, 29, 71, 14, 96, 38]),
        [5, 14, 17, 29, 38, 42, 63, 71, 88, 96], "the practice list from class")
t.check("duplicates", merge_sort([2, 2, 1, 1]), [1, 1, 2, 2], "equal values must not be lost")
t.check("reverse order", merge_sort([5, 4, 3, 2, 1]), [1, 2, 3, 4, 5], "worst case for simple sorts")

pairs = [(2, "a"), (1, "x"), (2, "b"), (1, "y")]
t.check("stability with a key", merge_sort(pairs, key=lambda p: p[0]),
        [(1, "x"), (1, "y"), (2, "a"), (2, "b")],
        "equal keys must keep their original order, which is why the merge uses <=")

original = [3, 1, 2]
merge_sort(original)
t.check("original list is not modified", original, [3, 1, 2], "merge sort returns a new list")

t.done()
