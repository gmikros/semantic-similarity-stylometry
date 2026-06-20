"""Generate the core intermediate figures.

Figures are written to:
  results/core/figures/

Run ``build_ieee_access_package.py`` for the current manuscript figures.
"""
from __future__ import annotations

from build_core_results import build_tables_and_figures


def main() -> None:
    build_tables_and_figures()
    print("Figures regenerated under results/core/figures/")


if __name__ == "__main__":
    main()
