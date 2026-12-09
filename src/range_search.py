from __future__ import annotations

from array import array
from dataclasses import dataclass
import math
import sys
from typing import Callable, List, Sequence


@dataclass(frozen=True)
class Point:
    """Immutable 2D map pin with finite (x, y) coordinates and a unique integer ID."""
    x: float
    y: float
    id: int


@dataclass
class Stats:
    # Modeled operation counters reset at the start of every query().
    nodes_visited: int = 0
    comparisons: int = 0
    points_reported: int = 0

    def reset(self) -> None:
        self.nodes_visited = self.comparisons = self.points_reported = 0


def validate_query_rect(x1: float, x2: float, y1: float, y2: float) -> None:
    """Reject NaN/Inf coordinates and inverted query rectangles (x1 > x2 or y1 > y2)."""
    if not all(map(math.isfinite, (x1, x2, y1, y2))):
        raise ValueError("Query coordinates must be finite.")
    if x1 > x2 or y1 > y2:
        raise ValueError("Invalid query rectangle: x1 <= x2 and y1 <= y2 required.")


def validate_points_input(points: Sequence[Point]) -> None:
    """Ensure finite coordinates, strict integer IDs (not bool), and zero duplicate IDs."""
    for p in points:
        if not (math.isfinite(p.x) and math.isfinite(p.y)):
            raise ValueError("Point coordinates must be finite.")
        # In Python bool is a subclass of int, so exclude True/False explicitly.
        if not isinstance(p.id, int) or isinstance(p.id, bool):
            raise ValueError("Point IDs must be integers (not booleans).")
    if len({p.id for p in points}) != len(points):
        raise ValueError("Point IDs must be unique.")


class BruteForce:
    """Baseline & independent oracle: O(n) expected build, Theta(n + k log k) query, O(n) space."""

    def __init__(self) -> None:
        self.stats = Stats()
        self._pts: List[tuple[float, float, int]] = []

    def build(self, points: Sequence[Point]) -> None:
        validate_points_input(points)
        self._pts = [(p.x, p.y, p.id) for p in points]

    def query(self, x1: float, x2: float, y1: float, y2: float) -> List[int]:
        validate_query_rect(x1, x2, y1, y2)
        self.stats.reset()
        n = len(self._pts)
        self.stats.nodes_visited = n
        # Modeled 4 coordinate checks per point (x1 <= x <= x2, y1 <= y <= y2) without short-circuiting.
        self.stats.comparisons = 4 * n
        ids = [pid for x, y, pid in self._pts if x1 <= x <= x2 and y1 <= y <= y2]
        self.stats.points_reported = len(ids)
        return sorted(ids)

    def estimated_memory_bytes(self) -> int:
        # Approximate retained Python object storage (excludes allocator/interpreter overhead).
        if not self._pts:
            return sys.getsizeof(self) + sys.getsizeof(self._pts)
        x0, y0, id0 = self._pts[0]
        elem_bytes = sys.getsizeof(self._pts[0]) + sys.getsizeof(x0) + sys.getsizeof(y0) + sys.getsizeof(id0)
        return sys.getsizeof(self) + sys.getsizeof(self._pts) + len(self._pts) * elem_bytes


class RangeTree2D:
    """Primary spatial index: O(n log n) build, O(log^2 n + k log k) query, O(n log n) space."""

    class Node:
        # __slots__ removes per-node __dict__ overhead across ~2n tree nodes.
        __slots__ = ("l", "r", "left", "right", "y_indices")

        def __init__(self, l: int, r: int) -> None:
            self.l, self.r = l, r
            self.left = self.right = -1
            # Compact 4-byte int32 indices into _master, sorted by (y, x, id).
            self.y_indices: array = array("i")

    def __init__(self) -> None:
        self.stats = Stats()
        self._master: List[Point] = []
        self._y_keys: List[tuple[float, float, int]] = []
        self._nodes: List[RangeTree2D.Node] = []
        self._root = -1

    def build(self, points: Sequence[Point]) -> None:
        validate_points_input(points)
        # Composite key (x, y, id) guarantees a strict total order even on tied coordinates.
        self._master = sorted(points, key=lambda p: (p.x, p.y, p.id))
        self._y_keys = [(p.y, p.x, p.id) for p in self._master]
        self._nodes = []
        self._root = self._build_rec(0, len(self._master)) if self._master else -1

    def query(self, x1: float, x2: float, y1: float, y2: float) -> List[int]:
        validate_query_rect(x1, x2, y1, y2)
        self.stats.reset()
        n = len(self._master)
        if n == 0:
            return []

        # Map [x1, x2] to contiguous index slice [lo, hi) in X-sorted _master.
        lo = self._bsearch(0, n, lambda i: self._master[i].x < x1)
        hi = self._bsearch(lo, n, lambda i: self._master[i].x <= x2)
        ids: List[int] = []
        if lo < hi:
            self._query_canonical(self._root, lo, hi, y1, y2, ids)
        return sorted(ids)

    def estimated_memory_bytes(self) -> int:
        # Approximate retained Python object storage (excludes allocator/interpreter overhead).
        total = (
            sys.getsizeof(self)
            + sys.getsizeof(self._master)
            + sys.getsizeof(self._y_keys)
            + sys.getsizeof(self._nodes)
        )
        if self._master:
            p0 = self._master[0]
            pt_bytes = sys.getsizeof(p0) + sys.getsizeof(p0.x) + sys.getsizeof(p0.y) + sys.getsizeof(p0.id)
            key_bytes = sys.getsizeof(self._y_keys[0])
            total += len(self._master) * (pt_bytes + key_bytes)
        return total + sum(sys.getsizeof(nd) + sys.getsizeof(nd.y_indices) for nd in self._nodes)

    def _bsearch(self, lo: int, hi: int, pred: Callable[[int], bool]) -> int:
        # Generic lower/upper-bound binary search returning first index where pred is False.
        while lo < hi:
            mid = (lo + hi) >> 1  # Bit-shift midpoint avoids overflow and integer-division overhead.
            self.stats.comparisons += 1
            if pred(mid):
                lo = mid + 1
            else:
                hi = mid
        return lo

    def _build_rec(self, l: int, r: int) -> int:
        idx = len(self._nodes)
        node = RangeTree2D.Node(l, r)
        self._nodes.append(node)
        if r - l == 1:
            node.y_indices = array("i", [l])
            return idx

        mid = (l + r) // 2
        node.left = self._build_rec(l, mid)
        node.right = self._build_rec(mid, r)

        ly, ry = self._nodes[node.left].y_indices, self._nodes[node.right].y_indices
        # CPython Timsort merges two already-sorted runs in O(r - l) using C-level key lookup.
        node.y_indices = array("i", sorted(list(ly) + list(ry), key=self._y_keys.__getitem__))
        return idx

    def _query_canonical(self, u: int, lo: int, hi: int, y1: float, y2: float, ids: List[int]) -> None:
        if u == -1:
            return
        self.stats.nodes_visited += 1
        node = self._nodes[u]

        self.stats.comparisons += 2
        if node.r <= lo or hi <= node.l:
            # Disjoint subtree: entire X-range is outside [lo, hi), so prune immediately.
            return

        self.stats.comparisons += 2
        if lo <= node.l and node.r <= hi:
            # Canonical subtree: entire X-range lies inside [lo, hi); binary-search Y directly.
            y_arr, master = node.y_indices, self._master
            low = self._bsearch(0, len(y_arr), lambda k: master[y_arr[k]].y < y1)
            high = self._bsearch(low, len(y_arr), lambda k: master[y_arr[k]].y <= y2)
            for k in range(low, high):
                ids.append(master[y_arr[k]].id)
            self.stats.points_reported += high - low
            return

        # Partial overlap: split down left and right subtrees.
        self._query_canonical(node.left, lo, hi, y1, y2, ids)
        self._query_canonical(node.right, lo, hi, y1, y2, ids)
