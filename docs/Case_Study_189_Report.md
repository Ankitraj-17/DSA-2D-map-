# Case Study No. 189: Range Search in a Two-Dimensional Map

**Course:** Data Structures and Algorithms II (B.Tech CSE 2025–29, Semester III: Sprint II)  
**Institution:** ITM Skills University  
**Topic:** Spatial Indexing, Range Trees  
**Implementation Language:** Python 3.14.0 (`CPython`)

---

## 1. Problem Definition & Algorithmic Model

A mapping application stores $n$ static two-dimensional locations $P = \{p_0, p_1, \dots, p_{n-1}\}$, where each location is $p_i = (x_i, y_i, \text{id}_i) \in \mathbb{R}^2 \times \mathbb{Z}$. Given an axis-aligned query rectangle

$$R = [x_1, x_2] \times [y_1, y_2], \quad x_1 \le x_2,\; y_1 \le y_2,$$

the **2D Orthogonal Range Search** problem asks us to report the sorted `id`s of all points $p \in P$ satisfying $x_1 \le p.x \le x_2$ and $y_1 \le p.y \le y_2$ (inclusive boundaries).

### Inputs, Outputs, Assumptions, and Constraints
- **Inputs:** `Sequence[Point]` (`Point(x: float, y: float, id: int)`) and rectangle bounds `(x1, x2, y1, y2)`.
- **Outputs:** Sorted `List[int]` of matching point IDs; `Stats(nodes_visited, comparisons, points_reported)` reset per query (`comparisons` tracks modeled coordinate/interval checks, including `4 * n` for `BruteForce` without short-circuit adjustment); `estimated_memory_bytes()`.
- **Assumptions:** Dataset is static (no online insert/delete); duplicate `(x, y)` coordinates are allowed with distinct integer `id`s; empty dataset returns `[]`.
- **Constraints:** Non-finite coordinates (`NaN`, `±inf`), non-integer/boolean IDs, duplicate point IDs, and inverted rectangles (`x1 > x2` or `y1 > y2`) are rejected with `ValueError`.

---

## 2. Data Structures, Invariants & Complexity

### 2.1 Baseline & Oracle: `BruteForce`
Scans every point sequentially, checking $x_1 \le p.x \le x_2 \land y_1 \le p.y \le y_2$, then sorts matching IDs.
- **Build:** $O(n)$ expected (set unique-ID check in `validate_points_input()`).
- **Query:** $\Theta(n)$ unsorted, $\Theta(n + k \log k)$ sorted.
- **Space:** $O(n)$ (`14.9 MB` est. at $N = 100{,}000$).

### 2.2 Primary Solution: `RangeTree2D`
1. **Master List:** Copies `points` into `_master` and sorts by composite key `(x, y, id)` so duplicate X/Y coordinates have a strict total order.
2. **Primary Binary Tree & Secondary Y-Arrays:** Builds a balanced binary tree over index ranges `[l, r)`. Each node stores `array('i')` `y_indices` (4-byte `int32` indices into `_master`), merged bottom-up in $O(n \log n)$ total time.
3. **Query Execution:** Maps `[x1, x2]` to `[lo, hi)` via binary search, decomposes `[lo, hi)` into $O(\log n)$ canonical nodes, binary-searches `y_indices` for `[y1, y2]`, and sorts output IDs.
- **Build:** $O(n \log n)$ | **Query:** $O(\log^2 n + k)$ unsorted, $O(\log^2 n + k \log k)$ sorted | **Space:** $O(n \log n)$.

### 2.3 Correctness Invariants
1. **Input Integrity:** All coordinates are finite and all point IDs are unique (`validate_points_input()`, `validate_query_rect()`).
2. **Oracle Equivalence:** Every `RangeTree2D` query output is sorted, duplicate-free, and identical to `BruteForce`.
3. **Tree Structural Invariant:** `_master` is sorted by `(x, y, id)`, and every node `[l, r)` stores an exact permutation of `{l, ..., r-1}` sorted by `(y, x, id)`.

---

## 3. Experimental Setup & Validation Evidence

| Component | Verified Specification (`results/env_info.txt`) |
| :--- | :--- |
| **Operating System** | macOS 27.2.1 |
| **Processor** | arm64 |
| **System RAM** | 16 GB |
| **Runtime** | Python 3.14.0 (CPython) |
| **Timing Method** | `time.perf_counter()`, median of 3 fresh builds & 3 query batches (30 queries/batch) |

### Correctness & Edge-Case Verification (`3,043 / 3,043 PASS`)
- **Hand-Worked 9-Point Map:** Query `X[2, 6], Y[2, 7]` returned exact `{1, 2, 3, 5, 7}` (`Hospital`, `Library`, `Park`, `School`, `Bookstore`) for both `BruteForce` and `RangeTree2D`.
- **Edge & Invalid Cases:** Empty dataset (`n=0`), single point (inside/outside), identical coordinates, boundary points, collinear points, and invalid inputs (`x1 > x2`, `y1 > y2`, `NaN`, `+inf`, `-inf`, non-integer/boolean IDs, duplicate IDs).
- **Randomized & Pre-Timing Oracle Checks:** 1,000 randomized duplicate-heavy datasets in the test suite (`3,043 / 3,043` checks passed, excluding `validate_benchmark_batch()`, which separately verifies every benchmark batch against `BruteForce` before timing with **0 failures**).

---

## 4. Benchmark Results & Visual Evidence

### 4.1 Scaling Results (`Uniform`, 1% Query Window)

| $N$ | Structure | Build (ms) | Query ($\mu$s) | Est. Memory (KB) | Avg Visits | Modeled Comps | Avg $k$ |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | `BruteForce` | 0.0715 | 20.7153 | 153.2 | 1,000.0 | 4,000.0 | 10.3 |
| 1,000 | `RangeTree2D` | 1.2932 | **15.3403** | 563.4 | 31.5 | 161.7 | 10.3 |
| 10,000 | `BruteForce` | 0.8595 | 201.4014 | 1,528.5 | 10,000.0 | 40,000.0 | 99.8 |
| 10,000 | `RangeTree2D` | 16.3926 | **26.1375** | 5,774.0 | 44.7 | 260.6 | 99.8 |
| 50,000 | `BruteForce` | 5.0253 | 989.9458 | 7,660.6 | 50,000.0 | 200,000.0 | 500.4 |
| 50,000 | `RangeTree2D` | 98.4600 | **69.6569** | 29,280.4 | 52.5 | 330.6 | 500.4 |
| 100,000 | `BruteForce` | 8.2660 | 2005.6722 | 15,235.4 | 100,000.0 | 400,000.0 | 990.4 |
| 100,000 | `RangeTree2D` | 230.3133 | **141.0764** | 58,887.4 | 58.3 | 391.1 | 990.4 |

![Query Time vs Dataset Size](../results/figures/query_time_vs_n.png)

![Build Time and Estimated Memory vs N](../results/figures/memory_and_build.png)

### 4.2 Scenario-Specific Results ($N = 50{,}000$)

| Scenario | `BruteForce` ($\mu$s) | `RangeTree2D` ($\mu$s) | Speedup | Avg $k$ |
| :--- | ---: | ---: | ---: | ---: |
| `Uniform (1% area)` | 975.85 | **75.10** | 13.0x | 497.9 |
| `Clustered (4 groups)` | 965.75 | **101.18** | 9.5x | 769.4 |
| `Duplicate Coordinates` | 986.32 | **48.26** | 20.4x | 500.7 |
| `Empty Query Region` | 1,477.93 | **25.98** | 56.9x | 0.0 |
| `Collinear X (fixed X)` | 770.63 | **33.91** | 22.7x | 333.0 |
| `Thin Slab Y (90% x 0.2%)` | 1,214.94 | **54.99** | 22.1x | 89.4 |
| `Large Rect (25% area)` | 1,455.24 | **1,438.15** | 1.0x | 12,510.0 |

![Scenario-Specific Query Performance](../results/figures/scenario_comparison.png)

---

## 5. Analysis, Limitations & Conclusion

### 5.1 Experimental Observations vs. Theoretical Guarantees
1. **Correlated Visit Reduction and Speedup at $N = 100{,}000$:** Decomposing `[lo, hi)` visits $O(\log n)$ canonical nodes (`58.3` avg visits vs `100,000` for `BruteForce`), observed alongside a **14.2x** query speedup (`141.08 us` vs `2,005.67 us`). Wall-clock runtime also reflects interpreter overhead, cache behavior, and implementation details. Modeled comparisons are coordinate/interval checks, including `4 * n` for `BruteForce` without short-circuit adjustment.
2. **Large rectangle workload:** With $k = 12,510$ matches (25% of $N = 50,000$), the measured query times are close (`1,455.24 us` for `BruteForce`, `1,438.15 us` for `RangeTree2D`, 1.01x ratio). Output reporting and sorting contribute to both costs; this observed result is workload and implementation specific.
3. **Why `Empty Query Region` takes `25.98 us`:** This benchmark queries the interior empty hole `[4500, 5500]^2` inside `[0, 10000]^2`. `RangeTree2D` visits `57.0` nodes and answers in `25.98 us` (56.9x faster than scanning 50,000 points).
4. **Approximate Memory Breakdown ($N = 100{,}000$):** `estimated_memory_bytes()` sums `sys.getsizeof` for retained containers, `_y_keys`, `Point` objects (including referenced `float`/`int` attributes), `Node` objects, and 4-byte `array('i')` buffers (excluding Python allocator/OS overhead), giving `~58,887.4 KB` (`~57.5 MB` approximate) vs `~14.9 MB` for `BruteForce`.

### 5.2 Updates, Safeguards, Limitations & Follow-Up
- **Dynamic Updates & Break-Even Estimate:** Online updates are not supported; periodic full rebuilds take `230.31 ms` at $N = 100,000$. Under the measured 1%-window uniform workload, preprocessing amortizes after roughly $Q^* \approx 119$ queries (assuming these costs remain representative).
- **Safeguard / Failure Case:** At very large $n$ (e.g., $n \ge 10^7$) or when $k \approx n$, `RangeTree2D`'s $O(n \log n)$ memory can exhaust RAM and its speedup narrows.
- **Recommended Follow-Up Experiment:** Implement **Fractional Cascading** to lower unsorted query time from $O(\log^2 n + k)$ to $O(\log n + k)$ and compare cache locality at $N \ge 10^6$.
