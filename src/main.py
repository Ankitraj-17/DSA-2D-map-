from __future__ import annotations

import sys

from benchmark import run_benchmarks
from tests import run_demo, run_tests


def main() -> int:
    """Single entry point: run 9-point demo, 3,043 correctness tests, and all benchmarks."""
    color = sys.stdout.isatty()
    cyan = "\033[1;36m" if color else ""
    bold = "\033[1m" if color else ""
    green = "\033[1;32m" if color else ""
    reset = "\033[0m" if color else ""

    print(
        f"{cyan}+-----------------------------------------------------------------+\n"
        f"|  {bold}RANGE SEARCH IN A TWO-DIMENSIONAL MAP{reset}{cyan}                          |\n"
        f"|  Data Structures & Algorithms II  |  Case Study No. 189 (Python)|\n"
        f"+-----------------------------------------------------------------+\n{reset}"
    )

    # 1. Run 9-point sample demo; 2. Run 3,043 correctness checks (abort on fail); 3. Benchmark.
    run_demo()
    if not run_tests():
        return 1
    run_benchmarks()

    print(
        f"{cyan}\n[5] Output Files{reset}\n"
        f"-------------------------------------------------------------------\n"
        f"  CSV Data : {bold}results/benchmark.csv{reset}\n"
        f"  Env Info : {bold}results/env_info.txt{reset}\n"
        f"  Graphs   : {bold}results/figures/{reset}\n"
        f"-------------------------------------------------------------------\n"
        f"{green}Execution completed successfully.{reset}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
