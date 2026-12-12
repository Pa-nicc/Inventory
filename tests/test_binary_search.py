from tests.harness import Suite
from src.dsa.binary_search import binary_search

t = Suite("Binary search (D9)", "find a value in a SORTED list by halving the range")
data = [5, 14, 17, 29, 38, 42, 63, 71, 88, 96]

t.check("value in the middle part (63)", binary_search(data, 63), 6, "index of 63 is 6")
t.check("first element (5)", binary_search(data, 5), 0, "the low marker must be able to reach index 0")
t.check("last element (96)", binary_search(data, 96), 9, "the high marker must be able to reach the end")
t.check("value not in the list (40)", binary_search(data, 40), -1, "40 falls between 38 and 42")
t.check("smaller than every element (1)", binary_search(data, 1), -1, "search must end, not loop")
t.check("larger than every element (100)", binary_search(data, 100), -1, "search must end, not loop")
t.check("empty list", binary_search([], 3), -1, "nothing to search")
t.check("single element, found", binary_search([7], 7), 0, "boundary case: one item")
t.check("single element, not found", binary_search([7], 8), -1, "boundary case: one item")

t.done()
