import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Algorithm Design Document - Case Study No. 189</title>
<style>
  @page {
    size: A4;
    margin: 18mm 18mm 18mm 18mm;
  }
  body {
    font-family: "Helvetica Neue", Arial, Helvetica, sans-serif;
    font-size: 10pt;
    line-height: 1.5;
    color: #000000;
    margin: 0;
  }
  .cover-page {
    padding-top: 24px;
  }
  h1.doc-title {
    font-size: 20pt;
    font-weight: 700;
    margin: 0 0 8px 0;
    color: #000000;
  }
  .subtitle {
    font-size: 12pt;
    color: #222222;
    margin: 0 0 18px 0;
  }
  .meta-block {
    font-size: 10pt;
    line-height: 1.75;
    margin-bottom: 16px;
    border: 0.75pt solid #444444;
    padding: 10px 14px;
    background-color: #fafafa;
  }
  hr.top-rule {
    border: none;
    border-top: 1.2pt solid #000000;
    margin: 14px 0 18px 0;
  }
  h2 {
    font-size: 13pt;
    font-weight: 700;
    color: #000000;
    border-bottom: 0.9pt solid #000000;
    padding-bottom: 4px;
    margin-top: 18px;
    margin-bottom: 10px;
    page-break-after: avoid;
  }
  h3 {
    font-size: 10.8pt;
    font-weight: 700;
    color: #000000;
    margin-top: 13px;
    margin-bottom: 5px;
    page-break-after: avoid;
  }
  p {
    margin: 6px 0 9px 0;
  }
  ul, ol {
    margin: 6px 0 10px 0;
    padding-left: 20px;
  }
  li {
    margin-bottom: 5px;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0 14px 0;
    font-size: 9.2pt;
    page-break-inside: avoid;
  }
  th, td {
    border: 0.75pt solid #000000;
    padding: 6px 8px;
    text-align: left;
    vertical-align: top;
  }
  th {
    background-color: #f2f2f2;
    font-weight: 700;
  }
  td.center, th.center {
    text-align: center;
  }
  td.num, th.num {
    text-align: right;
  }
  pre {
    font-family: "Menlo", "Courier New", monospace;
    font-size: 8.5pt;
    line-height: 1.4;
    background-color: #fafafa;
    border: 0.75pt solid #444444;
    padding: 9px 11px;
    margin: 8px 0 12px 0;
    page-break-inside: avoid;
    white-space: pre-wrap;
  }
  code {
    font-family: "Menlo", "Courier New", monospace;
    font-size: 8.8pt;
  }
  .callout {
    border-left: 2.5pt solid #000000;
    background-color: #f7f7f7;
    padding: 8px 12px;
    margin: 10px 0 12px 0;
    page-break-inside: avoid;
  }
  .figure {
    text-align: center;
    margin: 12px 0 14px 0;
    page-break-inside: avoid;
  }
  .caption {
    font-size: 8.8pt;
    color: #333333;
    margin-top: 5px;
  }
  .page-break {
    page-break-before: always;
  }
</style>
</head>
<body>

<div class="cover-page">
  <h1 class="doc-title">Algorithm Design Document &mdash; Case Study No. 189</h1>
  <div class="subtitle">Range Search in a Two-Dimensional Map (Static Spatial Indexing via 2D Range Trees)</div>

  <div class="meta-block">
    <div><strong>Author:</strong> Ankitraj Jha &nbsp;|&nbsp; <strong>Roll No.:</strong> 150096725050</div>
    <div><strong>Course:</strong> Data Structures and Algorithms II &nbsp;|&nbsp; <strong>Program:</strong> B.Tech CSE (2025&ndash;29)</div>
    <div><strong>Institution:</strong> ITM Skills University &nbsp;|&nbsp; <strong>Language / Runtime:</strong> Python 3.14.0 (CPython)</div>
    <div><strong>Core Modules:</strong> <code>src/range_search.py</code>, <code>src/tests.py</code>, <code>src/benchmark.py</code>, <code>src/main.py</code></div>
  </div>

  <div class="callout">
    <strong>Document Purpose:</strong> This Algorithm Design Document specifies the mathematical model, API contracts, input validation rules, memory layout, complete pseudocode, formal correctness proofs, asymptotic and empirical complexity tradeoffs, CPython engineering optimizations, and verification architecture for Case Study No. 189: <em>Range Search in a Two-Dimensional Map</em>.
  </div>

  <h2>Table of Contents</h2>
  <table>
    <thead>
      <tr>
        <th class="center" style="width: 12%;">Section</th>
        <th>Title &amp; Coverage</th>
      </tr>
    </thead>
    <tbody>
      <tr><td class="center">1</td><td>Problem Definition &amp; Mathematical Formulation</td></tr>
      <tr><td class="center">2</td><td>Input / Output Contract, API Specification &amp; Validation Rules</td></tr>
      <tr><td class="center">3</td><td>Data-Structure Architecture &amp; CPython Memory Layout</td></tr>
      <tr><td class="center">4</td><td>Complete Algorithms, Pseudocode &amp; Operational Trace</td></tr>
      <tr><td class="center">5</td><td>Formal Correctness Proofs &amp; Structural Invariants</td></tr>
      <tr><td class="center">6</td><td>Asymptotic Complexity &amp; Five-Structure Alternatives Comparison</td></tr>
      <tr><td class="center">7</td><td>CPython Engineering &amp; Low-Level Optimization Decisions</td></tr>
      <tr><td class="center">8</td><td>Verification Architecture, Oracle Fuzzing &amp; Reproducibility</td></tr>
      <tr><td class="center">9</td><td>Limitations, Dynamic Extensions, Fractional Cascading &amp; Web UI</td></tr>
      <tr><td class="center">10</td><td>Repository Module Map, CLI Pipeline &amp; Execution Contracts</td></tr>
    </tbody>
  </table>
</div>

<div class="page-break"></div>

<h2>1. Problem Definition &amp; Mathematical Formulation</h2>
<p>
Consider a static two-dimensional map containing <em>n &ge; 0</em> discrete points of interest (POIs), such as hospitals, schools, transit stations, or commercial landmarks. Formally, the dataset is modeled as a finite sequence:
</p>
<p style="text-align:center;">
  <strong><em>P = (p<sub>0</sub>, p<sub>1</sub>, &hellip;, p<sub>n&minus;1</sub>)</em>, &nbsp;&nbsp; where <em>p<sub>i</sub> = (x<sub>i</sub>, y<sub>i</sub>, id<sub>i</sub>) &isin; &#8477; &times; &#8477; &times; &#8484;</em></strong>
</p>
<p>
Each point <em>p<sub>i</sub></em> carries two finite floating-point planar coordinates <em>(x<sub>i</sub>, y<sub>i</sub>)</em> and a unique integer identifier <em>id<sub>i</sub></em>. While coordinates may repeat (for example, two distinct businesses located at the exact same street intersection or building footprint), identifiers are strictly unique across <em>P</em>.
</p>

<h3>1.1 Axis-Aligned Orthogonal Query Window</h3>
<p>
A user viewport or spatial filter is expressed as a closed, axis-aligned rectangle:
</p>
<p style="text-align:center;">
  <strong><em>R = [x<sub>1</sub>, x<sub>2</sub>] &times; [y<sub>1</sub>, y<sub>2</sub>]</em>, &nbsp;&nbsp; subject to <em>x<sub>1</sub> &le; x<sub>2</sub></em> and <em>y<sub>1</sub> &le; y<sub>2</sub></em></strong>
</p>
<p>
with all four bounds <em>x<sub>1</sub>, x<sub>2</sub>, y<sub>1</sub>, y<sub>2</sub> &isin; &#8477;</em> finite. The <strong>2D Orthogonal Range Reporting</strong> problem asks for the exact set of matching identifiers sorted in strictly ascending order:
</p>
<p style="text-align:center;">
  <strong><em>Report(P, R) = sorted({ p.id &mid; p &isin; P, &nbsp; x<sub>1</sub> &le; p.x &le; x<sub>2</sub>, &nbsp; y<sub>1</sub> &le; p.y &le; y<sub>2</sub> })</em></strong>
</p>

<h3>1.2 Total Ordering &amp; Degenerate Boundary Cases</h3>
<p>
To eliminate ambiguity when points share identical X-coordinates or identical Y-coordinates, the primary index defines two strict total orders over <em>P</em>:
</p>
<ul>
  <li><strong>Primary X-Order (<code>&lt;<sub>X</sub></code>):</strong> Ordered by composite tuple <code>(p.x, p.y, p.id)</code>. Because <code>p.id</code> is unique, no two distinct points compare equal under <code>&lt;<sub>X</sub></code>.</li>
  <li><strong>Secondary Y-Order (<code>&lt;<sub>Y</sub></code>):</strong> Ordered by composite tuple <code>(p.y, p.x, p.id)</code>. Again, uniqueness of <code>p.id</code> guarantees a strict total order even when many points lie on the same horizontal line <em>y = c</em>.</li>
</ul>
<p>
The specification explicitly supports all degenerate geometric inputs:
</p>
<table>
  <thead>
    <tr>
      <th>Degenerate Case</th>
      <th>Mathematical Condition</th>
      <th>Required Behavior</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Empty Dataset</td>
      <td><em>n = 0</em>, <em>P = &empty;</em></td>
      <td><code>build([])</code> succeeds; every valid <code>query()</code> returns <code>[]</code> with 0 visits.</td>
    </tr>
    <tr>
      <td>Point Query</td>
      <td><em>x<sub>1</sub> = x<sub>2</sub></em> and <em>y<sub>1</sub> = y<sub>2</sub></em></td>
      <td>Returns IDs of all points lying exactly at <em>(x<sub>1</sub>, y<sub>1</sub>)</em>.</td>
    </tr>
    <tr>
      <td>Vertical / Horizontal Line Query</td>
      <td><em>x<sub>1</sub> = x<sub>2</sub></em> or <em>y<sub>1</sub> = y<sub>2</sub></em></td>
      <td>Returns all points lying on the closed line segment.</td>
    </tr>
    <tr>
      <td>Coincident Coordinates</td>
      <td><em>p<sub>i</sub>.x = p<sub>j</sub>.x</em> and <em>p<sub>i</sub>.y = p<sub>j</sub>.y</em> (<em>i &ne; j</em>)</td>
      <td>Both <code>id<sub>i</sub></code> and <code>id<sub>j</sub></code> are reported in ascending order without deduplication loss.</td>
    </tr>
    <tr>
      <td>Boundary Touching</td>
      <td><em>p.x &isin; {x<sub>1</sub>, x<sub>2</sub>}</em> or <em>p.y &isin; {y<sub>1</sub>, y<sub>2</sub>}</em></td>
      <td>Included in result because boundaries are closed (<code>&le;</code>).</td>
    </tr>
  </tbody>
</table>

<div class="page-break"></div>

<h2>2. Input / Output Contract, API Specification &amp; Validation Rules</h2>
<p>
Both the baseline oracle (<code>BruteForce</code>) and the primary spatial index (<code>RangeTree2D</code>) implement an identical public interface in <code>src/range_search.py</code>. This symmetry allows automated differential testing and drop-in benchmarking.
</p>

<h3>2.1 Public Data Types &amp; Class Interface</h3>
<table>
  <thead>
    <tr>
      <th style="width: 26%;">Symbol</th>
      <th style="width: 24%;">Signature / Fields</th>
      <th>Contract &amp; Semantics</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>Point</code> (frozen dataclass)</td>
      <td><code>x: float, y: float, id: int</code></td>
      <td>Immutable value object representing a single map location. Frozen status prevents accidental post-build coordinate mutation.</td>
    </tr>
    <tr>
      <td><code>Stats</code> (dataclass)</td>
      <td><code>nodes_visited: int</code><br><code>comparisons: int</code><br><code>points_reported: int</code><br><code>reset() -&gt; None</code></td>
      <td>Per-query instrumentation counters reset at the start of every <code>query()</code> call. Tracks work without relying solely on wall-clock timers.</td>
    </tr>
    <tr>
      <td><code>build(points)</code></td>
      <td><code>points: Sequence[Point] -&gt; None</code></td>
      <td>Validates all points, copies references/tuples so caller mutations to the input list cannot corrupt the index, and constructs the structure.</td>
    </tr>
    <tr>
      <td><code>query(x1, x2, y1, y2)</code></td>
      <td><code>float &times; 4 -&gt; List[int]</code></td>
      <td>Validates rectangle bounds, resets <code>self.stats</code>, executes orthogonal range reporting, updates stats, and returns sorted IDs.</td>
    </tr>
    <tr>
      <td><code>estimated_memory_bytes()</code></td>
      <td><code>() -&gt; int</code></td>
      <td>Returns approximate retained Python object storage in bytes via <code>sys.getsizeof</code> (excluding allocator fragmentation and interpreter overhead).</td>
    </tr>
  </tbody>
</table>

<h3>2.2 Defensive Input Validation Matrix</h3>
<p>
Fail-fast validation is enforced by <code>validate_points_input(points)</code> during <code>build()</code> and <code>validate_query_rect(x1, x2, y1, y2)</code> during <code>query()</code>. Every invalid input raises <code>ValueError</code> deterministically before any tree traversal or sorting occurs.
</p>
<table>
  <thead>
    <tr>
      <th>Function</th>
      <th>Invalid Condition</th>
      <th>Check Implemented</th>
      <th>Rationale</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>validate_points_input</code></td>
      <td><code>NaN</code>, <code>+inf</code>, or <code>-inf</code> in <code>p.x</code> or <code>p.y</code></td>
      <td><code>not (math.isfinite(p.x) and math.isfinite(p.y))</code></td>
      <td><code>NaN</code> breaks strict weak ordering in Timsort (<code>NaN &lt; x</code> is always <code>False</code>), silently corrupting binary search.</td>
    </tr>
    <tr>
      <td><code>validate_points_input</code></td>
      <td>Boolean ID (<code>True</code> / <code>False</code>)</td>
      <td><code>isinstance(p.id, bool)</code></td>
      <td>In Python, <code>bool</code> subclasses <code>int</code>; <code>isinstance(True, int)</code> evaluates to <code>True</code>, so booleans must be explicitly rejected.</td>
    </tr>
    <tr>
      <td><code>validate_points_input</code></td>
      <td>Non-integer ID (e.g., <code>"bad_id"</code>, <code>1.5</code>)</td>
      <td><code>not isinstance(p.id, int)</code></td>
      <td>Enforces integer ID contract and prevents type-comparison <code>TypeError</code> during composite sorting.</td>
    </tr>
    <tr>
      <td><code>validate_points_input</code></td>
      <td>Duplicate <code>p.id</code> values</td>
      <td><code>len({p.id for p in points}) != len(points)</code></td>
      <td>Guarantees strict uniqueness of tie-breaker key and deterministic duplicate-free query output.</td>
    </tr>
    <tr>
      <td><code>validate_query_rect</code></td>
      <td>Non-finite query bound</td>
      <td><code>not all(map(math.isfinite, (x1, x2, y1, y2)))</code></td>
      <td>Prevents undefined interval comparisons against <code>NaN</code> or unbounded infinities.</td>
    </tr>
    <tr>
      <td><code>validate_query_rect</code></td>
      <td>Inverted rectangle</td>
      <td><code>x1 &gt; x2 or y1 &gt; y2</code></td>
      <td>Rejects malformed query windows rather than silently returning an empty list, surfacing caller bugs immediately.</td>
    </tr>
  </tbody>
</table>

<h3>2.3 Instrumentation Counter Semantics</h3>
<p>
In <code>BruteForce.query()</code>, <code>nodes_visited</code> is set to <code>n</code> and <code>comparisons</code> is modeled as <code>4 * n</code> (representing the four boundary checks <code>x1 &le; p.x</code>, <code>p.x &le; x2</code>, <code>y1 &le; p.y</code>, <code>p.y &le; y2</code> without short-circuit adjustment). In <code>RangeTree2D.query()</code>, <code>comparisons</code> increments by 1 on every binary search probe in <code>_bsearch()</code>, by 2 on the disjointness test <code>node.r &le; lo or hi &le; node.l</code>, and by 2 on the containment test <code>lo &le; node.l and node.r &le; hi</code>; <code>nodes_visited</code> increments by 1 per recursive call to <code>_query_canonical()</code> that reaches a non-null node.
</p>

<div class="page-break"></div>

<h2>3. Data-Structure Architecture &amp; CPython Memory Layout</h2>
<p>
A 2D Range Tree is a two-level orthogonal decomposition structure. The <strong>primary tree</strong> partitions points by X-coordinate, while each internal and leaf node stores an <strong>associated secondary array</strong> of its subtree's points ordered by Y-coordinate.
</p>

<div class="figure">
  <svg width="620" height="205" viewBox="0 0 640 215" xmlns="http://www.w3.org/2000/svg" style="border: 0.75pt solid #444444; background: #ffffff;">
    <text x="320" y="18" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="11" font-weight="bold">2D Range Tree Architecture (Primary X-Tree + Secondary Y-Index Arrays)</text>
    <rect x="65" y="28" width="510" height="24" fill="#f5f5f5" stroke="#000" stroke-width="1"/>
    <text x="320" y="44" text-anchor="middle" font-family="Menlo, monospace" font-size="9">_master [0 .. n-1] sorted by (x, y, id)  -&gt;  [x1, x2] maps to [lo, hi)</text>
    <rect x="240" y="68" width="160" height="32" fill="#ffffff" stroke="#000" stroke-width="1.2"/>
    <text x="320" y="82" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="9.5" font-weight="bold">Root [0, n)</text>
    <text x="320" y="95" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">y_indices (sorted by y)</text>
    <line x1="280" y1="100" x2="170" y2="122" stroke="#000" stroke-width="1"/>
    <line x1="360" y1="100" x2="470" y2="122" stroke="#000" stroke-width="1"/>
    <rect x="90" y="122" width="160" height="32" fill="#ffffff" stroke="#000" stroke-width="1.2"/>
    <text x="170" y="136" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="9.5" font-weight="bold">Left [0, mid)</text>
    <text x="170" y="149" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">y_indices (4-byte int32)</text>
    <rect x="390" y="122" width="160" height="32" fill="#eeeeee" stroke="#000" stroke-width="1.5"/>
    <text x="470" y="136" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="9.5" font-weight="bold">Canonical [mid, n)</text>
    <text x="470" y="149" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">binary search [y1, y2]</text>
    <line x1="130" y1="154" x2="85" y2="176" stroke="#000" stroke-width="1"/>
    <line x1="210" y1="154" x2="255" y2="176" stroke="#000" stroke-width="1"/>
    <rect x="35" y="176" width="100" height="24" fill="#ffffff" stroke="#000" stroke-width="1"/>
    <text x="85" y="192" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">Leaf [0, 1)</text>
    <rect x="205" y="176" width="100" height="24" fill="#eeeeee" stroke="#000" stroke-width="1.5"/>
    <text x="255" y="192" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">Canonical Leaf</text>
    <text x="470" y="190" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="9" font-style="italic">Shaded nodes = O(log n) canonical subtrees inside [lo, hi)</text>
  </svg>
  <div class="caption">Figure 1: Static 2D Range Tree pairing an X-ordered master list with per-node Y-sorted <code>array('i')</code> index arrays.</div>
</div>

<h3>3.1 Flat Arena Representation &amp; Node Anatomy</h3>
<p>
Rather than allocating pointer-linked heap objects with dynamic <code>__dict__</code> hash tables, <code>RangeTree2D</code> stores all <em>2n &minus; 1</em> nodes in a flat Python list <code>self._nodes</code> and links children by integer indices (<code>-1</code> for null). Each <code>Node</code> uses <code>__slots__ = ("l", "r", "left", "right", "y_indices")</code>:
</p>
<ul>
  <li><strong><code>l, r</code> (int):</strong> Half-open index interval <code>[l, r)</code> into <code>self._master</code> covered by this subtree.</li>
  <li><strong><code>left, right</code> (int):</strong> Integer indices into <code>self._nodes</code> (or <code>-1</code> at leaves).</li>
  <li><strong><code>y_indices</code> (<code>array('i')</code>):</strong> Dense 4-byte signed C <code>int32</code> buffer containing indices into <code>self._master</code>, sorted by <code>self._y_keys</code>.</li>
</ul>

<h3>3.2 Canonical Interval Decomposition Diagram</h3>
<p>
When a query maps <code>[x<sub>1</sub>, x<sub>2</sub>]</code> to <code>[lo, hi)</code> in <code>_master</code>, <code>_query_canonical</code> decomposes <code>[lo, hi)</code> into at most <code>2&lceil;log<sub>2</sub> n&rceil;</code> maximal disjoint canonical subtrees. Any subtree completely outside <code>[lo, hi)</code> is pruned in <em>O(1)</em>; any subtree completely inside <code>[lo, hi)</code> runs binary search on its <code>y_indices</code>; only boundary-straddling nodes recurse.
</p>

<div class="figure">
  <svg width="620" height="175" viewBox="0 0 640 180" xmlns="http://www.w3.org/2000/svg" style="border: 0.75pt solid #444444; background: #ffffff;">
    <text x="320" y="18" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="10.5" font-weight="bold">Canonical Decomposition of Query Slice [lo, hi) = [2, 8) over 9-Point Master Array</text>
    <!-- Master index bar -->
    <rect x="40" y="34" width="560" height="22" fill="#ffffff" stroke="#000" stroke-width="1"/>
    <rect x="164" y="34" width="374" height="22" fill="#e6e6e6" stroke="#000" stroke-width="1.2"/>
    <text x="102" y="49" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">[0, 2) Pruned</text>
    <text x="351" y="49" text-anchor="middle" font-family="Menlo, monospace" font-size="9" font-weight="bold">[lo=2 .. hi=8) Active X-Window</text>
    <text x="569" y="49" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">[8,9)</text>

    <!-- Level 0 -->
    <rect x="245" y="72" width="150" height="22" fill="#ffffff" stroke="#000" stroke-width="1"/>
    <text x="320" y="87" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">Split [0, 9) -&gt; recurse</text>

    <!-- Level 1 -->
    <line x1="280" y1="94" x2="170" y2="114" stroke="#000" stroke-width="1"/>
    <line x1="360" y1="94" x2="470" y2="114" stroke="#000" stroke-width="1"/>
    <rect x="95" y="114" width="150" height="22" fill="#ffffff" stroke="#000" stroke-width="1"/>
    <text x="170" y="129" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">Split [0, 4) -&gt; recurse</text>
    <rect x="395" y="114" width="150" height="22" fill="#ffffff" stroke="#000" stroke-width="1"/>
    <text x="470" y="129" text-anchor="middle" font-family="Menlo, monospace" font-size="8.5">Split [4, 9) -&gt; recurse</text>

    <!-- Level 2 -->
    <line x1="135" y1="136" x2="90" y2="152" stroke="#000" stroke-width="1"/>
    <line x1="205" y1="136" x2="250" y2="152" stroke="#000" stroke-width="1"/>
    <line x1="435" y1="136" x2="395" y2="152" stroke="#000" stroke-width="1"/>
    <line x1="505" y1="136" x2="545" y2="152" stroke="#000" stroke-width="1"/>

    <rect x="35" y="152" width="110" height="20" fill="#ffffff" stroke="#999" stroke-dasharray="3,2"/>
    <text x="90" y="165" text-anchor="middle" font-family="Menlo, monospace" font-size="8">[0, 2) PRUNED</text>

    <rect x="195" y="152" width="110" height="20" fill="#e0e0e0" stroke="#000" stroke-width="1.4"/>
    <text x="250" y="165" text-anchor="middle" font-family="Menlo, monospace" font-size="8" font-weight="bold">[2, 4) CANONICAL</text>

    <rect x="340" y="152" width="110" height="20" fill="#e0e0e0" stroke="#000" stroke-width="1.4"/>
    <text x="395" y="165" text-anchor="middle" font-family="Menlo, monospace" font-size="8" font-weight="bold">[4, 6) CANONICAL</text>

    <rect x="485" y="152" width="120" height="20" fill="#ffffff" stroke="#000" stroke-width="1"/>
    <text x="545" y="165" text-anchor="middle" font-family="Menlo, monospace" font-size="8">[6, 9) -&gt; [6,8)</text>
  </svg>
  <div class="caption">Figure 2: Canonical decomposition on the 9-point sample map for X-range <code>[2.0, 6.0]</code> (<code>[lo, hi) = [2, 8)</code>).</div>
</div>

<h3>3.3 Per-Object Memory Breakdown (CPython 64-bit)</h3>
<p>
Using <code>estimated_memory_bytes()</code>, we can account for the exact scaling factor between <code>BruteForce</code> and <code>RangeTree2D</code>:
</p>
<ul>
  <li><strong><code>BruteForce</code>:</strong> Stores <code>n</code> 3-tuples <code>(x, y, id)</code> inside a single Python list. At <em>n = 100,000</em>, <code>estimated_memory_bytes()</code> reports <strong>15,601,032 bytes (14.88 MB)</strong> (~156 bytes/point).</li>
  <li><strong><code>RangeTree2D</code>:</strong> Stores <code>_master</code> (<code>n</code> <code>Point</code> objects), <code>_y_keys</code> (<code>n</code> 3-tuples), and <code>2n &minus; 1</code> slotted <code>Node</code> instances whose <code>y_indices</code> arrays sum to <em>n(&lceil;log<sub>2</sub> n&rceil; + 1)</em> 4-byte integers. At <em>n = 100,000</em>, <code>estimated_memory_bytes()</code> reports <strong>60,300,704 bytes (57.51 MB)</strong> (~603 bytes/point, or only <strong>3.87&times;</strong> the baseline).</li>
</ul>

<div class="page-break"></div>

<h2>4. Complete Algorithms, Pseudocode &amp; Operational Trace</h2>
<p>
This section documents the complete pseudocode matching the exact implementation in <code>src/range_search.py</code>, followed by a complete worked trace on the 9-point <code>SAMPLE_MAP</code> from <code>src/tests.py</code>.
</p>

<h3>4.1 Baseline &amp; Independent Oracle: BruteForce</h3>
<pre>ALGORITHM BruteForce_Build(points):
    validate_points_input(points)
    _pts &lt;- [(p.x, p.y, p.id) for p in points]

ALGORITHM BruteForce_Query(x1, x2, y1, y2):
    validate_query_rect(x1, x2, y1, y2)
    stats.reset()
    stats.nodes_visited &lt;- len(_pts)
    stats.comparisons &lt;- 4 * len(_pts)
    ids &lt;- [pid for (x, y, pid) in _pts if x1 &lt;= x &lt;= x2 and y1 &lt;= y &lt;= y2]
    stats.points_reported &lt;- len(ids)
    return sorted(ids)</pre>

<h3>4.2 Primary Spatial Index: RangeTree2D</h3>
<pre>ALGORITHM RangeTree2D_Build(points):
    validate_points_input(points)
    _master &lt;- sorted(points, key = (p.x, p.y, p.id))
    _y_keys &lt;- [(p.y, p.x, p.id) for p in _master]
    _nodes  &lt;- []
    if len(_master) &gt; 0:
        _root &lt;- BuildRec(0, len(_master))
    else:
        _root &lt;- -1

FUNCTION BuildRec(l, r):
    idx  &lt;- len(_nodes)
    node &lt;- Node(l, r)
    append node to _nodes
    if r - l == 1:
        node.y_indices &lt;- array('i', [l])
        return idx
    mid &lt;- (l + r) // 2
    node.left  &lt;- BuildRec(l, mid)
    node.right &lt;- BuildRec(mid, r)
    ly &lt;- _nodes[node.left].y_indices
    ry &lt;- _nodes[node.right].y_indices
    node.y_indices &lt;- array('i', sorted(list(ly) + list(ry), key=_y_keys.__getitem__))
    return idx

ALGORITHM RangeTree2D_Query(x1, x2, y1, y2):
    validate_query_rect(x1, x2, y1, y2)
    stats.reset()
    n &lt;- len(_master)
    if n == 0:
        return []
    lo &lt;- BinarySearch(0, n,  lambda i: _master[i].x &lt; x1)
    hi &lt;- BinarySearch(lo, n, lambda i: _master[i].x &lt;= x2)
    ids &lt;- []
    if lo &lt; hi:
        QueryCanonical(_root, lo, hi, y1, y2, ids)
    return sorted(ids)

FUNCTION QueryCanonical(u, lo, hi, y1, y2, ids):
    if u == -1:
        return
    stats.nodes_visited += 1
    node &lt;- _nodes[u]
    stats.comparisons += 2
    if node.r &lt;= lo or hi &lt;= node.l:
        return
    stats.comparisons += 2
    if lo &lt;= node.l and node.r &lt;= hi:
        y_arr &lt;- node.y_indices
        low   &lt;- BinarySearch(0, len(y_arr), lambda k: _master[y_arr[k]].y &lt; y1)
        high  &lt;- BinarySearch(low, len(y_arr), lambda k: _master[y_arr[k]].y &lt;= y2)
        for k in range(low, high):
            append _master[y_arr[k]].id to ids
        stats.points_reported += (high - low)
        return
    QueryCanonical(node.left,  lo, hi, y1, y2, ids)
    QueryCanonical(node.right, lo, hi, y1, y2, ids)

FUNCTION BinarySearch(lo, hi, pred):
    while lo &lt; hi:
        mid &lt;- (lo + hi) &gt;&gt; 1
        stats.comparisons += 1
        if pred(mid):
            lo &lt;- mid + 1
        else:
            hi &lt;- mid
    return lo</pre>

<div class="page-break"></div>

<h3>4.3 Step-by-Step Operational Trace on <code>SAMPLE_MAP</code></h3>
<p>
Consider the 9-location sample map in <code>src/tests.py</code> and the query window <strong><em>R = [2.0, 6.0] &times; [2.0, 7.0]</em></strong>. During <code>build()</code>, <code>_master</code> is sorted by <code>(x, y, id)</code>:
</p>
<table>
  <thead>
    <tr>
      <th class="center"><code>_master</code> Index</th>
      <th class="center">Point ID</th>
      <th>Place Name</th>
      <th class="num"><code>x</code></th>
      <th class="num"><code>y</code></th>
      <th>In <em>R = [2,6] &times; [2,7]</em>?</th>
    </tr>
  </thead>
  <tbody>
    <tr><td class="center">0</td><td class="center">8</td><td>Warehouse</td><td class="num">&minus;2.0</td><td class="num">&minus;3.0</td><td>No (<code>x &lt; 2.0</code>)</td></tr>
    <tr><td class="center">1</td><td class="center">0</td><td>Airport</td><td class="num">1.0</td><td class="num">1.0</td><td>No (<code>x &lt; 2.0</code>)</td></tr>
    <tr><td class="center">2</td><td class="center">1</td><td>Hospital</td><td class="num">2.0</td><td class="num">3.0</td><td><strong>Yes</strong> (left edge)</td></tr>
    <tr><td class="center">3</td><td class="center">5</td><td>School</td><td class="num">3.5</td><td class="num">2.0</td><td><strong>Yes</strong> (bottom edge)</td></tr>
    <tr><td class="center">4</td><td class="center">6</td><td>Mall</td><td class="num">3.5</td><td class="num">7.5</td><td>No (<code>y &gt; 7.0</code>)</td></tr>
    <tr><td class="center">5</td><td class="center">2</td><td>Library</td><td class="num">4.0</td><td class="num">5.0</td><td><strong>Yes</strong> (interior)</td></tr>
    <tr><td class="center">6</td><td class="center">7</td><td>Bookstore</td><td class="num">4.0</td><td class="num">5.0</td><td><strong>Yes</strong> (duplicate coords)</td></tr>
    <tr><td class="center">7</td><td class="center">3</td><td>Park</td><td class="num">6.0</td><td class="num">7.0</td><td><strong>Yes</strong> (top-right corner)</td></tr>
    <tr><td class="center">8</td><td class="center">4</td><td>Station</td><td class="num">6.1</td><td class="num">5.0</td><td>No (<code>x &gt; 6.0</code>)</td></tr>
  </tbody>
</table>
<ol>
  <li><strong>X-Bounds Binary Search:</strong> <code>lo = _bsearch(0, 9, x &lt; 2.0) = 2</code>; <code>hi = _bsearch(2, 9, x &le; 6.0) = 8</code>. Thus the X-candidate slice is <code>[2, 8)</code>.</li>
  <li><strong>Canonical Decomposition:</strong> <code>QueryCanonical</code> splits <code>[0, 9)</code> &rarr; <code>[0, 4)</code> and <code>[4, 9)</code>:
    <ul>
      <li><code>[0, 2)</code> is pruned immediately (<code>node.r = 2 &le; lo = 2</code>).</li>
      <li><strong>Canonical Node <code>[2, 4)</code>:</strong> <code>y_indices = [3 (School, y=2.0), 2 (Hospital, y=3.0)]</code>. Binary search for <code>[2.0, 7.0]</code> selects slice <code>[0, 2)</code> &rarr; appends IDs <code>5, 1</code>.</li>
      <li><strong>Canonical Node <code>[4, 6)</code>:</strong> <code>y_indices = [5 (Library, y=5.0), 4 (Mall, y=7.5)]</code>. Binary search for <code>[2.0, 7.0]</code> selects slice <code>[0, 1)</code> &rarr; appends ID <code>2</code> (excluding Mall at <code>y=7.5</code>).</li>
      <li><code>[6, 9)</code> splits into <code>[6, 7)</code> (canonical, appends ID <code>7</code>) and <code>[7, 9)</code> &rarr; <code>[7, 8)</code> (canonical, appends ID <code>3</code>) and <code>[8, 9)</code> (pruned, <code>node.l = 8 &ge; hi = 8</code>).</li>
    </ul>
  </li>
  <li><strong>Final Output:</strong> Collected IDs <code>[5, 1, 2, 7, 3]</code> are sorted ascending and returned as <strong><code>[1, 2, 3, 5, 7]</code></strong>.</li>
</ol>

<div class="page-break"></div>

<h2>5. Formal Correctness Proofs &amp; Structural Invariants</h2>
<p>
Correctness of <code>RangeTree2D</code> rests on four invariants maintained across construction and query execution.
</p>

<h3>5.1 Invariant 1: Input Integrity &amp; Strict Weak Ordering</h3>
<p>
Because <code>validate_points_input</code> guarantees finite <code>x, y &isin; &#8477;</code> and distinct integer <code>id &isin; &#8484;</code>, the composite keys <code>(p.x, p.y, p.id)</code> and <code>(p.y, p.x, p.id)</code> induce strict total orders on <em>P</em>. No comparison can produce <code>NaN</code> anomalies or ties.
</p>

<h3>5.2 Invariant 2: Bottom-Up Y-Permutation (Proof by Structural Induction)</h3>
<p>
<strong>Claim:</strong> For every node <em>u</em> created by <code>_build_rec(l, r)</code> with <em>0 &le; l &lt; r &le; n</em>, <code>u.y_indices</code> is an exact permutation of <code>{l, l+1, &hellip;, r&minus;1}</code> sorted strictly in ascending order of <code>_y_keys</code>.
</p>
<ul>
  <li><strong>Base Case (<code>r &minus; l = 1</code>):</strong> <code>node.y_indices</code> is initialized to <code>array('i', [l])</code>, which trivially contains the single index <code>l</code> in sorted order.</li>
  <li><strong>Inductive Hypothesis:</strong> Assume for a node covering <code>[l, r)</code> with <code>mid = (l + r) // 2</code> that <code>left.y_indices</code> is a sorted permutation of <code>[l, mid)</code> and <code>right.y_indices</code> is a sorted permutation of <code>[mid, r)</code>.</li>
  <li><strong>Inductive Step:</strong> Since <code>[l, mid)</code> and <code>[mid, r)</code> are disjoint and their union is <code>[l, r)</code>, concatenating them yields an exact permutation of <code>[l, r)</code>. Sorting by <code>self._y_keys.__getitem__</code> produces a strictly ascending Y-sorted permutation of <code>[l, r)</code>. &#9724;</li>
</ul>

<h3>5.3 Invariant 3: Exact X-Interval Mapping &amp; Binary Search Correctness</h3>
<p>
In <code>_bsearch(lo, hi, pred)</code>, let <code>pred</code> be monotonic (<code>True</code> on a prefix, <code>False</code> on a suffix). Loop invariant: all indices <code>&lt; lo</code> satisfy <code>pred</code>, and all indices <code>&ge; hi</code> (up to initial <code>hi</code>) violate <code>pred</code>. Since <code>mid = (lo + hi) &gt;&gt; 1</code> satisfies <code>lo &le; mid &lt; hi</code> whenever <code>lo &lt; hi</code>, the interval strictly shrinks on every iteration and terminates with <code>lo == hi</code> at the exact first index where <code>pred</code> is <code>False</code>.
</p>
<ul>
  <li>Applying <code>pred(i) = (_master[i].x &lt; x1)</code> yields the first index <code>lo</code> with <code>_master[lo].x &ge; x1</code>.</li>
  <li>Applying <code>pred(i) = (_master[i].x &le; x2)</code> on <code>[lo, n)</code> yields the first index <code>hi</code> with <code>_master[hi].x &gt; x2</code>.</li>
  <li>Therefore, <code>p &isin; _master[lo:hi]</code> if and only if <code>x<sub>1</sub> &le; p.x &le; x<sub>2</sub></code>.</li>
</ul>

<h3>5.4 Invariant 4: Canonical Completeness, Disjointness &amp; <code>2&lceil;log<sub>2</sub> n&rceil;</code> Bound</h3>
<p>
<strong>Theorem:</strong> For any non-empty slice <code>[lo, hi)</code>, the canonical nodes visited by <code>_query_canonical</code> form a pairwise-disjoint partition of <code>[lo, hi)</code> containing at most <strong><code>2&lceil;log<sub>2</sub> n&rceil;</code></strong> canonical nodes.
</p>
<p>
<strong>Proof Sketch:</strong> At each depth <em>d</em> of the binary segment tree, the intervals of all nodes at depth <em>d</em> are pairwise disjoint. Any node <em>u</em> whose interval <code>[u.l, u.r)</code> is strictly contained in <code>[lo, hi)</code> becomes canonical and does <em>not</em> recurse; any disjoint node prunes immediately. Only nodes containing <code>lo</code> or <code>hi &minus; 1</code> (at most 2 nodes per level, forming the left and right search paths from the root) can partially overlap <code>[lo, hi)</code> and recurse. Each such boundary-path node can produce at most one canonical sibling inside <code>[lo, hi)</code> at the next level. Across <code>&lceil;log<sub>2</sub> n&rceil;</code> levels, at most <code>2&lceil;log<sub>2</sub> n&rceil;</code> canonical nodes are processed, and since no ancestor-descendant pair can both be canonical, their index sets are pairwise disjoint and union to exactly <code>[lo, hi)</code>.
</p>
<p>
<strong>Corollary (Oracle Equivalence):</strong> Every point <em>p &isin; P</em> with <em>x<sub>1</sub> &le; p.x &le; x<sub>2</sub></em> belongs to exactly one visited canonical node, where its Y-coordinate is checked via binary search for <em>y<sub>1</sub> &le; p.y &le; y<sub>2</sub></em>. Hence <code>RangeTree2D.query()</code> returns the exact same sorted duplicate-free ID list as <code>BruteForce.query()</code>.
</p>

<div class="page-break"></div>

<h2>6. Asymptotic Complexity &amp; Five-Structure Alternatives Comparison</h2>

<h3>6.1 Recurrence &amp; Cost Derivation for <code>RangeTree2D</code></h3>
<ul>
  <li><strong>Build Time:</strong> Initial sorting of <code>_master</code> takes <em>O(n log n)</em>. The recursive build satisfies <em>T(n) = 2T(n/2) + &Theta;(n)</em> because merging two already-sorted runs via Timsort takes linear <em>O(r &minus; l)</em> time per node. By the Master Theorem (Case 2), <strong><em>T(n) = &Theta;(n log n)</em></strong>.</li>
  <li><strong>Auxiliary Space:</strong> Every point index appears in exactly one node per tree level across <code>&lceil;log<sub>2</sub> n&rceil; + 1</code> levels, giving <strong><em>S(n) = &Theta;(n log n)</em></strong> 4-byte integers plus <em>2n &minus; 1</em> node headers.</li>
  <li><strong>Query Time:</strong> Computing <code>[lo, hi)</code> takes <em>O(log n)</em>. Traversing boundary paths visits at most <em>O(log n)</em> nodes and reaches at most <em>O(log n)</em> canonical nodes. Performing two binary searches on each canonical node's <code>y_indices</code> takes <em>O(log n)</em> per canonical node, totaling <em>O(log<sup>2</sup> n)</em> search overhead. Reporting <em>k</em> matching IDs takes <em>O(k)</em>, and sorting them ascending takes <em>O(k log k)</em>. Total query complexity: <strong><em>O(log<sup>2</sup> n + k log k)</em></strong> (or <em>O(log<sup>2</sup> n + k)</em> if unsorted IDs are sufficient).</li>
</ul>

<h3>6.2 Five-Structure Alternatives Comparison</h3>
<table>
  <thead>
    <tr>
      <th>Structure / Alternative</th>
      <th>Build Time</th>
      <th>Query Time (Unsorted)</th>
      <th>Query Time (Sorted IDs)</th>
      <th>Space</th>
      <th>Primary Strength / Failure Mode</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>BruteForce</code> (Baseline / Oracle)</td>
      <td><em>O(n)</em></td>
      <td><em>&Theta;(n)</em></td>
      <td><em>&Theta;(n + k log k)</em></td>
      <td><em>O(n)</em></td>
      <td>Zero tree overhead; linear scan fails as <em>n</em> grows.</td>
    </tr>
    <tr>
      <td>X-Only Sorted Array</td>
      <td><em>O(n log n)</em></td>
      <td><em>O(log n + n)</em></td>
      <td><em>O(log n + n + k log k)</em></td>
      <td><em>O(n)</em></td>
      <td>Degrades to <em>O(n)</em> on wide horizontal strips (<code>thin_slab_y</code>).</td>
    </tr>
    <tr>
      <td>2D k-d Tree</td>
      <td><em>O(n log n)</em></td>
      <td><em>O(&radic;n + k)</em></td>
      <td><em>O(&radic;n + k log k)</em></td>
      <td><em>O(n)</em></td>
      <td>Low memory, but worst-case <em>O(&radic;n + k)</em> on thin strips / collinear data.</td>
    </tr>
    <tr>
      <td><strong><code>RangeTree2D</code> (Primary)</strong></td>
      <td><strong><em>O(n log n)</em></strong></td>
      <td><strong><em>O(log<sup>2</sup> n + k)</em></strong></td>
      <td><strong><em>O(log<sup>2</sup> n + k log k)</em></strong></td>
      <td><strong><em>O(n log n)</em></strong></td>
      <td>Guaranteed polylogarithmic search across all point distributions.</td>
    </tr>
    <tr>
      <td>Range Tree + Fractional Cascading</td>
      <td><em>O(n log n)</em></td>
      <td><em>O(log n + k)</em></td>
      <td><em>O(log n + k log k)</em></td>
      <td><em>O(n log n)</em></td>
      <td>Eliminates repeated Y binary searches via bridge pointers; higher constant factor.</td>
    </tr>
  </tbody>
</table>

<h3>6.3 Detailed Architectural Justification</h3>
<p>
Why choose <code>RangeTree2D</code> over an X-only sorted array or a 2D k-d tree? On a horizontal strip such as <code>thin_slab_y</code> (90% X-width &times; 0.2% Y-height), X-only sorting eliminates only 10% of the dataset and must linearly scan 0.9<em>n</em> points for Y. A 2D k-d tree alternates X and Y splits, so a narrow window intersects <em>O(&radic;n)</em> subtrees in the worst case. In contrast, <code>RangeTree2D</code> bounds canonical nodes strictly by <em>2&lceil;log<sub>2</sub> n&rceil;</em> regardless of aspect ratio, clustering, or collinearity.
</p>

<div class="page-break"></div>

<h2>7. CPython Engineering &amp; Low-Level Optimization Decisions</h2>
<p>
Translating an asymptotic <em>O(n log n)</em> / <em>O(log<sup>2</sup> n + k)</em> algorithm into fast pure Python requires eliminating interpreter dispatch bottlenecks and object-header bloat:
</p>
<table>
  <thead>
    <tr>
      <th style="width: 26%;">Engineering Choice</th>
      <th>Implementation Detail</th>
      <th>Performance / Memory Impact</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Adaptive Timsort Merge</strong></td>
      <td><code>sorted(list(ly) + list(ry), key=self._y_keys.__getitem__)</code></td>
      <td>CPython Timsort detects the two pre-sorted runs <code>ly</code> and <code>ry</code> and merges them in C in linear <em>O(r &minus; l)</em> time, avoiding Python-level <code>while</code>-loop overhead while preserving <em>O(n log n)</em> total build time.</td>
    </tr>
    <tr>
      <td><strong>4-Byte <code>array('i')</code> Buffers</strong></td>
      <td><code>self.y_indices: array = array("i")</code></td>
      <td>Each stored index consumes 4 bytes instead of an 8-byte pointer + 28-byte <code>PyLongObject</code> (~9&times; smaller per entry across <em>n log n</em> entries).</td>
    </tr>
    <tr>
      <td><strong><code>__slots__</code> on <code>Node</code></strong></td>
      <td><code>__slots__ = ("l", "r", "left", "right", "y_indices")</code></td>
      <td>Eliminates per-instance <code>__dict__</code> (~104+ bytes saved per node across <em>2n &minus; 1</em> nodes, saving &gt;20 MB at <em>n = 100,000</em>).</td>
    </tr>
    <tr>
      <td><strong>Flat Integer Arena</strong></td>
      <td><code>self._nodes: List[Node]</code> with <code>int</code> child links</td>
      <td>Avoids recursive Python object reference cycles and keeps node storage contiguous in a single list.</td>
    </tr>
    <tr>
      <td><strong>Bit-Shift Midpoint</strong></td>
      <td><code>mid = (lo + hi) &gt;&gt; 1</code> inside <code>_bsearch</code></td>
      <td>Replaces integer floor division with a single right-shift inside the hottest query inner loop.</td>
    </tr>
  </tbody>
</table>

<div class="page-break"></div>

<h2>8. Verification Architecture, Oracle Fuzzing &amp; Reproducibility</h2>
<p>
Every change to <code>src/range_search.py</code> is validated by a 3,043-assertion automated suite in <code>src/tests.py</code> plus pre-timing oracle verification in <code>src/benchmark.py</code>:
</p>
<ul>
  <li><strong>Stage 1 &mdash; Deterministic 9-Point Demo:</strong> Verifies both <code>BruteForce</code> and <code>RangeTree2D</code> return <code>[1, 2, 3, 5, 7]</code> on <code>SAMPLE_MAP</code> for <code>[2.0, 6.0] &times; [2.0, 7.0]</code>.</li>
  <li><strong>Stage 2 &mdash; Targeted Edge Cases:</strong> Empty dataset, single-point hit/miss, triplicate coordinates <code>(3, 4)</code>, boundary/corner touches, and collinear vertical lines.</li>
  <li><strong>Stage 3 &mdash; Invalid Input Rejection (20 checks):</strong> 10 invalid cases tested identically on both <code>BruteForce</code> and <code>RangeTree2D</code> (<code>x1 &gt; x2</code>, <code>y1 &gt; y2</code>, <code>NaN</code>, <code>+inf</code>, <code>-inf</code>, duplicate ID, string ID, boolean ID).</li>
  <li><strong>Stage 4 &mdash; Seeded Oracle Fuzzing (1,000 iterations, 3,000 checks):</strong> Generates random datasets of size <em>n &isin; [1, 50]</em> on a dense <code>[0, 5] &times; [0, 5]</code> integer grid (seed <code>42</code>) to maximize coordinate collisions, asserting <code>RangeTree2D == BruteForce</code>, strict ascending order, and zero duplicate IDs.</li>
  <li><strong>Stage 5 &mdash; Benchmark Pre-Flight Checks:</strong> <code>_validate_batch()</code> asserts exact query-by-query equality between <code>RangeTree2D</code> and <code>BruteForce</code> across all 11 benchmark batches before any timing begins.</li>
</ul>

<div class="page-break"></div>

<h2>9. Limitations, Dynamic Extensions, Fractional Cascading &amp; Web UI</h2>

<h3>9.1 Static Design &amp; Dynamic Update Strategies</h3>
<p>
<code>RangeTree2D</code> is a static index: inserting or deleting a point requires rebuilding the structure in <em>O(n log n)</em> time. For write-heavy workloads, two standard extensions apply:
</p>
<ol>
  <li><strong>Logarithmic Method (Static-to-Dynamic Conversion):</strong> Maintain <em>O(log n)</em> static range trees of exponentially increasing sizes <em>2<sup>0</sup>, 2<sup>1</sup>, &hellip;</em>, merging trees on insert for <em>O(log<sup>2</sup> n)</em> amortized insertion and <em>O(log<sup>3</sup> n + k)</em> query.</li>
  <li><strong>Weight-Balanced Trees (BB[&alpha;]):</strong> Maintain balanced primary X-nodes with lazy rebuilding of subtrees when balance factor violates &alpha;, yielding <em>O(log<sup>2</sup> n)</em> amortized updates.</li>
</ol>

<h3>9.2 Fractional Cascading Optimization</h3>
<p>
Currently, <code>QueryCanonical</code> performs an independent <em>O(log n)</em> binary search on each of the <em>O(log n)</em> canonical nodes, resulting in <em>O(log<sup>2</sup> n)</em> search overhead. By augmenting each parent node's <code>y_indices</code> entry with two fractional-cascading bridge indices pointing to the first element <code>&ge; y</code> in <code>left.y_indices</code> and <code>right.y_indices</code>, a single binary search at the root propagates down both boundary paths in <em>O(1)</em> per level. This lowers unsorted query complexity to <strong><em>O(log n + k)</em></strong> while retaining <em>O(n log n)</em> space.
</p>

<div class="figure">
  <svg width="620" height="145" viewBox="0 0 640 150" xmlns="http://www.w3.org/2000/svg" style="border: 0.75pt solid #444444; background: #ffffff;">
    <text x="320" y="18" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="10.5" font-weight="bold">Fractional Cascading Bridge Pointers (Root -&gt; Left / Right Children)</text>
    <rect x="130" y="30" width="380" height="28" fill="#f4f4f4" stroke="#000" stroke-width="1"/>
    <text x="320" y="48" text-anchor="middle" font-family="Menlo, monospace" font-size="9">Parent y_indices: [ y=1.0 (L:0, R:0) | y=3.0 (L:1, R:0) | y=5.0 (L:2, R:1) ]</text>
    <line x1="250" y1="58" x2="165" y2="92" stroke="#000" stroke-width="1.2"/>
    <line x1="390" y1="58" x2="475" y2="92" stroke="#000" stroke-width="1.2"/>
    <rect x="40" y="92" width="250" height="28" fill="#ffffff" stroke="#000" stroke-width="1"/>
    <text x="165" y="110" text-anchor="middle" font-family="Menlo, monospace" font-size="9">Left y_indices: [ y=1.0 | y=3.0 | y=5.0 ]</text>
    <rect x="350" y="92" width="250" height="28" fill="#ffffff" stroke="#000" stroke-width="1"/>
    <text x="475" y="110" text-anchor="middle" font-family="Menlo, monospace" font-size="9">Right y_indices: [ y=2.0 | y=5.0 | y=7.5 ]</text>
    <text x="320" y="138" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="8.8" font-style="italic">One root binary search determines child start indices in O(1) per level -&gt; O(log n + k) total</text>
  </svg>
  <div class="caption">Figure 3: Fractional cascading bridge pointers eliminate O(log n) binary searches at canonical subtrees.</div>
</div>

<h3>9.3 Output-Dominated Queries &amp; Scale Limits</h3>
<ul>
  <li><strong>Large Output Windows (<em>k &approx; n</em>):</strong> When a query selects 25% of all points (e.g., <code>large_25pct</code> with <em>k &approx; 12,505</em> at <em>n = 50,000</em>), reporting and sorting <em>k</em> IDs dominates runtime, reducing speedup over <code>BruteForce</code> toward <em>1.01&times;</em>.</li>
  <li><strong>Extreme Dataset Scale (<em>n &ge; 10<sup>7</sup></em>):</strong> At <em>O(n log n)</em> space (~603 bytes/point at <em>n = 10<sup>5</sup></em>), tens of millions of points in pure Python exceed typical laptop RAM, motivating C++/Rust flat-arena implementations or <em>O(n)</em> space structures like R-trees / k-d trees.</li>
</ul>

<h3>9.4 Interactive Web Visualizer Integration</h3>
<p>
Beyond the Python CLI and benchmark suite, the repository includes a zero-dependency client-side visualizer in <code>web/index.html</code>, <code>web/app.js</code>, and <code>web/styles.css</code>, configured for deployment via <code>vercel.json</code>. It implements the same 2D Range Tree logic in JavaScript so users can interactively draw query rectangles, inspect canonical nodes, and compare visited counts against brute force in real time.
</p>

<div class="page-break"></div>

<h2>10. Repository Module Map, CLI Pipeline &amp; Execution Contracts</h2>
<p>
The project is organized into modular Python components separating core spatial algorithms, automated verification, benchmarking, figure generation, and browser visualization:
</p>
<table>
  <thead>
    <tr>
      <th style="width: 24%;">File / Module</th>
      <th style="width: 26%;">Key Symbols</th>
      <th>Responsibility in Pipeline</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>src/range_search.py</code></td>
      <td><code>Point</code>, <code>Stats</code>, <code>BruteForce</code>, <code>RangeTree2D</code></td>
      <td>Core data structures, defensive validation, memory estimator, and operation counters.</td>
    </tr>
    <tr>
      <td><code>src/tests.py</code></td>
      <td><code>SAMPLE_MAP</code>, <code>run_demo()</code>, <code>run_tests()</code></td>
      <td>9-point sample demonstration and 3,043 correctness/fuzzing assertions against <code>BruteForce</code>.</td>
    </tr>
    <tr>
      <td><code>src/benchmark.py</code></td>
      <td><code>run_benchmarks()</code>, <code>_bench_one()</code>, <code>_validate_batch()</code></td>
      <td>Executes scaling and 7-scenario benchmarks, writes <code>results/benchmark.csv</code> and <code>results/env_info.txt</code>.</td>
    </tr>
    <tr>
      <td><code>src/plot_results.py</code></td>
      <td>Matplotlib figure generator</td>
      <td>Reads <code>results/benchmark.csv</code> and renders <code>query_time_vs_n.png</code>, <code>memory_and_build.png</code>, and <code>scenario_comparison.png</code>.</td>
    </tr>
    <tr>
      <td><code>src/main.py</code></td>
      <td><code>main()</code></td>
      <td>Single CLI entrypoint executing demo &rarr; tests &rarr; benchmarks sequentially, aborting immediately on any test failure.</td>
    </tr>
    <tr>
      <td><code>datasets/map_dataset.csv</code></td>
      <td>100,000 uniform points</td>
      <td>Shared reproducible coordinate dataset (<code>id,x,y</code>) sliced at <code>[:n]</code> for scaling benchmarks.</td>
    </tr>
    <tr>
      <td><code>web/</code></td>
      <td><code>index.html</code>, <code>app.js</code>, <code>styles.css</code></td>
      <td>Interactive browser UI for drawing query windows and visualizing canonical range-tree pruning.</td>
    </tr>
  </tbody>
</table>

<h3>10.1 End-to-End Execution Flow</h3>
<ol>
  <li><strong>Run Full Pipeline:</strong> <code>python3 src/main.py</code> runs the 9-point demonstration, executes all 3,043 correctness checks, and regenerates <code>results/benchmark.csv</code> and <code>results/env_info.txt</code>.</li>
  <li><strong>Generate Plots:</strong> <code>python3 src/plot_results.py</code> renders the three PNG figures into <code>results/figures/</code>.</li>
  <li><strong>Rebuild Deliverables:</strong> <code>python3 docs/generators/build_design_doc_pdf.py</code> and <code>python3 docs/generators/build_report_pdf.py</code> compile the updated HTML documents into <code>deliverables/</code> via headless Chrome.</li>
</ol>

</body>
</html>
"""

html_path = "/tmp/case_study_189_design_doc.html"
os.makedirs(os.path.join(ROOT, "deliverables"), exist_ok=True)
pdf_path = os.path.join(ROOT, "deliverables", "Algorithm_Design_Document.pdf")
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
print("Generated Design Doc PDF:", pdf_path)
