import csv
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIG_DIR = os.path.join(ROOT, "results", "figures")
CSV_PATH = os.path.join(ROOT, "results", "benchmark.csv")

with open(CSV_PATH, newline="", encoding="utf-8") as f:
    _rows = list(csv.DictReader(f))
_by_key = {(r["scenario"], int(r["n"]), r["structure"]): r for r in _rows}

_bf100 = _by_key[("scaling", 100000, "BruteForce")]
_rt100 = _by_key[("scaling", 100000, "RangeTree2D")]
_spd100 = float(_bf100["query_us"]) / float(_rt100["query_us"])
_qstar100 = round(
    ((float(_rt100["build_ms"]) - float(_bf100["build_ms"])) * 1000.0)
    / (float(_bf100["query_us"]) - float(_rt100["query_us"]))
)

def _scen_speedup(key: str) -> tuple[float, float, float]:
    bf = float(_by_key[(key, 50000, "BruteForce")]["query_us"])
    rt = float(_by_key[(key, 50000, "RangeTree2D")]["query_us"])
    return bf, rt, bf / rt

_u_bf, _u_rt, _u_spd = _scen_speedup("uniform_1pct")
_c_bf, _c_rt, _c_spd = _scen_speedup("clustered_1pct")
_d_bf, _d_rt, _d_spd = _scen_speedup("duplicates")
_e_bf, _e_rt, _e_spd = _scen_speedup("empty_region")
_x_bf, _x_rt, _x_spd = _scen_speedup("collinear_x")
_s_bf, _s_rt, _s_spd = _scen_speedup("thin_slab_y")
_l_bf, _l_rt, _l_spd = _scen_speedup("large_25pct")

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Complete Study &amp; Explanation Guide - Case Study No. 189</title>
<style>
  @page {{
    size: A4;
    margin: 18mm 18mm 18mm 18mm;
  }}
  body {{
    font-family: "Helvetica Neue", Arial, Helvetica, sans-serif;
    font-size: 10.5pt;
    line-height: 1.62;
    color: #18201c;
    margin: 0;
  }}
  .cover {{
    padding-top: 4mm;
  }}
  .cover-tag {{
    display: inline-block;
    background: #e6f0ec;
    color: #0f4c3a;
    font-weight: 700;
    font-size: 9.5pt;
    padding: 5px 12px;
    border-radius: 4px;
    letter-spacing: 0.5px;
    margin-bottom: 14px;
  }}
  .cover h1 {{
    font-size: 26pt;
    line-height: 1.18;
    color: #0f4c3a;
    margin: 0 0 12px 0;
  }}
  .cover-sub {{
    font-size: 12.5pt;
    color: #44504a;
    margin-bottom: 24px;
  }}
  .meta-card {{
    background: #f6faf8;
    border: 1pt solid #b9d3c9;
    border-radius: 6px;
    padding: 14px 18px;
    margin-bottom: 24px;
    line-height: 1.85;
  }}
  h2.chapter {{
    font-size: 15pt;
    color: #0f4c3a;
    border-bottom: 1.5pt solid #0f4c3a;
    padding-bottom: 5px;
    margin-top: 22px;
    margin-bottom: 12px;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 11.8pt;
    color: #163026;
    margin-top: 14px;
    margin-bottom: 6px;
    page-break-after: avoid;
  }}
  p {{ margin: 6px 0 10px 0; }}
  ul, ol {{ margin: 6px 0 12px 0; padding-left: 22px; }}
  li {{ margin-bottom: 6px; }}
  .box {{
    background: #f2f7f5;
    border-left: 4px solid #0f4c3a;
    padding: 11px 14px;
    margin: 12px 0 14px 0;
    page-break-inside: avoid;
  }}
  .tip-box {{
    background: #fff9e6;
    border-left: 4px solid #d49b00;
    padding: 11px 14px;
    margin: 12px 0 14px 0;
    page-break-inside: avoid;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0 14px 0;
    font-size: 9.6pt;
    page-break-inside: avoid;
  }}
  th, td {{
    border: 0.6pt solid #66736d;
    padding: 7px 9px;
    text-align: left;
    vertical-align: top;
  }}
  th {{
    background-color: #e6f0ec;
    color: #0f4c3a;
    font-weight: 700;
  }}
  td.num, th.num {{ text-align: right; }}
  code {{
    font-family: "Menlo", "Courier New", monospace;
    font-size: 8.8pt;
    background: #f0f4f2;
    padding: 1px 4px;
    border-radius: 3px;
  }}
  .figure {{
    text-align: center;
    margin: 14px 0 16px 0;
    page-break-inside: avoid;
  }}
  .figure img {{
    max-width: 96%;
    max-height: 230px;
    border: 0.75pt solid #889690;
  }}
  .caption {{
    font-size: 9pt;
    color: #444d49;
    margin-top: 5px;
    font-style: italic;
  }}
  .page-break {{ page-break-before: always; }}
  .qa-item {{
    margin-bottom: 11px;
    padding-bottom: 8px;
    border-bottom: 0.5pt dashed #ccd6d1;
    page-break-inside: avoid;
  }}
  .qa-q {{ font-weight: 700; color: #0f4c3a; }}
</style>
</head>
<body>

<!-- PAGE 1: COVER & TOC -->
<div class="cover">
  <div class="cover-tag">DSA-II CASE STUDY NO. 189 &bull; COMPLETE GUIDE</div>
  <h1>Range Search in a<br>Two-Dimensional Map</h1>
  <div class="cover-sub">
    A Complete, Plain-English &amp; Visual Guide to the Problem, Algorithms, Architecture, Experiments, and Viva Preparation
  </div>
  <div class="meta-card">
    <div><strong>Student:</strong> Ankitraj Jha &nbsp;&bull;&nbsp; <strong>Roll No.:</strong> 150096725050</div>
    <div><strong>Subject:</strong> Data Structures and Algorithms II (B.Tech CSE 2025&ndash;29)</div>
    <div><strong>Institution:</strong> ITM Skills University</div>
    <div><strong>Primary Solution:</strong> 2D Range Tree (<code>RangeTree2D</code>) &nbsp;|&nbsp; <strong>Baseline &amp; Oracle:</strong> <code>BruteForce</code></div>
  </div>

  <h3>What You Will Learn in This Book</h3>
  <table style="font-size:8.6pt; page-break-inside:auto; margin:4px 0;">
    <thead><tr><th style="width:12%; padding:3px 6px;">Chapter</th><th style="padding:3px 6px;">Topic Covered</th></tr></thead>
    <tbody>
      <tr><td><strong>Ch. 1</strong></td><td>The Real-World Story: Why This Problem Exists &amp; Where It Is Used</td></tr>
      <tr><td><strong>Ch. 2</strong></td><td>Understanding the Map Problem Visually (Inclusive Rules &amp; 9-Place Example)</td></tr>
      <tr><td><strong>Ch. 3</strong></td><td>Brute Force Scan &amp; Why Sorting by X Only Fails</td></tr>
      <tr><td><strong>Ch. 4</strong></td><td>How the 2D Range Tree Works (Library Analogy &amp; Visual Tree)</td></tr>
      <tr><td><strong>Ch. 5</strong></td><td>Step-by-Step Hand-Worked Dry Run on Our 9-Point Map</td></tr>
      <tr><td><strong>Ch. 6</strong></td><td>Comparing All Other Options (k-d Trees, Quadtrees, Fractional Cascading)</td></tr>
      <tr><td><strong>Ch. 7</strong></td><td>Smart Engineering Choices &amp; Correctness Invariants</td></tr>
      <tr><td><strong>Ch. 8</strong></td><td>End-to-End Project Workflow &amp; Complete Folder/File Guide</td></tr>
      <tr><td><strong>Ch. 9</strong></td><td>How We Proved Accuracy: 3,043 / 3,043 Automated Oracle Checks</td></tr>
      <tr><td><strong>Ch. 10</strong></td><td>Benchmark Results, Labelled Graphs &amp; Surprising Findings Explained</td></tr>
      <tr><td><strong>Ch. 11</strong></td><td>Limitations, Memory Trade-Offs, Safeguards &amp; Future Upgrade</td></tr>
      <tr><td><strong>Ch. 12</strong></td><td>25 Viva &amp; Exam Questions with Simple, Ready-to-Speak Answers</td></tr>
      <tr><td><strong>Ch. 13</strong></td><td>Visual Guide to All 7 Real-World &amp; Stress Scenarios</td></tr>
      <tr><td><strong>Ch. 14</strong></td><td>Big-O, Break-Even &amp; Memory Math Explained Simply</td></tr>
      <tr><td><strong>Ch. 15</strong></td><td>How Fractional Cascading Works (Visual Upgrade Guide)</td></tr>
      <tr><td><strong>Ch. 16</strong></td><td>Interactive Web Visualizer &amp; 60-Second Viva Presentation Script</td></tr>
      <tr><td><strong>Ch. 17</strong></td><td>Step-by-Step Guide to Using the Interactive Web Demo</td></tr>
      <tr><td><strong>Ch. 18</strong></td><td>10 Common Viva Mistakes &amp; How to Avoid Them</td></tr>
      <tr><td><strong>Ch. 19</strong></td><td>Plain-English Glossary of Every Technical Term Used</td></tr>
      <tr><td><strong>Ch. 20</strong></td><td>Technical Implementation &mdash; How <code>range_search.py</code> Works Under the Hood</td></tr>
      <tr><td><strong>Ch. 21</strong></td><td>Technical Implementation &mdash; Testing, Benchmarking, Plotting &amp; Web Stack</td></tr>
    </tbody>
  </table>
</div>

<!-- CHAPTER 1 -->
<h2 class="chapter">Chapter 1: The Real-World Story &mdash; Why This Problem Exists</h2>
<p>
Every time you open a map application such as <strong>Google Maps</strong>, <strong>Apple Maps</strong>, <strong>Uber</strong>, or <strong>Zomato</strong> on your smartphone, your screen displays only a small rectangular piece of the world. Suppose the app&rsquo;s database stores <strong>100,000+ places</strong> across a city or country &mdash; hospitals, schools, libraries, ATMs, fuel stations, parks, and restaurants.
</p>
<p>
Whenever you drag your finger to pan the map or pinch to zoom in, your phone screen defines a brand-new <strong>axis-aligned rectangle</strong>:
</p>
<div class="box">
  <strong>Core Question:</strong> &ldquo;Given 100,000+ static map locations, find <em>every single location</em> that lies inside (or on the border of) my current rectangular screen &mdash; fast enough that the map feels instant.&rdquo;
</div>

<h3>What This Problem Is NOT (Common Viva Confusion)</h3>
<p>Students sometimes confuse three different map algorithms. Knowing the difference immediately impresses an examiner:</p>
<ul>
  <li><strong>Shortest Path (Dijkstra / A*):</strong> Finds the fastest driving route from Point A to Point B along roads. <em>Not our problem.</em></li>
  <li><strong>Nearest Neighbor:</strong> Finds only the <em>single</em> closest hospital to your current location. <em>Not our problem.</em></li>
  <li><strong>2D Orthogonal Range Search (Our Project):</strong> Finds <strong>ALL</strong> points inside a rectangular region <code>[x1, x2] &times; [y1, y2]</code>.</li>
</ul>

<h3>Where Is 2D Range Search Used in Real Software?</h3>
<table>
  <thead><tr><th style="width:28%;">Industry / Application</th><th>How 2D Range Search Is Used</th></tr></thead>
  <tbody>
    <tr><td><strong>Digital Maps &amp; Navigation</strong></td><td>Loading every landmark, bus stop, or cafe visible inside your phone&rsquo;s current map viewport.</td></tr>
    <tr><td><strong>Ride-Sharing &amp; Delivery</strong></td><td>Finding every available driver or open restaurant inside a rectangular city zone.</td></tr>
    <tr><td><strong>GIS &amp; Urban Planning</strong></td><td>Querying all buildings, trees, water valves, or sensors inside a rectangular district boundary.</td></tr>
    <tr><td><strong>2D Games &amp; CAD Tools</strong></td><td>Camera culling: drawing only the objects currently inside the player&rsquo;s rectangular screen.</td></tr>
    <tr><td><strong>Databases (SQL Indexing)</strong></td><td>Filtering two numerical columns at once (e.g., hotels with <code>price BETWEEN 1000 AND 3000</code> and <code>rating BETWEEN 4.0 AND 5.0</code>).</td></tr>
  </tbody>
</table>

<h3>Why Does the Case Study Say &ldquo;Large and Mostly Static&rdquo;?</h3>
<p>
City landmarks (hospitals, schools, parks, libraries) do not teleport every millisecond. They are mostly <strong>static</strong> (fixed in place). That means we can afford to spend a tiny fraction of a second once (<code>~240 ms</code>) organizing the map into a smart index, so that the thousands of screen queries that follow run in microseconds instead of milliseconds!
</p>

<!-- CHAPTER 2 -->
<h2 class="chapter">Chapter 2: Understanding the Problem Visually</h2>
<p>
To study and verify our algorithms before scaling to 100,000 points, we start with a small, human-readable map containing <strong>9 named places</strong> and a query screen window <code>X in [2.0, 6.0]</code> and <code>Y in [2.0, 7.0]</code>.
</p>

<div class="figure">
  <svg width="620" height="230" viewBox="0 0 620 230" xmlns="http://www.w3.org/2000/svg" style="border: 0.8pt solid #889690; background: #fbfaf7;">
    <text x="310" y="22" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#0f4c3a">Our 9-Place Sample Map &amp; Query Box X[2, 6], Y[2, 7]</text>
    <line x1="55" y1="185" x2="575" y2="185" stroke="#cccccc"/>
    <line x1="55" y1="45" x2="55" y2="185" stroke="#cccccc"/>
    <rect x="180" y="65" width="260" height="100" fill="#e2f2eb" stroke="#0f4c3a" stroke-width="2.2"/>
    <text x="310" y="57" text-anchor="middle" font-size="9.5" font-weight="bold" fill="#0f4c3a">Query Rectangle (Inclusive Borders)</text>
    <!-- Inside -->
    <circle cx="180" cy="122" r="5" fill="#0f4c3a"/><text x="188" y="120" font-size="9.2" font-weight="bold">Hospital (2.0, 3.0) &mdash; Left Edge</text>
    <circle cx="275" cy="165" r="5" fill="#0f4c3a"/><text x="283" y="160" font-size="9.2" font-weight="bold">School (3.5, 2.0) &mdash; Bottom Edge</text>
    <circle cx="310" cy="100" r="5" fill="#0f4c3a"/><text x="318" y="96" font-size="9.2" font-weight="bold">Library (4.0, 5.0) &amp; Bookstore (4.0, 5.0)</text>
    <circle cx="440" cy="65" r="5" fill="#0f4c3a"/><text x="348" y="79" font-size="9.2" font-weight="bold">Park (6.0, 7.0) &mdash; Corner</text>
    <!-- Outside -->
    <circle cx="115" cy="173" r="5" fill="#c0392b"/><text x="65" y="167" font-size="9" fill="#c0392b">Airport (1, 1)</text>
    <circle cx="488" cy="105" r="5" fill="#c0392b"/><text x="496" y="108" font-size="9" fill="#c0392b">Station (6.1, 5)</text>
    <circle cx="275" cy="39" r="5" fill="#c0392b"/><text x="188" y="38" font-size="9" fill="#c0392b">Mall (3.5, 7.5)</text>
    <circle cx="75" cy="200" r="5" fill="#c0392b"/><text x="85" y="203" font-size="9" fill="#c0392b">Warehouse (-2, -3)</text>
    <text x="310" y="220" text-anchor="middle" font-size="9.5" fill="#222222">Expected Sorted Output IDs: [1, 2, 3, 5, 7]</text>
  </svg>
  <div class="caption">Figure 1: Boundary points (Hospital, School, Park) and duplicate coordinates (Library &amp; Bookstore) must all be reported.</div>
</div>

<table>
  <thead>
    <tr><th>ID</th><th>Place Name</th><th>Coordinates (X, Y)</th><th>Inside X[2,6] &amp; Y[2,7]?</th><th>Why?</th></tr>
  </thead>
  <tbody>
    <tr><td>0</td><td>Airport</td><td>(1.0, 1.0)</td><td><strong>NO</strong></td><td>X = 1.0 is left of 2.0</td></tr>
    <tr><td><strong>1</strong></td><td><strong>Hospital</strong></td><td><strong>(2.0, 3.0)</strong></td><td><strong>YES</strong></td><td>Sitting right on the left edge (inclusive)</td></tr>
    <tr><td><strong>2</strong></td><td><strong>Library</strong></td><td><strong>(4.0, 5.0)</strong></td><td><strong>YES</strong></td><td>Strictly inside the rectangle</td></tr>
    <tr><td><strong>3</strong></td><td><strong>Park</strong></td><td><strong>(6.0, 7.0)</strong></td><td><strong>YES</strong></td><td>Sitting right on the top-right corner</td></tr>
    <tr><td>4</td><td>Station</td><td>(6.1, 5.0)</td><td><strong>NO</strong></td><td>X = 6.1 is just outside 6.0</td></tr>
    <tr><td><strong>5</strong></td><td><strong>School</strong></td><td><strong>(3.5, 2.0)</strong></td><td><strong>YES</strong></td><td>Sitting right on the bottom edge</td></tr>
    <tr><td>6</td><td>Mall</td><td>(3.5, 7.5)</td><td><strong>NO</strong></td><td>Y = 7.5 is above 7.0</td></tr>
    <tr><td><strong>7</strong></td><td><strong>Bookstore</strong></td><td><strong>(4.0, 5.0)</strong></td><td><strong>YES</strong></td><td>Same coordinates as Library, distinct ID!</td></tr>
    <tr><td>8</td><td>Warehouse</td><td>(-2.0, -3.0)</td><td><strong>NO</strong></td><td>Far outside the query box</td></tr>
  </tbody>
</table>

<div class="tip-box">
  <strong>Why Duplicate Coordinates Matter:</strong> In real maps, two shops (like Library #2 and Bookstore #7) can sit in the same building at the exact same <code>(4.0, 5.0)</code> coordinates. Our system gives every point a unique integer ID so neither shop is ever dropped or overwritten.
</div>

<!-- CHAPTER 3 -->
<h2 class="chapter">Chapter 3: Brute Force &amp; Why Sorting by X Only Fails</h2>

<h3>Approach 1: Brute Force (Linear Scan)</h3>
<p>
The simplest way to solve this problem is to keep all points in a plain list and, for every search box, loop through every single point one by one and ask four questions:
</p>
<ol>
  <li>Is <code>point.x &gt;= x1</code>?</li>
  <li>Is <code>point.x &lt;= x2</code>?</li>
  <li>Is <code>point.y &gt;= y1</code>?</li>
  <li>Is <code>point.y &lt;= y2</code>?</li>
</ol>
<p>
If all four answers are <em>yes</em>, we add the point&rsquo;s ID to our answer list, then sort the answer IDs at the end.
</p>
<ul>
  <li><strong>Strength:</strong> Zero tree setup (instant build), very low memory (<code>~14.9 MB</code> at 100,000 points), and impossible to get subtle boundary bugs wrong. That is why we also use Brute Force as our <strong>independent correctness oracle</strong> (judge) to check our faster algorithm!</li>
  <li><strong>Weakness:</strong> Even if your screen shows only <strong>10 shops</strong> out of <strong>100,000</strong>, Brute Force still wastes time inspecting all 100,000 points &mdash; every single time you move the map.</li>
</ul>

<h3>Why Can&rsquo;t We Just Sort All Points by X Alone?</h3>
<p>
A very common student idea is: <em>&ldquo;Why not just sort the list by X, use binary search to jump to <code>[x1, x2]</code>, and loop through Y?&rdquo;</em>
</p>
<p>
Think about what happens if your query is a <strong>wide horizontal strip</strong> (covering 90% of the map&rsquo;s width, but only 0.2% of its height &mdash; like searching along a long east-west highway). Binary search on X immediately gives you <strong>90,000 points</strong>! Inside that X-slice, the Y coordinates are completely scrambled, so you still end up scanning 90,000 points one by one!
</p>

<div class="figure">
  <svg width="620" height="175" viewBox="0 0 620 175" xmlns="http://www.w3.org/2000/svg" style="border: 0.8pt solid #889690; background: #ffffff;">
    <text x="310" y="20" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#922b21">Why X-Only Sorting Fails on a Wide Horizontal Strip (Thin Slab Y)</text>
    <rect x="40" y="34" width="540" height="98" fill="#fafafa" stroke="#888"/>
    <!-- Wide X highlight -->
    <rect x="68" y="34" width="484" height="98" fill="#fdecea" stroke="#c0392b" stroke-dasharray="4,3"/>
    <!-- Thin Y query -->
    <rect x="68" y="76" width="484" height="16" fill="#d9efe6" stroke="#0f4c3a" stroke-width="2"/>
    <text x="310" y="88" text-anchor="middle" font-size="8.8" font-weight="bold" fill="#0f4c3a">Actual Query Strip (90% Width &times; 0.2% Height)</text>
    <text x="310" y="54" text-anchor="middle" font-size="8.8" fill="#922b21">X-only sorting forces scanning ALL 90% of points inside this red box because Y is unsorted!</text>
    <text x="310" y="155" text-anchor="middle" font-size="9.2" fill="#222">Solution: Sort by Y inside every X-subtree &rarr; 2D Range Tree finishes this strip 24.2&times; faster!</text>
  </svg>
  <div class="caption">Figure 2: Sorting by X alone collapses on wide horizontal queries. Pre-sorting Y inside tree nodes fixes this completely.</div>
</div>

<!-- CHAPTER 4 -->
<h2 class="chapter">Chapter 4: How the 2D Range Tree Works (Library Analogy)</h2>
<p>
Imagine a giant library with <strong>100,000 books</strong>. Instead of storing books in one random pile, you build a <strong>two-level index</strong>:
</p>
<ol>
  <li><strong>Level 1 (Left-to-Right X-Tree):</strong> Sort all 100,000 points from left to right by X. Put all 100,000 at the Root. Split them into Left Half (first 50,000) and Right Half (next 50,000). Keep splitting halves until each leaf has 1 point.</li>
  <li><strong>Level 2 (Top-to-Bottom Y-Lists):</strong> At <em>every single box (node)</em> in that X-tree, keep a compact list of those same points sorted from bottom to top by Y!</li>
</ol>

<div class="figure">
  <svg width="620" height="225" viewBox="0 0 620 225" xmlns="http://www.w3.org/2000/svg" style="border: 0.8pt solid #889690; background: #ffffff;">
    <text x="310" y="20" text-anchor="middle" font-size="11" font-weight="bold" fill="#0f4c3a">2D Range Tree: Skipping Outside Branches &amp; Searching Canonical Nodes</text>
    <rect x="200" y="34" width="220" height="36" rx="4" fill="#f3f7f5" stroke="#0f4c3a" stroke-width="1.3"/>
    <text x="310" y="49" text-anchor="middle" font-size="9.2" font-weight="bold">Root: All Points [0, n)</text>
    <text x="310" y="62" text-anchor="middle" font-size="8">Stores Y-sorted index list</text>

    <line x1="255" y1="70" x2="150" y2="98" stroke="#333"/>
    <line x1="365" y1="70" x2="470" y2="98" stroke="#333"/>

    <rect x="45" y="98" width="210" height="38" rx="4" fill="#fae5e5" stroke="#c0392b" stroke-width="1.3"/>
    <text x="150" y="114" text-anchor="middle" font-size="9.2" font-weight="bold" fill="#922b21">Disjoint Branch (Outside X)</text>
    <text x="150" y="128" text-anchor="middle" font-size="8" fill="#922b21">SKIPPED IMMEDIATELY</text>

    <rect x="365" y="98" width="210" height="38" rx="4" fill="#fff7df" stroke="#b38600" stroke-width="1.3"/>
    <text x="470" y="114" text-anchor="middle" font-size="9.2" font-weight="bold">Partial Overlap Branch</text>
    <text x="470" y="128" text-anchor="middle" font-size="8">Split into Left &amp; Right children</text>

    <line x1="420" y1="136" x2="365" y2="162" stroke="#333"/>
    <line x1="520" y1="136" x2="555" y2="162" stroke="#333"/>

    <rect x="255" y="162" width="205" height="40" rx="4" fill="#0f4c3a"/>
    <text x="357" y="179" text-anchor="middle" font-size="9.2" font-weight="bold" fill="#fff">Canonical Node (Fully Inside X)</text>
    <text x="357" y="193" text-anchor="middle" font-size="8" fill="#d9efe6">Stop! Binary-search Y-list for [y1, y2]</text>

    <rect x="475" y="162" width="120" height="40" rx="4" fill="#fae5e5" stroke="#c0392b"/>
    <text x="535" y="179" text-anchor="middle" font-size="8.8" font-weight="bold" fill="#922b21">Outside X</text>
    <text x="535" y="193" text-anchor="middle" font-size="8" fill="#922b21">Skipped!</text>
  </svg>
  <div class="caption">Figure 3: Three simple rules at every node &mdash; Skip if outside, Search Y if completely inside, Split if partially overlapping.</div>
</div>

<h3>The Magic of &ldquo;Canonical Nodes&rdquo;</h3>
<p>
Any contiguous range of X-points splits cleanly into at most a handful of <strong>canonical nodes</strong> (about <code>15&ndash;20</code> matching groups out of <code>100,000</code> points, visiting ~<code>58</code> tree nodes total).
</p>
<p>
Why is that so fast? Because once a tree node&rsquo;s entire X-range fits inside your screen&rsquo;s left-to-right range, you <strong>no longer need to check X at all</strong> for any point in that group! Every point in that group already passes the X check, so you jump straight to its Y-sorted list using binary search!
</p>

<!-- CHAPTER 5 -->
<h2 class="chapter">Chapter 5: Step-by-Step Dry Run on Our 9-Point Map</h2>
<p>
Let&rsquo;s trace the exact journey of our 9 places when searching the box <strong><code>X[2.0, 6.0], Y[2.0, 7.0]</code></strong>.
</p>

<h3>Step 1: Sort All 9 Places Left-to-Right (by X, then Y, then ID)</h3>
<table>
  <thead><tr><th>Slot #</th><th>Place (ID)</th><th>X</th><th>Y</th><th>In X[2, 6]?</th></tr></thead>
  <tbody>
    <tr><td>0</td><td>Warehouse (8)</td><td>-2.0</td><td>-3.0</td><td>No (too far left)</td></tr>
    <tr><td>1</td><td>Airport (0)</td><td>1.0</td><td>1.0</td><td>No (too far left)</td></tr>
    <tr><td><strong>2</strong></td><td>Hospital (1)</td><td>2.0</td><td>3.0</td><td><strong>Yes (Start = slot 2)</strong></td></tr>
    <tr><td><strong>3</strong></td><td>School (5)</td><td>3.5</td><td>2.0</td><td><strong>Yes</strong></td></tr>
    <tr><td><strong>4</strong></td><td>Mall (6)</td><td>3.5</td><td>7.5</td><td><strong>Yes</strong></td></tr>
    <tr><td><strong>5</strong></td><td>Library (2)</td><td>4.0</td><td>5.0</td><td><strong>Yes</strong></td></tr>
    <tr><td><strong>6</strong></td><td>Bookstore (7)</td><td>4.0</td><td>5.0</td><td><strong>Yes</strong></td></tr>
    <tr><td><strong>7</strong></td><td>Park (3)</td><td>6.0</td><td>7.0</td><td><strong>Yes (End = before slot 8)</strong></td></tr>
    <tr><td>8</td><td>Station (4)</td><td>6.1</td><td>5.0</td><td>No (too far right)</td></tr>
  </tbody>
</table>

<h3>Step 2: Walk the Tree for Slots [2, 8)</h3>
<div class="figure">
  <svg width="620" height="205" viewBox="0 0 620 205" xmlns="http://www.w3.org/2000/svg" style="border: 0.8pt solid #889690; background: #ffffff;">
    <text x="310" y="18" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#0f4c3a">Exact 11-Node Traversal for Slots [2, 8)</text>
    <!-- Root -->
    <rect x="245" y="28" width="130" height="28" rx="4" fill="#fff7df" stroke="#b38600"/>
    <text x="310" y="46" text-anchor="middle" font-size="8.8" font-weight="bold">[0, 9) Split</text>
    <line x1="280" y1="56" x2="155" y2="78" stroke="#333"/>
    <line x1="340" y1="56" x2="455" y2="78" stroke="#333"/>
    <!-- Level 1 -->
    <rect x="95" y="78" width="120" height="28" rx="4" fill="#fff7df" stroke="#b38600"/>
    <text x="155" y="96" text-anchor="middle" font-size="8.8" font-weight="bold">[0, 4) Split</text>
    <rect x="395" y="78" width="120" height="28" rx="4" fill="#fff7df" stroke="#b38600"/>
    <text x="455" y="96" text-anchor="middle" font-size="8.8" font-weight="bold">[4, 9) Split</text>
    <!-- Level 2 -->
    <line x1="125" y1="106" x2="70" y2="128" stroke="#333"/>
    <line x1="185" y1="106" x2="225" y2="128" stroke="#333"/>
    <rect x="15" y="128" width="110" height="32" rx="4" fill="#fae5e5" stroke="#c0392b"/>
    <text x="70" y="143" text-anchor="middle" font-size="8.5" font-weight="bold" fill="#922b21">[0, 2) Skipped</text>
    <text x="70" y="155" text-anchor="middle" font-size="7.5" fill="#922b21">Warehouse, Airport</text>

    <rect x="160" y="128" width="130" height="32" rx="4" fill="#0f4c3a"/>
    <text x="225" y="143" text-anchor="middle" font-size="8.5" font-weight="bold" fill="#fff">[2, 4) Canonical</text>
    <text x="225" y="155" text-anchor="middle" font-size="7.5" fill="#d9efe6">Finds Hospital(1), School(5)</text>

    <line x1="425" y1="106" x2="365" y2="128" stroke="#333"/>
    <line x1="485" y1="106" x2="535" y2="128" stroke="#333"/>
    <rect x="305" y="128" width="125" height="32" rx="4" fill="#0f4c3a"/>
    <text x="367" y="143" text-anchor="middle" font-size="8.5" font-weight="bold" fill="#fff">[4, 6) Canonical</text>
    <text x="367" y="155" text-anchor="middle" font-size="7.5" fill="#d9efe6">Finds Library(2), skips Mall</text>

    <rect x="460" y="128" width="145" height="32" rx="4" fill="#fff7df" stroke="#b38600"/>
    <text x="532" y="143" text-anchor="middle" font-size="8.5" font-weight="bold">[6, 9) Splits to Leaves</text>
    <text x="532" y="155" text-anchor="middle" font-size="7.5">Bookstore(7), Park(3); skips Station</text>

    <text x="310" y="190" text-anchor="middle" font-size="9" font-weight="bold" fill="#0f4c3a">Collected IDs: [1, 5, 2, 7, 3] &rarr; Sorted Final Output: [1, 2, 3, 5, 7]</text>
  </svg>
  <div class="caption">Figure 4: Notice how Mall (Y=7.5) is filtered out inside [4, 6), while Station (X=6.1) is skipped completely!</div>
</div>

<!-- CHAPTER 6 -->
<h2 class="chapter">Chapter 6: Comparing All Other Options</h2>
<p>
Why did we pick a <strong>2D Range Tree</strong> over every other spatial data structure? Here is an honest, plain-English comparison of all 6 options:
</p>

<table>
  <thead>
    <tr><th style="width:22%;">Algorithm</th><th style="width:16%;">Search Speed</th><th style="width:15%;">Memory</th><th>Real-World Strengths &amp; Weaknesses</th></tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Brute Force Scan</strong></td>
      <td>Slow: <code>O(n)</code></td>
      <td>Tiny: <code>O(n)</code></td>
      <td>Best for tiny maps (&lt; 50 pins) or 1-off queries. Repeats full scan on every zoom.</td>
    </tr>
    <tr>
      <td><strong>Sort by X Only</strong></td>
      <td><code>O(n)</code> worst</td>
      <td>Tiny: <code>O(n)</code></td>
      <td>Fast on narrow vertical strips, but collapses on wide horizontal strips because Y is unsorted.</td>
    </tr>
    <tr>
      <td><strong>2D k-d Tree</strong></td>
      <td><code>O(&radic;n + k)</code></td>
      <td>Small: <code>O(n)</code></td>
      <td>Great when memory is tight, but slows down on thin strips and clustered/duplicate pins.</td>
    </tr>
    <tr>
      <td><strong>Quadtree / Grid</strong></td>
      <td>Unpredictable</td>
      <td>Medium</td>
      <td>Divides map into 4 squares; becomes very deep/slow if thousands of pins share one small spot.</td>
    </tr>
    <tr>
      <td><strong>2D Range Tree (Ours)</strong></td>
      <td><strong><code>O(log<sup>2</sup> n + k)</code></strong></td>
      <td><code>O(n log n)</code></td>
      <td><strong>Guaranteed fast worst-case</strong> on any box shape, clustered pins, or duplicate coordinates.</td>
    </tr>
    <tr>
      <td><strong>+ Fractional Cascading</strong></td>
      <td><strong><code>O(log n + k)</code></strong></td>
      <td><code>O(n log n)</code></td>
      <td>Links parent Y-lists to child Y-lists to avoid repeating Y binary searches. Recommended next step.</td>
    </tr>
  </tbody>
</table>

<!-- CHAPTER 7 -->
<h2 class="chapter">Chapter 7: Smart Engineering Choices &amp; 3 Correctness Rules</h2>
<p>
Even a great textbook algorithm can become slow or buggy if implemented carelessly. Here are the key engineering decisions inside our project:
</p>
<ul>
  <li><strong>1. Strict Tie-Breaking (`(x, y, id)`):</strong> If 50,000 points all have the exact same X-coordinate (our <em>Collinear X</em> test), a naive tree could become lopsided. Sorting by <code>(x, y, id)</code> guarantees every point has a unique rank, keeping the tree perfectly balanced.</li>
  <li><strong>2. Memory-Saving Integer Arrays:</strong> Instead of copying full point objects into every level of the tree, each node stores compact 4-byte integers (<code>array('i')</code>) pointing back to the single master list &mdash; cutting memory dramatically.</li>
  <li><strong>3. Fast Bottom-Up Building via Timsort:</strong> Instead of re-sorting Y-lists from scratch at every tree node (which would take <code>O(n log<sup>2</sup> n)</code>), each parent merges its two already-sorted child Y-lists using Python&rsquo;s built-in Timsort in linear time &mdash; keeping total build time <strong><code>O(n log n)</code></strong>.</li>
  <li><strong>4. Strict Input Safety Checks:</strong> Rejects broken inputs (<code>NaN</code>, <code>&plusmn;infinity</code>, inverted boxes where <code>x1 &gt; x2</code>, duplicate IDs, and even Python booleans like <code>True</code> pretending to be ID <code>1</code>).</li>
</ul>

<h3>Three Correctness Invariants (Rules That Must Always Be True)</h3>
<ol>
  <li><strong>Rule 1 &mdash; Clean Inputs:</strong> Every map point has valid finite coordinates and a unique integer ID; every query box has valid ordered edges.</li>
  <li><strong>Rule 2 &mdash; Perfect Subtree Sorting:</strong> Every node in the tree contains the exact right slice of points, and its Y-list is always a 100% complete, Y-sorted permutation of those points.</li>
  <li><strong>Rule 3 &mdash; Zero Misses, Zero Duplicates:</strong> The canonical nodes visited by a query form a clean, non-overlapping cover of the X-window, guaranteeing our Range Tree always returns the <strong>exact same sorted IDs</strong> as Brute Force.</li>
</ol>

<!-- CHAPTER 8 -->
<h2 class="chapter">Chapter 8: End-to-End Workflow &amp; Every Project File</h2>
<div class="figure">
  <svg width="620" height="190" viewBox="0 0 620 190" xmlns="http://www.w3.org/2000/svg" style="border: 0.8pt solid #889690; background: #fbfaf7;">
    <rect x="18" y="25" width="125" height="45" rx="5" fill="#e6f0ec" stroke="#0f4c3a"/>
    <text x="80" y="44" text-anchor="middle" font-size="9" font-weight="bold">1. Input Map Data</text>
    <text x="80" y="58" text-anchor="middle" font-size="8">datasets/map_dataset.csv</text>

    <line x1="143" y1="47" x2="170" y2="47" stroke="#0f4c3a" stroke-width="1.5"/>
    <polygon points="170,43 178,47 170,51" fill="#0f4c3a"/>

    <rect x="178" y="25" width="125" height="45" rx="5" fill="#0f4c3a"/>
    <text x="240" y="44" text-anchor="middle" font-size="9" font-weight="bold" fill="#fff">2. Verify Accuracy</text>
    <text x="240" y="58" text-anchor="middle" font-size="8" fill="#d9efe6">3,043 tests must pass</text>

    <line x1="303" y1="47" x2="330" y2="47" stroke="#0f4c3a" stroke-width="1.5"/>
    <polygon points="330,43 338,47 330,51" fill="#0f4c3a"/>

    <rect x="338" y="25" width="125" height="45" rx="5" fill="#e6f0ec" stroke="#0f4c3a"/>
    <text x="400" y="44" text-anchor="middle" font-size="9" font-weight="bold">3. Speed &amp; Memory</text>
    <text x="400" y="58" text-anchor="middle" font-size="8">1k to 100k + 7 scenarios</text>

    <line x1="463" y1="47" x2="490" y2="47" stroke="#0f4c3a" stroke-width="1.5"/>
    <polygon points="490,43 498,47 490,51" fill="#0f4c3a"/>

    <rect x="498" y="25" width="105" height="45" rx="5" fill="#fff5d6" stroke="#b38600"/>
    <text x="550" y="44" text-anchor="middle" font-size="9" font-weight="bold">4. Save Results</text>
    <text x="550" y="58" text-anchor="middle" font-size="8">CSV + Machine Info</text>

    <line x1="550" y1="70" x2="550" y2="105" stroke="#0f4c3a" stroke-width="1.5"/>
    <polygon points="546,105 550,113 554,105" fill="#0f4c3a"/>

    <rect x="370" y="113" width="233" height="45" rx="5" fill="#e6f0ec" stroke="#0f4c3a"/>
    <text x="486" y="132" text-anchor="middle" font-size="9" font-weight="bold">5. Draw 3 Labelled Graphs</text>
    <text x="486" y="146" text-anchor="middle" font-size="8">Speed scaling, Build/Memory, 7 Scenarios</text>

    <line x1="370" y1="135" x2="338" y2="135" stroke="#0f4c3a" stroke-width="1.5"/>
    <polygon points="338,131 330,135 338,139" fill="#0f4c3a"/>

    <rect x="18" y="113" width="312" height="45" rx="5" fill="#0f4c3a"/>
    <text x="174" y="132" text-anchor="middle" font-size="9" font-weight="bold" fill="#fff">6. Final Deliverables &amp; Live Web Demo</text>
    <text x="174" y="146" text-anchor="middle" font-size="8" fill="#d9efe6">Design Doc PDF, 7-Page Report PDF, 5-Slide Deck, Live Website</text>
  </svg>
  <div class="caption">Figure 5: Complete data pipeline from datasets/map_dataset.csv through testing, benchmarking, plotting, and PDFs.</div>
</div>

<table>
  <thead><tr><th style="width:30%;">Folder / File</th><th>Plain-English Job</th></tr></thead>
  <tbody>
    <tr><td><code>datasets/map_dataset.csv</code></td><td>Single input dataset holding 100,000 reproducible 2D map coordinates (<code>id,x,y</code>).</td></tr>
    <tr><td><code>src/range_search.py</code></td><td>Core engine holding <code>BruteForce</code>, <code>RangeTree2D</code>, and input validation. Zero printing or file I/O.</td></tr>
    <tr><td><code>src/tests.py</code></td><td>Runs the 9-point map demo plus 3,043 automated correctness &amp; edge-case checks.</td></tr>
    <tr><td><code>src/benchmark.py</code></td><td>Loads <code>map_dataset.csv</code>, checks accuracy before timing, runs scaling &amp; 7 scenarios, saves CSV.</td></tr>
    <tr><td><code>src/plot_results.py</code></td><td>Reads <code>results/benchmark.csv</code> and draws the 3 PNG charts into <code>results/figures/</code>.</td></tr>
    <tr><td><code>src/main.py</code></td><td>Single start button: runs Demo &rarr; Tests &rarr; Benchmarks in one command.</td></tr>
    <tr><td><code>results/</code></td><td>Measured <code>benchmark.csv</code>, hardware specs (<code>env_info.txt</code>), and 3 PNG charts.</td></tr>
    <tr><td><code>deliverables/</code></td><td>Submission PDFs &amp; slides (Design Doc, 7-page Report, 5-slide Presentation).</td></tr>
    <tr><td><code>docs/</code></td><td>PDF generator scripts (<code>generators/</code>) and study/NotebookLM guides (<code>viva_prep/</code>).</td></tr>
    <tr><td><code>web/</code></td><td>Interactive website (<code>https://map-2d.vercel.app/</code>) to visually test boxes on a live map.</td></tr>
  </tbody>
</table>

<!-- CHAPTER 9 -->
<h2 class="chapter">Chapter 9: How We Proved Accuracy (3,043 / 3,043 Checks)</h2>
<p>
Fast code is useless if it misses even one hospital or returns a duplicate ID. To prove <code>RangeTree2D</code> is 100% bug-free, we used <strong>Differential Oracle Testing</strong>: we trust the simple <code>BruteForce</code> scan as our &ldquo;judge&rdquo; (oracle) and verify that <code>RangeTree2D</code> gives the <strong>exact same answer</strong> on every test.
</p>
<table>
  <thead><tr><th>Test Category</th><th>What We Tested</th><th>Why It Matters</th></tr></thead>
  <tbody>
    <tr><td><strong>9-Point Hand-Worked Map</strong></td><td><code>Hospital, Library, Park, School, Bookstore</code></td><td>Easy-to-verify visual baseline including edges, corners &amp; duplicates.</td></tr>
    <tr><td><strong>Minimal &amp; Empty Inputs</strong></td><td>Empty map (0 pins), 1 pin inside, 1 pin outside</td><td>Ensures no crash or division-by-zero on empty/tiny datasets.</td></tr>
    <tr><td><strong>Duplicates &amp; Collinear</strong></td><td>3 identical points at (3,4); vertical line at X=5</td><td>Proves tie-breaking works and no points are dropped.</td></tr>
    <tr><td><strong>Invalid Inputs (20 checks)</strong></td><td><code>NaN</code>, <code>&plusmn;inf</code>, inverted box, dup ID, string/bool ID</td><td>Confirms bad data is rejected cleanly with <code>ValueError</code>.</td></tr>
    <tr><td><strong>1,000 Random Stress Maps</strong></td><td>1,000 random duplicate-heavy maps &times; 3 checks</td><td>Tests 3,000 random edge combinations automatically (seed=42).</td></tr>
    <tr><td><strong>Pre-Timing Batch Checks</strong></td><td>All 30 queries on every benchmark size &amp; scenario</td><td>Guarantees benchmarked timings are measured on 100% accurate results.</td></tr>
  </tbody>
</table>

<!-- CHAPTER 10 -->
<h2 class="chapter">Chapter 10: Experimental Benchmarks &amp; Visual Graphs</h2>
<p>
All benchmarks were run on <strong>macOS 27.2.1 (Apple M4, 16 GB RAM, Python 3.14.0)</strong> using <code>datasets/map_dataset.csv</code>. Every timing is the median of 3 runs.
</p>

<table>
  <thead>
    <tr><th class="num">N (Points)</th><th>Method</th><th class="num">Build (ms)</th><th class="num">Query (&mu;s)</th><th class="num">Memory</th><th class="num">Node Visits</th><th class="num">Speedup</th></tr>
  </thead>
  <tbody>
    <tr><td class="num">1,000</td><td>Brute Force</td><td class="num">0.07</td><td class="num">21.40</td><td class="num">153 KB</td><td class="num">1,000</td><td class="num">1.0&times;</td></tr>
    <tr><td class="num">1,000</td><td><strong>RangeTree2D</strong></td><td class="num">1.34</td><td class="num"><strong>12.57</strong></td><td class="num">563 KB</td><td class="num"><strong>29.7</strong></td><td class="num"><strong>1.7&times;</strong></td></tr>
    <tr><td class="num">10,000</td><td>Brute Force</td><td class="num">0.84</td><td class="num">208.48</td><td class="num">1.5 MB</td><td class="num">10,000</td><td class="num">1.0&times;</td></tr>
    <tr><td class="num">10,000</td><td><strong>RangeTree2D</strong></td><td class="num">16.77</td><td class="num"><strong>26.76</strong></td><td class="num">5.8 MB</td><td class="num"><strong>45.2</strong></td><td class="num"><strong>7.8&times;</strong></td></tr>
    <tr><td class="num">50,000</td><td>Brute Force</td><td class="num">4.26</td><td class="num">1,036.81</td><td class="num">7.7 MB</td><td class="num">50,000</td><td class="num">1.0&times;</td></tr>
    <tr><td class="num">50,000</td><td><strong>RangeTree2D</strong></td><td class="num">107.32</td><td class="num"><strong>91.20</strong></td><td class="num">29.3 MB</td><td class="num"><strong>53.6</strong></td><td class="num"><strong>11.4&times;</strong></td></tr>
    <tr><td class="num">100,000</td><td>Brute Force</td><td class="num">11.48</td><td class="num">2,022.15</td><td class="num">14.9 MB</td><td class="num">100,000</td><td class="num">1.0&times;</td></tr>
    <tr><td class="num">100,000</td><td><strong>RangeTree2D</strong></td><td class="num">240.42</td><td class="num"><strong>156.01</strong></td><td class="num">57.5 MB</td><td class="num"><strong>58.3</strong></td><td class="num"><strong>{_spd100:.1f}&times;</strong></td></tr>
  </tbody>
</table>

<div class="figure">
  <img src="file://{os.path.join(FIG_DIR, 'query_time_vs_n.png')}" alt="Query Time vs N">
  <div class="caption">Figure 6: Brute Force climbs linearly with map size, while RangeTree2D stays almost flat (~156 &mu;s at 100k).</div>
</div>

<div class="figure">
  <img src="file://{os.path.join(FIG_DIR, 'memory_and_build.png')}" alt="Build Time and Memory">
  <div class="caption">Figure 7: The trade-off &mdash; RangeTree2D takes ~240 ms to build and ~57.5 MB RAM at 100k, paying off after ~{_qstar100} searches.</div>
</div>

<h3>Seven Real-World Stress Scenarios (50,000 Points)</h3>
<div class="figure">
  <img src="file://{os.path.join(FIG_DIR, 'scenario_comparison.png')}" alt="Scenario Comparison">
  <div class="caption">Figure 8: RangeTree2D dominates 6 scenarios and ties only when the output itself contains 12,505+ points (25% of the map).</div>
</div>

<ul>
  <li><strong>Empty Query Region ({_e_spd:.1f}&times; faster &mdash; {_e_rt:.1f} &mu;s vs {_e_bf:.1f} &mu;s):</strong> When zooming over an empty area, Brute Force still scans all 50,000 pins! RangeTree2D checks ~57 tree groups, finds empty Y-slices, and finishes immediately.</li>
  <li><strong>Thin Slab Y ({_s_spd:.1f}&times; faster &mdash; {_s_rt:.1f} &mu;s vs {_s_bf:.1f} &mu;s):</strong> Proves why sorted Y-lists inside every node are essential for wide horizontal searches.</li>
  <li><strong>Collinear X ({_x_spd:.1f}&times; faster) &amp; Duplicates ({_d_spd:.1f}&times; faster):</strong> Even when all 50,000 points share X=5000 or sit on a 20&times;20 grid, composite sorting keeps the tree balanced.</li>
  <li><strong>Clustered ({_c_spd:.1f}&times; faster) &amp; Uniform ({_u_spd:.1f}&times; faster):</strong> City-like clusters still benefit strongly from pruning outside clusters.</li>
  <li><strong>Large Box Covering 25% of Map ({_l_spd:.2f}&times; &mdash; {_l_rt:.1f} &mu;s vs {_l_bf:.1f} &mu;s):</strong> When 12,505 points match, simply collecting and sorting 12,505 IDs dominates both algorithms!</li>
</ul>

<!-- CHAPTER 11 -->
<h2 class="chapter">Chapter 11: Limitations, Safeguards &amp; Next Upgrade</h2>
<ul>
  <li><strong>Limitation 1 &mdash; Static Dataset:</strong> Our RangeTree2D is built once (<code>build()</code>). Adding or deleting pins online requires rebuilding the tree (<code>~240 ms</code> at 100k points). That is ideal for mostly static maps, not high-frequency live tracking.</li>
  <li><strong>Limitation 2 &mdash; Memory Trade-Off:</strong> Storing Y-lists at every depth uses <code>O(n log n)</code> memory (<code>57.5 MB</code> vs <code>14.9 MB</code> at 100k). On massive datasets (10M+ points), memory-budget safeguards or disk/k-d indexing are required.</li>
  <li><strong>Limitation 3 &mdash; Huge Output Boxes:</strong> When a query returns a large fraction of the entire map (25%+), no spatial index can beat the <code>O(k log k)</code> cost of reporting and sorting <code>k</code> IDs.</li>
</ul>

<div class="box">
  <strong>Recommended Follow-Up Experiment: Fractional Cascading</strong><br>
  Right now, RangeTree2D runs a fresh binary search on Y at each of the ~15&ndash;20 canonical nodes (<code>O(log<sup>2</sup> n + k)</code>). With <strong>Fractional Cascading</strong>, each item in a parent&rsquo;s Y-list stores direct &ldquo;shortcut pointers&rdquo; to its children&rsquo;s Y-lists &mdash; meaning we binary-search Y <em>only once</em> at the root and follow pointers downward in <code>O(log n + k)</code> time!
</div>

<!-- CHAPTER 12 -->
<h2 class="chapter">Chapter 12: 25 Viva Questions &amp; Ready-to-Speak Answers</h2>

<div class="qa-item"><div class="qa-q">1. What problem does your case study solve?</div><div>2D Orthogonal Range Search: retrieving the sorted IDs of all static map points inside or on the border of a rectangle <code>[x1, x2] &times; [y1, y2]</code>.</div></div>
<div class="qa-item"><div class="qa-q">2. Is this shortest-path or nearest-neighbor search?</div><div>No. Shortest path finds a route (Dijkstra) and nearest neighbor finds 1 closest point; range search returns <em>every</em> point inside a rectangular area.</div></div>
<div class="qa-item"><div class="qa-q">3. Where is this used in real life?</div><div>Google/Apple Maps viewports, Uber/Zomato nearby search, GIS urban planning, 2D game culling, and 2D database range queries.</div></div>
<div class="qa-item"><div class="qa-q">4. Why did you implement Brute Force if it is slow?</div><div>As our simple <code>O(n)</code> baseline and our independent correctness oracle (verified across 3,043 checks).</div></div>
<div class="qa-item"><div class="qa-q">5. Why isn&rsquo;t sorting by X alone enough?</div><div>Inside an X-slice <code>[lo, hi)</code>, Y is still unsorted, so wide horizontal queries (<code>Thin Slab Y</code>) still scan up to <code>O(n)</code> points.</div></div>
<div class="qa-item"><div class="qa-q">6. How does RangeTree2D solve that?</div><div>It builds a balanced binary tree on X and stores a Y-sorted index list inside every tree node.</div></div>
<div class="qa-item"><div class="qa-q">7. What is a canonical node?</div><div>A tree node whose entire X-range fits inside <code>[lo, hi)</code>, so we stop recursing down X and binary-search its Y-list directly.</div></div>
<div class="qa-item"><div class="qa-q">8. How many nodes does a query visit at 100,000 points?</div><div>About 58.3 tree nodes on average, compared to scanning all 100,000 points in Brute Force.</div></div>
<div class="qa-item"><div class="qa-q">9. Why is query complexity O(log<sup>2</sup> n + k)?</div><div>We visit <code>O(log n)</code> canonical nodes and run an <code>O(log n)</code> Y binary search at each, plus <code>O(k)</code> to collect <code>k</code> matching points.</div></div>
<div class="qa-item"><div class="qa-q">10. Why does build take O(n log n) instead of O(n log<sup>2</sup> n)?</div><div>Each parent merges two already-sorted child Y-lists bottom-up in linear <code>O(r - l)</code> time via Python&rsquo;s adaptive Timsort.</div></div>
<div class="qa-item"><div class="qa-q">11. Why store 4-byte integer indices instead of Point objects?</div><div>Storing compact C integer indices (<code>array('i')</code>) referencing one master list avoids duplicating heavy Python objects across every tree level.</div></div>
<div class="qa-item"><div class="qa-q">12. How do you handle duplicate (x, y) coordinates?</div><div>By sorting on composite key <code>(x, y, id)</code>. Unique IDs break all ties deterministically so no point is ever lost.</div></div>
<div class="qa-item"><div class="qa-q">13. How do you handle 50,000 collinear points with the same X?</div><div>Composite <code>(x, y, id)</code> sorting keeps the binary tree balanced even when every X value is identical (21.9&times; faster than Brute Force).</div></div>
<div class="qa-item"><div class="qa-q">14. Why reject boolean IDs in validation?</div><div>In Python <code>bool</code> subclasses <code>int</code>, so we explicitly block <code>True</code>/<code>False</code> from acting as IDs <code>1</code>/<code>0</code>.</div></div>
<div class="qa-item"><div class="qa-q">15. What happens on an empty map or inverted rectangle?</div><div>Empty map returns <code>[]</code>; inverted bounds (<code>x1 &gt; x2</code> or <code>y1 &gt; y2</code>) or <code>NaN</code>/<code>&plusmn;inf</code> raise <code>ValueError</code>.</div></div>
<div class="qa-item"><div class="qa-q">16. Why is RangeTree2D better than a k-d tree here?</div><div>A k-d tree has <code>O(&radic;n + k)</code> worst-case queries and degrades on thin strips &amp; clusters; RangeTree2D guarantees <code>O(log<sup>2</sup> n + k)</code>.</div></div>
<div class="qa-item"><div class="qa-q">17. Why did Brute Force win on the 9-point map?</div><div>On tiny inputs (9 points), recursive tree traversal overhead exceeds a simple 9-element loop.</div></div>
<div class="qa-item"><div class="qa-q">18. When does RangeTree2D pay back its build time at 100k?</div><div>After approximately <strong>~{_qstar100} queries</strong> on the 1% uniform window.</div></div>
<div class="qa-item"><div class="qa-q">19. Why is Empty Query Region 56.6&times; faster?</div><div>Brute Force still scans all 50,000 points, while RangeTree2D sees empty Y-slices in 25.8 &mu;s.</div></div>
<div class="qa-item"><div class="qa-q">20. Why does a 25%-area huge box tie (~1.00&times;)?</div><div>Returning and sorting 12,505 IDs takes <code>O(k log k)</code> work in both algorithms, dominating search time.</div></div>
<div class="qa-item"><div class="qa-q">21. What is the memory trade-off at 100,000 points?</div><div>RangeTree2D uses ~57.5 MB (<code>O(n log n)</code>) vs ~14.9 MB for Brute Force (<code>O(n)</code>).</div></div>
<div class="qa-item"><div class="qa-q">22. What if points are added or deleted constantly?</div><div>Static RangeTree2D requires a rebuild (~240 ms at 100k), so dynamic updates would need dynamic balanced trees.</div></div>
<div class="qa-item"><div class="qa-q">23. Why keep range_search.py separate from tests &amp; benchmarks?</div><div>Clean modularity: pure algorithm logic has zero print/file I/O so it can be tested and reused independently.</div></div>
<div class="qa-item"><div class="qa-q">24. Why say node visits and speedup are &ldquo;correlated&rdquo;?</div><div>Because wall-clock runtime also reflects Python interpreter overhead, cache locality, and constant factors &mdash; not just visit counts.</div></div>
<div class="qa-item"><div class="qa-q">25. What is your recommended future improvement?</div><div>Implementing <strong>Fractional Cascading</strong> to lower unsorted query complexity from <code>O(log<sup>2</sup> n + k)</code> to <code>O(log n + k)</code>.</div></div>

<!-- CHAPTER 13 -->
<h2 class="chapter">Chapter 13: Visual Guide to All 7 Benchmark Scenarios</h2>
<p>
To make sure our 2D Range Tree doesn&rsquo;t just look fast on one lucky dataset, we tested it on <strong>seven completely different map situations</strong> at 50,000 points:
</p>

<div class="figure">
  <svg width="620" height="230" viewBox="0 0 620 230" xmlns="http://www.w3.org/2000/svg" style="border: 0.8pt solid #889690; background: #fbfaf7;">
    <text x="310" y="20" text-anchor="middle" font-size="11" font-weight="bold" fill="#0f4c3a">How Each Map Scenario Looks Visually</text>
    <!-- Box 1: Uniform -->
    <rect x="20" y="34" width="135" height="80" fill="#fff" stroke="#777"/><rect x="65" y="60" width="35" height="28" fill="#d9efe6" stroke="#0f4c3a"/>
    <text x="87" y="106" text-anchor="middle" font-size="8.5" font-weight="bold">1. Uniform (13.7&times;)</text>
    <!-- Box 2: Clustered -->
    <rect x="170" y="34" width="135" height="80" fill="#fff" stroke="#777"/>
    <circle cx="205" cy="58" r="10" fill="#ccc"/><circle cx="268" cy="58" r="10" fill="#ccc"/><circle cx="205" cy="92" r="10" fill="#ccc"/>
    <rect x="195" y="48" width="24" height="22" fill="#d9efe6" fill-opacity="0.7" stroke="#0f4c3a"/>
    <text x="237" y="106" text-anchor="middle" font-size="8.5" font-weight="bold">2. Clustered (9.7&times;)</text>
    <!-- Box 3: Duplicates -->
    <rect x="320" y="34" width="135" height="80" fill="#fff" stroke="#777"/>
    <circle cx="355" cy="65" r="4" fill="#0f4c3a"/><circle cx="385" cy="65" r="4" fill="#0f4c3a"/><circle cx="415" cy="65" r="4" fill="#0f4c3a"/>
    <rect x="372" y="54" width="26" height="24" fill="#d9efe6" fill-opacity="0.6" stroke="#0f4c3a"/>
    <text x="387" y="106" text-anchor="middle" font-size="8.5" font-weight="bold">3. Duplicates (18.9&times;)</text>
    <!-- Box 4: Empty -->
    <rect x="470" y="34" width="135" height="80" fill="#fff" stroke="#777"/>
    <rect x="512" y="55" width="48" height="34" fill="#fdecea" stroke="#c0392b"/>
    <text x="537" y="106" text-anchor="middle" font-size="8.5" font-weight="bold">4. Empty Hole (56.6&times;)</text>
    <!-- Box 5: Collinear -->
    <rect x="75" y="132" width="145" height="80" fill="#fff" stroke="#777"/>
    <line x1="147" y1="138" x2="147" y2="195" stroke="#0f4c3a" stroke-width="3"/>
    <rect x="130" y="152" width="34" height="26" fill="#d9efe6" fill-opacity="0.6" stroke="#0f4c3a"/>
    <text x="147" y="205" text-anchor="middle" font-size="8.5" font-weight="bold">5. Collinear X (21.9&times;)</text>
    <!-- Box 6: Thin Slab -->
    <rect x="240" y="132" width="145" height="80" fill="#fff" stroke="#777"/>
    <rect x="250" y="162" width="125" height="10" fill="#d9efe6" stroke="#0f4c3a"/>
    <text x="312" y="205" text-anchor="middle" font-size="8.5" font-weight="bold">6. Thin Slab Y (24.2&times;)</text>
    <!-- Box 7: Large 25% -->
    <rect x="405" y="132" width="145" height="80" fill="#fff" stroke="#777"/>
    <rect x="435" y="142" width="85" height="48" fill="#fff5d6" stroke="#b38600" stroke-width="1.5"/>
    <text x="477" y="205" text-anchor="middle" font-size="8.5" font-weight="bold">7. Huge 25% Box (1.00&times;)</text>
  </svg>
  <div class="caption">Figure 9: All seven workloads tested at 50,000 points, covering normal, clustered, tied, empty, thin-strip, and output-bound cases.</div>
</div>

<ul>
  <li><strong>Uniform (1%):</strong> Points spread evenly like rural towns; Range Tree skips 99% of the map.</li>
  <li><strong>Clustered (4 groups):</strong> Simulates 4 dense cities with empty countryside between them.</li>
  <li><strong>Duplicates (20&times;20 grid):</strong> Hundreds of pins stacked on the exact same coordinates.</li>
  <li><strong>Empty Region:</strong> A carved-out empty zone (like a lake or desert) where 0 points match.</li>
  <li><strong>Collinear X:</strong> All 50,000 pins share the exact same X-coordinate (e.g., along one vertical road).</li>
  <li><strong>Thin Slab Y:</strong> Very wide horizontal strip (90% width &times; 0.2% height) &mdash; the hardest test for X-only or k-d trees.</li>
  <li><strong>Large Rect (25%):</strong> Returns 12,505 points; writing and sorting that huge list dominates runtime for both methods.</li>
</ul>

<!-- CHAPTER 14 -->
<h2 class="chapter">Chapter 14: Big-O, Break-Even &amp; Memory Math Made Simple</h2>
<p>
You do not need scary calculus to explain Big-O in a viva. Here is what each formula means in real numbers when <strong><code>N = 100,000</code></strong>:
</p>

<table>
  <thead><tr><th>Formula</th><th>What It Means at 100,000 Points</th><th>Plain-English Meaning</th></tr></thead>
  <tbody>
    <tr><td><strong><code>O(n)</code></strong> (Brute Force Query)</td><td><code>100,000</code> steps</td><td>Work grows 1-to-1 with map size. Double the map &rarr; double the wait.</td></tr>
    <tr><td><strong><code>O(log n)</code></strong> (Binary Search)</td><td><code>~17</code> steps</td><td>Halving 100,000 repeatedly takes only 17 steps!</td></tr>
    <tr><td><strong><code>O(log<sup>2</sup> n)</code></strong> (Range Tree Search)</td><td><code>~17 &times; 17</code> worst-case</td><td>Visiting ~17 groups and doing ~17-step Y binary search at each (~58 total visits).</td></tr>
    <tr><td><strong><code>O(n log n)</code></strong> (Build &amp; Memory)</td><td><code>~1,700,000</code> units</td><td>Slightly larger than <code>n</code>, which is why build takes 240 ms and RAM is 57.5 MB.</td></tr>
    <tr><td><strong><code>O(k log k)</code></strong> (Sort Results)</td><td>Depends on <code>k</code> matches</td><td>If <code>k = 12,505</code> matches, sorting those results dominates both algorithms!</td></tr>
  </tbody>
</table>

<h3>How the Break-Even Formula Works (<code>~{_qstar100}</code> Searches)</h3>
<div class="box">
  <strong>Extra Build Time:</strong> <code>240.42 ms &minus; 11.48 ms = 228.94 ms</code> (<code>228,939 &mu;s</code>)<br>
  <strong>Time Saved Per Search:</strong> <code>2,022.15 &mu;s &minus; 156.01 &mu;s = 1,866.14 &mu;s</code><br>
  <strong>Break-Even Point:</strong> <code>228,939 &divide; 1,866.14 &approx; <strong>{_qstar100} searches</strong></code>
</div>
<p>
Think of this like buying a monthly metro pass: paying upfront takes a tiny bit more effort, but after <strong>~{_qstar100} trips</strong>, every trip after that is 13&times; cheaper!
</p>

<!-- CHAPTER 15 -->
<h2 class="chapter">Chapter 15: How Fractional Cascading Works (Future Upgrade)</h2>
<p>
Why did our Range Tree take <code>O(log<sup>2</sup> n + k)</code> instead of <code>O(log n + k)</code>? Because at every canonical group we visit, we start a brand-new binary search on that group&rsquo;s Y-list!
</p>
<p>
<strong>Fractional Cascading</strong> fixes that in one clever step:
</p>
<ul>
  <li>Each item in a parent&rsquo;s Y-list stores two tiny <strong>shortcut arrows</strong> pointing straight to the matching Y-position in its Left Child and Right Child.</li>
  <li>Now, during a query, you binary-search Y <strong>only once at the Root</strong>! As you walk down the tree, you simply follow the shortcut arrows in <code>O(1)</code> time per node.</li>
</ul>

<div class="figure">
  <svg width="620" height="165" viewBox="0 0 620 165" xmlns="http://www.w3.org/2000/svg" style="border: 0.8pt solid #889690; background: #ffffff;">
    <text x="310" y="20" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#0f4c3a">Fractional Cascading: Shortcut Arrows Eliminate Repeated Binary Searches</text>
    <rect x="175" y="34" width="270" height="36" rx="4" fill="#e6f0ec" stroke="#0f4c3a"/>
    <text x="310" y="50" text-anchor="middle" font-size="9" font-weight="bold">Parent Y-List: [ y=10, y=25, y=40, y=70 ]</text>
    <text x="310" y="63" text-anchor="middle" font-size="8">Binary search Y ONCE here &rarr; jump via pointers!</text>

    <line x1="255" y1="70" x2="155" y2="104" stroke="#0f4c3a" stroke-width="1.5" stroke-dasharray="3,2"/>
    <line x1="365" y1="70" x2="465" y2="104" stroke="#0f4c3a" stroke-width="1.5" stroke-dasharray="3,2"/>

    <rect x="45" y="104" width="220" height="36" rx="4" fill="#f7f9f8" stroke="#0f4c3a"/>
    <text x="155" y="120" text-anchor="middle" font-size="8.8" font-weight="bold">Left Child Y-List: [ y=10, y=40 ]</text>
    <text x="155" y="133" text-anchor="middle" font-size="7.8">Instant O(1) arrival (no binary search!)</text>

    <rect x="355" y="104" width="220" height="36" rx="4" fill="#f7f9f8" stroke="#0f4c3a"/>
    <text x="465" y="120" text-anchor="middle" font-size="8.8" font-weight="bold">Right Child Y-List: [ y=25, y=70 ]</text>
    <text x="465" y="133" text-anchor="middle" font-size="7.8">Instant O(1) arrival (no binary search!)</text>
  </svg>
  <div class="caption">Figure 10: Fractional Cascading drops unsorted query time from O(log<sup>2</sup> n + k) to O(log n + k).</div>
</div>

<!-- CHAPTER 16 -->
<h2 class="chapter">Chapter 16: Live Web Demo &amp; 60-Second Viva Script</h2>
<p>
In addition to the Python benchmark suite, your project includes an interactive website in <code>web/</code> (live at <strong><code>https://map-2d.vercel.app/</code></strong>) where an examiner can watch Brute Force vs. 2D Range Tree in real time by dragging a query box on a 2D map.
</p>

<div class="box">
  <strong>Your Ready-to-Speak 60-Second Viva Introduction:</strong><br><br>
  &ldquo;My Case Study No. 189 solves <strong>2D Orthogonal Range Search</strong> &mdash; finding all static map locations inside a rectangular screen window <code>[x1, x2] &times; [y1, y2]</code>. I implemented a simple linear scan (<code>BruteForce</code>) as both our baseline and correctness oracle, and a two-level <code>RangeTree2D</code> as our fast spatial index.<br><br>
  The Range Tree sorts points by X into a balanced binary tree and keeps a compact Y-sorted integer array at every node, merged bottom-up in <code>O(n log n)</code> using Timsort. During a search, it skips outside regions and binary-searches only canonical nodes in <code>O(log<sup>2</sup> n + k)</code>.<br><br>
  Both algorithms match across all <strong>3,043 / 3,043</strong> automated tests. On 100,000 points from <code>datasets/map_dataset.csv</code>, RangeTree2D inspects ~58 nodes instead of 100,000, running <strong>{_spd100:.1f}&times; faster</strong> while using ~57.5 MB vs 14.9 MB &mdash; paying off after ~{_qstar100} queries. We also tested 7 stress scenarios, identified huge output boxes (25% area) as the tie case, and proposed Fractional Cascading as our follow-up optimization.&rdquo;
</div>

<h2 class="chapter">Chapter 17: Step-by-Step Guide to the Interactive Web Demo</h2>
<p>
Your project includes a live browser-based visualizer in <code>web/</code> (hosted at <strong><code>https://map-2d.vercel.app/</code></strong>) designed specifically so you can <em>show</em> your examiner how the algorithm works in real time during a viva:
</p>
<ol>
  <li><strong>Pick a Dataset Pattern:</strong> Choose between uniform city pins, clustered hubs, duplicate coordinates, or collinear points.</li>
  <li><strong>Draw or Drag Any Query Rectangle:</strong> Click and drag on the 2D canvas to create a rectangular viewport.</li>
  <li><strong>Watch Brute Force vs. 2D Range Tree Side-by-Side:</strong> The visualizer highlights which points fall inside the box, shows how many nodes Brute Force checked versus how few canonical groups RangeTree2D visited, and displays which algorithm wins for that box shape!</li>
  <li><strong>Test the &ldquo;25% Huge Box&rdquo; Live:</strong> Drag a giant rectangle covering a quarter of the map and show the examiner how the speedup narrows when <code>k</code> becomes huge &mdash; proving our theoretical analysis visually.</li>
</ol>

<h2 class="chapter">Chapter 18: 8 Common Viva Mistakes &amp; How to Avoid Them</h2>
<ul>
  <li><strong>Mistake 1:</strong> Saying &ldquo;Range search finds the shortest path.&rdquo; &rarr; <em>Fix:</em> Clearly state it finds <strong>all points inside a rectangle</strong>.</li>
  <li><strong>Mistake 2:</strong> Saying &ldquo;Sorting by X alone is enough.&rdquo; &rarr; <em>Fix:</em> Explain that Y stays unsorted inside an X-slice, which fails on wide horizontal strips (<code>Thin Slab Y</code>).</li>
  <li><strong>Mistake 3:</strong> Saying &ldquo;Building a 2D Range Tree takes O(n log<sup>2</sup> n).&rdquo; &rarr; <em>Fix:</em> Explain our bottom-up Timsort merge of two pre-sorted child lists achieves <strong><code>O(n log n)</code></strong>.</li>
  <li><strong>Mistake 4:</strong> Forgetting why <code>RangeTree2D</code> ties on a 25% box. &rarr; <em>Fix:</em> Point out that outputting and sorting <code>k = 12,505</code> IDs dominates both algorithms.</li>
  <li><strong>Mistake 5:</strong> Claiming node visits alone cause wall-clock speedup. &rarr; <em>Fix:</em> State accurately that node visits and speedup are <em>correlated</em>, while Python loop overhead and cache locality also affect runtime.</li>
  <li><strong>Mistake 6:</strong> Ignoring duplicate coordinates. &rarr; <em>Fix:</em> Mention composite <code>(x, y, id)</code> sorting keeps every duplicate pin intact.</li>
  <li><strong>Mistake 7:</strong> Forgetting that Brute Force is useful. &rarr; <em>Fix:</em> Explain it is both our <code>O(n)</code> baseline and our 3,043-check correctness oracle, and wins on tiny maps (&lt; 50 pins).</li>
  <li><strong>Mistake 8:</strong> Overlooking memory trade-offs. &rarr; <em>Fix:</em> Quote ~57.5 MB vs ~14.9 MB at 100k points and mention memory safeguards at 10M+ points.</li>
</ul>

<h2 class="chapter">Chapter 19: Plain-English Glossary of Key Terms</h2>
<table>
  <thead><tr><th style="width:28%;">Term</th><th>Simple Human Meaning</th></tr></thead>
  <tbody>
    <tr><td><strong>Spatial Indexing</strong></td><td>Organizing locations on a map beforehand so searches can skip empty or irrelevant areas.</td></tr>
    <tr><td><strong>Orthogonal Rectangle</strong></td><td>An upright (non-tilted) box defined by left/right X-bounds and bottom/top Y-bounds.</td></tr>
    <tr><td><strong>Canonical Node</strong></td><td>A tree group whose entire X-range fits inside the query window, so we stop splitting and search its Y-list.</td></tr>
    <tr><td><strong>Binary Search</strong></td><td>Repeatedly cutting a sorted list in half to find a boundary in ~17 steps out of 100,000 items.</td></tr>
    <tr><td><strong>Timsort</strong></td><td>Python&rsquo;s built-in sorting algorithm that merges two already-sorted lists in linear time.</td></tr>
    <tr><td><strong>Correctness Oracle</strong></td><td>A simple, trusted method (<code>BruteForce</code>) used to double-check every answer from a complex fast method.</td></tr>
    <tr><td><strong>Break-Even Point (Q*)</strong></td><td>The number of searches needed (~123 at 100k) for a fast index&rsquo;s time savings to pay back its build time.</td></tr>
    <tr><td><strong>Fractional Cascading</strong></td><td>Linking parent Y-lists directly to child Y-lists so queries only binary-search Y once (<code>O(log n + k)</code>).</td></tr>
  </tbody>
</table>

<h2 class="chapter">Chapter 20: Technical Implementation &mdash; Inside <code>src/range_search.py</code></h2>
<p>
Beyond the high-level concept, here is how the core Python module is engineered so it stays fast, memory-compact, and bug-free:
</p>

<h3>20.1 Immutable Data Modeling &amp; Modeled Counters</h3>
<ul>
  <li><strong><code>Point(x, y, id)</code> (<code>@dataclass(frozen=True)</code>):</strong> Making <code>Point</code> frozen guarantees coordinates cannot mutate after the tree is built, preserving tree ordering invariants.</li>
  <li><strong><code>Stats</code>:</strong> Tracks <code>nodes_visited</code>, modeled <code>comparisons</code>, and <code>points_reported</code>. In <code>BruteForce</code>, <code>comparisons</code> records <code>4 * n</code> (modeling all 4 rectangle bounds per point without short-circuit adjustment). In <code>RangeTree2D</code>, <code>_bsearch()</code> adds <code>1</code> per binary-search probe and <code>_query_canonical()</code> adds <code>2</code> for disjointness and <code>2</code> for containment.</li>
</ul>

<h3>20.2 Input Validation Layer</h3>
<ul>
  <li><strong><code>validate_query_rect(x1, x2, y1, y2)</code>:</strong> Uses <code>math.isfinite()</code> on all 4 bounds to reject <code>NaN</code>, <code>+inf</code>, and <code>-inf</code>, and raises <code>ValueError</code> if <code>x1 &gt; x2</code> or <code>y1 &gt; y2</code>.</li>
  <li><strong><code>validate_points_input(points)</code>:</strong> Rejects non-finite point coordinates, explicitly rejects booleans via <code>isinstance(p.id, int) and not isinstance(p.id, bool)</code> (since <code>bool</code> subclasses <code>int</code> in Python), and verifies unique IDs via <code>len({{p.id for p in points}}) != len(points)</code> in <code>O(n)</code> expected time.</li>
</ul>

<h3>20.3 Memory-Compact <code>RangeTree2D</code> Representation</h3>
<ul>
  <li><strong>Flat Node Pool with <code>__slots__</code>:</strong> All tree nodes are stored in a flat Python list <code>self._nodes</code> referenced by integer indices (<code>left</code>, <code>right</code>), and <code>Node</code> defines <code>__slots__ = ("l", "r", "left", "right", "y_indices")</code> to eliminate per-node <code>__dict__</code> memory across ~<code>2n</code> nodes.</li>
  <li><strong>Single Master List + 4-Byte Index Buffers:</strong> <code>_master</code> stores sorted <code>Point</code> objects once by composite key <code>(x, y, id)</code>, and <code>_y_keys</code> caches <code>(p.y, p.x, p.id)</code> once. Every node&rsquo;s <code>y_indices</code> is an <code>array("i")</code> of compact 4-byte C signed integers referencing <code>_master</code> instead of duplicating <code>Point</code> objects.</li>
  <li><strong>Linear Bottom-Up Merge via Timsort:</strong> In <code>_build_rec(l, r)</code>, leaf nodes store <code>array("i", [l])</code>. Internal nodes build left <code>[l, mid)</code> and right <code>[mid, r)</code>, then merge their already-sorted <code>y_indices</code> via <code>sorted(list(ly) + list(ry), key=self._y_keys.__getitem__)</code>. Because <code>ly</code> and <code>ry</code> are 2 pre-sorted runs, CPython&rsquo;s adaptive Timsort merges them in linear <code>O(r - l)</code> time &mdash; giving <code>O(n log n)</code> total build time.</li>
  <li><strong>Binary Search &amp; Canonical Pruning:</strong> <code>_bsearch(lo, hi, pred)</code> computes <code>mid = (lo + hi) &gt;&gt; 1</code> to find <code>[lo, hi)</code> in <code>_master</code>. Then <code>_query_canonical()</code> skips disjoint nodes (<code>node.r &lt;= lo or hi &lt;= node.l</code>), binary-searches <code>node.y_indices</code> at canonical nodes (<code>lo &lt;= node.l and node.r &lt;= hi</code>), or recurses into children. Finally, <code>query()</code> returns <code>sorted(ids)</code>.</li>
  <li><strong>Memory Estimation (<code>estimated_memory_bytes()</code>):</strong> Sums <code>sys.getsizeof()</code> across retained containers, <code>_y_keys</code>, <code>Point</code> objects (including their <code>float</code>/<code>int</code> attributes), <code>Node</code> objects, and <code>array("i")</code> buffers (excluding OS/allocator metadata).</li>
</ul>

<h2 class="chapter">Chapter 21: Technical Implementation &mdash; Pipeline, Testing, Plots &amp; Web Stack</h2>
<ul>
  <li><strong>Differential Oracle Testing (<code>src/tests.py</code>):</strong> <code>_verify_all()</code> runs both <code>BruteForce</code> and <code>RangeTree2D</code> on identical inputs, asserting strictly ascending unique IDs and exact equality (<code>got == oracle</code>). <code>_expect_invalid()</code> catches <code>ValueError</code> across 10 invalid cases &times; 2 structures, and a seeded <code>random.Random(42)</code> loop runs 1,000 duplicate-heavy randomized maps (total <strong>3,043 / 3,043 PASS</strong>).</li>
  <li><strong>CSV Loading &amp; Precision Timing (<code>src/benchmark.py</code>):</strong> <code>_load_map_dataset()</code> streams <code>datasets/map_dataset.csv</code> via <code>csv.reader</code>. Before timing any batch, <code>_validate_batch()</code> confirms <code>RangeTree2D</code> matches <code>BruteForce</code> on all 30 queries. <code>_bench_one()</code> measures <code>time.perf_counter()</code> across 3 fresh builds (median <code>build_ms</code>) and 3 repetitions of 30 queries (median <code>query_us</code>), while <code>_write_env_info()</code> queries <code>sw_vers</code> and <code>sysctl</code> to log hardware specs.</li>
  <li><strong>Headless Charting &amp; PDF Generation (<code>src/plot_results.py</code>, <code>docs/generators/</code>):</strong> <code>plot_results.py</code> uses Matplotlib&rsquo;s non-GUI <code>Agg</code> backend to render 160-DPI PNG figures directly from <code>results/benchmark.csv</code>. The PDF generators dynamically inject CSV metrics and SVG/PNG figures into HTML and compile crisp A4 PDFs via headless Google Chrome (<code>--print-to-pdf</code>).</li>
  <li><strong>Interactive Web Visualizer (<code>web/</code> &amp; <code>vercel.json</code>):</strong> Pure HTML/CSS/JavaScript frontend (no framework overhead) implementing both linear scan and 2D Range Tree visually on an interactive HTML5 canvas, routed cleanly via <code>vercel.json</code> rewrites.</li>
</ul>

</body>
</html>
"""

html_path = "/tmp/case_study_189_explanation.html"
out_dir = os.path.join(ROOT, "docs", "viva_prep")
os.makedirs(out_dir, exist_ok=True)
pdf_path = os.path.join(out_dir, "Full_Project_Explanation_Guide.pdf")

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
print("Generated Comprehensive Explanation PDF:", pdf_path)
