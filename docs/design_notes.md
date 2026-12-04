# Design Notes — Case Study No. 189: Range Search in a Two-Dimensional Map

**Course:** Data Structures and Algorithms II (ITM Skills University, B.Tech CSE 2025–29)  
**Topic:** Spatial Indexing, Range Trees  

---

## (a) Problem Definition

Given a static set $P = \{p_0, p_1, \dots, p_{n-1}\}$ of $n \ge 0$ two-dimensional map points, where each point is $p_i = (x_i, y_i, \text{id}_i)$ with finite $x_i, y_i \in \mathbb{R}$ and unique integer $\text{id}_i$, and an axis-aligned query rectangle

$$R = [x_1, x_2] \times [y_1, y_2], \quad x_1 \le x_2,\; y_1 \le y_2,$$

return the `id`s (sorted ascending) of every point $p \in P$ such that $x_1 \le p.x \le x_2$ and $y_1 \le p.y \le y_2$.

- **Inputs:** `Sequence[Point]` where `Point(x: float, y: float, id: int)`; query bounds `(x1, x2, y1, y2)`.
- **Outputs:** `List[int]` of matching point IDs sorted ascending; `Stats(nodes_visited, comparisons, points_reported)` reset per query (where `comparisons` records modeled coordinate/interval comparison checks, including `4 * n` for `BruteForce` without short-circuit adjustment); `estimated_memory_bytes()`.
- **Assumptions & Constraints:** Static dataset (no online insert/delete); inclusive boundaries; duplicate `(x, y)` coordinates allowed with unique integer `id`s; empty dataset returns `[]`; non-finite coordinates (`NaN`, `±inf`), non-integer or boolean point IDs, duplicate point IDs, or inverted rectangles (`x1 > x2` or `y1 > y2`) raise `ValueError`.

---

## (b) Program Interface & Benchmark Outputs

- **Python API (`range_search.py`):**
  - `build(points)` — validates finite coordinates & unique IDs, then constructs the structure.
  - `query(x1, x2, y1, y2)` — validates bounds and returns sorted matching `id`s.
  - `estimated_memory_bytes()` — sums `sys.getsizeof` for retained containers, `Point` objects, `Node` objects, and `array('i')` buffers.
- **Generated Outputs (`results/`):**
  - `results/benchmark.csv`: one row per `(scenario, n, structure)` with `build_ms`, `query_us`, `estimated_memory_bytes`, `avg_visits`, `avg_comparisons`, `avg_k`.
  - `results/env_info.txt`: OS, CPU/arch, RAM, Python runtime.
  - `results/figures/*.png`: `query_time_vs_n.png`, `memory_and_build.png`, `scenario_comparison.png`.

---

## (c) Correctness Invariants & Validation Rules

1. **Input Integrity:** Every point has finite `(x, y)` and a unique `id`; every query has finite bounds with $x_1 \le x_2$ and $y_1 \le y_2$.
2. **Soundness & Completeness:** `RangeTree2D.query()` returns the exact same sorted, duplicate-free `id` set as the `BruteForce` oracle.
3. **`RangeTree2D` Structural Invariant:** `_master` is sorted by `(x, y, id)`. Every node covering index range `[l, r)` stores `y_indices` (`array('i')`, 4-byte `int32`) sorted by `(y, x, id)` containing an exact permutation of `{l, l+1, ..., r-1}`.

---

## (d) Pseudocode

### 1. BruteForce (Baseline & Oracle)
```text
BUILD(points):
    validate_points_input(points)
    store copy of points

QUERY(x1, x2, y1, y2):
    validate_query_rect(x1, x2, y1, y2)
    stats.reset()
    ids <- []
    for p in points:
        if x1 <= p.x <= x2 and y1 <= p.y <= y2:
            ids.push_back(p.id)
    sort(ids)
    return ids
```

### 2. RangeTree2D (Primary)
```text
BUILD(points):
    validate_points_input(points)
    master <- copy of points sorted by (x, y, id)
    if n > 0: root <- BUILD_REC(0, n)

BUILD_REC(l, r):
    node <- Node(l, r)
    if r - l == 1:
        node.y_indices <- [l]
        return node_index
    mid <- l + (r - l) / 2
    node.left  <- BUILD_REC(l, mid)
    node.right <- BUILD_REC(mid, r)
    node.y_indices <- merge(left.y_indices, right.y_indices) ordered by master[idx].y
    return node_index

QUERY(x1, x2, y1, y2):
    validate_query_rect(x1, x2, y1, y2)
    stats.reset()
    if n == 0: return []
    lo <- lower_bound(master, x1)
    hi <- upper_bound(master, x2)
    if lo < hi:
        QUERY_CANONICAL(root, lo, hi, y1, y2, ids)
    sort(ids)
    return ids

QUERY_CANONICAL(u, lo, hi, y1, y2, ids):
    if node.r <= lo or hi <= node.l: return
    if lo <= node.l and node.r <= hi:
        a <- lower_bound(node.y_indices, y1)
        b <- upper_bound(node.y_indices, y2)
        append master[node.y_indices[k]].id for k in [a, b) to ids
        return
    QUERY_CANONICAL(node.left, lo, hi, y1, y2, ids)
    QUERY_CANONICAL(node.right, lo, hi, y1, y2, ids)
```

---

## (e) Complexity & Justification

| Structure | Build Time | Query Time (Sorted IDs) | Query Time (Unsorted) | Auxiliary Space |
| :--- | :--- | :--- | :--- | :--- |
| `BruteForce` | $O(n)$ expected (set ID check) | $\Theta(n + k \log k)$ | $\Theta(n)$ | $O(n)$ |
| `RangeTree2D` | $O(n \log n)$ | $O(\log^2 n + k \log k)$ | $O(\log^2 n + k)$ | $O(n \log n)$ |

**Justification:** For a large, mostly static 2D map, `RangeTree2D` guarantees $O(\log^2 n + k)$ spatial search time regardless of point clustering or thin-slab query shapes. Storing 4-byte `array('i')` indices into `_master` instead of duplicating `Point` objects keeps secondary-array entries compact, while `BruteForce` serves as the linear baseline and independent correctness oracle.
