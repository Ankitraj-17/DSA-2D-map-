# 4-Slide Presentation — Case Study No. 189
## Range Search in a Two-Dimensional Map

**Course:** Data Structures and Algorithms II (ITM Skills University, B.Tech CSE 2025–29)

---

## Slide 1: Scenario & Problem Formalization
- **Scenario:** A mapping application needs to retrieve all points inside a rectangular viewport $[x_1, x_2] \times [y_1, y_2]$ on a large, mostly static 2D dataset.
- **Computational Model:** 2D Orthogonal Range Search over $n$ points $p_i = (x_i, y_i, \text{id}_i)$ with inclusive boundaries and unique IDs.
- **Validation & Invariants:**
  - Strict finite coordinates (`NaN`/`±inf` rejected), integer-only IDs (non-int/bool rejected), and unique IDs (`ValueError`).
  - `RangeTree2D` master list sorted by `(x, y, id)`; each node's `y_indices` (`array('i')`) sorted by `(y, x, id)`.
  - Verified with **3,043 / 3,043** automated checks (hand-worked 9-point map `{1, 2, 3, 5, 7}`, edge cases, invalid inputs, and 1,000 randomized trials).

---

## Slide 2: Algorithms & Complexity Comparison

| Algorithm | Role | Build Time | Query Time (Sorted IDs) | Query Time (Unsorted) | Est. Space |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`BruteForce`** | Baseline & Oracle | $O(n)$ expected (set check) | $\Theta(n + k \log k)$ | $\Theta(n)$ | $O(n)$ |
| **`RangeTree2D`** | **Primary Index** | $O(n \log n)$ | $O(\log^2 n + k \log k)$ | $O(\log^2 n + k)$ | $O(n \log n)$ |

- **`RangeTree2D` Design (Python 3.14):**
  - `_master` stores `Point` objects once, sorted by `(x, y, id)`.
  - Balanced binary tree over `[l, r)` stores 4-byte `array('i')` indices into `_master` instead of duplicating `Point` objects, merged bottom-up via adaptive Timsort.
  - Queries binary-search X for `[lo, hi)`, decompose into $O(\log n)$ canonical nodes, and binary-search Y in each.

---

## Slide 3: Experimental Evidence (macOS arm64, Python 3.14.0)
- **Scaling (`Uniform`, 1% query window, median of 3 runs):**
  - $N = 1{,}000$: `BruteForce` `20.72 us` vs `RangeTree2D` `15.34 us` (`1.4x` faster)
  - $N = 10{,}000$: `BruteForce` `201.40 us` vs `RangeTree2D` `26.14 us` (`7.7x` faster)
  - $N = 50{,}000$: `BruteForce` `989.95 us` vs `RangeTree2D` `69.66 us` (`14.2x` faster)
  - $N = 100{,}000$: `BruteForce` `2,005.67 us` (`14.9 MB`) vs `RangeTree2D` `141.08 us` (`~57.5 MB` est., **14.2x faster**, `58.3` node visits vs `100,000`)
- **Scenario Highlights ($N = 50{,}000$):**
  - `Empty Query Region`: `25.98 us` vs `1,477.93 us` (**56.9x faster**, interior `[4500, 5500]^2` hole).
  - `Thin Slab Y`: `54.99 us` vs `1,214.94 us` (**22.1x faster**, 90% X × 0.2% Y).
  - `Large Rect` (25% area, $k = 12,510$): `1,455.24 us` vs `1,438.15 us` (1.01x ratio; measured times are close).

---

## Slide 4: Recommendation, Limitations & Follow-Up
- **Recommendation:**
  - Use **`RangeTree2D`** for large, mostly static maps with repeated rectangular queries (estimated break-even is `~119` queries at $N = 100,000$ for this 1%-window uniform workload).
  - Use **`BruteForce`** only for very small datasets or single-shot queries where $O(n \log n)$ preprocessing is not amortized.
- **Limitations:** Static structure (updates require rebuilding: `230.31 ms` at $N = 100,000$); $O(n \log n)$ estimated retained-object space (`~57.5 MB` at $N = 100,000$, excluding interpreter/allocator overhead); uses binary search per canonical node rather than Fractional Cascading.
- **Follow-Up Experiment:** Implement **Fractional Cascading** to reduce `RangeTree2D` unsorted query time from $O(\log^2 n + k)$ to $O(\log n + k)$ and measure the space-vs-speed impact.
