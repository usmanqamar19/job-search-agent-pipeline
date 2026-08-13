#!/usr/bin/env python3
"""Scan UK job boards for target sales/BD roles and save results to CSV.

Usage:
    .venv/bin/python scripts/scan_jobs.py
    .venv/bin/python scripts/scan_jobs.py --location "Manchester, UK" --results 30
"""
import argparse
import datetime as dt
import pathlib

import pandas as pd
from jobspy import scrape_jobs

DEFAULT_TERMS = [
    "business development executive",
    "business development manager",
    "sales executive",
    "account executive",
    "inside sales executive",
]

KEEP_COLS = [
    "site", "title", "company", "location", "date_posted",
    "min_amount", "max_amount", "interval", "job_url",
    "description", "search_term",
]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--terms", nargs="*", default=DEFAULT_TERMS)
    ap.add_argument("--location", default="London, UK")
    ap.add_argument("--results", type=int, default=40,
                    help="results wanted per term per board")
    ap.add_argument("--hours-old", type=int, default=168,
                    help="max posting age in hours (default: 1 week)")
    ap.add_argument("--boards", nargs="*",
                    default=["indeed", "linkedin", "glassdoor"])
    args = ap.parse_args()

    frames = []
    for term in args.terms:
        print(f"Scanning: {term!r} ...")
        try:
            df = scrape_jobs(
                site_name=args.boards,
                search_term=term,
                location=args.location,
                results_wanted=args.results,
                hours_old=args.hours_old,
                country_indeed="UK",
                linkedin_fetch_description=True,
            )
        except Exception as e:  # boards rate-limit unpredictably; keep going
            print(f"  skipped ({e})")
            continue
        if df is None or df.empty:
            print("  no results")
            continue
        df["search_term"] = term
        frames.append(df)
        print(f"  {len(df)} results")

    if not frames:
        raise SystemExit("No results from any board — try again later or with --boards indeed.")

    jobs = pd.concat(frames, ignore_index=True)
    jobs = jobs.drop_duplicates(subset=["title", "company"], keep="first")

    out_dir = pathlib.Path(__file__).resolve().parent.parent / "data"
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / f"jobs_{dt.date.today():%Y%m%d}.csv"
    keep = [c for c in KEEP_COLS if c in jobs.columns]
    jobs[keep].to_csv(out_path, index=False)
    print(f"\n{len(jobs)} unique jobs -> {out_path}")


if __name__ == "__main__":
    main()
