"""Run and export significance tests used in the manuscript.

This script reuses the core package builder and writes:
  results/core/tables/table_significance_tests.csv
"""
from __future__ import annotations

from build_core_results import build_tables_and_figures


def main() -> None:
    _, _, sig = build_tables_and_figures()
    print(sig.to_string(index=False))


if __name__ == "__main__":
    main()
