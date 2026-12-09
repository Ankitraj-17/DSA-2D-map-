# Complete Master Source & Study Guide for NotebookLM
# DSA-II Case Study No. 189: Range Search in a Two-Dimensional Map

> **How to use this file in Google NotebookLM:**
> Upload this single Markdown file into NotebookLM. It contains **everything** about your project in **simple, clear language plus full DSA technical depth**:
> - Plain-English explanation & real-world analogies
> - Complete folder & code structure (`deliverables/`, `datasets/`, `src/`, `results/`, `docs/`, `web/`)
> - Exact verbatim Python code & line-by-line walkthroughs
> - Full DSA theory (time/space complexity, invariants, Timsort merge, k-d tree comparison, Fractional Cascading)
> - Exact terminal outputs, `3,043 / 3,043` test checks, and latest benchmark results (`results/benchmark.csv`)
> - A **Slide-by-Slide Explanation Deck Blueprint** you can ask NotebookLM to turn into an easy-to-follow explanation deck
> - **20 Viva Questions & Simple Spoken Answers**

---

## 1. Simple Overview (Explain Like I'm New to DSA)

### What Is This Case Study About?
Imagine you open **Google Maps** or **Uber** and look at a rectangular area of your city on the screen. You want to find **every place inside that rectangle** — every Hospital, School, Library, or Restaurant.

- **Case Study No. 189:** *Range Search in a Two-Dimensional Map*
- **Topic:** Spatial Indexing, 2D Orthogonal Range Trees
- **Student:** Ankitraj Jha (`Roll No.: 150096725050`)
- **Course & University:** Data Structures and Algorithms II (B.Tech CSE 2025–29, Semester III), ITM Skills University
- **Official Problem Statement:** *"A mapping application needs to retrieve all points inside a rectangular region. The dataset may be large and mostly static."*

### Important Clarification
- We are **NOT** finding the shortest path between two places (that is Dijkstra / A*).
- We are **NOT** finding only the 1 closest place (that is Nearest Neighbor).
- We are finding **ALL points inside a rectangle** $[x_1, x_2] \times [y_1, y_2]$ (including points sitting right on the border/edges).

### Everyday Library Analogy
Suppose a city has **100,000 pins**, and you only want pins inside a small map screen:
1. **Brute Force (Slow Scan):** Walk up to all 100,000 pins one by one and check: *"Is your X inside the screen? Is your Y inside the screen?"* Simple, uses little memory, but repeats all 100,000 checks on every single pan or zoom.
2. **Sorting by X only (Still Not Enough):** Grouping pins left-to-right lets you jump to the left-to-right slice `[x1, x2]` fast. **Problem:** inside that slice, pins are still jumbled top-to-bottom (`Y` is unsorted). If your screen is a wide horizontal strip covering 90% of the map width, you still scan 90,000 pins!
3. **2D Range Tree (Smart Two-Level Index):** First organize pins left-to-right (`X`) into a balanced binary tree. Then, at **every group (node)** in that tree, also keep a mini-list sorted top-to-bottom (`Y`).
   - Now, any screen `[x1, x2]` skips whole outside regions and lands on only a handful of **inside groups** (~`58` nodes at `100,000` points).
   - Inside each matching group, `Y` is already sorted, so binary search grabs `[y1, y2]` in a few steps!

### Where & Why Is This Used in the Real World?
- **Digital Maps & GPS Viewports (Google Maps, Apple Maps):** Panning/zooming creates a bounding box `[min_lng, max_lng] × [min_lat, max_lat]` to show all visible landmarks.
- **Ride-Sharing & Delivery Apps (Uber, Zomato):** Finding all drivers or restaurants inside a rectangular city zone.
- **GIS & Urban Planning:** Querying all buildings, utility poles, or sensors inside a district rectangle.
- **2D Databases & Game Engines:** Multi-attribute SQL range queries (`price BETWEEN a AND b AND rating BETWEEN c AND d`) and 2D camera object culling.

---

## 2. Exact Project Folder & File Structure

Your workspace (`DSA2 main/`) is organized into 5 clean folders by responsibility:

```text
DSA2 main/
├── deliverables/              # 1. Final PDFs & PPTX for submission
│   ├── Algorithm_Design_Document.pdf               (3 pages)
│   ├── Case_Study_189_Report.pdf                   (7 pages)
│   ├── Range-Search-in-a-Two-Dimensional-Map.pdf   (5 slides)
│   └── Range-Search-in-a-Two-Dimensional-Map.pptx
├── datasets/                  # 2. Input CSV dataset
│   └── map_dataset.csv                             (100,000 points: id,x,y)
├── src/                       # 3. Python source code (logic separated from runner/plots)
│   ├── range_search.py        # Core BruteForce & RangeTree2D (zero print/file I/O)
│   ├── tests.py               # 9-point demo + 3,043 correctness & edge-case checks
│   ├── benchmark.py           # Loads map_dataset.csv + adversarial scenarios -> CSV
│   ├── plot_results.py        # Generates 3 labelled PNG charts
│   └── main.py                # Single entry point (demo -> tests -> benchmark)
├── results/                   # 4. Experimental evidence
│   ├── benchmark.csv          # 22 measured rows (scaling + 7 scenarios)
│   ├── env_info.txt           # Machine specs (macOS 27.2.1, Apple M4, 16 GB, Python 3.14.0)
│   └── figures/               # query_time_vs_n.png, memory_and_build.png, scenario_comparison.png
├── docs/
│   ├── viva_prep/             # NotebookLM_Source_Case_Study_189.md & this Full Study Guide
│   └── generators/            # build_design_doc_pdf.py & build_report_pdf.py
├── web/                       # 5. Live interactive 2D map visualizer (https://map-2d.vercel.app/)
├── Makefile                   # make all, make run, make plots, make pdfs, make clean
├── README.md
└── vercel.json
```

---

## 3. Formal DSA Model, Invariants & Complexity

### 3.1 Formal Problem Definition
- **Input Points:** Static set $P = \{p_0, p_1, \dots, p_{n-1}\}$ where each `Point(x: float, y: float, id: int)` has finite coordinates and a unique non-boolean integer `id`.
- **Query Rectangle:** Axis-aligned closed rectangle $R = [x_1, x_2] \times [y_1, y_2]$ with finite bounds and $x_1 \le x_2,\; y_1 \le y_2$.
- **Output:** Ascending-sorted `List[int]` of all `p.id` where $x_1 \le p.x \le x_2$ and $y_1 \le p.y \le y_2$.
- **Diagnostics:** `Stats(nodes_visited, comparisons, points_reported)` reset per query, plus `estimated_memory_bytes()`.

### 3.2 Three Correctness Invariants
1. **Input Integrity Invariant:** Every stored point has finite `(x, y)` coordinates and a unique non-boolean integer `id`; every query rectangle has finite bounds with $x_1 \le x_2$ and $y_1 \le y_2$. Invalid inputs raise `ValueError`.
2. **Structural Partition & Ordering Invariant:** `_master` is strictly ordered by composite key `(x, y, id)`. Every tree node covering index slice `[l, r)` stores `y_indices` (`array('i')`, 4-byte `int32`) containing an exact permutation of `{l, l+1, ..., r-1}` sorted by `(y, x, id)`.
3. **Canonical Completeness & Soundness Invariant:** `[lo, hi)` is the exact contiguous range in `_master` with $x_1 \le p.x \le x_2$. The maximal canonical subtrees visited by `_query_canonical()` form a **disjoint partition** of `[lo, hi)`, so every matching point appears in **exactly one** visited node's Y-slice `[low, high)`. Thus `RangeTree2D.query()` always matches `BruteForce.query()` identically.

### 3.3 Complexity Comparison Table

| Structure | Build Time | Query Time (Unsorted) | Query Time (Sorted IDs) | Auxiliary Space |
| :--- | :--- | :--- | :--- | :--- |
| `BruteForce` (Baseline / Oracle) | $O(n)$ expected | $\Theta(n)$ | $\Theta(n + k \log k)$ | $O(n)$ |
| `RangeTree2D` (Primary) | $O(n \log n)$ | $O(\log^2 n + k)$ | $O(\log^2 n + k \log k)$ | $O(n \log n)$ |

- **Why `RangeTree2D` build is $O(n \log n)$ and not $O(n \log^2 n)$:** Each parent merges two already-sorted child arrays (`ly` and `ry`) bottom-up using CPython's adaptive **Timsort** (`sorted(list(ly) + list(ry), key=self._y_keys.__getitem__)`), which detects the 2 already-sorted runs and merges them in linear $O(r - l)$ time per node ($O(n)$ per level × $\log_2 n$ levels).
- **Why `RangeTree2D` beats a 2D k-d Tree:** A standard 2D k-d tree has $O(\sqrt{n} + k)$ worst-case query time (degrading on thin horizontal/vertical strips and clustered/collinear points). `RangeTree2D` guarantees $O(\log^2 n + k)$ worst-case search regardless of query shape or point distribution.

---

## 4. Exact Code & Walkthrough (`src/range_search.py`)

### 4.1 Data Structures & Validation (`src/range_search.py`, lines 10–43)
```python
@dataclass(frozen=True)
class Point:
    x: float
    y: float
    id: int

@dataclass
class Stats:
    nodes_visited: int = 0
    comparisons: int = 0
    points_reported: int = 0

    def reset(self) -> None:
        self.nodes_visited = self.comparisons = self.points_reported = 0
```
- `validate_query_rect(x1, x2, y1, y2)` rejects `NaN`, `+inf`, `-inf` (`math.isfinite`) and inverted bounds (`x1 > x2` or `y1 > y2`) with `ValueError`.
- `validate_points_input(points)` rejects non-finite coordinates, non-integer or `bool` IDs (since `bool` subclasses `int` in Python), and duplicate IDs via `len({p.id for p in points}) != len(points)` in $O(n)$ expected time.

### 4.2 Baseline & Oracle: `BruteForce` (`src/range_search.py`, lines 45–73)
```python
    def query(self, x1: float, x2: float, y1: float, y2: float) -> List[int]:
        validate_query_rect(x1, x2, y1, y2)
        self.stats.reset()
        n = len(self._pts)
        self.stats.nodes_visited = n
        self.stats.comparisons = 4 * n
        ids = [pid for x, y, pid in self._pts if x1 <= x <= x2 and y1 <= y <= y2]
        self.stats.points_reported = len(ids)
        return sorted(ids)
```
- **Plain-English explanation:** Loops over all `n` points, models `4 * n` boundary checks (`x >= x1`, `x <= x2`, `y >= y1`, `y <= y2` without short-circuiting), collects matching IDs, and returns `sorted(ids)`.

### 4.3 Primary Index: `RangeTree2D` (`src/range_search.py`, lines 76–178)
```python
    def build(self, points: Sequence[Point]) -> None:
        validate_points_input(points)
        self._master = sorted(points, key=lambda p: (p.x, p.y, p.id))
        self._y_keys = [(p.y, p.x, p.id) for p in self._master]
        self._nodes = []
        self._root = self._build_rec(0, len(self._master)) if self._master else -1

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
        node.y_indices = array("i", sorted(list(ly) + list(ry), key=self._y_keys.__getitem__))
        return idx
```
- **Why `array("i")`?** Stores compact 4-byte C integers referencing `_master` instead of copying full Python `Point` objects at every tree depth.
- **Why `__slots__` on `Node`?** Eliminates per-node Python `__dict__` overhead across ~`2n` tree nodes.

```python
    def _query_canonical(self, u: int, lo: int, hi: int, y1: float, y2: float, ids: List[int]) -> None:
        if u == -1:
            return
        self.stats.nodes_visited += 1
        node = self._nodes[u]

        self.stats.comparisons += 2
        if node.r <= lo or hi <= node.l:
            return

        self.stats.comparisons += 2
        if lo <= node.l and node.r <= hi:
            y_arr, master = node.y_indices, self._master
            low = self._bsearch(0, len(y_arr), lambda k: master[y_arr[k]].y < y1)
            high = self._bsearch(low, len(y_arr), lambda k: master[y_arr[k]].y <= y2)
            for k in range(low, high):
                ids.append(master[y_arr[k]].id)
            self.stats.points_reported += high - low
            return

        self._query_canonical(node.left, lo, hi, y1, y2, ids)
        self._query_canonical(node.right, lo, hi, y1, y2, ids)
```

---

## 5. Exact Sample Output, Tests & Latest Benchmark Results

### 5.1 Hand-Worked 9-Point Map Output (`src/tests.py`)
Query box: **`X[2, 6] × Y[2, 7]`**
- **Included (`5` places):** `Hospital(1)` at `(2.0, 3.0)` on left edge, `Library(2)` at `(4.0, 5.0)` inside, `Park(3)` at `(6.0, 7.0)` on corner, `School(5)` at `(3.5, 2.0)` on bottom edge, `Bookstore(7)` at `(4.0, 5.0)` duplicate coords with Library.
- **Excluded (`4` places):** `Airport(0)` `(1.0, 1.0)`, `Station(4)` `(6.1, 5.0)`, `Mall(6)` `(3.5, 7.5)`, `Warehouse(8)` `(-2.0, -3.0)`.
- **Output:** `Expected IDs: 1 2 3 5 7` — both `BruteForce` and `RangeTree2D` return `[1, 2, 3, 5, 7]`.

### 5.2 Automated Verification (`3,043 / 3,043 PASS`)
- `2` sample demonstration checks
- `18` minimal/boundary/duplicate/collinear checks (empty `[]`, single point inside/outside, 3 identical `(3,4)` points, edge ties, vertical collinear)
- `20` invalid-input checks (`x1 > x2`, `y1 > y2`, `NaN`, `+inf`, `-inf`, duplicate ID, string ID, boolean ID `True` -> all raise `ValueError`)
- `3,000` randomized duplicate-heavy oracle trials (`1,000` trials × `3` invariants, `seed = 42`)
- `3` sample oracle invariant checks
- Plus pre-timing `_validate_batch()` in `src/benchmark.py` verifying every benchmark batch against `BruteForce` with `0` mismatches.

### 5.3 Scaling Results (`datasets/map_dataset.csv`, 1% Window `1000 × 1000`)
*(Measured via `time.perf_counter()`, median of 3 builds & 3 batches of 30 queries on `macOS 27.2.1`, `Apple M4`, `16 GB`, `Python 3.14.0`)*

| $N$ | Structure | Build (ms) | Query ($\mu$s) | Est. Memory | Avg Visits | Modeled Comps | Avg $k$ | Speedup |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | `BruteForce` | 0.0737 | 21.3972 | 153.2 KB | 1,000.0 | 4,000.0 | 8.5 | — |
| 1,000 | `RangeTree2D` | 1.3368 | 12.5694 | 563.4 KB | 29.7 | 156.2 | 8.5 | **1.7×** |
| 10,000 | `BruteForce` | 0.8425 | 208.4847 | 1,528.5 KB | 10,000.0 | 40,000.0 | 97.5 | — |
| 10,000 | `RangeTree2D` | 16.7693 | 26.7639 | 5,774.0 KB | 45.2 | 260.0 | 97.5 | **7.8×** |
| 50,000 | `BruteForce` | 4.2610 | 1,036.8069 | 7,660.6 KB | 50,000.0 | 200,000.0 | 494.9 | — |
| 50,000 | `RangeTree2D` | 107.3155 | 91.1986 | 29,280.4 KB | 53.6 | 348.2 | 494.9 | **11.4×** |
| 100,000 | `BruteForce` | 11.4814 | 2,022.1514 | 14.9 MB | 100,000.0 | 400,000.0 | 990.4 | — |
| 100,000 | `RangeTree2D` | 240.4203 | 156.0083 | 57.5 MB | 58.3 | 391.1 | 990.4 | **13.0×** |

**Break-Even Estimate at $N = 100{,}000$:**
$$Q^* = \frac{240{,}420.3 - 11{,}481.4}{2{,}022.15 - 156.01} \approx \mathbf{123\text{ queries}}$$
After ~123 searches, `RangeTree2D`'s one-time build cost (`240.4 ms`) is completely paid back.

### 5.4 Seven Scenario Benchmarks ($N = 50{,}000$)
1. **`Uniform (1% area)`:** `975.93 µs` vs `71.38 µs` (**13.7× faster**)
2. **`Clustered (4 groups)`:** `954.47 µs` vs `98.57 µs` (**9.7× faster**)
3. **`Duplicate Coordinates` (`20×20` grid):** `954.31 µs` vs `50.59 µs` (**18.9× faster**)
4. **`Empty Query Region` (`[4500, 5500]^2` hole):** `1,463.22 µs` vs `25.84 µs` (**56.6× faster**, `avg_k = 0.0`)
5. **`Collinear X` (all 50k points at `x = 5000.0`):** `738.21 µs` vs `33.69 µs` (**21.9× faster**)
6. **`Thin Slab Y` (`90% X × 0.2% Y`):** `1,193.53 µs` vs `49.34 µs` (**24.2× faster**)
7. **`Large Rect (25% area)` (`~12,505` matches):** `1,418.28 µs` vs `1,411.13 µs` (**1.00×** — sorting/reporting `12,505` IDs in $O(k \log k)$ dominates both!)

---

## 6. Explanatory Slide Deck Blueprint (For NotebookLM)
If you ask NotebookLM *"Create an easy-to-understand explanation slide deck from this source"*, use this structure:
- **Slide 1 — What Problem Are We Solving?:** Real-world map viewport search (`Hospital`, `School`, `Library`, `Park` example). Not shortest path — finding *all* places inside a rectangle.
- **Slide 2 — Why Simple Methods Fail:** Brute Force scans 100,000 pins every time; X-only sorting fails on wide horizontal strips (`Thin Slab Y`).
- **Slide 3 — How the 2D Range Tree Works (Visual Analogy):** X-sorted binary tree + per-node Y-sorted `array('i')` lists + skipping outside subtrees (`58.3` checks vs `100,000`).
- **Slide 4 — Code & Project Architecture:** Clean 5-folder layout (`deliverables/`, `datasets/map_dataset.csv`, `src/`, `results/`, `docs/`), separating pure algorithm logic (`range_search.py`) from tests (`3,043/3,043`) and benchmarks.
- **Slide 5 — Scaling & Scenario Evidence:** `13.0×` faster at 100k, `56.6×` on empty regions, `24.2×` on thin strips, and why `25%` huge boxes tie (`1.00×`).
- **Slide 6 — When to Use Which + Future Upgrade:** `RangeTree2D` for large static maps (`> 123` queries); `BruteForce` for tiny/one-off/tight-RAM cases; **Fractional Cascading** ($O(\log n + k)$) as next upgrade.

---

## 7. Top 20 Viva Questions & Simple Model Answers

1. **Q: What problem does your project solve?**  
   **A:** 2D Orthogonal Range Search — retrieving the sorted IDs of all static map points inside or on the boundary of an axis-aligned rectangle `[x1, x2] × [y1, y2]`.
2. **Q: How is it different from Dijkstra or Nearest Neighbor?**  
   **A:** Dijkstra finds shortest paths and Nearest Neighbor finds the single closest point; range search returns *every* point inside a rectangular area.
3. **Q: Why is `BruteForce` included if it is slow?**  
   **A:** It serves two roles: our linear $O(n)$ performance baseline and our independent correctness oracle (verified across `3,043` checks).
4. **Q: Why isn't sorting all points by X alone enough?**  
   **A:** Inside any X-interval `[lo, hi)`, the Y-coordinates are unsorted, so wide horizontal queries (`Thin Slab Y`, 90% width) still scan almost the entire dataset linearly.
5. **Q: How does `RangeTree2D` solve that?**  
   **A:** It builds a balanced binary tree on X (`_master`), and every node stores an auxiliary `y_indices` array sorted by Y so matching X-subtrees can be binary-searched by Y.
6. **Q: What is a "canonical node"?**  
   **A:** A tree node whose entire X-range `[node.l, node.r)` lies completely inside `[lo, hi)`. We stop recursing down X at canonical nodes and binary-search their `y_indices` directly.
7. **Q: How many canonical nodes can a query visit?**  
   **A:** At most $O(\log n)$ (around `58.3` total tree node visits at `N = 100,000`).
8. **Q: Why is query complexity $O(\log^2 n + k)$ (or $O(\log^2 n + k \log k)$ sorted)?**  
   **A:** Visiting $O(\log n)$ canonical nodes × $O(\log n)$ Y-binary search at each gives $O(\log^2 n)$, plus $O(k)$ to collect results and $O(k \log k)$ to sort the $k$ returned IDs.
9. **Q: Why is build complexity $O(n \log n)$ instead of $O(n \log^2 n)$?**  
   **A:** `_build_rec()` merges two already-sorted child `y_indices` arrays bottom-up using CPython's adaptive Timsort in $O(r - l)$ per node ($O(n)$ per level × $\log n$ levels).
10. **Q: Why does `RangeTree2D` use `array('i')` and `__slots__`?**  
    **A:** `array('i')` stores 4-byte integer indices into `_master` instead of duplicating full `Point` objects, and `__slots__` removes per-node Python dict overhead.
11. **Q: How do you handle duplicate `(x, y)` coordinates or collinear points?**  
    **A:** By sorting `_master` on composite key `(x, y, id)` and `y_indices` on `(y, x, id)`. Because `id`s are unique, ties are broken deterministically and the tree stays balanced.
12. **Q: Why does `validate_points_input()` explicitly reject `bool` IDs?**  
    **A:** In Python, `bool` is a subclass of `int` (`isinstance(True, int)` is `True`), so rejecting `isinstance(p.id, bool)` prevents `True`/`False` from acting as IDs `1`/`0`.
13. **Q: What happens on an empty dataset or inverted rectangle?**  
    **A:** Empty dataset returns `[]`; inverted bounds (`x1 > x2` or `y1 > y2`) or `NaN`/`±inf` coordinates raise `ValueError`.
14. **Q: Why does `RangeTree2D` tie with `BruteForce` on `Large Rect (25% area)`?**  
    **A:** When $k = 12{,}505$ points match, iterating and sorting $k$ IDs in $O(k \log k)$ dominates both algorithms (`1,411 µs` vs `1,418 µs`).
15. **Q: Why is `RangeTree2D` `56.6×` faster on `Empty Query Region`?**  
    **A:** It traverses ~57 canonical nodes, sees empty Y-slices in `25.84 µs` (`avg_k = 0`), while `BruteForce` still scans all 50,000 points (`1,463.22 µs`).
16. **Q: Why is `RangeTree2D` preferred over a 2D k-d tree here?**  
    **A:** A k-d tree has $O(\sqrt{n} + k)$ worst-case query time and degrades on thin strips and clustered data, whereas `RangeTree2D` guarantees $O(\log^2 n + k)$.
17. **Q: Why did `BruteForce` win on the 9-point map?**  
    **A:** On tiny inputs (`n = 9`), recursive tree traversal overhead exceeds a 9-item loop (`9` visits vs `11`).
18. **Q: When does `RangeTree2D` pay back its build time?**  
    **A:** At `N = 100,000`, after roughly `~123` queries (`(240.42 - 11.48) ms / (2,022.15 - 156.01) µs`).
19. **Q: What is the main limitation of `RangeTree2D`?**  
    **A:** Static-only (online insert/delete requires rebuilding) and $O(n \log n)$ memory (`57.5 MB` at `100k`), requiring RAM-budget safeguards at `n >= 10^7`.
20. **Q: What is the recommended follow-up improvement?**  
    **A:** **Fractional Cascading**, linking parent-to-child `y_indices` to eliminate repeated Y-binary searches and reduce unsorted query time to **$O(\log n + k)$**.

---

## 8. Step-by-Step Hand-Worked Dry Run on the 9-Point Map (`SAMPLE_MAP`)

This is the exact step-by-step execution of `RangeTree2D` on our 9 map locations for the query box **$X \in [2.0, 6.0],\; Y \in [2.0, 7.0]$**.

### Step 1: Sort All 9 Points by `(x, y, id)` into `_master`
Notice how `School (3.5, 2.0, id=5)` comes before `Mall (3.5, 7.5, id=6)` because `y=2.0 < y=7.5`, and `Library (4.0, 5.0, id=2)` comes before `Bookstore (4.0, 5.0, id=7)` because `id=2 < id=7`:

| Index in `_master` | `id` | Place | `x` | `y` |
| :---: | :---: | :--- | ---: | ---: |
| `0` | `8` | Warehouse | `-2.0` | `-3.0` |
| `1` | `0` | Airport | `1.0` | `1.0` |
| `2` | `1` | Hospital | `2.0` | `3.0` |
| `3` | `5` | School | `3.5` | `2.0` |
| `4` | `6` | Mall | `3.5` | `7.5` |
| `5` | `2` | Library | `4.0` | `5.0` |
| `6` | `7` | Bookstore | `4.0` | `5.0` |
| `7` | `3` | Park | `6.0` | `7.0` |
| `8` | `4` | Station | `6.1` | `5.0` |

### Step 2: Binary Search X-Bounds `[2.0, 6.0]`
- `lo = _bsearch(0, 9, x < 2.0)` → **`lo = 2`** (points at index `0, 1` have `x < 2.0`, so they are eliminated immediately).
- `hi = _bsearch(2, 9, x <= 6.0)` → **`hi = 8`** (index `8`, Station at `x = 6.1`, is excluded).
- So the active X-range is **`[lo, hi) = [2, 8)`** (indices `2, 3, 4, 5, 6, 7`).

### Step 3: Canonical Tree Traversal on `[2, 8)`
The balanced binary tree splits `[0, 9)` at `mid = 4` into `[0, 4)` and `[4, 9)`:
1. **Root `[0, 9)`** — partial overlap with `[2, 8)` → split into `[0, 4)` and `[4, 9)`.
2. **Left child `[0, 4)`** — partial overlap → split at `mid = 2` into `[0, 2)` and `[2, 4)`:
   - **`[0, 2)`:** `r = 2 <= lo = 2` → **Disjoint! Skipped immediately.**
   - **`[2, 4)`:** `lo=2 <= 2` and `4 <= hi=8` → **Canonical Node!** Binary-search its `y_indices` (Hospital `y=3.0`, School `y=2.0`) for `Y ∈ [2.0, 7.0]` → collects **`1` (Hospital)** and **`5` (School)**.
3. **Right child `[4, 9)`** — partial overlap → split at `mid = 6` into `[4, 6)` and `[6, 9)`:
   - **`[4, 6)`:** `lo=2 <= 4` and `6 <= hi=8` → **Canonical Node!** Binary-search its `y_indices` (Library `y=5.0`, Mall `y=7.5`) for `Y ∈ [2.0, 7.0]` → Mall (`7.5 > 7.0`) is filtered out, collects **`2` (Library)**.
   - **`[6, 9)`:** partial overlap → split at `mid = 7` into `[6, 7)` and `[7, 9)`:
     - **`[6, 7)`:** **Canonical Leaf!** Bookstore (`y=5.0`) ∈ `[2.0, 7.0]` → collects **`7` (Bookstore)**.
     - **`[7, 9)`:** partial overlap → split at `mid = 8` into `[7, 8)` and `[8, 9)`:
       - **`[7, 8)`:** **Canonical Leaf!** Park (`y=7.0`) ∈ `[2.0, 7.0]` → collects **`3` (Park)**.
       - **`[8, 9)`:** `l = 8 >= hi = 8` → **Disjoint! Skipped immediately.**
4. **Sort Collected IDs:** `[1, 5, 2, 7, 3]` → **`[1, 2, 3, 5, 7]`** (`11` tree nodes visited).

---

## 9. Plain-English Walkthrough of Every Other File in `src/` & `web/`

- **`src/tests.py`:**
  - Keeps testing completely separate from `range_search.py`.
  - Runs `run_demo()` (prints the 9-point map table) and `run_tests()` (checks 6 boundary/edge cases, 10 invalid inputs across both classes, and 1,000 randomized duplicate-heavy datasets against `BruteForce` as an oracle = **3,043 / 3,043 PASS**).
- **`src/benchmark.py`:**
  - Loads the single `datasets/map_dataset.csv` (`100,000` points) via `_load_map_dataset()` and slices `base_pts[:n]` for `1,000`, `10,000`, `50,000`, `100,000` plus uniform scenarios (`uniform_1pct`, `thin_slab_y`, `large_25pct`), and generates adversarial stress distributions (`clustered`, `duplicates`, `empty_hole`, `collinear`) at `N = 50,000`.
  - Before timing *each* batch, calls `_validate_batch()` to confirm `RangeTree2D` matches `BruteForce` on every query.
  - Writes `results/env_info.txt` and `results/benchmark.csv`.
- **`src/plot_results.py`:**
  - Reads `results/benchmark.csv` and uses Matplotlib to render 3 labelled PNG charts into `results/figures/`:
    1. `query_time_vs_n.png` (log-log scaling curve with direct value labels & speedup callout)
    2. `memory_and_build.png` (side-by-side build time & retained memory comparison)
    3. `scenario_comparison.png` (grouped bar chart across all 7 scenarios with speedup badges)
- **`src/main.py`:**
  - Single entry point that executes `run_demo()` → `run_tests()` → `run_benchmarks()` cleanly in sequence.
- **`web/` (`index.html`, `styles.css`, `app.js`):**
  - Interactive browser visualizer (live at `https://map-2d.vercel.app/`) where you can draw query boxes on a 2D map, compare Brute Force vs. 2D Range Tree step-by-step, and inspect live operation counts and when each algorithm wins.

---

## 10. Official Case Study No. 189 Checklist (Every Single Requirement Explained)

1. **Objectives:**
   - Formalized problem (`[x1, x2] × [y1, y2]`, I/O, assumptions, constraints) → `Algorithm_Design_Document.pdf`.
   - Primary (`RangeTree2D`) + Baseline/Oracle (`BruteForce`) + justification → `src/range_search.py` & `Algorithm_Design_Document.pdf`.
   - Reproducible correctness & efficiency evaluation → `src/tests.py` (`3,043 / 3,043`) + `src/benchmark.py`.
2. **Expected Learning Outcomes:**
   - Translated map screen problem into orthogonal range search with 3 explicit invariants.
   - Analyzed time (`O(n log n)` build, `O(log^2 n + k log k)` query) & space (`O(n log n)`), validated boundaries, and carefully distinguished observed wall-clock timings from asymptotic guarantees (without claiming node visits are the *only* factor in wall-clock speed).
3. **Approach / Complexity Comparison:**
   - Compared linear scan vs. 2D Range Tree (and justified Range Tree over k-d tree for worst-case strip/clustering guarantees).
   - Measured build time, query time, `estimated_memory_bytes()`, `avg_visits`, and modeled `avg_comparisons`, identifying when each wins (tiny `n` / single query / tight RAM / huge `k` vs. large static maps with repeated queries).
4. **Scenario-Specific Analysis & Surprising Results:**
   - **`Empty Query Region` (`56.6×` faster):** `BruteForce` still scans all `50,000` points (`1,463.22 µs`), while `RangeTree2D` checks ~57 canonical nodes, sees empty Y-slices, and finishes in `25.84 µs`.
   - **`Large Rect 25%` (`1.00×` tie):** When `12,505` points match, building and sorting the `12,505`-element output list takes $O(k \log k)$ in *both* algorithms, hiding the tree's search advantage.
   - **`Collinear X` (`21.9×` faster):** Even when all `50,000` points have the exact same `x = 5000.0`, composite `(x, y, id)` sorting keeps the binary tree balanced instead of degenerating.
   - **`Thin Slab Y` (`24.2×` faster):** Proves why secondary Y-arrays are essential when a wide horizontal box covers `90%` of X-values.
   - **Updates, Safeguards & Follow-Up:** Static-only design (periodic rebuilds take `~240.4 ms` at `100k`); memory-budget safeguard needed near $n \ge 10^7$; **Fractional Cascading** recommended to improve unsorted query time to $O(\log n + k)$.
5. **Deliverables (All Complete in `deliverables/` & `src/`):**
   - **Algorithm Design Document:** `deliverables/Algorithm_Design_Document.pdf` (`3` pages)
   - **Source Code & Tests:** `src/` (`range_search.py`, `tests.py`, `benchmark.py`, `plot_results.py`, `main.py`) + `datasets/map_dataset.csv`
   - **Benchmark Package & 5–7 Page Report:** `results/` + `deliverables/Case_Study_189_Report.pdf` (`7` pages, 3 labelled graphs + architecture SVG)
   - **Presentation:** `deliverables/Range-Search-in-a-Two-Dimensional-Map.pdf` (`5` slides) & `.pptx`
