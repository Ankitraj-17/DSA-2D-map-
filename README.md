# Case Study No. 189 — Range Search in a Two-Dimensional Map

Python 3 implementation and experimental analysis for **Data Structures and Algorithms II** (ITM Skills University, B.Tech CSE 2025–29).
live demo :https://map-2d.vercel.app/

## Project Files
- [docs/design_notes.md](docs/design_notes.md) — Problem definition, Python interface, invariants, pseudocode, complexity, and justification.
- [range_search.py](range_search.py) — Core implementations (`Point`, `Stats`, `validate_query_rect`, `validate_points_input`, `BruteForce`, `RangeTree2D`).
- [tests.py](tests.py) — 9-point sample demonstration (`{1, 2, 3, 5, 7}`), edge cases, invalid-input checks, and 1,000 randomized oracle trials.
- [benchmark.py](benchmark.py) — Pre-timing oracle validation, scaling benchmarks (`1k`–`100k`), 7 scenario benchmarks (`N = 50,000`), CSV and environment export.
- [main.py](main.py) — Single entry point running demo, tests, and benchmarks.
- [plot_results.py](plot_results.py) — Generates labelled matplotlib graphs in `results/figures/`.
- [Makefile](Makefile) — Run, plot, PDF, and clean targets (`python3 main.py`).
- [docs/build_report_pdf.py](docs/build_report_pdf.py), [docs/build_slides_pdf.py](docs/build_slides_pdf.py) — Reproducible HTML-to-PDF generators for the 7-page report and 4-slide presentation.

## Generated Outputs (`results/`)
- `results/benchmark.csv` — 22 measured rows (scaling + 7 scenarios for `BruteForce` and `RangeTree2D`).
- `results/env_info.txt` — Machine and Python runtime environment details.
- `results/figures/query_time_vs_n.png` — Query time vs $N$ (log-log).
- `results/figures/memory_and_build.png` — Build time and estimated data-structure memory vs $N$.
- `results/figures/scenario_comparison.png` — Query performance across all 7 scenarios.

## How to Run
```bash
make all     # Run tests, benchmarks, plots, and PDFs in one synchronized pass
make run     # Run demo, 3,043 correctness checks, and all benchmarks
make plots   # Generate all 3 PNG graphs in results/figures/
make pdfs    # Regenerate report and presentation PDFs from results/benchmark.csv
make clean   # Remove __pycache__
```
