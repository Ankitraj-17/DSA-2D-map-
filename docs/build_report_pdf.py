import csv
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "results", "figures")
CSV_PATH = os.path.join(ROOT, "results", "benchmark.csv")
ENV_PATH = os.path.join(ROOT, "results", "env_info.txt")

with open(CSV_PATH, newline="", encoding="utf-8") as f:
    _rows = list(csv.DictReader(f))

_by_key = {(r["scenario"], int(r["n"]), r["structure"]): r for r in _rows}
_env = {}
if os.path.exists(ENV_PATH):
    with open(ENV_PATH, encoding="utf-8") as f:
        for line in f:
            if ":" in line:
                k, v = line.split(":", 1)
                _env[k.strip()] = v.strip()

def _scaling_rows_html() -> str:
    out = []
    for n in (1000, 10000, 50000, 100000):
        for s in ("BruteForce", "RangeTree2D"):
            r = _by_key[("scaling", n, s)]
            q_txt = f"<strong>{float(r['query_us']):,.4f}</strong>" if s == "RangeTree2D" else f"{float(r['query_us']):,.4f}"
            mem_kb = float(r["estimated_memory_bytes"]) / 1024.0
            out.append(
                f"    <tr><td class=\"num\">{n:,}</td><td>{s}</td>"
                f"<td class=\"num\">{float(r['build_ms']):,.4f}</td>"
                f"<td class=\"num\">{q_txt}</td>"
                f"<td class=\"num\">{mem_kb:,.1f}</td>"
                f"<td class=\"num\">{float(r['avg_visits']):,.1f}</td>"
                f"<td class=\"num\">{float(r['avg_comparisons']):,.1f}</td>"
                f"<td class=\"num\">{float(r['avg_k']):,.1f}</td></tr>"
            )
    return "\n".join(out)

def _scenario_rows_html() -> str:
    specs = [
        ("uniform_1pct", "Uniform (1% area)"),
        ("clustered_1pct", "Clustered (4 groups)"),
        ("duplicates", "Duplicate Coordinates"),
        ("empty_region", "Empty Query Region"),
        ("collinear_x", "Collinear X (fixed X)"),
        ("thin_slab_y", "Thin Slab Y (90% &times; 0.2%)"),
        ("large_25pct", "Large Rect (25% area)"),
    ]
    out = []
    for key, label in specs:
        bf = _by_key[(key, 50000, "BruteForce")]
        rt = _by_key[(key, 50000, "RangeTree2D")]
        bf_q, rt_q = float(bf["query_us"]), float(rt["query_us"])
        spd = bf_q / rt_q
        spd_txt = f"{spd:.2f}&times;" if spd < 1.0 else f"{spd:.1f}&times;"
        bf_cell = f"<strong>{bf_q:,.2f}</strong>" if bf_q < rt_q else f"{bf_q:,.2f}"
        rt_cell = f"<strong>{rt_q:,.2f}</strong>" if rt_q <= bf_q else f"{rt_q:,.2f}"
        out.append(
            f"    <tr><td>{label}</td><td class=\"num\">{bf_cell}</td>"
            f"<td class=\"num\">{rt_cell}</td><td class=\"num\">{spd_txt}</td>"
            f"<td class=\"num\">{float(rt['avg_visits']):,.1f}</td>"
            f"<td class=\"num\">{float(rt['avg_k']):,.1f}</td></tr>"
        )
    return "\n".join(out)

def _breakeven_rows_html() -> str:
    out = []
    for n in (1000, 10000, 50000, 100000):
        bf = _by_key[("scaling", n, "BruteForce")]
        rt = _by_key[("scaling", n, "RangeTree2D")]
        extra_b = (float(rt["build_ms"]) - float(bf["build_ms"])) * 1000.0
        sav_q = float(bf["query_us"]) - float(rt["query_us"])
        q_star = round(extra_b / sav_q)
        ratio = float(bf["avg_visits"]) / float(rt["avg_visits"])
        out.append(
            f"    <tr><td class=\"num\">{n:,}</td><td class=\"num\">{extra_b:,.1f}</td>"
            f"<td class=\"num\">{sav_q:,.2f}</td><td class=\"num\"><strong>{q_star} queries</strong></td>"
            f"<td class=\"num\">{ratio:,.1f}&times; ({n:,} &rarr; {float(rt['avg_visits']):.1f})</td></tr>"
        )
    return "\n".join(out)

_bf100 = _by_key[("scaling", 100000, "BruteForce")]
_rt100 = _by_key[("scaling", 100000, "RangeTree2D")]
_spd100 = float(_bf100["query_us"]) / float(_rt100["query_us"])
_qstar100 = round((float(_rt100["build_ms"]) - float(_bf100["build_ms"])) * 1000.0 / (float(_bf100["query_us"]) - float(_rt100["query_us"])))
_rt_mem100_kb = float(_rt100["estimated_memory_bytes"]) / 1024.0
_bf_mem100_mb = float(_bf100["estimated_memory_bytes"]) / (1024.0 ** 2)
_rt_mem100_mb = _rt_mem100_kb / 1024.0
_empty_bf = float(_by_key[("empty_region", 50000, "BruteForce")]["query_us"])
_empty_rt = float(_by_key[("empty_region", 50000, "RangeTree2D")]["query_us"])
_slab_bf = float(_by_key[("thin_slab_y", 50000, "BruteForce")]["query_us"])
_slab_rt = float(_by_key[("thin_slab_y", 50000, "RangeTree2D")]["query_us"])
_large_bf = float(_by_key[("large_25pct", 50000, "BruteForce")]["query_us"])
_large_rt = float(_by_key[("large_25pct", 50000, "RangeTree2D")]["query_us"])
_large_k = float(_by_key[("large_25pct", 50000, "RangeTree2D")]["avg_k"])

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Case Study No. 189 - Range Search in a Two-Dimensional Map</title>
<style>
  @page {{
    size: A4;
    margin: 16mm 18mm 16mm 18mm;
  }}
  body {{
    font-family: "Helvetica Neue", Arial, Helvetica, sans-serif;
    font-size: 10pt;
    line-height: 1.45;
    color: #000000;
    margin: 0;
  }}
  h1.doc-title {{
    font-size: 18pt;
    font-weight: 700;
    margin: 0 0 12px 0;
    color: #000000;
  }}
  .meta-block {{
    font-size: 10.5pt;
    line-height: 1.75;
    margin-bottom: 14px;
  }}
  .meta-block div strong {{
    font-weight: 700;
  }}
  hr.top-rule {{
    border: none;
    border-top: 1pt solid #444444;
    margin: 12px 0 18px 0;
  }}
  h2.index-title {{
    font-size: 13pt;
    font-weight: 700;
    margin: 0 0 10px 0;
    border: none;
  }}
  h2 {{
    font-size: 12.5pt;
    font-weight: 700;
    color: #000000;
    border-bottom: 0.75pt solid #000000;
    padding-bottom: 3px;
    margin-top: 18px;
    margin-bottom: 8px;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 11pt;
    font-weight: 700;
    color: #000000;
    margin-top: 12px;
    margin-bottom: 5px;
    page-break-after: avoid;
  }}
  p {{
    margin: 6px 0 9px 0;
    text-align: left;
  }}
  ul, ol {{
    margin: 6px 0 10px 0;
    padding-left: 20px;
  }}
  li {{
    margin-bottom: 4px;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0 14px 0;
    font-size: 9.8pt;
    page-break-inside: avoid;
  }}
  th, td {{
    border: 0.75pt solid #000000;
    padding: 6px 8px;
    text-align: left;
  }}
  th {{
    background-color: #ffffff;
    font-weight: 700;
  }}
  td.center, th.center {{
    text-align: center;
  }}
  td.num, th.num {{
    text-align: right;
  }}
  pre {{
    font-family: "Menlo", "Courier New", monospace;
    font-size: 8.6pt;
    line-height: 1.38;
    background-color: #fafafa;
    border: 0.75pt solid #444444;
    padding: 8px 10px;
    margin: 8px 0 12px 0;
    page-break-inside: avoid;
  }}
  code {{
    font-family: "Menlo", "Courier New", monospace;
    font-size: 9pt;
  }}
  .figure {{
    text-align: center;
    margin: 12px 0 14px 0;
    page-break-inside: avoid;
  }}
  .figure img {{
    max-width: 94%;
    max-height: 245px;
    border: 0.75pt solid #444444;
  }}
  .caption {{
    font-size: 9pt;
    color: #222222;
    margin-top: 4px;
  }}
  .page-break {{
    page-break-before: always;
  }}
</style>
</head>
<body>

<h1 class="doc-title">Case Study No. 189: Range Search in a Two-Dimensional Map</h1>

<div class="meta-block">
  <div><strong>Name:</strong> Ankitraj Jha</div>
  <div><strong>Roll No.:</strong> 150096725050</div>
  <div><strong>Subject:</strong> Data Structures and Algorithms II</div>
  <div><strong>Class:</strong> B.Tech CSE (2025&ndash;29)</div>
</div>

<hr class="top-rule">

<h2 class="index-title">Index</h2>
<table>
  <thead>
    <tr>
      <th class="center" style="width: 10%;">No.</th>
      <th>Topic / Section</th>
    </tr>
  </thead>
  <tbody>
    <tr><td class="center" colspan="2"><strong>Part A &mdash; Algorithm Design &amp; Complexity</strong></td></tr>
    <tr><td class="center">1</td><td>Problem Definition, Inputs, Outputs, Assumptions, and Constraints</td></tr>
    <tr><td class="center">2</td><td>Algorithm Design &amp; Pseudocode (BruteForce and RangeTree2D)</td></tr>
    <tr><td class="center">3</td><td>Correctness Invariants and Reasoning</td></tr>
    <tr><td class="center">4</td><td>Time and Auxiliary-Space Complexity &amp; Data-Structure Justification</td></tr>
    <tr><td class="center" colspan="2"><strong>Part B &mdash; Implementation, Testing &amp; Experimental Analysis</strong></td></tr>
    <tr><td class="center">5</td><td>Experimental Setup, Hand-Worked Example, and Automated Validation</td></tr>
    <tr><td class="center">6</td><td>Scaling Benchmark Results and Labelled Graphs</td></tr>
    <tr><td class="center">7</td><td>Scenario-Specific Analysis (7 Workload Scenarios)</td></tr>
    <tr><td class="center">8</td><td>Limitations, Updates Discussion, and Follow-Up Experiment</td></tr>
    <tr><td class="center">9</td><td>Conclusion</td></tr>
  </tbody>
</table>

<div class="page-break"></div>

<h2>1. Problem Definition, Inputs, Outputs, Assumptions, and Constraints</h2>
<p>
A mapping application stores <em>n</em> static two-dimensional locations <em>P = {{p<sub>0</sub>, p<sub>1</sub>, ..., p<sub>n-1</sub>}}</em>, where each location is represented as <code>Point(x: float, y: float, id: int)</code> with finite coordinates and a unique integer identifier. Given an axis-aligned rectangular query region <em>R = [x<sub>1</sub>, x<sub>2</sub>] &times; [y<sub>1</sub>, y<sub>2</sub>]</em> with <em>x<sub>1</sub> &le; x<sub>2</sub></em> and <em>y<sub>1</sub> &le; y<sub>2</sub></em>, the <strong>2D Orthogonal Range Search</strong> problem requires retrieving the sorted IDs of all points <em>p &isin; P</em> satisfying <em>x<sub>1</sub> &le; p.x &le; x<sub>2</sub></em> and <em>y<sub>1</sub> &le; p.y &le; y<sub>2</sub></em>.
</p>
<ul>
  <li><strong>Inputs:</strong> <code>Sequence[Point]</code> passed to <code>build(points)</code>, and four finite bounds <code>(x1, x2, y1, y2)</code> passed to <code>query(x1, x2, y1, y2)</code>.</li>
  <li><strong>Outputs:</strong> Sorted <code>List[int]</code> of matching point IDs, per-query counters <code>Stats(nodes_visited, comparisons, points_reported)</code>, and <code>estimated_memory_bytes()</code>.</li>
  <li><strong>Assumptions:</strong> The dataset is static (no online insert/delete); rectangle boundaries are inclusive; duplicate <code>(x, y)</code> coordinates are allowed with distinct IDs; an empty dataset returns <code>[]</code>.</li>
  <li><strong>Constraints &amp; Validation:</strong> Non-finite coordinates (<code>NaN</code>, <code>+inf</code>, <code>-inf</code>), non-integer or boolean point IDs, duplicate point IDs, and inverted rectangles (<code>x1 &gt; x2</code> or <code>y1 &gt; y2</code>) raise <code>ValueError</code>.</li>
</ul>

<h2>2. Algorithm Design &amp; Pseudocode</h2>
<h3>2.1 Baseline &amp; Independent Oracle: BruteForce</h3>
<p>
<code>BruteForce</code> validates and stores a linear copy of all points. For each query, it scans every point, tests the four inclusive rectangle inequalities, and sorts the matching IDs ascending. It serves as both the linear baseline and the independent correctness oracle.
</p>
<pre>ALGORITHM BruteForce_Build(points):
    validate_points_input(points)   // check finite coords and unique IDs
    store copy of points

ALGORITHM BruteForce_Query(x1, x2, y1, y2):
    validate_query_rect(x1, x2, y1, y2)
    stats.reset()
    ids &lt;- empty list
    for each p in points:
        stats.nodes_visited++
        stats.comparisons += 4
        if x1 &lt;= p.x &lt;= x2 and y1 &lt;= p.y &lt;= y2:
            append p.id to ids
    sort(ids)
    return ids</pre>

<h3>2.2 Primary Spatial Index: RangeTree2D</h3>
<p>
<code>RangeTree2D</code> sorts a copy of the points by composite key <code>(x, y, id)</code> into <code>_master</code>, builds a balanced binary tree over index ranges <code>[l, r)</code>, and merges 4-byte <code>array('i')</code> indices sorted by Y-coordinate bottom-up using Python's adaptive Timsort.
</p>

<div class="figure">
  <svg width="640" height="225" viewBox="0 0 640 225" xmlns="http://www.w3.org/2000/svg" style="border: 0.75pt solid #444444; background: #ffffff;">
    <text x="320" y="18" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="11" font-weight="bold">2D Range Tree Architecture (Primary X-Tree + Secondary Y-Index Arrays)</text>
    <!-- Master Array -->
    <rect x="70" y="28" width="500" height="24" fill="#f5f5f5" stroke="#000" stroke-width="1"/>
    <text x="320" y="44" text-anchor="middle" font-family="Menlo, monospace" font-size="9.5">_master [0 .. n-1]  (Points sorted by x, y, id)  &rarr;  Query [x1, x2] maps to [lo, hi)</text>
    <!-- Root Node -->
    <rect x="240" y="72" width="160" height="32" fill="#ffffff" stroke="#000" stroke-width="1.2"/>
    <text x="320" y="86" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="9.5" font-weight="bold">Root [0, n)</text>
    <text x="320" y="99" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">y_indices (sorted by y)</text>
    <!-- Left & Right Children -->
    <line x1="280" y1="104" x2="170" y2="128" stroke="#000" stroke-width="1"/>
    <line x1="360" y1="104" x2="470" y2="128" stroke="#000" stroke-width="1"/>
    <rect x="90" y="128" width="160" height="32" fill="#ffffff" stroke="#000" stroke-width="1.2"/>
    <text x="170" y="142" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="9.5" font-weight="bold">Left [0, mid)</text>
    <text x="170" y="155" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">y_indices (4-byte int32)</text>
    <rect x="390" y="128" width="160" height="32" fill="#eeeeee" stroke="#000" stroke-width="1.5"/>
    <text x="470" y="142" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="9.5" font-weight="bold">Canonical [mid, n)</text>
    <text x="470" y="155" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">binary search [y1, y2]</text>
    <!-- Leaves -->
    <line x1="130" y1="160" x2="85" y2="184" stroke="#000" stroke-width="1"/>
    <line x1="210" y1="160" x2="255" y2="184" stroke="#000" stroke-width="1"/>
    <rect x="35" y="184" width="100" height="26" fill="#ffffff" stroke="#000" stroke-width="1"/>
    <text x="85" y="201" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">Leaf [0, 1)</text>
    <rect x="205" y="184" width="100" height="26" fill="#eeeeee" stroke="#000" stroke-width="1.5"/>
    <text x="255" y="201" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">Canonical Leaf</text>
    <text x="470" y="198" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="9" font-style="italic">Shaded nodes = O(log n) canonical subtrees inside [lo, hi)</text>
  </svg>
  <div class="caption">Figure 1: 2D Range Tree structure showing the X-sorted master array, canonical decomposition, and secondary Y-index arrays.</div>
</div>
<pre>ALGORITHM RangeTree2D_Build(points):
    validate_points_input(points)
    master &lt;- copy of points sorted by (x, y, id)
    if n &gt; 0: root &lt;- BuildRec(0, n)

FUNCTION BuildRec(l, r):
    node &lt;- new Node(l, r)
    if r - l == 1:
        node.y_indices &lt;- [l]
        return node
    mid &lt;- l + (r - l) / 2
    node.left  &lt;- BuildRec(l, mid)
    node.right &lt;- BuildRec(mid, r)
    node.y_indices &lt;- merge_sorted(left.y_indices, right.y_indices) ordered by _y_keys
    return node

ALGORITHM RangeTree2D_Query(x1, x2, y1, y2):
    validate_query_rect(x1, x2, y1, y2)
    stats.reset()
    if master is empty: return []
    lo &lt;- lower_bound(master, x1)   // first index with master[idx].x &gt;= x1
    hi &lt;- upper_bound(master, x2)   // first index with master[idx].x &gt;  x2
    if lo &lt; hi:
        QueryCanonical(root, lo, hi, y1, y2, ids)
    sort(ids)
    return ids</pre>

<h2>3. Correctness Invariants and Reasoning</h2>
<ol>
  <li><strong>Input Integrity:</strong> <code>validate_points_input()</code> ensures finite coordinates and unique point IDs before sorting; <code>validate_query_rect()</code> rejects inverted or non-finite query rectangles.</li>
  <li><strong>Structural Ordering:</strong> <code>_master</code> is strictly ordered by <code>(x, y, id)</code>, and every node covering <code>[l, r)</code> stores an exact permutation of <code>{{l, ..., r-1}}</code> sorted by <code>(y, x, id)</code>, maintained inductively by bottom-up adaptive Timsort merge.</li>
  <li><strong>Exact Canonical Decomposition:</strong> Any X-range <code>[lo, hi)</code> decomposes into disjoint canonical subtrees whose union equals <code>[lo, hi)</code>, ensuring every matching point is visited once and never missed or duplicated.</li>
</ol>

<h2>4. Time and Auxiliary-Space Complexity &amp; Justification</h2>
<table>
  <thead>
    <tr>
      <th>Structure</th>
      <th>Build Time</th>
      <th>Query Time (Unsorted)</th>
      <th>Query Time (Sorted IDs)</th>
      <th>Auxiliary Space</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>BruteForce</code></td>
      <td><em>O(n)</em> expected (set ID check)</td>
      <td>&Theta;(<em>n</em>)</td>
      <td>&Theta;(<em>n + k log k</em>)</td>
      <td><em>O(n)</em></td>
    </tr>
    <tr>
      <td><code>RangeTree2D</code></td>
      <td><em>O(n log n)</em></td>
      <td><em>O(log<sup>2</sup> n + k)</em></td>
      <td><em>O(log<sup>2</sup> n + k log k)</em></td>
      <td><em>O(n log n)</em></td>
    </tr>
  </tbody>
</table>
<p>
Because the map dataset is mostly static, the <em>O(n log n)</em> build cost of <code>RangeTree2D</code> is amortized over repeated queries. Merging already-sorted child runs via Python's adaptive Timsort avoids <em>O(n log<sup>2</sup> n)</em> construction, and storing 4-byte <code>array('i')</code> indices instead of duplicating <code>Point</code> objects keeps secondary-array buffers compact.
</p>

<h2>5. Experimental Setup, Hand-Worked Example, and Validation</h2>
<table>
  <thead>
    <tr><th>Component</th><th>Verified Specification (<code>results/env_info.txt</code>)</th></tr>
  </thead>
  <tbody>
    <tr><td>Operating System</td><td>{_env.get("Operating System", "macOS")}</td></tr>
    <tr><td>Processor</td><td>{_env.get("Processor", "Not available")}</td></tr>
    <tr><td>System RAM</td><td>{_env.get("System RAM", "Not available")}</td></tr>
    <tr><td>Runtime</td><td>{_env.get("Runtime", "Python 3")}</td></tr>
    <tr><td>Timing Clock</td><td><code>time.perf_counter()</code> (median of 3 fresh builds &amp; 3 query batches of 30 queries)</td></tr>
  </tbody>
</table>

<h3>5.1 Hand-Worked 9-Point Example &amp; Automated Tests (3,043 / 3,043 PASS)</h3>
<p>
A 9-point map (<code>Airport(0)</code> at <code>(1,1)</code>, <code>Hospital(1)</code> at <code>(2,3)</code>, <code>Library(2)</code> at <code>(4,5)</code>, <code>Park(3)</code> at <code>(6,7)</code>, <code>Station(4)</code> at <code>(6.1,5)</code>, <code>School(5)</code> at <code>(3.5,2)</code>, <code>Mall(6)</code> at <code>(3.5,7.5)</code>, <code>Bookstore(7)</code> at <code>(4,5)</code>, <code>Warehouse(8)</code> at <code>(-2,-3)</code>) was queried with <code>X[2, 6] &times; Y[2, 7]</code>. Both <code>BruteForce</code> and <code>RangeTree2D</code> returned exact expected IDs <code>{{1, 2, 3, 5, 7}}</code>. Across edge cases (including an interior empty region on the 9-point map), invalid inputs (including non-integer/boolean IDs), and 1,000 randomized duplicate-heavy trials, all <strong>3,043 / 3,043</strong> automated checks passed with <strong>0 failures</strong>. Additionally, <code>validate_benchmark_batch()</code> verified <code>RangeTree2D</code> against <code>BruteForce</code> on every benchmark dataset and query prior to timing.
</p>

<h2>6. Scaling Benchmark Results and Labelled Graphs</h2>
<table>
  <thead>
    <tr>
      <th class="num">N</th>
      <th>Structure</th>
      <th class="num">Build (ms)</th>
      <th class="num">Query (&mu;s)</th>
      <th class="num">Est. Memory (KB)</th>
      <th class="num">Avg Visits</th>
      <th class="num">Avg Comps</th>
      <th class="num">Avg k</th>
    </tr>
  </thead>
  <tbody>
{_scaling_rows_html()}
  </tbody>
</table>

<div class="figure">
  <img src="file://{os.path.join(FIG, 'query_time_vs_n.png')}" alt="Query Time vs N">
  <div class="caption">Figure 2: Median per-query time vs dataset size N (log-log scale). RangeTree2D is {_spd100:.1f}&times; faster at N = 100,000.</div>
</div>

<div class="figure">
  <img src="file://{os.path.join(FIG, 'memory_and_build.png')}" alt="Build Time and Memory vs N">
  <div class="caption">Figure 3: Index build time and estimated data-structure memory vs N.</div>
</div>

<h2>7. Scenario-Specific Analysis (N = 50,000)</h2>
<table>
  <thead>
    <tr>
      <th>Scenario</th>
      <th class="num">BruteForce (&mu;s)</th>
      <th class="num">RangeTree2D (&mu;s)</th>
      <th class="num">Speedup</th>
      <th class="num">Avg Visits</th>
      <th class="num">Avg k</th>
    </tr>
  </thead>
  <tbody>
{_scenario_rows_html()}
  </tbody>
</table>

<div class="figure">
  <img src="file://{os.path.join(FIG, 'scenario_comparison.png')}" alt="Scenario Comparison">
  <div class="caption">Figure 4: Scenario-specific query performance comparison at N = 50,000 (log scale).</div>
</div>

<h3>7.1 Break-Even &amp; Operation-Count Analysis</h3>
<p>
Because <code>RangeTree2D</code> pays an upfront <em>O(n log n)</em> build cost, we estimate the break-even query count <em>Q* = (Build<sub>RT</sub> &minus; Build<sub>BF</sub>) / (Query<sub>BF</sub> &minus; Query<sub>RT</sub>)</em> for this 1%-window uniform workload on this machine, assuming the measured build and per-query costs remain representative as queries accumulate:
</p>
<table>
  <thead>
    <tr>
      <th class="num">Dataset Size (N)</th>
      <th class="num">Extra Build Cost (&mu;s)</th>
      <th class="num">Savings / Query (&mu;s)</th>
      <th class="num">Est. Break-Even (Q*)</th>
      <th class="num">Visit Reduction Ratio</th>
    </tr>
  </thead>
  <tbody>
{_breakeven_rows_html()}
  </tbody>
</table>

<ul>
  <li><strong>Canonical Pruning &amp; Correlated Speedup:</strong> At <em>N = 100,000</em>, <code>RangeTree2D</code> visits <strong>{float(_rt100['avg_visits']):.2f} nodes</strong> on average vs 100,000 scans in <code>BruteForce</code>. The lower node-visit count and the <strong>{_spd100:.1f}&times;</strong> wall-clock speedup are correlated benchmark observations; actual runtime also reflects Python interpreter overhead, cache locality, and hardware behavior. (Note: <code>comparisons</code> records modeled coordinate/interval checks, including <code>4 * n</code> for <code>BruteForce</code> without short-circuit adjustment.)</li>
  <li><strong>Large-<em>k</em> Output Dominance:</strong> On the 25%-area query (<em>k = {_large_k:,.0f}</em>), sorting and reporting IDs (<em>O(k log k)</em>) dominates both algorithms (<code>{_large_rt:,.2f} &mu;s</code> vs <code>{_large_bf:,.2f} &mu;s</code>, <strong>{_large_bf / _large_rt:.2f}&times;</strong>).</li>
  <li><strong>Empty &amp; Collinear Cases:</strong> The interior empty-region query <code>[4500, 5500]<sup>2</sup></code> traverses <code>57.0</code> canonical nodes and finds empty Y-slices in <code>{_empty_rt:.2f} &mu;s</code> (<strong>{_empty_bf / _empty_rt:.1f}&times;</strong> faster than scanning); collinear X points remain balanced via <code>(x, y, id)</code> sorting.</li>
</ul>

<h2>8. Limitations, Updates Discussion, and Follow-Up Experiment</h2>
<ul>
  <li><strong>Updates:</strong> Static design; periodic full rebuilds take <code>{float(_rt100['build_ms']):.2f} ms</code> at <em>N = 100,000</em>, suitable for mostly static maps.</li>
  <li><strong>Estimated Memory &amp; Safeguards:</strong> <code>estimated_memory_bytes()</code> sums <code>sys.getsizeof</code> for retained containers, <code>_y_keys</code>, <code>Point</code> objects (including referenced <code>float</code>/<code>int</code> attributes), <code>Node</code> objects, and 4-byte <code>array('i')</code> buffers (excluding Python allocator metadata and OS process overhead). At <em>N = 100,000</em>, <code>RangeTree2D</code> reports <code>{_rt_mem100_kb:,.1f} KB</code> (~{_rt_mem100_mb:.1f} MB) vs <code>{_bf_mem100_mb:.1f} MB</code> for <code>BruteForce</code>. Very large datasets (<em>N &ge; 10<sup>7</sup></em>) require memory-budget safeguards.</li>
  <li><strong>Poor-Performance Case:</strong> When <em>k &approx; n</em> or only a single query is executed, preprocessing is not amortized (estimated break-even: <code>~{_qstar100}</code> queries at <em>N = 100,000</em>).</li>
  <li><strong>Follow-Up Experiment:</strong> Implement <strong>Fractional Cascading</strong> to reduce unsorted query time from <em>O(log<sup>2</sup> n + k)</em> to <em>O(log n + k)</em>.</li>
</ul>

<h2>9. Conclusion</h2>
<p>
<code>RangeTree2D</code> delivers a <strong>{_spd100:.1f}&times;</strong> query speedup at <em>N = 100,000</em> (1% window), <strong>{_slab_bf / _slab_rt:.1f}&times;</strong> on thin-slab queries, and <strong>{_empty_bf / _empty_rt:.1f}&times;</strong> on an interior empty query region while passing all <strong>3,043 / 3,043</strong> automated checks. For static maps with repeated queries and sufficient RAM, <code>RangeTree2D</code> is recommended; for very small datasets or one-off queries, <code>BruteForce</code> is simpler.
</p>

</body>
</html>
"""

html_path = "/tmp/case_study_189_report.html"
pdf_path = os.path.join(ROOT, "docs", "Case_Study_189_Report.pdf")
with open(html_path, "w") as f:
    f.write(html)

chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
subprocess.run([
    chrome,
    "--headless",
    "--disable-gpu",
    "--no-pdf-header-footer",
    f"--print-to-pdf={pdf_path}",
    f"file://{html_path}"
], check=True)
print("Generated Report PDF:", pdf_path)
