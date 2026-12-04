import csv
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(ROOT, "results", "env_info.txt")
_env = {}
with open(ENV_PATH, encoding="utf-8") as f:
    for line in f:
        if ":" in line:
            key, value = line.split(":", 1)
            _env[key.strip()] = value.strip()
_env_label = f"{_env.get('Processor', 'Unknown CPU')}, {_env.get('Runtime', 'Python runtime unknown')}"
html_path = "/tmp/case_study_189_slides.html"
pdf_path = os.path.join(ROOT, "docs", "Case_Study_189_Presentation.pdf")

with open(os.path.join(ROOT, "results", "benchmark.csv"), newline="", encoding="utf-8") as f:
    _by_key = {(r["scenario"], int(r["n"]), r["structure"]): r for r in csv.DictReader(f)}

def _row(scen: str, n: int, label: str) -> str:
    bf = _by_key[(scen, n, "BruteForce")]
    rt = _by_key[(scen, n, "RangeTree2D")]
    bf_q, rt_q = float(bf["query_us"]), float(rt["query_us"])
    spd = bf_q / rt_q
    spd_txt = f"<strong>{spd:.1f}&times;</strong>" if n == 100000 else (f"{spd:.2f}&times;" if spd < 1.0 else f"{spd:.1f}&times;")
    bf_cell = f"<strong>{bf_q:,.2f}</strong>" if bf_q < rt_q else f"{bf_q:,.2f}"
    rt_cell = f"<strong>{rt_q:,.2f}</strong>" if rt_q <= bf_q else f"{rt_q:,.2f}"
    k_val = float(rt["avg_k"])
    k_txt = f"{k_val:,.0f}" if k_val >= 1000 else f"{k_val:.1f}"
    return f"        <tr><td>{label}</td><td>{bf_cell}</td><td>{rt_cell}</td><td>{spd_txt}</td><td>{float(rt['avg_visits']):.1f} visits / k = {k_txt}</td></tr>"

_bf100, _rt100 = _by_key[("scaling", 100000, "BruteForce")], _by_key[("scaling", 100000, "RangeTree2D")]
_spd100 = float(_bf100["query_us"]) / float(_rt100["query_us"])
_qstar100 = round((float(_rt100["build_ms"]) - float(_bf100["build_ms"])) * 1000.0 / (float(_bf100["query_us"]) - float(_rt100["query_us"])))
_rt_mb100 = float(_rt100["estimated_memory_bytes"]) / (1024.0 ** 2)
_bf_mb100 = float(_bf100["estimated_memory_bytes"]) / (1024.0 ** 2)

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Case Study No. 189 - 4-Slide Presentation</title>
<style>
  @page { size: A4 landscape; margin: 14mm 18mm; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: #1f2937;
    margin: 0;
  }
  .slide {
    page-break-after: always;
    border: 2px solid #0f766e;
    border-radius: 8px;
    padding: 20px 26px;
    height: 155mm;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .slide:last-child { page-break-after: auto; }
  .kicker { font-size: 10pt; font-weight: 700; color: #0f766e; text-transform: uppercase; letter-spacing: 0.05em; }
  h1 { font-size: 20pt; margin: 4px 0 12px 0; color: #111827; border-bottom: 2px solid #e5e7eb; padding-bottom: 6px; }
  ul { font-size: 12pt; line-height: 1.55; margin: 8px 0; padding-left: 22px; }
  li { margin-bottom: 6px; }
  table { width: 100%; border-collapse: collapse; font-size: 10.5pt; margin: 10px 0; }
  th, td { border: 1px solid #d1d5db; padding: 7px 10px; text-align: left; }
  th { background: #f0fdfa; color: #134e4a; }
  .footer { font-size: 9pt; color: #6b7280; display: flex; justify-content: space-between; border-top: 1px solid #e5e7eb; padding-top: 6px; }
  code { font-family: Menlo, monospace; background: #f1f5f9; padding: 1px 4px; border-radius: 3px; font-size: 10.5pt; }
</style>
</head>
<body>

<div class="slide">
  <div>
    <div class="kicker">Slide 1 of 4 &bull; Scenario &amp; Problem Formalization</div>
    <h1>Range Search in a Two-Dimensional Map (Case Study No. 189)</h1>
    <ul>
      <li><strong>Scenario:</strong> Retrieve all 2D map locations inside an axis-aligned rectangular viewport <code>[x1, x2] &times; [y1, y2]</code> on a large, mostly static dataset.</li>
      <li><strong>Model:</strong> <em>n</em> points <code>Point(x: float, y: float, id: int)</code> with inclusive boundaries and unique integer IDs.</li>
      <li><strong>Input Validation &amp; Invariants:</strong>
        <ul>
          <li>Reject non-finite coordinates (<code>NaN</code>, <code>&plusmn;inf</code>), non-integer/boolean or duplicate point IDs, and inverted rectangles (<code>x1 &gt; x2</code> or <code>y1 &gt; y2</code>).</li>
          <li><code>RangeTree2D</code> maintains <code>_master</code> sorted by <code>(x, y, id)</code> and node <code>y_indices</code> sorted by <code>(y, x, id)</code>.</li>
        </ul>
      </li>
      <li><strong>Correctness Verification:</strong> <strong>3,043 / 3,043</strong> checks passed (9-point hand-worked map <code>{1, 2, 3, 5, 7}</code>, edge cases, invalid inputs, and 1,000 randomized trials).</li>
    </ul>
  </div>
  <div class="footer"><span>ITM Skills University &bull; B.Tech CSE (DSA-II)</span><span>Slide 1</span></div>
</div>

<div class="slide">
  <div>
    <div class="kicker">Slide 2 of 4 &bull; Algorithms &amp; Complexity</div>
    <h1>Baseline vs. 2D Range Tree Architecture</h1>
    <table>
      <thead>
        <tr><th>Structure</th><th>Role</th><th>Build Time</th><th>Query (Sorted IDs)</th><th>Query (Unsorted)</th><th>Aux. Space</th></tr>
      </thead>
      <tbody>
        <tr><td><code>BruteForce</code></td><td>Baseline &amp; Oracle</td><td>O(n) expected (set check)</td><td>&Theta;(n + k log k)</td><td>&Theta;(n)</td><td>O(n)</td></tr>
        <tr><td><code>RangeTree2D</code></td><td><strong>Primary Index</strong></td><td>O(n log n)</td><td>O(log<sup>2</sup> n + k log k)</td><td>O(log<sup>2</sup> n + k)</td><td>O(n log n)</td></tr>
      </tbody>
    </table>
    <ul>
      <li><strong>Why RangeTree2D?</strong> Sorts <code>_master</code> by X once, builds a balanced tree over <code>[l, r)</code>, and merges 4-byte <code>array('i')</code> Y-indices bottom-up via adaptive Timsort instead of duplicating <code>Point</code> objects.</li>
      <li><strong>Query Flow:</strong> Binary-search X for <code>[lo, hi)</code>, visit O(log n) canonical nodes, binary-search Y in each, and sort matching IDs.</li>
    </ul>
  </div>
  <div class="footer"><span>ITM Skills University &bull; B.Tech CSE (DSA-II)</span><span>Slide 2</span></div>
</div>

<div class="slide">
  <div>
    <div class="kicker">Slide 3 of 4 &bull; Experimental Evidence (__ENV_LABEL__)</div>
    <h1>Scaling &amp; Scenario Benchmark Results</h1>
    <table>
      <thead>
        <tr><th>Experiment</th><th>BruteForce (&mu;s)</th><th>RangeTree2D (&mu;s)</th><th>Speedup</th><th>Avg Visits / Avg k</th></tr>
      </thead>
      <tbody>
__SLIDE3_ROWS__
      </tbody>
    </table>
  </div>
  <div class="footer"><span>ITM Skills University &bull; B.Tech CSE (DSA-II)</span><span>Slide 3</span></div>
</div>

<div class="slide">
  <div>
    <div class="kicker">Slide 4 of 4 &bull; Recommendation, Limitations &amp; Follow-Up</div>
    <h1>Conclusions &amp; Practical Trade-Offs</h1>
    <ul>
      <li><strong>Recommendation:</strong> Use <code>RangeTree2D</code> for large, mostly static maps with repeated rectangular queries (estimated break-even is <code>~__QSTAR100__</code> queries at <code>N = 100,000</code> for this 1%-window uniform workload). Use <code>BruteForce</code> only for very small datasets or single-shot queries where preprocessing is not amortized.</li>
      <li><strong>Time&ndash;Space Trade-off:</strong> At <code>N = 100,000</code>, <code>RangeTree2D</code> reports <code>~__RT_MB100__ MB</code> estimated retained-object memory (<code>O(n log n)</code>) vs <code>~__BF_MB100__ MB</code> for <code>BruteForce</code> (<code>O(n)</code>), alongside a <strong>__SPD100__&times;</strong> query speedup.</li>
      <li><strong>Limitations:</strong> Static index (updates require full rebuild); output sorting adds <code>O(k log k)</code> when <code>k</code> is very large; uses binary search per canonical node instead of Fractional Cascading.</li>
      <li><strong>Follow-Up Experiment:</strong> Implement <strong>Fractional Cascading</strong> to improve unsorted query time from <code>O(log<sup>2</sup> n + k)</code> to <code>O(log n + k)</code>.</li>
    </ul>
  </div>
  <div class="footer"><span>ITM Skills University &bull; B.Tech CSE (DSA-II)</span><span>Slide 4</span></div>
</div>

</body>
</html>
"""

_slide3_rows = "\n".join([
    _row("scaling", 1000, "Scaling: N = 1,000 (1% window)"),
    _row("scaling", 10000, "Scaling: N = 10,000 (1% window)"),
    _row("scaling", 50000, "Scaling: N = 50,000 (1% window)"),
    _row("scaling", 100000, "Scaling: N = 100,000 (1% window)"),
    _row("empty_region", 50000, "Scenario: Empty Query Region (N=50k)"),
    _row("thin_slab_y", 50000, "Scenario: Thin Slab Y (90% &times; 0.2%)"),
    _row("large_25pct", 50000, "Scenario: Large Rect (25% area)"),
])
html = (
    html.replace("__SLIDE3_ROWS__", _slide3_rows)
    .replace("__QSTAR100__", str(_qstar100))
    .replace("__ENV_LABEL__", _env_label)
    .replace("__RT_MB100__", f"{_rt_mb100:.1f}")
    .replace("__BF_MB100__", f"{_bf_mb100:.1f}")
    .replace("__SPD100__", f"{_spd100:.1f}")
)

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
print("Generated Presentation PDF:", pdf_path)
