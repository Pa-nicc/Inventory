"""Small test helper: prints what was tested, what was expected, what happened and why."""
import sys
import time


class Suite:
    def __init__(self, name: str, purpose: str) -> None:
        self.name = name
        self.passed = 0
        self.failed: list[str] = []
        self.start = time.perf_counter()
        print(f"\n=== {name} ===")
        print(f"Purpose: {purpose}")

    def check(self, what: str, actual, expected, why: str = "") -> None:
        """Compare actual with expected and print the result."""
        ok = actual == expected
        print(f"  [{'PASS' if ok else 'FAIL'}] {what}")
        print(f"         expected: {expected!r}   got: {actual!r}")
        if why:
            print(f"         why: {why}")
        if ok:
            self.passed += 1
        else:
            self.failed.append(what)

    def raises(self, what: str, exc, fn, *args, why: str = "") -> None:
        """Pass only if fn(*args) raises the expected exception type."""
        try:
            fn(*args)
            got = "no error"
            ok = False
        except exc as e:
            got = f"{type(e).__name__}: {e}"
            ok = True
        except Exception as e:                       # a different error type is a failure
            got = f"{type(e).__name__}: {e}"
            ok = False
        print(f"  [{'PASS' if ok else 'FAIL'}] {what}")
        print(f"         expected: {exc.__name__}   got: {got}")
        if why:
            print(f"         why: {why}")
        if ok:
            self.passed += 1
        else:
            self.failed.append(what)

    def done(self) -> None:
        seconds = time.perf_counter() - self.start
        total = self.passed + len(self.failed)
        print(f"--- {self.name}: {self.passed}/{total} checks passed in {seconds:.3f} s")
        print(f"RESULT|{self.name}|{self.passed}|{len(self.failed)}|{seconds:.3f}")
        if self.failed:
            print("FAILED: " + "; ".join(self.failed))
            sys.exit(1)
