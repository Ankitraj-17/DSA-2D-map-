# Case Study No. 189 — Range Search in a Two-Dimensional Map

Python 3 implementation and experimental analysis for **Data Structures and Algorithms II** (ITM Skills University, B.Tech CSE 2025–29).  
Live demo: https://map-2d.vercel.app/

## Folder Structure
- `deliverables/` — Submission PDFs and presentation slides (`Algorithm_Design_Document.pdf`, `Case_Study_189_Report.pdf`, `Range-Search-in-a-Two-Dimensional-Map.pdf` / `.pptx`).
- `datasets/` — Input CSV dataset (`map_dataset.csv` with 100,000 map points).
- `src/` — Python source code separating core logic (`range_search.py`), tests (`tests.py`), benchmarks (`benchmark.py`), plotting (`plot_results.py`), and CLI entry point (`main.py`).
- `results/` — Measured benchmark evidence (`benchmark.csv`, `env_info.txt`, `figures/*.png`).
- `docs/` — Viva preparation guides (`docs/viva_prep/`) and HTML-to-PDF generators (`docs/generators/`).
- `web/` — Interactive 2D map visualizer deployed via `vercel.json`.

## Project Files
- [deliverables/Algorithm_Design_Document.pdf](deliverables/Algorithm_Design_Document.pdf) — Problem definition, I/O spec, invariants, pseudocode, complexity, and justification.
- [deliverables/Case_Study_189_Report.pdf](deliverables/Case_Study_189_Report.pdf) — 7-page benchmark and analysis final report.
- [deliverables/Range-Search-in-a-Two-Dimensional-Map.pdf](deliverables/Range-Search-in-a-Two-Dimensional-Map.pdf) — 5-slide presentation deck (also available as `.pptx`).
- [src/range_search.py](src/range_search.py) — Core implementations (`Point`, `Stats`, `validate_query_rect`, `validate_points_input`, `BruteForce`, `RangeTree2D`).
- [src/tests.py](src/tests.py) — 9-point sample demonstration (`{1, 2, 3, 5, 7}`), edge cases, invalid-input checks, and 1,000 randomized oracle trials.
- [src/benchmark.py](src/benchmark.py) — Pre-timing oracle validation, scaling benchmarks (`1k`–`100k`), 7 scenario benchmarks (`N = 50,000`), CSV and environment export.
- [src/main.py](src/main.py) — Single entry point running demo, tests, and benchmarks.
- [src/plot_results.py](src/plot_results.py) — Generates labelled matplotlib graphs in `results/figures/`.
- [Makefile](Makefile) — Run, plot, PDF, and clean targets (`python3 src/main.py`).
- [docs/generators/build_design_doc_pdf.py](docs/generators/build_design_doc_pdf.py), [docs/generators/build_report_pdf.py](docs/generators/build_report_pdf.py) — Reproducible HTML-to-PDF generators for the design document and 7-page report.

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
make pdfs    # Regenerate design doc and report PDFs into deliverables/
make clean   # Remove __pycache__
```
