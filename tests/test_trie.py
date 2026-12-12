from tests.harness import Suite
from src.dsa.trie import Trie

t = Suite("Trie (D3)", "prefix tree for search-box autocomplete")
tr = Trie()

t.check("new trie has length 0", len(tr), 0, "nothing inserted yet")
t.check("prefix search on empty trie", tr.search_prefix("a"), [], "no words stored")
t.check("contains on empty trie", tr.contains("Caliper"), False, "no words stored")

results = [tr.insert(w) for w in ["Multimeter", "Multiplier", "Oscilloscope", "Caliper", "Cal"]]
t.check("inserting 5 new words", results, [True] * 5, "insert returns True for a new word")
t.check("size after 5 inserts", len(tr), 5, "five distinct words")

t.check("exact word is found", tr.contains("Caliper"), True, "a word-end marker is set on its last letter")
t.check("search is case-insensitive", tr.contains("cal"), True, "paths use lowercase letters")
t.check("a prefix is not a stored word", tr.contains("Cali"), False,
        "the path exists, but no word ends there")

t.check("prefix 'mult'", sorted(tr.search_prefix("mult")), ["Multimeter", "Multiplier"],
        "both words share the path m-u-l-t")
t.check("prefix in capitals", sorted(tr.search_prefix("MULTI")), ["Multimeter", "Multiplier"],
        "the prefix is lowercased before walking")
t.check("prefix 'cal' includes the word 'Cal' itself", sorted(tr.search_prefix("cal")), ["Cal", "Caliper"],
        "a word that is a prefix of another must still be returned")
t.check("prefix 'Osc'", tr.search_prefix("Osc"), ["Oscilloscope"], "only one word starts with it")
t.check("prefix with no match", tr.search_prefix("xyz"), [], "the path breaks at the first letter")
t.check("empty prefix returns everything", len(tr.search_prefix("")), 5, "walking zero letters stays at the root")

t.check("duplicate insert in another case", tr.insert("caliper"), False, "the word already exists")
t.check("size unchanged by the duplicate", len(tr), 5, "no new word was stored")

t.check("remove a word that is a prefix of another", tr.remove("Cal"), True, "only the word marker is cleared")
t.check("removed word is gone", tr.contains("Cal"), False, "marker cleared")
t.check("the longer word survives", tr.contains("Caliper"), True, "its path must not be pruned")
t.check("search after removal", tr.search_prefix("cal"), ["Caliper"], "only Caliper is left")

t.check("remove the long word", tr.remove("Caliper"), True, "now the whole branch is unused")
t.check("branch is pruned", tr.search_prefix("cal"), [], "unused letter nodes were deleted")
t.check("size after removals", len(tr), 3, "5 inserted, 2 removed")
t.check("remove a word that is already gone", tr.remove("Caliper"), False, "not found, so False")
t.check("remove something that is only a prefix", tr.remove("Mult"), False, "'Mult' is not a stored word")
t.check("other words untouched", tr.contains("Multimeter"), True, "failed removals must change nothing")

big = Trie()
for n in range(2000):
    big.insert(f"item{n}")
t.check("2000 words stored", len(big), 2000, "volume test")
t.check("prefix 'item19' matches 111 words", len(big.search_prefix("item19")), 111,
        "item19, item190-199 (10) and item1900-1999 (100)")
t.check("prefix 'item1999' matches 1 word", len(big.search_prefix("item1999")), 1, "exactly one word")

t.raises("empty word", ValueError, tr.insert, "", why="empty strings are not valid words")
t.raises("non-string word", TypeError, tr.insert, 5, why="only strings are valid words")

t.done()
