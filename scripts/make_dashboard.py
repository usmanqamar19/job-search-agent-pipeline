#!/usr/bin/env python3
"""Generate dashboard.html from the newest shortlist CSV + tracker.csv.

Self-contained single file: no CDNs, works offline, light/dark via system theme.

Usage:  .venv/bin/python scripts/make_dashboard.py
"""
import datetime as dt
import html
import os
import pathlib
import re

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent

STATUS = {  # label, icon, css class — icon+label so state is never colour-alone
    "cv_ready":  ("CV ready",  "◔", "s-ready"),
    "applied":   ("Applied",   "➤", "s-applied"),
    "interview": ("Interview", "★", "s-good"),
    "offer":     ("OFFER",     "✓", "s-good"),
    "rejected":  ("Rejected",  "✗", "s-muted"),
}


def esc(x) -> str:
    return html.escape("" if pd.isna(x) else str(x))


def money(row) -> str:
    if pd.notna(row.get("min_amount")):
        lo = f"£{row['min_amount']:,.0f}"
        hi = f"–£{row['max_amount']:,.0f}" if pd.notna(row.get("max_amount")) else ""
        return lo + hi
    return ""


def main() -> None:
    shortlist_path = sorted((ROOT / "data").glob("shortlist_*.csv"))[-1]
    jobs = pd.read_csv(shortlist_path)
    tracker = pd.read_csv(ROOT / "tracker.csv")
    today = dt.date.today()

    shortlist = jobs

    # --- stat tiles ---
    tiles = [
        (f"{len(jobs)}", "jobs scanned", esc(shortlist_path.stem.split("_")[-1])),
        (f"{len(tracker)}", "applications in play",
         ", ".join(f"{n} {STATUS.get(s, (s,))[0].lower()}"
                   for s, n in tracker["status"].value_counts().items()) or "none yet"),
    ]
    tiles_html = "".join(
        f'<div class="tile"><div class="tile-n">{v}</div>'
        f'<div class="tile-l">{l}</div><div class="tile-s">{s}</div></div>'
        for v, l, s in tiles
    )

    # --- deadlines ---
    dl_rows = []
    for _, r in tracker.iterrows():
        m = re.search(r"DEADLINE\s*([^;]+)", str(r.get("notes", "")))
        if m:
            dl_rows.append(
                f'<li><strong>{esc(r["company"])}</strong> — {esc(m.group(1).strip())}'
                f' <span class="chip s-ready">◔ {esc(STATUS.get(r["status"], (r["status"],))[0])}</span></li>'
            )
    deadlines_html = ("<ul class='dl'>" + "".join(dl_rows) + "</ul>") if dl_rows \
        else "<p class='muted'>No deadlines tracked.</p>"

    # --- bar strip: shortlisted jobs per search term (single hue) ---
    counts = shortlist["search_term"].value_counts()
    mx = int(counts.max()) if len(counts) else 1
    bars_html = "".join(
        f'<div class="brow"><span class="blab">{esc(term)}</span>'
        f'<span class="btrack"><span class="bfill" style="width:{100 * int(n) / mx:.0f}%"></span></span>'
        f'<span class="bval">{int(n)}</span></div>'
        for term, n in counts.items()
    )

    # --- shortlist table (capped) ---
    srows = []
    for _, r in shortlist.head(50).iterrows():
        srows.append(
            f'<tr><td><a href="{esc(r["job_url"])}" target="_blank">{esc(r["title"])}</a></td>'
            f'<td>{esc(r["company"])}</td><td>{esc(r["location"])}</td>'
            f'<td>{money(r)}</td><td>{esc(r["site"])}</td></tr>'
        )

    # --- tracker table ---
    trows = []
    for _, r in tracker.iterrows():
        lab, icon, cls = STATUS.get(str(r["status"]), (str(r["status"]), "•", "s-muted"))
        trows.append(
            f'<tr><td>{esc(r["date"])}</td><td><strong>{esc(r["company"])}</strong></td>'
            f'<td>{esc(r["role"])}</td><td><span class="chip {cls}">{icon} {lab}</span></td>'
            f'<td>{esc(r.get("salary", ""))}</td><td class="notes">{esc(r.get("notes", ""))}</td></tr>'
        )

    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>UK job search</title>
<style>
:root {{ --bg:#f6f6f8; --surface:#ffffff; --ink:#1b1b20; --ink2:#5a5a64; --muted:#8b8b96;
  --line:#e4e4ea; --accent:#3b63c4; --accent-soft:#dbe4f7;
  --good:#1a7f4e; --ready:#8a5a10; --ready-bg:#f6ead2; --good-bg:#dcf0e5; --muted-bg:#ececf0; }}
@media (prefers-color-scheme: dark) {{
  :root {{ --bg:#141418; --surface:#1e1e24; --ink:#ececf0; --ink2:#a7a7b2; --muted:#7c7c88;
  --line:#2c2c34; --accent:#7d9ff0; --accent-soft:#28324d;
  --good:#57c28a; --ready:#d9a84e; --ready-bg:#3a2f18; --good-bg:#1d3a2b; --muted-bg:#2a2a32; }}
}}
* {{ box-sizing:border-box; margin:0 }}
body {{ background:var(--bg); color:var(--ink);
  font:15px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; padding:28px; }}
h1 {{ font-size:20px; margin-bottom:2px }} h2 {{ font-size:15px; margin:26px 0 10px }}
.sub {{ color:var(--ink2); font-size:13px; margin-bottom:20px }}
.tiles {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:12px }}
.tile {{ background:var(--surface); border:1px solid var(--line); border-radius:10px; padding:14px 16px }}
.tile-n {{ font-size:30px; font-weight:700; letter-spacing:-.5px }}
.tile-l {{ color:var(--ink2); font-size:13px; margin-top:2px }}
.tile-s {{ color:var(--muted); font-size:12px; margin-top:4px }}
.card {{ background:var(--surface); border:1px solid var(--line); border-radius:10px;
  padding:16px; overflow-x:auto }}
table {{ border-collapse:collapse; width:100%; font-size:13.5px }}
th {{ text-align:left; color:var(--muted); font-weight:600; font-size:12px;
  text-transform:uppercase; letter-spacing:.4px; padding:6px 10px;
  border-bottom:1px solid var(--line) }}
td {{ padding:7px 10px; border-bottom:1px solid var(--line); vertical-align:top }}
tr:last-child td {{ border-bottom:none }}
a {{ color:var(--accent); text-decoration:none }} a:hover {{ text-decoration:underline }}
.chip {{ display:inline-block; padding:1px 8px; border-radius:99px; font-size:12px;
  font-weight:600; white-space:nowrap }}
.s-ready {{ background:var(--ready-bg); color:var(--ready) }}
.s-good {{ background:var(--good-bg); color:var(--good) }}
.s-applied {{ background:var(--accent-soft); color:var(--accent) }}
.s-muted {{ background:var(--muted-bg); color:var(--muted) }}
.brow {{ display:grid; grid-template-columns:minmax(110px,240px) 1fr 34px; gap:10px;
  align-items:center; padding:4px 0 }}
.blab {{ font-size:13px; color:var(--ink2); white-space:nowrap; overflow:hidden;
  text-overflow:ellipsis }}
.btrack {{ background:var(--muted-bg); border-radius:4px; height:14px }}
.bfill {{ display:block; background:var(--accent); border-radius:4px 4px 4px 4px; height:14px }}
.bval {{ font-size:13px; font-weight:600; text-align:right }}
.dl li {{ margin:4px 0 4px 18px }}
.muted {{ color:var(--muted) }}
input.filter {{ width:100%; max-width:340px; margin-bottom:10px; padding:7px 10px;
  border:1px solid var(--line); border-radius:8px; background:var(--bg);
  color:var(--ink); font-size:14px }}
.notes {{ color:var(--ink2); font-size:12.5px }}
</style></head><body>
<h1>UK job search</h1>
<p class="sub">Generated {today:%d %b %Y} · scan file: {esc(shortlist_path.name)}</p>

<div class="tiles">{tiles_html}</div>

<h2>⏰ Deadlines</h2><div class="card">{deadlines_html}</div>

<h2>Shortlisted jobs by search term</h2><div class="card">{bars_html}</div>

<h2>Shortlist ({len(shortlist)})</h2>
<div class="card">
<input class="filter" placeholder="Filter by title, company or location…"
 oninput="const q=this.value.toLowerCase();document.querySelectorAll('#sl tbody tr')
 .forEach(r=>r.style.display=r.textContent.toLowerCase().includes(q)?'':'none')">
<table id="sl"><thead><tr><th>Role</th><th>Company</th><th>Location</th>
<th>Salary</th><th>Source</th></tr></thead><tbody>{''.join(srows)}</tbody></table>
</div>

<h2>Application tracker</h2>
<div class="card"><table><thead><tr><th>Date</th><th>Company</th><th>Role</th>
<th>Status</th><th>Salary</th><th>Notes</th></tr></thead>
<tbody>{''.join(trows)}</tbody></table></div>
</body></html>"""

    out = ROOT / "dashboard.html"
    out.write_text(page)
    print(f"dashboard -> {out}  ({len(shortlist)} shortlisted jobs, {len(tracker)} tracked apps)")


if __name__ == "__main__":
    main()
