from __future__ import annotations

import csv
from dataclasses import dataclass
import os
import platform
import random
import statistics
import subprocess
import sys
import time
from typing import List

from range_search import BruteForce, Point, RangeTree2D

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_DIR = os.path.join(ROOT_DIR, "results")
DATASET_CSV = os.path.join(ROOT_DIR, "datasets", "map_dataset.csv")


def _load_map_dataset() -> List[Point]:
    """Load the shared 100,000-point uniform map dataset from datasets/map_dataset.csv."""
    with open(DATASET_CSV, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)  # skip header: id,x,y
        return [Point(float(x), float(y), int(pid)) for pid, x, y in reader]


@dataclass
class Rect:
    x1: float; x2: float; y1: float; y2: float


@dataclass
class BenchRow:
    name: str; n: int; build_ms: float; query_us: float
    avg_visits: float; avg_comps: float; avg_k: float; memory_bytes: int


def _make_dataset(n: int, kind: str, seed: int) -> List[Point]:
    rng = random.Random(seed)
    if kind == "uniform":
        return [Point(rng.uniform(0, 10000), rng.uniform(0, 10000), i) for i in range(n)]
    if kind == "clustered":
        centers = ((2000, 2000), (8000, 2000), (2000, 8000), (8000, 8000))
        return [
            Point(
                min(10000.0, max(0.0, centers[c][0] + rng.gauss(0, 300))),
                min(10000.0, max(0.0, centers[c][1] + rng.gauss(0, 300))),
                i,
            )
            for i, c in ((i, rng.randint(0, 3)) for i in range(n))
        ]
    if kind == "duplicates":
        return [Point(rng.randint(0, 19) * 500.0, rng.randint(0, 19) * 500.0, i) for i in range(n)]
    if kind == "collinear":
        return [Point(5000.0, rng.uniform(0, 10000), i) for i in range(n)]

    pts: List[Point] = []
    while len(pts) < n:
        x, y = rng.uniform(0, 10000), rng.uniform(0, 10000)
        if not (4500.0 <= x <= 5500.0 and 4500.0 <= y <= 5500.0):
            pts.append(Point(x, y, len(pts)))
    return pts


def _make_queries(q: int, w: float, h: float, seed: int) -> List[Rect]:
    rng = random.Random(seed)
    mx, my = max(0.0, 10000.0 - w), max(0.0, 10000.0 - h)
    return [Rect(x1, x1 + w, y1, y1 + h) for x1, y1 in ((rng.uniform(0, mx), rng.uniform(0, my)) for _ in range(q))]


def _validate_batch(pts: List[Point], queries: List[Rect], label: str) -> None:
    """Verify RangeTree2D matches BruteForce on every query before timing."""
    bf, rt = BruteForce(), RangeTree2D()
    bf.build(pts); rt.build(pts)
    for i, q in enumerate(queries):
        if rt.query(q.x1, q.x2, q.y1, q.y2) != bf.query(q.x1, q.x2, q.y1, q.y2):
            sys.exit(f"Benchmark validation error in {label} at query {i}")


def _bench_one(writer: csv.writer, name: str, label: str, pts: List[Point], queries: List[Rect]) -> BenchRow:
    cls = RangeTree2D if name == "RangeTree2D" else BruteForce
    # Measure median build time across 3 fresh builds to reduce OS jitter.
    build_times = []
    for _ in range(3):
        obj = cls()
        t0 = time.perf_counter(); obj.build(pts); t1 = time.perf_counter()
        build_times.append((t1 - t0) * 1000.0)

    # Measure median per-query time across 3 batch repetitions (30 queries each).
    idx = cls(); idx.build(pts)
    times, visits, comps, reported = [], 0, 0, 0
    for rep in range(3):
        t0 = time.perf_counter()
        for q in queries:
            idx.query(q.x1, q.x2, q.y1, q.y2)
            if rep == 0:
                visits += idx.stats.nodes_visited
                comps += idx.stats.comparisons
                reported += idx.stats.points_reported
        times.append(((time.perf_counter() - t0) * 1e6) / len(queries))

    qn = float(len(queries))
    row = BenchRow(name, len(pts), statistics.median(build_times), statistics.median(times),
                   visits / qn, comps / qn, reported / qn, idx.estimated_memory_bytes())
    writer.writerow([label, row.n, row.name, f"{row.build_ms:.4f}", f"{row.query_us:.4f}",
                     row.memory_bytes, f"{row.avg_visits:.4f}", f"{row.avg_comps:.4f}", f"{row.avg_k:.4f}"])
    return row


def _write_env_info() -> None:
    def cmd(*args: str) -> str:
        try:
            return subprocess.check_output(args, stderr=subprocess.DEVNULL, text=True).strip() or "Not available"
        except Exception:
            return "Not available"

    if sys.platform == "darwin":
        os_str = f"{cmd('sw_vers', '-productName')} {cmd('sw_vers', '-productVersion')}"
        if "Not available" in os_str:
            os_str = f"macOS {platform.mac_ver()[0] or platform.release()}"
        cpu = cmd("sysctl", "-n", "machdep.cpu.brand_string")
        if cpu == "Not available":
            cpu = platform.machine() or "Not available"
        raw_ram = cmd("sysctl", "-n", "hw.memsize")
        if raw_ram.isdigit():
            ram = f"{int(raw_ram) / (1024 ** 3):.0f} GB"
        else:
            try:
                ram = f"{(os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES')) / (1024 ** 3):.0f} GB"
            except Exception:
                ram = raw_ram
    else:
        os_str, cpu, ram = f"{platform.system()} {platform.release()}", platform.processor() or platform.machine() or "Not available", "Not available"

    with open(os.path.join(RESULTS_DIR, "env_info.txt"), "w", encoding="utf-8") as f:
        f.write(f"Operating System  : {os_str}\nProcessor         : {cpu}\n"
                f"System RAM        : {ram}\nRuntime           : Python {platform.python_version()} ({platform.python_implementation()})\n")


def run_benchmarks() -> None:
    os.makedirs(RESULTS_DIR, exist_ok=True)
    _write_env_info()

    with open(os.path.join(RESULTS_DIR, "benchmark.csv"), "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["scenario", "n", "structure", "build_ms", "query_us",
                         "estimated_memory_bytes", "avg_visits", "avg_comparisons", "avg_k"])

        queries_1pct = _make_queries(30, 1000.0, 1000.0, 1337)
        c = sys.stdout.isatty()
        cyan, green, bold, reset = ("\033[1;36m", "\033[1;32m", "\033[1m", "\033[0m") if c else ("", "", "", "")

        print(f"{cyan}[3] Performance Comparison (Uniform, 1% Query Window){reset}\n" + "-" * 67)
        print(f"{bold}{'Algorithm':<13}{'N':>8}{'Build':>12}{'Query(us)':>12}{'Mem(KB)':>12}{'Speedup':>10}{reset}\n" + "-" * 67)

        # Load the single 100k CSV dataset once and slice [:n] for scaling benchmarks.
        base_pts = _load_map_dataset()
        last_bf = last_rt = None
        for n in (1000, 10000, 50000, 100000):
            pts = base_pts[:n]
            _validate_batch(pts, queries_1pct, f"scaling_N{n}")
            rows = [_bench_one(writer, s, "scaling", pts, queries_1pct) for s in ("BruteForce", "RangeTree2D")]
            last_bf, last_rt = rows
            best_us = min(r.query_us for r in rows)
            for r in rows:
                btxt = f"{r.build_ms * 1000:.2f} us" if r.build_ms < 1.0 else f"{r.build_ms:.3f} ms"
                col, rst = (green, reset) if r.query_us == best_us else ("", "")
                print(f"{col}{r.name:<13}{r.n:>8}{btxt:>12}{r.query_us:>12.2f}{r.memory_bytes / 1024:>12.1f}"
                      f"{rows[0].query_us / r.query_us:>9.1f}x{rst}")
            print("-" * 67)

        print(f"  Takeaway: At N=100k, RangeTree2D is {last_bf.query_us / last_rt.query_us:.1f}x faster "
              f"({last_rt.query_us:.1f} vs {last_bf.query_us:.1f} us)\n"
              f"            using {last_rt.memory_bytes / 1024**2:.1f} MB vs {last_bf.memory_bytes / 1024**2:.1f} MB (time vs memory tradeoff).")

        scenarios = [
            ("uniform_1pct",   "Uniform (1% area)",        "uniform",    1000.0, 1000.0),
            ("clustered_1pct", "Clustered (4 groups)",     "clustered",  1000.0, 1000.0),
            ("duplicates",     "Duplicate Coordinates",    "duplicates", 1000.0, 1000.0),
            ("empty_region",   "Empty Query Region",       "empty_hole",    0.0,    0.0),
            ("collinear_x",    "Collinear X (fixed X)",    "collinear",  1000.0, 1000.0),
            ("thin_slab_y",    "Thin Slab Y (90% x 0.2%)", "uniform",    9000.0,   20.0),
            ("large_25pct",    "Large Rect (25% area)",    "uniform",    5000.0, 5000.0),
        ]
        print(f"\n{cyan}[4] Scenario Benchmarks (N = 50000){reset}\n" + "-" * 67)
        print(f"{bold}{'Scenario':<28}{'Brute(us)':>13}{'Range(us)':>13}{'Avg k':>13}{reset}\n" + "-" * 67)

        slab = (0.0, 0.0)
        for label, title, kind, w, h in scenarios:
            pts = base_pts[:50000] if kind == "uniform" else _make_dataset(50000, kind, 999)
            qs = [Rect(4500, 5500, 4500, 5500)] * 30 if label == "empty_region" else _make_queries(30, w, h, 777)
            _validate_batch(pts, qs, label)
            r_bf, r_rt = _bench_one(writer, "BruteForce", label, pts, qs), _bench_one(writer, "RangeTree2D", label, pts, qs)
            if label == "thin_slab_y":
                slab = (r_bf.query_us, r_rt.query_us)
            print(f"{title:<28}{r_bf.query_us:>13.2f}{green}{r_rt.query_us:>13.2f}{reset}{r_rt.avg_k:>13.1f}")
        print("-" * 67)
        print(f"  Takeaway: On Thin Slab Y, RangeTree2D ({slab[1]:.1f} us) beats BruteForce ({slab[0]:.1f} us).")
