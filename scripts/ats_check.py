#!/usr/bin/env python3
"""ATS keyword-coverage check: compare a finished CV (.docx, .md or .txt) against a job ad.

Reports which of the ad's most important terms appear in the CV and which are
missing, so "ATS-friendly" is a measurable report, not a feeling.

Usage:
    .venv/bin/python scripts/ats_check.py "applications/Acme/cv.docx" --company "Acme"
    .venv/bin/python scripts/ats_check.py cv.docx --desc-file ad.txt
"""
import argparse
import pathlib
import re
import sys
import zipfile

import pandas as pd

STOPWORDS = set("""
the and you our we with for will this that are your to of in a is on be as at or
an have has from by it its they their them us if not but can all more most other
than then into about across after before during per plus etc who what when where
how why which while would could should out up down over under again further once
here there any both each few some such only own same so too very just don now
job role team company opportunity candidate work working looking join apply
application benefits salary offer day days week weeks month year years within
including include great good new like well make sure able https www com uk
""".split())


def docx_text(path: str) -> str:
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", "ignore")
    xml = xml.replace("</w:p>", "\n")
    return re.sub(r"<[^>]+>", " ", xml).lower()


def tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z][a-z+&/'-]{2,}", text.lower())
            if t not in STOPWORDS]


def top_terms(text: str, n: int) -> list[tuple[str, int]]:
    toks = tokens(text)
    counts: dict[str, int] = {}
    for t in toks:
        counts[t] = counts.get(t, 0) + 1
    # bigrams of consecutive meaningful tokens (as they appear in raw text)
    raw = re.findall(r"[a-z][a-z+&/'-]{2,}", text.lower())
    for a, b in zip(raw, raw[1:]):
        if a in STOPWORDS or b in STOPWORDS:
            continue
        bg = f"{a} {b}"
        counts[bg] = counts.get(bg, 0) + 1
    # prefer repeated bigrams, then frequent unigrams
    ranked = sorted(counts.items(),
                    key=lambda kv: (kv[1] * (2 if " " in kv[0] else 1), len(kv[0])),
                    reverse=True)
    seen, out = set(), []
    for term, c in ranked:
        if c < 2 and " " in term:
            continue
        # skip unigrams fully contained in an already-picked bigram
        if " " not in term and any(term in b for b in seen if " " in b):
            continue
        seen.add(term)
        out.append((term, c))
        if len(out) >= n:
            break
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cv_docx")
    ap.add_argument("--company", help="match this company in the latest jobs CSV")
    ap.add_argument("--desc-file", help="plain-text file containing the job ad")
    ap.add_argument("--jobs-csv", help="jobs/shortlist CSV (default: newest in data/)")
    ap.add_argument("--top", type=int, default=25)
    args = ap.parse_args()

    if args.desc_file:
        ad = pathlib.Path(args.desc_file).read_text()
    elif args.company:
        data = pathlib.Path(__file__).resolve().parent.parent / "data"
        csv = pathlib.Path(args.jobs_csv) if args.jobs_csv else sorted(data.glob("jobs_*.csv"))[-1]
        df = pd.read_csv(csv)
        rows = df[df["company"].str.contains(args.company, case=False, na=False)]
        rows = rows[rows["description"].notna()]
        if rows.empty:
            sys.exit(f"No row with a description for {args.company!r} in {csv}. "
                     "Use --desc-file with the ad text instead.")
        ad = str(rows.iloc[0]["description"])
        print(f"Job ad: {rows.iloc[0]['title']} @ {rows.iloc[0]['company']}\n")
    else:
        sys.exit("Provide --company or --desc-file.")

    cv_path = pathlib.Path(args.cv_docx)
    cv = (docx_text(str(cv_path)) if cv_path.suffix == ".docx"
          else cv_path.read_text().lower())
    terms = top_terms(ad, args.top)

    covered, missing = [], []
    for term, freq in terms:
        pattern = re.escape(term).replace(r"\ ", r"\s+")
        (covered if re.search(pattern, cv) else missing).append((term, freq))

    pct = round(100 * len(covered) / max(len(terms), 1))
    print(f"Coverage: {len(covered)}/{len(terms)} of the ad's top terms ({pct}%)\n")
    print("COVERED : " + ", ".join(t for t, _ in covered))
    print("MISSING : " + ", ".join(f"{t}(x{f})" for t, f in missing))
    print("\nNote: only add a missing term if it is honestly true — "
          "keyword stuffing is worse than a gap.")


if __name__ == "__main__":
    main()
