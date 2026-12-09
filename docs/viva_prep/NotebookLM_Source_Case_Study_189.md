# NotebookLM Source File — DSA-II Case Study No. 189
## Range Search in a Two-Dimensional Map

**Student Name:** Ankitraj Jha  
**Roll No.:** 150096725050  
**Course:** Data Structures and Algorithms II (B.Tech CSE 2025–29, Semester III: Sprint II)  
**Institution:** ITM Skills University  
**Implementation Language:** Python 3.14.0 (`CPython`) on Apple M4 (16 GB RAM, macOS 27.2.1)

---

## 1. Problem Statement & Real-World Scenario
A mapping application needs to retrieve all 2D points inside an axis-aligned rectangular viewport `[x1, x2] × [y1, y2]`. The dataset is large and mostly static.

- **Formal Model (2D Orthogonal Range Search):** Given `n` static points `Point(x: float, y: float, id: int)` and a rectangle `R = [x1, x2] × [y1, y2]` (`x1 <= x2`, `y1 <= y2`), return the ascending sorted `List[int]` of matching point IDs where `x1 <= p.x <= x2` and `y1 <= p.y <= y2` (inclusive edges/corners).
- **Assumptions & Validation Rules:**
  - Dataset is static (no online insert/delete); duplicate `(x, y)` coordinates are allowed if each point has a unique integer ID.
  - Empty dataset returns `[]`.
  - Non-finite coordinates (`NaN`, `±inf`), non-integer or boolean IDs, duplicate IDs, and inverted rectangles (`x1 > x2` or `y1 > y2`) raise `ValueError`.
- **Three Correctness Invariants:**
  1. **Input Integrity:** Every point has finite coordinates and a unique integer ID; query rectangles are valid and finite.
  2. **Oracle Equivalence:** `RangeTree2D.query()` returns the exact same sorted, duplicate-free ID list as the `BruteForce` baseline oracle.
  3. **Structural Ordering:** `_master` is strictly sorted by `(x, y, id)`, and every tree node `[l, r)` stores an exact permutation of indices `{l, ..., r-1}` sorted by `(y, x, id)`.

---

## 2. Algorithms & Complexity Comparison

### Baseline & Independent Oracle: `BruteForce`
- Scans every point sequentially, checking `x1 <= x <= x2` and `y1 <= y <= y2`, then sorts matching IDs.
- **Build Time:** `O(n)` expected (set-based unique integer ID validation).
- **Query Time:** `Theta(n)` unsorted, `Theta(n + k log k)` sorted IDs.
- **Auxiliary Space:** `O(n)` (`~14.9 MB` estimated retained storage at `N = 100,000`).

### Primary Spatial Index: `RangeTree2D`
1. Sorts `_master` once by `(x, y, id)`.
2. Builds a balanced binary tree over index slices `[l, r)`.
3. Each node stores a secondary Y-sorted buffer of **4-byte `array('i')` indices** pointing into `_master` instead of duplicating `Point` objects.
4. Merges already Y-sorted left and right child arrays bottom-up using Python's adaptive Timsort over precomputed `_y_keys`, preserving **`O(n log n)` build time**.
5. **Query Execution:** Binary-searches `_master` for X-bounds `[lo, hi)`, walks down the tree stopping at **`O(log n)` disjoint canonical subtrees** completely inside `[lo, hi)`, binary-searches `y_indices` for `[y1, y2]` in each canonical node, and sorts reported IDs.
- **Build Time:** `O(n log n)` (`239.50 ms` at `N = 100,000`).
- **Query Time:** `O(log^2 n + k)` unsorted, `O(log^2 n + k log k)` sorted IDs.
- **Auxiliary Space:** `O(n log n)` (`~57.5 MB` estimated retained Python object storage at `N = 100,000`, excluding allocator/interpreter overhead).

---

## 3. Correctness Testing & Hand-Worked Example (`3,043 / 3,043 PASS`)
- **Hand-Worked 9-Point Map:**
  - `Airport(0)` at `(1, 1)` — outside (`x < 2`)
  - `Hospital(1)` at `(2, 3)` — inside (on left edge)
  - `Library(2)` at `(4, 5)` — inside
  - `Park(3)` at `(6, 7)` — inside (on top-right corner)
  - `Station(4)` at `(6.1, 5)` — outside (`x > 6`)
  - `School(5)` at `(3.5, 2)` — inside (on bottom edge)
  - `Mall(6)` at `(3.5, 7.5)` — outside (`y > 7`)
  - `Bookstore(7)` at `(4, 5)` — inside (duplicate coordinates with `Library`)
  - `Warehouse(8)` at `(-2, -3)` — outside
  - Query `X[2, 6] × Y[2, 7]` returns exact sorted IDs **`{1, 2, 3, 5, 7}`** for both algorithms.
- **Automated Verification (`3,043 / 3,043` checks passed, `0` failed):** Covers empty dataset, single point inside/outside, identical coordinates, boundary points, collinear points, invalid inputs (`NaN`, `±inf`, inverted rectangle, duplicate IDs, non-integer/boolean IDs), and 1,000 randomized duplicate-heavy datasets checked against `BruteForce`, plus pre-timing benchmark oracle validation (`_validate_batch()`).

---

## 4. Experimental Benchmarks (`results/benchmark.csv`)
Measured with `time.perf_counter()` (median of 3 fresh builds & 3 query batches of 30 queries each on Apple M4, Python 3.14.0).

### Scaling Results (Uniform Points, 1% Query Window)
- **N = 1,000:** `BruteForce` `21.17 us` (1,000 visits) vs `RangeTree2D` `12.29 us` (31.5 visits) — **1.7x faster** (break-even `~150` queries)
- **N = 10,000:** `BruteForce` `213.25 us` (10,000 visits) vs `RangeTree2D` `27.07 us` (44.7 visits) — **7.9x faster** (break-even `~88` queries)
- **N = 50,000:** `BruteForce` `1,025.54 us` (50,000 visits) vs `RangeTree2D` `72.65 us` (52.5 visits) — **14.1x faster** (break-even `~100` queries)
- **N = 100,000:** `BruteForce` `2,088.40 us` (100,000 visits, `14.9 MB`) vs `RangeTree2D` `157.30 us` (58.3 visits, `57.5 MB`) — **13.3x faster** (break-even **`~118` queries**)

### Scenario Results (N = 50,000)
- **Uniform (1% area):** `BruteForce` `1,008.70 us` vs `RangeTree2D` `75.01 us` (**13.4x faster**, avg `k = 497.9`)
- **Clustered (4 groups):** `BruteForce` `1,010.89 us` vs `RangeTree2D` `101.66 us` (**9.9x faster**, avg `k = 769.4`)
- **Duplicate Coordinates (20x20 grid):** `BruteForce` `990.20 us` vs `RangeTree2D` `53.78 us` (**18.4x faster**, avg `k = 500.7`)
- **Empty Query Region (interior `[4500, 5500]^2` hole):** `BruteForce` `1,499.04 us` vs `RangeTree2D` `26.30 us` (**57.0x faster**, avg `k = 0.0`, `57.0` canonical visits)
- **Collinear X (`x = 5000`):** `BruteForce` `827.40 us` vs `RangeTree2D` `38.98 us` (**21.2x faster**, avg `k = 333.0`)
- **Thin Slab Y (90% X × 0.2% Y):** `BruteForce` `1,284.86 us` vs `RangeTree2D` `52.62 us` (**24.4x faster**, avg `k = 89.4`)
- **Large Rect (25% area):** `BruteForce` `1,580.37 us` vs `RangeTree2D` `1,594.36 us` (**0.99x**, avg `k = 12,510.0` — `O(k log k)` output ID sorting dominates both)

*Note on observations vs theory:* Lower node-visit counts (`58.3` vs `100,000` at `100k`) and query speedup (`13.3x`) are correlated benchmark observations; runtime also reflects Python interpreter overhead and cache behavior.

---

## 5. Conclusions, When Each Wins & Follow-Up
- **Best Overall Algorithm (`RangeTree2D`):** Best for large, mostly static maps receiving repeated rectangular queries (13.3x faster at `100k`, 24.4x on Thin Slab Y, 57.0x on Empty Query Region).
- **When `BruteForce` Is Better:**
  - Tiny datasets (e.g., 9-point map: 9 scans vs 11 tree node visits).
  - One-off or rare queries (fewer than `~118` queries at `100k`, where `239.5 ms` build isn't amortized).
  - Very large outputs (`k ≈ n`, e.g. 25%-area query where `O(k log k)` sorting dominates) or strict RAM limits (`~14.9 MB` vs `~57.5 MB`).
- **Limitations & Updates:** Static structure (updates require periodic full rebuilds); `O(n log n)` memory requires safeguards at `N >= 10^7`.
- **Recommended Follow-Up Experiment:** Implement **Fractional Cascading** (parent-to-child pointer bridging across `y_indices`) to lower unsorted query time from `O(log^2 n + k)` to `O(log n + k)`.

---

## Prompt to Paste into NotebookLM for Your 5-Slide Deck
> Create a clean, visual 5-slide presentation summarizing DSA-II Case Study No. 189 (Range Search in a Two-Dimensional Map) for Ankitraj Jha (Roll No. 150096725050):
> - **Slide 1:** Title, Problem Statement, Inputs/Outputs, 3 Invariants, and 3,043/3,043 test pass highlight.
> - **Slide 2:** How `BruteForce` vs `RangeTree2D` work (X-sorted `_master`, 4-byte `array('i')` Y-arrays, Timsort merge, `O(log n)` canonical decomposition) + complexity table.
> - **Slide 3:** Scaling benchmarks (`1k` to `100k` points: `13.3x` faster, `58.3` vs `100,000` node visits).
> - **Slide 4:** 7-scenario comparison highlights (`57.0x` Empty Hole, `24.4x` Thin Slab Y, `0.99x` on 25% Large Rect due to `O(k log k)` output dominance).
> - **Slide 5:** Which algorithm is best & when each wins (`~118`-query break-even, `~57.5 MB` vs `~14.9 MB` trade-off), static update note, and Fractional Cascading follow-up.
