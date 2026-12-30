"""End-to-end pipeline: download -> surprises -> panel -> local projections -> results/.

Usage:
    python run_all.py            # uses cached raw data in data/raw if present
    python run_all.py --refresh  # re-download everything from the BCB APIs
"""
import argparse
import sys
import time

from src import data
from src.analysis import run
from src.panel import build_panel


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="re-download raw data")
    args = ap.parse_args()
    t0 = time.time()
    print("1/3 downloading (or loading cached) BCB open data ...")
    data.download_all(refresh=args.refresh)
    print("2/3 building surprises and the monthly panel ...")
    panel, table = build_panel()
    print("3/3 estimating local projections and writing results/ ...")
    out = run(panel, table)
    print(out["counts"].to_string(index=False))
    print(out["headline"].to_string(index=False))
    print(f"done in {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
