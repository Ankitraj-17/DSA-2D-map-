// Standalone client-side port of BruteForce and RangeTree2D from range_search.py
// Runs entirely in the browser inside web/ without modifying any Python project files.

const DEMO_9_POINTS = [
  { x: 1.0,  y: 1.0,  id: 0, name: "Airport" },
  { x: 2.0,  y: 3.0,  id: 1, name: "Hospital" },
  { x: 4.0,  y: 5.0,  id: 2, name: "Library" },
  { x: 6.0,  y: 7.0,  id: 3, name: "Park" },
  { x: 6.1,  y: 5.0,  id: 4, name: "Station" },
  { x: 3.5,  y: 2.0,  id: 5, name: "School" },
  { x: 3.5,  y: 7.5,  id: 6, name: "Mall" },
  { x: 4.0,  y: 5.0,  id: 7, name: "Bookstore" },
  { x: -2.0, y: -3.0, id: 8, name: "Warehouse" },
];

function seededRng(seed) {
  let s = seed >>> 0;
  return function () {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

function makeDataset(kind) {
  if (kind === "demo9") {
    return {
      points: DEMO_9_POINTS.map((p) => ({ ...p })),
      bounds: { minX: -3, maxX: 8, minY: -4, maxY: 9 },
      defaultRect: { x1: 2, x2: 6, y1: 2, y2: 7 },
    };
  }

  const rng = seededRng(42);
  const pts = [];
  if (kind === "uniform") {
    for (let i = 0; i < 120; i++) {
      pts.push({ x: +(rng() * 100).toFixed(1), y: +(rng() * 100).toFixed(1), id: i });
    }
    return { points: pts, bounds: { minX: 0, maxX: 100, minY: 0, maxY: 100 }, defaultRect: { x1: 25, x2: 65, y1: 25, y2: 65 } };
  }
  if (kind === "clustered") {
    const centers = [[22, 22], [78, 22], [22, 78], [78, 78]];
    for (let i = 0; i < 120; i++) {
      const c = centers[i % 4];
      const dx = (rng() + rng() + rng() - 1.5) * 14;
      const dy = (rng() + rng() + rng() - 1.5) * 14;
      pts.push({
        x: +Math.max(1, Math.min(99, c[0] + dx)).toFixed(1),
        y: +Math.max(1, Math.min(99, c[1] + dy)).toFixed(1),
        id: i,
      });
    }
    return { points: pts, bounds: { minX: 0, maxX: 100, minY: 0, maxY: 100 }, defaultRect: { x1: 10, x2: 38, y1: 62, y2: 92 } };
  }
  if (kind === "duplicates") {
    for (let i = 0; i < 120; i++) {
      const gx = Math.floor(rng() * 8) * 12 + 8;
      const gy = Math.floor(rng() * 8) * 12 + 8;
      pts.push({ x: gx, y: gy, id: i });
    }
    return { points: pts, bounds: { minX: 0, maxX: 100, minY: 0, maxY: 100 }, defaultRect: { x1: 20, x2: 60, y1: 20, y2: 60 } };
  }
  if (kind === "collinear") {
    for (let i = 0; i < 80; i++) {
      pts.push({ x: 50, y: +(rng() * 94 + 3).toFixed(1), id: i });
    }
    return { points: pts, bounds: { minX: 0, maxX: 100, minY: 0, maxY: 100 }, defaultRect: { x1: 35, x2: 65, y1: 25, y2: 75 } };
  }
  // empty_hole
  while (pts.length < 120) {
    const x = +(rng() * 100).toFixed(1);
    const y = +(rng() * 100).toFixed(1);
    if (x >= 35 && x <= 65 && y >= 35 && y <= 65) continue;
    pts.push({ x, y, id: pts.length });
  }
  return { points: pts, bounds: { minX: 0, maxX: 100, minY: 0, maxY: 100 }, defaultRect: { x1: 37, x2: 63, y1: 37, y2: 63 } };
}

class BruteForceJS {
  build(points) {
    this.points = points.slice();
  }
  query(x1, x2, y1, y2) {
    const stats = { nodesVisited: 0, comparisons: 0, pointsReported: 0 };
    const ids = [];
    for (const p of this.points) {
      stats.nodesVisited++;
      stats.comparisons += 4;
      if (p.x >= x1 && p.x <= x2 && p.y >= y1 && p.y <= y2) {
        ids.push(p.id);
        stats.pointsReported++;
      }
    }
    ids.sort((a, b) => a - b);
    return { ids, stats };
  }
}

class RangeTree2DJS {
  build(points) {
    this.master = points.slice().sort((a, b) => {
      if (a.x !== b.x) return a.x - b.x;
      if (a.y !== b.y) return a.y - b.y;
      return a.id - b.id;
    });
    this.nodes = [];
    this.root = this.master.length ? this._buildRec(0, this.master.length) : -1;
  }

  _cmpY(i, j) {
    const a = this.master[i];
    const b = this.master[j];
    if (a.y !== b.y) return a.y - b.y;
    if (a.x !== b.x) return a.x - b.x;
    return a.id - b.id;
  }

  _buildRec(l, r) {
    const idx = this.nodes.length;
    const node = { l, r, left: -1, right: -1, yIndices: [] };
    this.nodes.push(node);
    if (r - l === 1) {
      node.yIndices = [l];
      return idx;
    }
    const mid = l + ((r - l) >> 1);
    node.left = this._buildRec(l, mid);
    node.right = this._buildRec(mid, r);

    const ly = this.nodes[node.left].yIndices;
    const ry = this.nodes[node.right].yIndices;
    const merged = new Array(ly.length + ry.length);
    let i = 0, j = 0, k = 0;
    while (i < ly.length && j < ry.length) {
      merged[k++] = this._cmpY(ly[i], ry[j]) <= 0 ? ly[i++] : ry[j++];
    }
    while (i < ly.length) merged[k++] = ly[i++];
    while (j < ry.length) merged[k++] = ry[j++];
    node.yIndices = merged;
    return idx;
  }

  query(x1, x2, y1, y2) {
    const stats = { nodesVisited: 0, comparisons: 0, pointsReported: 0 };
    const trace = [];
    const ids = [];
    if (!this.master.length) return { ids, stats, trace, lo: 0, hi: 0 };

    // lower_bound for x1
    let lo = 0, hiSearch = this.master.length;
    while (lo < hiSearch) {
      const m = (lo + hiSearch) >> 1;
      stats.comparisons++;
      if (this.master[m].x < x1) lo = m + 1;
      else hiSearch = m;
    }

    // upper_bound for x2 starting from lo
    let hi = lo;
    hiSearch = this.master.length;
    while (hi < hiSearch) {
      const m = (hi + hiSearch) >> 1;
      stats.comparisons++;
      if (x2 < this.master[m].x) hiSearch = m;
      else hi = m + 1;
    }

    if (lo < hi) {
      this._queryCanonical(this.root, lo, hi, y1, y2, ids, stats, trace);
    }
    ids.sort((a, b) => a - b);
    return { ids, stats, trace, lo, hi };
  }

  _reportYSlice(yArr, y1, y2, ids, stats) {
    let low = 0, highSearch = yArr.length;
    while (low < highSearch) {
      const m = (low + highSearch) >> 1;
      stats.comparisons++;
      if (this.master[yArr[m]].y < y1) low = m + 1;
      else highSearch = m;
    }
    let high = low;
    highSearch = yArr.length;
    while (high < highSearch) {
      const m = (high + highSearch) >> 1;
      stats.comparisons++;
      if (y2 < this.master[yArr[m]].y) highSearch = m;
      else high = m + 1;
    }
    for (let k = low; k < high; k++) {
      ids.push(this.master[yArr[k]].id);
      stats.pointsReported++;
    }
    return high - low;
  }

  _queryCanonical(u, lo, hi, y1, y2, ids, stats, trace) {
    if (u === -1) return;
    stats.nodesVisited++;
    const node = this.nodes[u];
    stats.comparisons += 2;
    if (node.r <= lo || hi <= node.l) {
      trace.push({ idx: u, l: node.l, r: node.r, kind: "pruned", count: 0 });
      return;
    }
    stats.comparisons += 2;
    if (lo <= node.l && node.r <= hi) {
      const count = this._reportYSlice(node.yIndices, y1, y2, ids, stats);
      trace.push({ idx: u, l: node.l, r: node.r, kind: "canonical", count });
      return;
    }
    trace.push({ idx: u, l: node.l, r: node.r, kind: "split", count: 0 });
    this._queryCanonical(node.left, lo, hi, y1, y2, ids, stats, trace);
    this._queryCanonical(node.right, lo, hi, y1, y2, ids, stats, trace);
  }
}

// UI State & Canvas Renderer
const canvas = document.getElementById("mapCanvas");
const ctx = canvas.getContext("2d");
const pad = { left: 48, right: 20, top: 20, bottom: 38 };

let currentKind = "demo9";
let state = makeDataset("demo9");
let rect = { ...state.defaultRect };
const bf = new BruteForceJS();
const rt = new RangeTree2DJS();

function rebuildStructures() {
  bf.build(state.points);
  rt.build(state.points);
}

function toPx(x, y) {
  const { minX, maxX, minY, maxY } = state.bounds;
  const w = canvas.width - pad.left - pad.right;
  const h = canvas.height - pad.top - pad.bottom;
  return {
    px: pad.left + ((x - minX) / (maxX - minX)) * w,
    py: pad.top + (1 - (y - minY) / (maxY - minY)) * h,
  };
}

function toWorld(px, py) {
  const { minX, maxX, minY, maxY } = state.bounds;
  const w = canvas.width - pad.left - pad.right;
  const h = canvas.height - pad.top - pad.bottom;
  const x = minX + ((px - pad.left) / w) * (maxX - minX);
  const y = minY + (1 - (py - pad.top) / h) * (maxY - minY);
  return {
    x: +Math.max(minX, Math.min(maxX, x)).toFixed(1),
    y: +Math.max(minY, Math.min(maxY, y)).toFixed(1),
  };
}

function syncInputs() {
  document.getElementById("inpX1").value = rect.x1;
  document.getElementById("inpX2").value = rect.x2;
  document.getElementById("inpY1").value = rect.y1;
  document.getElementById("inpY2").value = rect.y2;
}

function renderAll() {
  const x1 = Math.min(rect.x1, rect.x2);
  const x2 = Math.max(rect.x1, rect.x2);
  const y1 = Math.min(rect.y1, rect.y2);
  const y2 = Math.max(rect.y1, rect.y2);

  const resBF = bf.query(x1, x2, y1, y2);
  const resRT = rt.query(x1, x2, y1, y2);
  const matchSet = new Set(resRT.ids);
  const exactMatch =
    resBF.ids.length === resRT.ids.length &&
    resBF.ids.every((v, idx) => v === resRT.ids[idx]);

  // Update DOM metrics
  const banner = document.getElementById("oracleBanner");
  banner.className = exactMatch ? "oracle-banner" : "oracle-banner error";
  const winner = resRT.stats.nodesVisited <= resBF.stats.nodesVisited
    ? `RangeTree2D (${resRT.stats.nodesVisited} vs ${resBF.stats.nodesVisited} visits)`
    : `BruteForce (${resBF.stats.nodesVisited} vs ${resRT.stats.nodesVisited} visits)`;
  banner.innerHTML = exactMatch
    ? `<span>ORACLE: PASS</span><span>Fewer visits: ${winner}</span>`
    : `<span>ORACLE: MISMATCH</span><span>Check console</span>`;

  document.getElementById("bfVisits").textContent = resBF.stats.nodesVisited;
  document.getElementById("bfComps").textContent = resBF.stats.comparisons;
  document.getElementById("bfReported").textContent = resBF.stats.pointsReported;

  document.getElementById("rtVisits").textContent = resRT.stats.nodesVisited;
  document.getElementById("rtComps").textContent = resRT.stats.comparisons;
  document.getElementById("rtReported").textContent = resRT.stats.pointsReported;

  document.getElementById("coordReadout").textContent =
    `Query: X[${x1.toFixed(1)}, ${x2.toFixed(1)}] × Y[${y1.toFixed(1)}, ${y2.toFixed(1)}]`;
  document.getElementById("xRangeSpan").textContent = `lo=${resRT.lo}, hi=${resRT.hi}`;

  const idsBox = document.getElementById("idsBox");
  if (resRT.ids.length === 0) {
    idsBox.textContent = "{} (empty result)";
  } else if (currentKind === "demo9") {
    const byId = new Map(state.points.map((p) => [p.id, p.name]));
    idsBox.textContent = resRT.ids.map((id) => `${id} (${byId.get(id)})`).join(", ");
  } else {
    idsBox.textContent = resRT.ids.join(", ");
  }

  const traceEl = document.getElementById("traceList");
  if (resRT.trace.length === 0) {
    traceEl.innerHTML = `<div class="trace-item"><span>No canonical nodes visited (lo == hi)</span><span class="tag tag-split">exit</span></div>`;
  } else {
    traceEl.innerHTML = resRT.trace
      .slice(0, 60)
      .map((t) => {
        const cls = t.kind === "canonical" ? "tag-canon" : "tag-split";
        const detail =
          t.kind === "canonical"
            ? `y-slice reported ${t.count}`
            : t.kind === "pruned"
            ? "outside [lo, hi)"
            : "recurse children";
        return `<div class="trace-item"><span>Node [${t.l}, ${t.r}) &mdash; ${detail}</span><span class="tag ${cls}">${t.kind}</span></div>`;
      })
      .join("");
  }

  // Draw Canvas
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#FFFFFF";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  // Grid lines
  const { minX, maxX, minY, maxY } = state.bounds;
  ctx.strokeStyle = "#EFECE2";
  ctx.lineWidth = 1;
  for (let i = 0; i <= 5; i++) {
    const gx = minX + ((maxX - minX) * i) / 5;
    const gy = minY + ((maxY - minY) * i) / 5;
    const p1 = toPx(gx, minY);
    const p2 = toPx(gx, maxY);
    ctx.beginPath();
    ctx.moveTo(p1.px, p1.py);
    ctx.lineTo(p2.px, p2.py);
    ctx.stroke();

    const q1 = toPx(minX, gy);
    const q2 = toPx(maxX, gy);
    ctx.beginPath();
    ctx.moveTo(q1.px, q1.py);
    ctx.lineTo(q2.px, q2.py);
    ctx.stroke();

    ctx.fillStyle = "#626A63";
    ctx.font = "10px 'JetBrains Mono', monospace";
    ctx.textAlign = "center";
    ctx.fillText(gx.toFixed(0), p1.px, canvas.height - 14);
    ctx.textAlign = "right";
    ctx.fillText(gy.toFixed(0), pad.left - 8, q1.py + 3);
  }

  // Query Rectangle
  const topLeft = toPx(x1, y2);
  const botRight = toPx(x2, y1);
  ctx.fillStyle = "rgba(28, 77, 59, 0.11)";
  ctx.strokeStyle = "#1C4D3B";
  ctx.lineWidth = 1.8;
  ctx.fillRect(topLeft.px, topLeft.py, botRight.px - topLeft.px, botRight.py - topLeft.py);
  ctx.strokeRect(topLeft.px, topLeft.py, botRight.px - topLeft.px, botRight.py - topLeft.py);

  // Points
  const labelGroups = new Map();
  for (const p of state.points) {
    const { px, py } = toPx(p.x, p.y);
    const inside = matchSet.has(p.id);
    ctx.beginPath();
    ctx.arc(px, py, inside ? 5.5 : 3.8, 0, Math.PI * 2);
    ctx.fillStyle = inside ? "#C85332" : "#8E968F";
    ctx.fill();
    if (inside) {
      ctx.strokeStyle = "#FFFFFF";
      ctx.lineWidth = 1.4;
      ctx.stroke();
    }
    if (currentKind === "demo9") {
      const key = `${p.x},${p.y}`;
      if (!labelGroups.has(key)) {
        labelGroups.set(key, { px, py, inside, names: [] });
      }
      labelGroups.get(key).names.push(`${p.name}(${p.id})`);
    }
  }
  if (currentKind === "demo9") {
    for (const grp of labelGroups.values()) {
      ctx.fillStyle = grp.inside ? "#1A211D" : "#626A63";
      ctx.font = grp.inside ? "600 11px Inter, sans-serif" : "10.5px Inter, sans-serif";
      ctx.textAlign = "left";
      grp.names.forEach((label, idx) => {
        ctx.fillText(label, grp.px + 8, grp.py - 4 + idx * 13);
      });
    }
  }

  renderTreeSvg(resRT.trace);
}

function renderTreeSvg(trace) {
  const svg = document.getElementById("treeSvg");
  const note = document.getElementById("treeScopeNote");
  if (!svg || rt.root === -1) return;

  const statusByIdx = new Map();
  for (const t of trace) {
    statusByIdx.set(t.idx, t);
  }

  // BFS up to maxDepth (show full tree for 9-point map, top 4 levels for large datasets)
  const maxDepth = currentKind === "demo9" ? 4 : 3;
  note.textContent = currentKind === "demo9"
    ? ` — showing all ${rt.nodes.length} nodes`
    : ` — showing top 4 levels of ${rt.nodes.length} nodes`;

  const levels = [];
  const queue = [{ idx: rt.root, depth: 0, slot: 0 }];
  while (queue.length) {
    const cur = queue.shift();
    if (cur.depth > maxDepth) continue;
    if (!levels[cur.depth]) levels[cur.depth] = [];
    levels[cur.depth].push(cur);
    const node = rt.nodes[cur.idx];
    if (cur.depth < maxDepth) {
      if (node.left !== -1) queue.push({ idx: node.left, depth: cur.depth + 1, slot: cur.slot * 2 });
      if (node.right !== -1) queue.push({ idx: node.right, depth: cur.depth + 1, slot: cur.slot * 2 + 1 });
    }
  }

  const width = 1100;
  const height = currentKind === "demo9" ? 330 : 280;
  svg.setAttribute("viewBox", `0 0 ${width} ${height}`);

  const pos = new Map();
  const rowGap = (height - 56) / Math.max(1, levels.length - 1);
  for (let d = 0; d < levels.length; d++) {
    const maxSlots = 1 << d;
    const y = 30 + d * rowGap;
    for (const item of levels[d]) {
      const x = ((item.slot + 0.5) / maxSlots) * (width - 40) + 20;
      pos.set(item.idx, { x, y });
    }
  }

  let out = "";
  // Edges
  for (const [idx, p] of pos.entries()) {
    const node = rt.nodes[idx];
    for (const childIdx of [node.left, node.right]) {
      if (childIdx !== -1 && pos.has(childIdx)) {
        const cp = pos.get(childIdx);
        const childVisited = statusByIdx.has(childIdx);
        const stroke = childVisited ? "#1A211D" : "#DCD8CB";
        const sw = childVisited ? "1.6" : "1";
        out += `<line x1="${p.x}" y1="${p.y}" x2="${cp.x}" y2="${cp.y}" stroke="${stroke}" stroke-width="${sw}"/>`;
      }
    }
  }

  // Nodes
  for (const [idx, p] of pos.entries()) {
    const node = rt.nodes[idx];
    const st = statusByIdx.get(idx);
    let fill = "#FFFFFF", stroke = "#DCD8CB", textCol = "#626A63", subCol = "#8E968F";
    let subText = `y[${node.yIndices.length}]`;
    if (st) {
      if (st.kind === "canonical") {
        fill = "#1C4D3B"; stroke = "#1C4D3B"; textCol = "#FFFFFF"; subCol = "#DCEAE3";
        subText = `k=${st.count} / y[${node.yIndices.length}]`;
      } else if (st.kind === "split") {
        fill = "#EFECE2"; stroke = "#1A211D"; textCol = "#1A211D"; subCol = "#626A63";
      } else if (st.kind === "pruned") {
        fill = "#FBEAE6"; stroke = "#C85332"; textCol = "#C85332"; subCol = "#C85332";
      }
    }
    const bw = currentKind === "demo9" && node.r - node.l === 1 ? 58 : 74;
    const bh = 32;
    out += `<rect x="${p.x - bw / 2}" y="${p.y - bh / 2}" width="${bw}" height="${bh}" rx="4" fill="${fill}" stroke="${stroke}" stroke-width="1.3"/>`;
    out += `<text x="${p.x}" y="${p.y - 2}" text-anchor="middle" font-family="'JetBrains Mono', monospace" font-size="10.5" font-weight="600" fill="${textCol}">[${node.l},${node.r})</text>`;
    out += `<text x="${p.x}" y="${p.y + 11}" text-anchor="middle" font-family="'JetBrains Mono', monospace" font-size="9" fill="${subCol}">${subText}</text>`;
  }

  svg.innerHTML = out;
}

// Mouse drag interaction
let dragging = false;
let dragStart = null;

canvas.addEventListener("mousedown", (e) => {
  const r = canvas.getBoundingClientRect();
  const scaleX = canvas.width / r.width;
  const scaleY = canvas.height / r.height;
  dragStart = toWorld((e.clientX - r.left) * scaleX, (e.clientY - r.top) * scaleY);
  dragging = true;
});

window.addEventListener("mousemove", (e) => {
  if (!dragging || !dragStart) return;
  const r = canvas.getBoundingClientRect();
  const scaleX = canvas.width / r.width;
  const scaleY = canvas.height / r.height;
  const cur = toWorld((e.clientX - r.left) * scaleX, (e.clientY - r.top) * scaleY);
  rect = {
    x1: Math.min(dragStart.x, cur.x),
    x2: Math.max(dragStart.x, cur.x),
    y1: Math.min(dragStart.y, cur.y),
    y2: Math.max(dragStart.y, cur.y),
  };
  syncInputs();
  renderAll();
});

window.addEventListener("mouseup", () => {
  dragging = false;
  dragStart = null;
});

// Input listeners
["inpX1", "inpX2", "inpY1", "inpY2"].forEach((id) => {
  document.getElementById(id).addEventListener("input", () => {
    rect = {
      x1: parseFloat(document.getElementById("inpX1").value) || 0,
      x2: parseFloat(document.getElementById("inpX2").value) || 0,
      y1: parseFloat(document.getElementById("inpY1").value) || 0,
      y2: parseFloat(document.getElementById("inpY2").value) || 0,
    };
    renderAll();
  });
});

// Dataset pills
function selectDataset(kind) {
  currentKind = kind;
  state = makeDataset(kind);
  rect = { ...state.defaultRect };
  document.querySelectorAll("#datasetPills .pill").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.kind === kind);
  });
  rebuildStructures();
  syncInputs();
  renderAll();
}

document.querySelectorAll("#datasetPills .pill").forEach((btn) => {
  btn.addEventListener("click", () => selectDataset(btn.dataset.kind));
});

document.getElementById("navDemoBtn").addEventListener("click", () => selectDataset("demo9"));
document.getElementById("heroDemoLink").addEventListener("click", () => selectDataset("demo9"));

// Init
rebuildStructures();
syncInputs();
renderAll();
