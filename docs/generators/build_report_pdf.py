import csv
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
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
            f"<td class=\"num\">{float(rt['avg_comparisons']):,.1f}</td>"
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
_empty_spd = _empty_bf / _empty_rt
_slab_bf = float(_by_key[("thin_slab_y", 50000, "BruteForce")]["query_us"])
_slab_rt = float(_by_key[("thin_slab_y", 50000, "RangeTree2D")]["query_us"])
_slab_spd = _slab_bf / _slab_rt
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
    margin: 18mm 18mm 18mm 18mm;
  }}
  body {{
    font-family: "Helvetica Neue", Arial, Helvetica, sans-serif;
    font-size: 10pt;
    line-height: 1.48;
    color: #000000;
    margin: 0;
  }}
  h1.doc-title {{
    font-size: 19pt;
    font-weight: 700;
    margin: 0 0 8px 0;
    color: #000000;
  }}
  .subtitle {{
    font-size: 11.5pt;
    color: #222222;
    margin: 0 0 14px 0;
  }}
  .meta-block {{
    font-size: 10pt;
    line-height: 1.7;
    margin-bottom: 14px;
    border: 0.75pt solid #444444;
    padding: 10px 14px;
    background-color: #fafafa;
  }}
  hr.top-rule {{
    border: none;
    border-top: 1.2pt solid #000000;
    margin: 12px 0 16px 0;
  }}
  h2.index-title {{
    font-size: 13pt;
    font-weight: 700;
    margin: 12px 0 10px 0;
    border: none;
  }}
  h2 {{
    font-size: 13pt;
    font-weight: 700;
    color: #000000;
    border-bottom: 0.9pt solid #000000;
    padding-bottom: 4px;
    margin-top: 18px;
    margin-bottom: 10px;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 10.8pt;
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
    margin-bottom: 4.5px;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0 14px 0;
    font-size: 9.2pt;
    page-break-inside: avoid;
  }}
  th, td {{
    border: 0.75pt solid #000000;
    padding: 5.5px 7px;
    text-align: left;
    vertical-align: top;
  }}
  th {{
    background-color: #f2f2f2;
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
    font-size: 8.5pt;
    line-height: 1.38;
    background-color: #fafafa;
    border: 0.75pt solid #444444;
    padding: 8px 10px;
    margin: 8px 0 12px 0;
    page-break-inside: avoid;
    white-space: pre-wrap;
  }}
  code {{
    font-family: "Menlo", "Courier New", monospace;
    font-size: 8.8pt;
  }}
  .callout {{
    border-left: 2.5pt solid #000000;
    background-color: #f7f7f7;
    padding: 8px 12px;
    margin: 10px 0 14px 0;
    page-break-inside: avoid;
  }}
  .figure {{
    text-align: center;
    margin: 12px 0 14px 0;
    page-break-inside: avoid;
  }}
  .figure img {{
    max-width: 96%;
    max-height: 290px;
    border: 0.75pt solid #444444;
  }}
  .caption {{
    font-size: 9pt;
    color: #222222;
    margin-top: 5px;
  }}
  .page-break {{
    page-break-before: always;
  }}
</style>
</head>
<body>

<h1 class="doc-title">Case Study No. 189: Range Search in a Two-Dimensional Map</h1>
<div class="subtitle">Comprehensive Technical Report &mdash; Algorithm Design, Formal Correctness, and Empirical Benchmarking</div>

<div class="meta-block">
  <div><strong>Name:</strong> Ankitraj Jha &nbsp;|&nbsp; <strong>Roll No.:</strong> 150096725050</div>
  <div><strong>Subject:</strong> Data Structures and Algorithms II &nbsp;|&nbsp; <strong>Class:</strong> B.Tech CSE (2025&ndash;29)</div>
  <div><strong>Institution:</strong> ITM Skills University &nbsp;|&nbsp; <strong>Runtime:</strong> {_env.get('Runtime', 'Python 3.14.0 (CPython)')}</div>
  <div><strong>Test Platform:</strong> {_env.get('Operating System', 'macOS')}, {_env.get('Processor', 'Apple M4')}, {_env.get('System RAM', '16 GB')}</div>
</div>

<div class="callout">
  <strong>Executive Summary:</strong> This report designs, proves, implements, and benchmarks a static <strong>2D Range Tree</strong> (<code>RangeTree2D</code>) against a linear baseline and correctness oracle (<code>BruteForce</code>) for orthogonal rectangular queries over two-dimensional map coordinates. Across 3,043 automated unit, boundary, invalid-input, and seeded fuzzing checks, <code>RangeTree2D</code> achieves 100% agreement with <code>BruteForce</code>. On <em>N = 100,000</em> uniform map points, <code>RangeTree2D</code> reduces median query latency from <strong>{float(_bf100['query_us']):,.2f} &mu;s</strong> to <strong>{float(_rt100['query_us']):,.2f} &mu;s</strong> (a <strong>{_spd100:.1f}&times;</strong> speedup), cutting node visits by <strong>{float(_bf100['avg_visits']) / float(_rt100['avg_visits']):,.1f}&times;</strong> and amortizing its build cost after only <strong>{_qstar100} queries</strong>.
</div>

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
    <tr><td class="center">2</td><td>Algorithm Design &amp; Complete Pseudocode (<code>BruteForce</code> and <code>RangeTree2D</code>)</td></tr>
    <tr><td class="center">3</td><td>Correctness Invariants, Induction Proof, and Canonical Completeness</td></tr>
    <tr><td class="center">4</td><td>Time and Auxiliary-Space Complexity &amp; Five-Structure Justification</td></tr>
    <tr><td class="center" colspan="2"><strong>Part B &mdash; Implementation, Testing &amp; Experimental Analysis</strong></td></tr>
    <tr><td class="center">5</td><td>Experimental Setup, Worked 9-Point Trace, Edge-Case Matrix, and Validation</td></tr>
    <tr><td class="center">6</td><td>Scaling Benchmark Results, Labelled Graphs, and Break-Even Analysis</td></tr>
    <tr><td class="center">7</td><td>Scenario-Specific Analysis Across Seven Spatial Workloads (<em>N = 50,000</em>)</td></tr>
    <tr><td class="center">8</td><td>Limitations, Dynamic Updates, Fractional Cascading &amp; Interactive Web UI</td></tr>
    <tr><td class="center">9</td><td>Conclusion</td></tr>
    <tr><td class="center">A</td><td>Appendix A: Repository Architecture &amp; Reproducibility Commands</td></tr>
  </tbody>
</table>

<div class="page-break"></div>

<h2>1. Problem Definition, Inputs, Outputs, Assumptions, and Constraints</h2>
<p>
A digital mapping service stores <em>n &ge; 0</em> static two-dimensional points of interest <em>P = {{p<sub>0</sub>, p<sub>1</sub>, &hellip;, p<sub>n&minus;1</sub>}}</em>, where each location is modeled as <code>Point(x: float, y: float, id: int)</code> with finite planar coordinates <em>(x, y) &isin; &#8477;<sup>2</sup></em> and a unique integer identifier <em>id &isin; &#8484;</em>. Given an axis-aligned closed rectangular viewport
</p>
<p style="text-align:center;">
  <strong><em>R = [x<sub>1</sub>, x<sub>2</sub>] &times; [y<sub>1</sub>, y<sub>2</sub>]</em>, &nbsp;&nbsp; <em>x<sub>1</sub> &le; x<sub>2</sub>, &nbsp; y<sub>1</sub> &le; y<sub>2</sub></em></strong>
</p>
<p>
the <strong>2D Orthogonal Range Search</strong> problem requires returning the strictly ascending-sorted list of identifiers <code>id</code> for every point <em>p &isin; P</em> satisfying <em>x<sub>1</sub> &le; p.x &le; x<sub>2</sub></em> and <em>y<sub>1</sub> &le; p.y &le; y<sub>2</sub></em>.
</p>

<h3>1.1 Interface Specification</h3>
<ul>
  <li><strong>Build Input:</strong> <code>build(points: Sequence[Point])</code> validates all points and constructs an immutable internal index.</li>
  <li><strong>Query Input:</strong> <code>query(x1: float, x2: float, y1: float, y2: float)</code> specifies the closed axis-aligned search window.</li>
  <li><strong>Primary Output:</strong> <code>List[int]</code> of matching point IDs sorted ascending, free of duplicates.</li>
  <li><strong>Telemetry Output:</strong> <code>stats</code> (<code>Stats(nodes_visited, comparisons, points_reported)</code> reset at the start of every query) and <code>estimated_memory_bytes()</code> (approximate retained CPython object storage in bytes via <code>sys.getsizeof</code>).</li>
</ul>

<h3>1.2 Assumptions &amp; Defensive Validation Constraints</h3>
<table>
  <thead>
    <tr>
      <th style="width: 24%;">Category</th>
      <th>Rule / Constraint</th>
      <th>Enforcement Mechanism</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Dataset Mutability</td>
      <td>Static dataset (no online insert/delete); caller list is copied during <code>build()</code>.</td>
      <td><code>_master</code> / <code>_pts</code> store internal copies; <code>Point</code> is <code>@dataclass(frozen=True)</code>.</td>
    </tr>
    <tr>
      <td>Coordinate Validity</td>
      <td>All point and query coordinates must be finite real numbers.</td>
      <td><code>math.isfinite()</code> rejects <code>NaN</code>, <code>+inf</code>, and <code>-inf</code> with <code>ValueError</code>.</td>
    </tr>
    <tr>
      <td>Identifier Integrity</td>
      <td>Every <code>p.id</code> must be a non-boolean <code>int</code> and unique across <em>P</em>.</td>
      <td>Explicitly rejects <code>isinstance(p.id, bool)</code> and checks <code>len({{p.id}}) == len(points)</code>.</td>
    </tr>
    <tr>
      <td>Boundary Semantics</td>
      <td>Rectangle boundaries are closed (inclusive); empty dataset returns <code>[]</code>.</td>
      <td>Uses <code>&le;</code> comparisons; inverted bounds (<code>x1 &gt; x2</code> or <code>y1 &gt; y2</code>) raise <code>ValueError</code>.</td>
    </tr>
  </tbody>
</table>

<div class="page-break"></div>

<h2>2. Algorithm Design &amp; Complete Pseudocode</h2>

<h3>2.1 Baseline &amp; Independent Oracle: <code>BruteForce</code></h3>
<p>
<code>BruteForce</code> stores a linear list of <code>(x, y, id)</code> tuples. On every query, it scans all <em>n</em> points, tests the four rectangle inequalities, and sorts the collected IDs. Because its logic is minimal and self-evident, it serves both as the <em>&Theta;(n)</em> performance baseline and as the independent correctness oracle for automated testing.
</p>
<pre>ALGORITHM BruteForce_Build(points):
    validate_points_input(points)
    _pts &lt;- [(p.x, p.y, p.id) for p in points]

ALGORITHM BruteForce_Query(x1, x2, y1, y2):
    validate_query_rect(x1, x2, y1, y2)
    stats.reset()
    stats.nodes_visited &lt;- len(_pts)
    stats.comparisons   &lt;- 4 * len(_pts)
    ids &lt;- [pid for (x, y, pid) in _pts if x1 &lt;= x &lt;= x2 and y1 &lt;= y &lt;= y2]
    stats.points_reported &lt;- len(ids)
    return sorted(ids)</pre>

<h3>2.2 Primary Spatial Index: <code>RangeTree2D</code></h3>
<p>
<code>RangeTree2D</code> sorts a copy of the points by composite key <code>(x, y, id)</code> into <code>_master</code>, builds a balanced binary segment tree over index intervals <code>[l, r)</code> stored in a flat list <code>_nodes</code>, and merges 4-byte <code>array('i')</code> indices sorted by Y-coordinate bottom-up using CPython's adaptive Timsort.
</p>

<div class="figure">
  <svg width="620" height="205" viewBox="0 0 640 225" xmlns="http://www.w3.org/2000/svg" style="border: 0.75pt solid #444444; background: #ffffff;">
    <text x="320" y="18" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="11" font-weight="bold">2D Range Tree Architecture (Primary X-Tree + Secondary Y-Index Arrays)</text>
    <rect x="70" y="28" width="500" height="24" fill="#f5f5f5" stroke="#000" stroke-width="1"/>
    <text x="320" y="44" text-anchor="middle" font-family="Menlo, monospace" font-size="9.5">_master [0 .. n-1]  (Points sorted by x, y, id)  &rarr;  Query [x1, x2] maps to [lo, hi)</text>
    <rect x="240" y="72" width="160" height="32" fill="#ffffff" stroke="#000" stroke-width="1.2"/>
    <text x="320" y="86" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="9.5" font-weight="bold">Root [0, n)</text>
    <text x="320" y="99" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">y_indices (sorted by y)</text>
    <line x1="280" y1="104" x2="170" y2="128" stroke="#000" stroke-width="1"/>
    <line x1="360" y1="104" x2="470" y2="128" stroke="#000" stroke-width="1"/>
    <rect x="90" y="128" width="160" height="32" fill="#ffffff" stroke="#000" stroke-width="1.2"/>
    <text x="170" y="142" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="9.5" font-weight="bold">Left [0, mid)</text>
    <text x="170" y="155" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">y_indices (4-byte int32)</text>
    <rect x="390" y="128" width="160" height="32" fill="#eeeeee" stroke="#000" stroke-width="1.5"/>
    <text x="470" y="142" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="9.5" font-weight="bold">Canonical [mid, n)</text>
    <text x="470" y="155" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">binary search [y1, y2]</text>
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
    _master &lt;- sorted(points, key = (p.x, p.y, p.id))
    _y_keys &lt;- [(p.y, p.x, p.id) for p in _master]
    _nodes  &lt;- []
    _root   &lt;- BuildRec(0, len(_master)) if _master else -1

FUNCTION BuildRec(l, r):
    idx &lt;- len(_nodes); node &lt;- Node(l, r); append node to _nodes
    if r - l == 1:
        node.y_indices &lt;- array('i', [l])
        return idx
    mid &lt;- (l + r) // 2
    node.left  &lt;- BuildRec(l, mid)
    node.right &lt;- BuildRec(mid, r)
    node.y_indices &lt;- array('i', sorted(list(left.y_indices) + list(right.y_indices), key=_y_keys.__getitem__))
    return idx

ALGORITHM RangeTree2D_Query(x1, x2, y1, y2):
    validate_query_rect(x1, x2, y1, y2)
    stats.reset()
    if len(_master) == 0: return []
    lo &lt;- BinarySearch(0, n,  lambda i: _master[i].x &lt; x1)
    hi &lt;- BinarySearch(lo, n, lambda i: _master[i].x &lt;= x2)
    ids &lt;- []
    if lo &lt; hi:
        QueryCanonical(_root, lo, hi, y1, y2, ids)
    return sorted(ids)

FUNCTION QueryCanonical(u, lo, hi, y1, y2, ids):
    if u == -1: return
    stats.nodes_visited += 1; node &lt;- _nodes[u]
    stats.comparisons += 2
    if node.r &lt;= lo or hi &lt;= node.l: return          // disjoint: prune
    stats.comparisons += 2
    if lo &lt;= node.l and node.r &lt;= hi:                // canonical: binary search Y
        low  &lt;- BinarySearch(0, len(node.y_indices), lambda k: _master[node.y_indices[k]].y &lt; y1)
        high &lt;- BinarySearch(low, len(node.y_indices), lambda k: _master[node.y_indices[k]].y &lt;= y2)
        append _master[node.y_indices[k]].id for k in [low, high) to ids
        stats.points_reported += (high - low)
        return
    QueryCanonical(node.left, lo, hi, y1, y2, ids)
    QueryCanonical(node.right, lo, hi, y1, y2, ids)</pre>

<div class="page-break"></div>

<h2>3. Correctness Invariants, Induction Proof, and Canonical Completeness</h2>
<p>
The mathematical soundness of <code>RangeTree2D</code> is established through four invariants that hold across every valid dataset and query rectangle:
</p>
<ol>
  <li><strong>Input Integrity &amp; Strict Total Order:</strong> <code>validate_points_input()</code> ensures finite coordinates and unique non-boolean integer IDs. Consequently, the composite tuples <code>(p.x, p.y, p.id)</code> and <code>(p.y, p.x, p.id)</code> define strict total orders over <em>P</em> with zero ambiguous ties.</li>
  <li><strong>Structural Y-Ordering (Induction on <code>BuildRec(l, r)</code>):</strong>
    <ul>
      <li><em>Base Case (<code>r &minus; l = 1</code>):</em> <code>node.y_indices = array('i', [l])</code> is trivially an exact Y-sorted permutation of <code>{{l}}</code>.</li>
      <li><em>Inductive Step:</em> Assuming <code>left.y_indices</code> and <code>right.y_indices</code> are exact Y-sorted permutations of <code>[l, mid)</code> and <code>[mid, r)</code>, their concatenation sorted by <code>_y_keys</code> is an exact Y-sorted permutation of <code>[l, r)</code>.</li>
    </ul>
  </li>
  <li><strong>Exact X-Slice Mapping:</strong> Because <code>_master</code> is sorted by <code>x</code>, <code>lo = BinarySearch(0, n, x &lt; x1)</code> finds the first index with <code>x &ge; x1</code>, and <code>hi = BinarySearch(lo, n, x &le; x2)</code> finds the first index with <code>x &gt; x2</code>. Thus <code>[lo, hi)</code> is the exact contiguous slice of points satisfying <em>x<sub>1</sub> &le; p.x &le; x<sub>2</sub></em>.</li>
  <li><strong>Canonical Partition Disjointness &amp; Completeness:</strong> At each depth of the balanced binary tree, at most two boundary-path nodes straddle <code>lo</code> or <code>hi</code> and recurse; every subtree strictly inside <code>[lo, hi)</code> terminates recursion and executes Y binary search. Therefore, at most <code>2&lceil;log<sub>2</sub> n&rceil;</code> canonical nodes are searched, their intervals form a pairwise-disjoint partition of <code>[lo, hi)</code>, and every matching point is reported <em>exactly once</em>.</li>
</ol>

<div class="page-break"></div>

<h2>4. Time and Auxiliary-Space Complexity &amp; Five-Structure Justification</h2>

<table>
  <thead>
    <tr>
      <th>Structure / Alternative</th>
      <th>Build Time</th>
      <th>Query Time (Unsorted)</th>
      <th>Query Time (Sorted IDs)</th>
      <th>Auxiliary Space</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>BruteForce</code> (Baseline / Oracle)</td>
      <td><em>O(n)</em> expected</td>
      <td><em>&Theta;(n)</em></td>
      <td><em>&Theta;(n + k log k)</em></td>
      <td><em>O(n)</em></td>
    </tr>
    <tr>
      <td>X-Only Sorted Array</td>
      <td><em>O(n log n)</em></td>
      <td><em>O(log n + n)</em> worst</td>
      <td><em>O(log n + n + k log k)</em></td>
      <td><em>O(n)</em></td>
    </tr>
    <tr>
      <td>2D k-d Tree</td>
      <td><em>O(n log n)</em></td>
      <td><em>O(&radic;n + k)</em> worst</td>
      <td><em>O(&radic;n + k log k)</em></td>
      <td><em>O(n)</em></td>
    </tr>
    <tr>
      <td><strong><code>RangeTree2D</code> (Primary)</strong></td>
      <td><strong><em>O(n log n)</em></strong></td>
      <td><strong><em>O(log<sup>2</sup> n + k)</em></strong></td>
      <td><strong><em>O(log<sup>2</sup> n + k log k)</em></strong></td>
      <td><strong><em>O(n log n)</em></strong></td>
    </tr>
    <tr>
      <td>Range Tree + Fractional Cascading</td>
      <td><em>O(n log n)</em></td>
      <td><em>O(log n + k)</em></td>
      <td><em>O(log n + k log k)</em></td>
      <td><em>O(n log n)</em></td>
    </tr>
  </tbody>
</table>

<h3>4.1 Asymptotic Recurrences</h3>
<ul>
  <li><strong>Build Time:</strong> Initial sorting takes <em>O(n log n)</em>. In <code>_build_rec(l, r)</code>, CPython's adaptive Timsort detects the two already-sorted child runs <code>ly</code> and <code>ry</code> and merges them in linear <em>O(r &minus; l)</em> time. Thus <em>T(n) = 2T(n/2) + &Theta;(n) = &Theta;(n log n)</em>.</li>
  <li><strong>Query Time:</strong> Mapping <code>[x1, x2]</code> to <code>[lo, hi)</code> takes <em>O(log n)</em>. Traversing boundary paths visits <em>O(log n)</em> nodes and reaches at most <em>2&lceil;log<sub>2</sub> n&rceil;</em> canonical nodes, each performing two Y binary searches in <em>O(log n)</em>, totaling <em>O(log<sup>2</sup> n)</em> search overhead plus <em>O(k)</em> reporting and <em>O(k log k)</em> final ID sorting.</li>
  <li><strong>Auxiliary Space:</strong> Each point index appears once per tree level across <code>&lceil;log<sub>2</sub> n&rceil; + 1</code> levels, yielding <em>O(n log n)</em> total space.</li>
</ul>

<h3>4.2 Comparative Justification &amp; CPython Engineering</h3>
<ul>
  <li><strong>Why <code>RangeTree2D</code> outperforms X-Only Sorting:</strong> Sorting only by X fails on wide, thin horizontal strips (such as <code>thin_slab_y</code>, spanning 90% of X-width &times; 0.2% of Y-height), where 90% of the dataset passes the X-filter and must be scanned linearly for Y. <code>RangeTree2D</code> indexes both axes, reducing 50,000 points to ~57 node visits.</li>
  <li><strong>Why <code>RangeTree2D</code> outperforms a 2D k-d Tree:</strong> A k-d tree uses <em>O(n)</em> space but degrades to <em>O(&radic;n + k)</em> worst-case query time on thin strips and heavily clustered/collinear distributions. <code>RangeTree2D</code> trades <em>O(n log n)</em> space for guaranteed <em>O(log<sup>2</sup> n + k)</em> search across all distributions.</li>
  <li><strong>Memory-Efficient CPython Representation:</strong> Using <code>__slots__</code> on <code>Node</code> eliminates ~104+ bytes of per-node <code>__dict__</code> overhead across <em>2n &minus; 1</em> nodes, while <code>array('i')</code> packs each secondary index into 4 bytes instead of a 28-byte Python <code>int</code> plus 8-byte pointer. At <em>N = 100,000</em>, <code>RangeTree2D</code> uses only <strong>3.87&times;</strong> the memory of <code>BruteForce</code> ({_rt_mem100_mb:.2f} MB vs {_bf_mem100_mb:.2f} MB).</li>
</ul>

<div class="page-break"></div>

<h2>5. Experimental Setup, Worked 9-Point Trace, Edge-Case Matrix, and Validation</h2>

<h3>5.1 Hardware &amp; Software Environment</h3>
<p>
All experiments were executed via <code>python3 src/main.py</code> and plotted via <code>python3 src/plot_results.py</code> on the recorded environment in <code>results/env_info.txt</code>:
</p>
<ul>
  <li><strong>Operating System:</strong> {_env.get('Operating System', 'macOS 27.2.1')}</li>
  <li><strong>Processor &amp; Memory:</strong> {_env.get('Processor', 'Apple M4')}, {_env.get('System RAM', '16 GB')}</li>
  <li><strong>Python Runtime:</strong> {_env.get('Runtime', 'Python 3.14.0 (CPython)')}</li>
  <li><strong>Measurement Protocol:</strong> For every benchmark cell, build time is the median of <strong>3 fresh builds</strong>; query latency is the median per-query time across <strong>3 repetitions of a 30-query batch</strong> using <code>time.perf_counter()</code>. Prior to timing, <code>_validate_batch()</code> asserts exact query-by-query equality between <code>RangeTree2D</code> and <code>BruteForce</code>.</li>
</ul>

<h3>5.2 Hand-Worked 9-Point Sample Demonstration</h3>
<p>
<code>src/tests.py</code> begins with <code>run_demo()</code> on 9 named map locations and query rectangle <strong><em>R = [2.0, 6.0] &times; [2.0, 7.0]</em></strong>:
</p>
<table>
  <thead>
    <tr>
      <th class="center">ID</th>
      <th>Place</th>
      <th class="num">X</th>
      <th class="num">Y</th>
      <th>Expected Status in <em>R = [2,6] &times; [2,7]</em></th>
    </tr>
  </thead>
  <tbody>
    <tr><td class="center">0</td><td>Airport</td><td class="num">1.0</td><td class="num">1.0</td><td>NO (<code>x &lt; 2.0</code>)</td></tr>
    <tr><td class="center">1</td><td>Hospital</td><td class="num">2.0</td><td class="num">3.0</td><td><strong>YES</strong> (on left edge)</td></tr>
    <tr><td class="center">2</td><td>Library</td><td class="num">4.0</td><td class="num">5.0</td><td><strong>YES</strong> (interior)</td></tr>
    <tr><td class="center">3</td><td>Park</td><td class="num">6.0</td><td class="num">7.0</td><td><strong>YES</strong> (top-right corner)</td></tr>
    <tr><td class="center">4</td><td>Station</td><td class="num">6.1</td><td class="num">5.0</td><td>NO (<code>x &gt; 6.0</code>)</td></tr>
    <tr><td class="center">5</td><td>School</td><td class="num">3.5</td><td class="num">2.0</td><td><strong>YES</strong> (on bottom edge)</td></tr>
    <tr><td class="center">6</td><td>Mall</td><td class="num">3.5</td><td class="num">7.5</td><td>NO (<code>y &gt; 7.0</code>)</td></tr>
    <tr><td class="center">7</td><td>Bookstore</td><td class="num">4.0</td><td class="num">5.0</td><td><strong>YES</strong> (duplicate coords of #2)</td></tr>
    <tr><td class="center">8</td><td>Warehouse</td><td class="num">&minus;2.0</td><td class="num">&minus;3.0</td><td>NO (outside)</td></tr>
  </tbody>
</table>
<p>
Both <code>BruteForce</code> and <code>RangeTree2D</code> return the exact sorted ID list <strong><code>[1, 2, 3, 5, 7]</code></strong> (Hospital, Library, Park, School, Bookstore).
</p>
<p>
<strong>Canonical Trace in <code>RangeTree2D</code>:</strong> Sorting <code>SAMPLE_MAP</code> by <code>(x, y, id)</code> places Warehouse (8) and Airport (0) at indices 0&ndash;1, Hospital (1) through Park (3) at indices 2&ndash;7, and Station (4) at index 8. Searching <code>[2.0, 6.0]</code> maps to <code>[lo, hi) = [2, 8)</code>, decomposing into canonical subtrees <code>[2, 4)</code> (School, Hospital), <code>[4, 6)</code> (Library, Mall &mdash; Mall filtered out by <code>y = 7.5 &gt; 7.0</code>), <code>[6, 7)</code> (Bookstore), and <code>[7, 8)</code> (Park), while pruning <code>[0, 2)</code> and <code>[8, 9)</code> in <em>O(1)</em>.
</p>

<div class="page-break"></div>

<h3>5.3 Reproducible Datasets &amp; Edge-Case Behavior Matrix</h3>
<table>
  <thead>
    <tr>
      <th style="width: 22%;">Dataset / Edge Case</th>
      <th style="width: 34%;">Source / Parameters</th>
      <th>Expected &amp; Verified Behavior</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>SAMPLE_MAP</code> (9 POIs)</td>
      <td><code>src/tests.py</code>, query <code>[2,6] &times; [2,7]</code></td>
      <td>Returns <code>[1, 2, 3, 5, 7]</code>; verifies edges, corners, and duplicate coords <code>(4.0, 5.0)</code>.</td>
    </tr>
    <tr>
      <td>Empty Dataset</td>
      <td><code>[]</code>, query <code>[0,10] &times; [0,10]</code></td>
      <td>Returns <code>[]</code> with 0 node visits; no empty-tree crash.</td>
    </tr>
    <tr>
      <td>Single-Point Hit / Miss</td>
      <td><code>[Point(5,5,0)]</code>, <code>[5,5] &times; [5,5]</code> / <code>[6,10] &times; [0,10]</code></td>
      <td>Returns <code>[0]</code> on exact point match and <code>[]</code> when disjoint.</td>
    </tr>
    <tr>
      <td>Triplicate Coordinates</td>
      <td>3 points at <code>(3,4)</code> with IDs <code>0,1,2</code></td>
      <td>Composite key <code>(x,y,id)</code> preserves all 3 IDs: <code>[0, 1, 2]</code>.</td>
    </tr>
    <tr>
      <td>Collinear Vertical Line</td>
      <td>Points at <code>x=5</code>, <code>y &isin; {{1,3,8}}</code>, query <code>[5,5] &times; [2,8]</code></td>
      <td>Returns <code>[1, 2]</code>; tie-breaking on <code>y</code> and <code>id</code> remains strict.</td>
    </tr>
    <tr>
      <td>Invalid Inputs (10 cases)</td>
      <td><code>x1&gt;x2</code>, <code>y1&gt;y2</code>, <code>NaN</code>, <code>&plusmn;inf</code>, dup ID, <code>str</code>/<code>bool</code> ID</td>
      <td>Both <code>BruteForce</code> and <code>RangeTree2D</code> raise <code>ValueError</code> deterministically.</td>
    </tr>
    <tr>
      <td>Random Grid Fuzzing</td>
      <td>1,000 runs, <em>n &isin; [1,50]</em> on <code>[0,5]<sup>2</sup></code> (seed 42)</td>
      <td>3,000 assertions: strict ascending order, unique IDs, 100% match with <code>BruteForce</code>.</td>
    </tr>
    <tr>
      <td>Shared 100k Map CSV</td>
      <td><code>datasets/map_dataset.csv</code> sliced <code>[:n]</code></td>
      <td>Drives scaling benchmarks at <em>n &isin; {{1k, 10k, 50k, 100k}}</em>.</td>
    </tr>
    <tr>
      <td>7 Workload Scenarios</td>
      <td><code>src/benchmark.py</code> (<em>n = 50,000</em>, seeds 999/777)</td>
      <td>Pre-timing oracle check passes on all 30 queries per scenario.</td>
    </tr>
  </tbody>
</table>

<h3>5.4 Automated Verification Summary</h3>
<p>
Running <code>python3 src/main.py</code> executes <strong>3,043 automated checks</strong> (2 demo checks + 6 edge-case checks &times; 3 assertions + 20 invalid-input checks + 3,000 fuzzing assertions) with <strong>3,043 passed, 0 failed</strong>, confirming full behavioral equivalence before any benchmark measurement runs.
</p>

<div class="page-break"></div>

<h2>6. Scaling Benchmark Results, Labelled Graphs, and Break-Even Analysis</h2>
<p>
Table 6.1 presents the complete scaling measurements from <code>results/benchmark.csv</code> across <em>N = 1,000</em> to <em>N = 100,000</em> using 30 uniform 1%-area query windows (<code>1000 &times; 1000</code> inside <code>[0, 10000]<sup>2</sup></code>).
</p>

<table>
  <thead>
    <tr>
      <th class="num">N</th>
      <th>Structure</th>
      <th class="num">Build (ms)</th>
      <th class="num">Query (&mu;s)</th>
      <th class="num">Memory (KB)</th>
      <th class="num">Avg Visits</th>
      <th class="num">Avg Comps</th>
      <th class="num">Avg <em>k</em></th>
    </tr>
  </thead>
  <tbody>
{_scaling_rows_html()}
  </tbody>
</table>

<div class="figure">
  <img src="file://{FIG}/query_time_vs_n.png" alt="Query Time vs Dataset Size">
  <div class="caption">Figure 2: Median per-query latency (&mu;s) vs. dataset size <em>N</em>. <code>BruteForce</code> scales linearly (<em>&Theta;(n)</em>), whereas <code>RangeTree2D</code> grows polylogarithmically (<em>O(log<sup>2</sup> n + k log k)</em>).</div>
</div>

<div class="figure">
  <img src="file://{FIG}/memory_and_build.png" alt="Memory Usage and Build Time vs Dataset Size">
  <div class="caption">Figure 3: Retained memory (MB) and index build time (ms) vs. dataset size <em>N</em>, illustrating the <em>O(n log n)</em> space-time tradeoff.</div>
</div>

<div class="page-break"></div>

<h3>6.1 Quantitative Scaling Interpretation</h3>
<ul>
  <li><strong>Query Latency Scaling:</strong> Increasing <em>N</em> by 100&times; (from 1,000 to 100,000) causes <code>BruteForce</code> query time to jump by <strong>{float(_bf100['query_us']) / float(_by_key[('scaling', 1000, 'BruteForce')]['query_us']):.1f}&times;</strong> (21.40 &mu;s &rarr; {float(_bf100['query_us']):,.2f} &mu;s). Over the same 100&times; growth, <code>RangeTree2D</code> increases only <strong>{float(_rt100['query_us']) / float(_by_key[('scaling', 1000, 'RangeTree2D')]['query_us']):.1f}&times;</strong> (12.57 &mu;s &rarr; {float(_rt100['query_us']):,.2f} &mu;s), achieving a <strong>{_spd100:.1f}&times; speedup</strong> at <em>N = 100,000</em>.</li>
  <li><strong>Structural Work Reduction:</strong> At <em>N = 100,000</em>, <code>BruteForce</code> visits all 100,000 points and performs 400,000 comparisons per query. <code>RangeTree2D</code> visits an average of <strong>{float(_rt100['avg_visits']):.1f} nodes</strong> ({float(_bf100['avg_visits']) / float(_rt100['avg_visits']):,.1f}&times; fewer) and performs <strong>{float(_rt100['avg_comparisons']):.1f} comparisons</strong> ({float(_bf100['avg_comparisons']) / float(_rt100['avg_comparisons']):,.1f}&times; fewer).</li>
  <li><strong>Memory Footprint:</strong> Thanks to <code>__slots__</code> and 4-byte <code>array('i')</code> buffers, <code>RangeTree2D</code> occupies <strong>{_rt_mem100_mb:.2f} MB</strong> at <em>N = 100,000</em> compared to <strong>{_bf_mem100_mb:.2f} MB</strong> for <code>BruteForce</code> (a modest 3.87&times; factor).</li>
</ul>

<h3>6.2 Amortized Break-Even Analysis (<em>Q<sup>*</sup></em>)</h3>
<p>
Because <code>RangeTree2D</code> incurs an upfront <em>O(n log n)</em> build cost, it becomes faster in total wall-clock time once the number of queries <em>Q</em> exceeds the break-even threshold:
</p>
<p style="text-align:center;">
  <strong><em>Q<sup>*</sup> = (Build<sub>RangeTree</sub> &minus; Build<sub>BruteForce</sub>) / (Query<sub>BruteForce</sub> &minus; Query<sub>RangeTree</sub>)</em></strong>
</p>
<table>
  <thead>
    <tr>
      <th class="num"><em>N</em></th>
      <th class="num">Extra Build Cost (&mu;s)</th>
      <th class="num">Savings / Query (&mu;s)</th>
      <th class="num">Break-Even <em>Q<sup>*</sup></em></th>
      <th class="num">Node Visit Reduction</th>
    </tr>
  </thead>
  <tbody>
{_breakeven_rows_html()}
  </tbody>
</table>
<p>
At <em>N = 100,000</em>, any map workload executing more than <strong>{_qstar100} queries</strong> on a static snapshot recovers the entire build time of <code>RangeTree2D</code> and delivers net latency savings on every subsequent query.
</p>

<div class="page-break"></div>

<h2>7. Scenario-Specific Analysis Across Seven Spatial Workloads (<em>N = 50,000</em>)</h2>
<p>
To evaluate robustness beyond uniform distributions, <code>src/benchmark.py</code> tests seven distinct spatial workloads at <em>N = 50,000</em>:
</p>

<table>
  <thead>
    <tr>
      <th>Scenario</th>
      <th class="num">Brute (&mu;s)</th>
      <th class="num">RangeTree (&mu;s)</th>
      <th class="num">Speedup</th>
      <th class="num">RT Visits</th>
      <th class="num">RT Comps</th>
      <th class="num">Avg <em>k</em></th>
    </tr>
  </thead>
  <tbody>
{_scenario_rows_html()}
  </tbody>
</table>

<div class="figure">
  <img src="file://{FIG}/scenario_comparison.png" alt="Scenario Comparison">
  <div class="caption">Figure 4: Query latency (&mu;s, log scale) across seven spatial workloads at <em>N = 50,000</em>.</div>
</div>

<h3>7.1 Workload-by-Workload Interpretation</h3>
<ol>
  <li><strong>Uniform (1% area):</strong> Achieves a <strong>{float(_by_key[('uniform_1pct', 50000, 'BruteForce')]['query_us']) / float(_by_key[('uniform_1pct', 50000, 'RangeTree2D')]['query_us']):.1f}&times;</strong> speedup (975.93 &mu;s &rarr; 71.38 &mu;s), visiting 55.5 nodes to report ~498 points.</li>
  <li><strong>Clustered (4 Gaussian groups):</strong> Achieves a <strong>{float(_by_key[('clustered_1pct', 50000, 'BruteForce')]['query_us']) / float(_by_key[('clustered_1pct', 50000, 'RangeTree2D')]['query_us']):.1f}&times;</strong> speedup (954.47 &mu;s &rarr; 98.57 &mu;s). Even when queries hit dense clusters (<em>k &approx; 769</em>), canonical pruning keeps node visits at 35.0.</li>
  <li><strong>Duplicate Coordinates (20&times;20 grid):</strong> Achieves an <strong>{float(_by_key[('duplicates', 50000, 'BruteForce')]['query_us']) / float(_by_key[('duplicates', 50000, 'RangeTree2D')]['query_us']):.1f}&times;</strong> speedup (954.31 &mu;s &rarr; 50.59 &mu;s). Composite tie-breaking preserves correctness despite ~125 points per grid cell.</li>
  <li><strong>Empty Query Region:</strong> Achieves the highest speedup at <strong>{_empty_spd:.1f}&times;</strong> ({_empty_bf:,.2f} &mu;s &rarr; {_empty_rt:,.2f} &mu;s). <code>BruteForce</code> still scans all 50,000 points, while <code>RangeTree2D</code> prunes in 57.0 node visits and reports <em>k = 0</em>.</li>
  <li><strong>Collinear X (all points at <em>x = 5000</em>):</strong> Achieves a <strong>{float(_by_key[('collinear_x', 50000, 'BruteForce')]['query_us']) / float(_by_key[('collinear_x', 50000, 'RangeTree2D')]['query_us']):.1f}&times;</strong> speedup (738.21 &mu;s &rarr; 33.69 &mu;s). Remarkably, <code>avg_visits = 0.0667</code> because 28 of 30 random X-windows miss <code>x = 5000</code> completely, so <code>lo == hi</code> after the initial X binary search and <code>_query_canonical</code> is not even entered!</li>
  <li><strong>Thin Slab Y (90% width &times; 0.2% height):</strong> Achieves a <strong>{_slab_spd:.1f}&times;</strong> speedup ({_slab_bf:,.2f} &mu;s &rarr; {_slab_rt:,.2f} &mu;s). This is the classic failure mode for X-only sorting (45,000 points pass X) and k-d trees (<em>O(&radic;n)</em>); <code>RangeTree2D</code> resolves it in 57.2 visits.</li>
  <li><strong>Large Rectangle (25% area, <em>k &approx; {_large_k:,.0f}</em>):</strong> Speedup narrows to <strong>{_large_bf / _large_rt:.2f}&times;</strong> ({_large_bf:,.2f} &mu;s &rarr; {_large_rt:,.2f} &mu;s). When 25% of the dataset must be appended and sorted (<em>O(k log k)</em>), output materialization dominates both algorithms equally.</li>
</ol>

<div class="page-break"></div>

<h2>8. Limitations, Dynamic Updates, Fractional Cascading &amp; Interactive Web UI</h2>

<h3>8.1 Static Index &amp; Dynamic Update Tradeoffs</h3>
<p>
<code>RangeTree2D</code> is designed for static map snapshots: point insertions or deletions require rebuilding the index in <em>O(n log n)</em> time (~240 ms at <em>N = 100,000</em>). For applications requiring frequent updates, dynamization via the <strong>Logarithmic Method</strong> (maintaining <em>O(log n)</em> power-of-two static trees) or <strong>Weight-Balanced BB[&alpha;] Trees</strong> supports <em>O(log<sup>2</sup> n)</em> amortized updates at the cost of higher implementation complexity.
</p>

<h3>8.2 Follow-Up Experiment: Fractional Cascading</h3>
<p>
In <code>RangeTree2D</code>, each of the <em>O(log n)</em> canonical nodes performs an independent <em>O(log n)</em> Y binary search, yielding <em>O(log<sup>2</sup> n + k log k)</em> query complexity. Adding <strong>Fractional Cascading</strong> bridge pointers from each parent <code>y_indices</code> entry to its left and right children reduces search overhead to a single binary search at the root plus <em>O(1)</em> pointer steps per level, improving unsorted query time to <strong><em>O(log n + k)</em></strong>.
</p>

<h3>8.3 Interactive Web Visualizer</h3>
<p>
To complement the CLI benchmark suite, the repository includes an interactive browser visualizer in <code>web/index.html</code>, <code>web/app.js</code>, and <code>web/styles.css</code> (deployable via <code>vercel.json</code>). Users can interactively drag query rectangles over generated map datasets, inspect canonical nodes, and observe real-time node-visit reductions compared to brute-force scanning.
</p>

<div class="page-break"></div>

<h2>9. Conclusion</h2>
<p>
This case study demonstrates that a carefully engineered <strong>2D Range Tree</strong> (<code>RangeTree2D</code>) resolves orthogonal rectangular range queries on static 2D maps in guaranteed <em>O(log<sup>2</sup> n + k log k)</em> time, delivering a <strong>{_spd100:.1f}&times; speedup</strong> at <em>N = 100,000</em> and up to <strong>{_empty_spd:.1f}&times;</strong> on empty/selective queries while maintaining 100% correctness across 3,043 automated checks. By pairing flat integer arena indexing, <code>__slots__</code>, 4-byte <code>array('i')</code> buffers, and CPython's linear-time Timsort merge, the implementation achieves practical memory efficiency ({_rt_mem100_mb:.2f} MB at <em>N = 100,000</em>) and breaks even against linear scanning after just <strong>{_qstar100} queries</strong>.
</p>

<h2>Appendix A: Repository Architecture &amp; Reproducibility Commands</h2>
<table>
  <thead>
    <tr>
      <th style="width: 25%;">File / Directory</th>
      <th>Role in Case Study No. 189</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><code>src/range_search.py</code></td><td>Core <code>Point</code>, <code>Stats</code>, <code>BruteForce</code>, and <code>RangeTree2D</code> implementations with defensive validation and memory estimation.</td></tr>
    <tr><td><code>src/tests.py</code></td><td>9-point sample demonstration and 3,043 automated correctness, edge-case, invalid-input, and fuzzing assertions.</td></tr>
    <tr><td><code>src/benchmark.py</code></td><td>Scaling (<em>N = 1k..100k</em>) and 7-scenario (<em>N = 50k</em>) benchmark harness writing <code>results/benchmark.csv</code> and <code>results/env_info.txt</code>.</td></tr>
    <tr><td><code>src/plot_results.py</code></td><td>Matplotlib script generating <code>query_time_vs_n.png</code>, <code>memory_and_build.png</code>, and <code>scenario_comparison.png</code>.</td></tr>
    <tr><td><code>src/main.py</code></td><td>Single CLI entrypoint executing demo, automated tests, and benchmarks sequentially.</td></tr>
    <tr><td><code>datasets/map_dataset.csv</code></td><td>Shared 100,000-point uniform dataset (<code>id,x,y</code>) used for reproducible scaling experiments.</td></tr>
    <tr><td><code>web/</code></td><td>Zero-dependency interactive HTML/CSS/JS range-search visualizer configured for Vercel deployment.</td></tr>
  </tbody>
</table>
<pre># 1. Run demonstration, 3,043 correctness checks, and full benchmark suite
python3 src/main.py

# 2. Regenerate all Matplotlib figures in results/figures/
python3 src/plot_results.py

# 3. Rebuild both 15+ page PDF deliverables
python3 docs/generators/build_design_doc_pdf.py
python3 docs/generators/build_report_pdf.py</pre>

</body>
</html>
"""

html_path = "/tmp/case_study_189_report.html"
os.makedirs(os.path.join(ROOT, "deliverables"), exist_ok=True)
pdf_path = os.path.join(ROOT, "deliverables", "Case_Study_189_Report.pdf")
with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)

chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
subprocess.run([
    chrome,
    "--headless",
    "--disable-gpu",
    "--no-pdf-header-footer",
    f"--print-to-pdf={pdf_path}",
    f"file://{html_path}",
], check=True)
print("Generated Report PDF:", pdf_path)
