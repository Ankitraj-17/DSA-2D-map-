from __future__ import annotations

import random
import sys
from typing import Callable, List

from range_search import BruteForce, Point, RangeTree2D

_g_passed = _g_failed = 0

SAMPLE_MAP = [
    (Point(1.0, 1.0, 0), "Airport",   "NO  (x < 2)"),
    (Point(2.0, 3.0, 1), "Hospital",  "YES (on left edge)"),
    (Point(4.0, 5.0, 2), "Library",   "YES (inside)"),
    (Point(6.0, 7.0, 3), "Park",      "YES (on corner)"),
    (Point(6.1, 5.0, 4), "Station",   "NO  (x > 6)"),
    (Point(3.5, 2.0, 5), "School",    "YES (on bottom edge)"),
    (Point(3.5, 7.5, 6), "Mall",      "NO  (y > 7)"),
    (Point(4.0, 5.0, 7), "Bookstore", "YES (same coords as #2)"),
    (Point(-2.0, -3.0, 8), "Warehouse", "NO  (outside)"),
]


def _check(cond: bool, desc: str) -> None:
    global _g_passed, _g_failed
    if cond:
        _g_passed += 1
    else:
        _g_failed += 1
        print(f"FAIL: {desc}", file=sys.stderr)


def _verify_all(pts: List[Point], x1: float, x2: float, y1: float, y2: float) -> None:
    """Compare RangeTree2D against BruteForce (oracle) and verify sorted unique IDs."""
    bf, rt = BruteForce(), RangeTree2D()
    bf.build(pts); rt.build(pts)
    oracle, got = bf.query(x1, x2, y1, y2), rt.query(x1, x2, y1, y2)
    _check(all(oracle[i] < oracle[i + 1] for i in range(len(oracle) - 1)), "oracle sorted unique")
    _check(all(got[i] < got[i + 1] for i in range(len(got) - 1)), "range tree sorted unique")
    _check(got == oracle, "range tree == oracle")


def _expect_invalid(fn: Callable[[], object], desc: str) -> None:
    try:
        fn()
        _check(False, f"expected ValueError: {desc}")
    except ValueError:
        _check(True, desc)


def run_demo() -> None:
    pts = [p for p, _, _ in SAMPLE_MAP]
    expected = [1, 2, 3, 5, 7]
    bf, rt = BruteForce(), RangeTree2D()
    bf.build(pts); rt.build(pts)
    r_bf, r_rt = bf.query(2.0, 6.0, 2.0, 7.0), rt.query(2.0, 6.0, 2.0, 7.0)

    c = sys.stdout.isatty()
    cyan, green, bold, reset = ("\033[1;36m", "\033[1;32m", "\033[1m", "\033[0m") if c else ("", "", "", "")

    print(f"{cyan}[1] Sample Demonstration (9 Map Locations){reset}")
    print("-" * 67)
    print(f"{bold}  ID  Place       (   X,    Y)   Inside X[2,6] & Y[2,7]?{reset}")
    print("-" * 67)
    for p, name, note in SAMPLE_MAP:
        col = green if (2.0 <= p.x <= 6.0 and 2.0 <= p.y <= 7.0) else ""
        print(f"  {p.id:<4}{name:<12}({p.x:>5.1f},{p.y:>5.1f})   {col}{note}{reset}")
    print("-" * 67)
    print(f"  Expected IDs : {bold}1 2 3 5 7{reset}")
    print(f"  Brute Force  : {' '.join(map(str, r_bf))}")
    print(f"  Range Tree   : {' '.join(map(str, r_rt))}")

    _check(r_bf == expected, "demo brute == expected")
    _check(r_rt == expected, "demo range == expected")
    if r_bf != expected or r_rt != expected:
        sys.exit("Sample demonstration failed expected output {1, 2, 3, 5, 7}.")

    found = ", ".join(f"{SAMPLE_MAP[i][1]}({i})" for i in r_rt)
    print(f"  Status       : {green}[PASS] Both algorithms match{reset}")
    print(f"  Found Places : {found}\n" + "-" * 67 + "\n")


def run_tests() -> bool:
    """Run boundary, edge-case, invalid-input, and 1,000 randomized duplicate-heavy oracle checks."""
    sample_pts = [p for p, _, _ in SAMPLE_MAP]
    _verify_all(sample_pts, 2.0, 6.0, 2.0, 7.0)

    # Minimal, boundary, identical-coordinate, and collinear edge cases.
    for pts, rect in [
        ([], (0, 10, 0, 10)),
        ([Point(5, 5, 0)], (5, 5, 5, 5)),
        ([Point(5, 5, 0)], (6, 10, 0, 10)),
        ([Point(3, 4, 0), Point(3, 4, 1), Point(3, 4, 2)], (3, 3, 4, 4)),
        ([Point(2, 2, 0), Point(6, 7, 1), Point(4, 5, 2), Point(6.1, 5, 3)], (2, 6, 2, 7)),
        ([Point(5, 1, 0), Point(5, 3, 1), Point(5, 8, 2)], (5, 5, 2, 8)),
    ]:
        _verify_all(pts, *rect)

    # Verify both algorithms reject invalid inputs (inverted bounds, NaN/Inf, bad/duplicate IDs).
    nan_v, inf_v, ninf_v = float("nan"), float("inf"), float("-inf")
    for cls in (BruteForce, RangeTree2D):
        idx = cls(); idx.build([Point(1.0, 1.0, 0)])
        for fn, desc in [
            (lambda: idx.query(5, 2, 0, 10), "x1 > x2"),
            (lambda: idx.query(0, 10, 8, 3), "y1 > y2"),
            (lambda: idx.query(nan_v, 10, 0, 10), "nan x1"),
            (lambda: idx.query(0, inf_v, 0, 10), "inf x2"),
            (lambda: idx.query(ninf_v, 10, 0, 10), "-inf x1"),
            (lambda: idx.build([Point(1.0, nan_v, 0)]), "nan point"),
            (lambda: idx.build([Point(ninf_v, 2.0, 0)]), "-inf point"),
            (lambda: idx.build([Point(1.0, 2.0, 0), Point(3.0, 4.0, 0)]), "dup id"),
            (lambda: idx.build([Point(1.0, 2.0, "bad_id")]), "non-int id"),  # type: ignore[arg-type]
            (lambda: idx.build([Point(1.0, 2.0, True)]), "bool id"),
        ]:
            _expect_invalid(fn, desc)

    # Seeded randomized fuzzing on integer grid [0, 5]^2 to stress duplicate coordinates.
    rng = random.Random(42)
    for _ in range(1000):
        n = rng.randint(1, 50)
        pts = [Point(float(rng.randint(0, 5)), float(rng.randint(0, 5)), i) for i in range(n)]
        a, b, c, d = (rng.randint(0, 5) for _ in range(4))
        _verify_all(pts, min(a, b), max(a, b), min(c, d), max(c, d))

    tty = sys.stdout.isatty()
    cyan, green, red, reset = ("\033[1;36m", "\033[1;32m", "\033[1;31m", "\033[0m") if tty else ("", "", "", "")
    scol = green if _g_failed == 0 else red
    print(f"{cyan}[2] Correctness Tests{reset}\n" + "-" * 67)
    print(f"  Passed : {green}{_g_passed}{reset}\n  Failed : {scol}{_g_failed}{reset}")
    print(f"  Status : {scol}{'[PASS]' if _g_failed == 0 else '[FAIL]'}{reset}\n" + "-" * 67 + "\n")
    return _g_failed == 0
