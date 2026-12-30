"""Write the clinical trial results that drug companies expect in 2027 into this repository.

Reads the open feed of NewScience (or a saved copy of it), then writes
data/expected-trial-results.csv, data/expected-trial-results.json and the tables in README.md.
Python 3.9 or newer, no packages.

    python update.py             read the live feed
    python update.py feed.json   read a saved copy
"""
import base64
import csv
import datetime as dt
import hashlib
import io
import json
import pathlib
import sys
import urllib.request

FEED = "https://newscience.ac/api/v1/expected-readouts"
SHORTLIST_BASE = "https://newscience.ac/expected-trial-results?utm_source=github&utm_medium=readme&utm_campaign=result_shortlist#list="
SHORTLIST_LIMIT = 25
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
FIELDS = ["drug", "company", "ticker", "for", "trial", "phase", "pivotal", "expected", "status", "quote", "source_url", "announced_on", "url"]
DATES = ["primary_completion", "primary_completion_actual", "earlier_completion", "earlier_plan_on", "moved_later"]
FIELDS += ["nct", "analysis", *DATES, "registry_checked_on", "registry_url"]


def shortlist_code(row):
    if row.get("shortlist_code"):
        return row["shortlist_code"]
    slug = row.get("slug") or row["url"].rstrip("/").rsplit("/", 1)[-1]
    return base64.urlsafe_b64encode(hashlib.sha256(f"readout:{slug}".encode("utf-8")).digest()).decode("ascii")[:7]


def shortlist_url(rows):
    waiting = [r for r in rows if r.get("status") == "waiting"]
    if not waiting or len(waiting) > SHORTLIST_LIMIT:
        return None
    codes = list(dict.fromkeys(shortlist_code(r) for r in waiting))
    if len(codes) != len(waiting):
        return None
    return SHORTLIST_BASE + ".".join(codes)


def flatten(row):
    trial = row.get("registry") or {}
    nct = row.get("nct")
    if trial and (not nct or nct != trial["nct"]):
        raise ValueError("Mismatched trial number")
    return {**row, **{k: trial.get(k) for k in DATES}, "registry_checked_on": trial.get("checked_on"),
            "registry_url": f"https://clinicaltrials.gov/study/{nct}" if nct else None}


START, END = "<!-- list:start -->", "<!-- list:end -->"


def read():
    if len(sys.argv) > 1:
        return pathlib.Path(sys.argv[1]).read_bytes()
    ask = urllib.request.Request(FEED, headers={"User-Agent": "expected-trial-results-repo/1.0"})
    with urllib.request.urlopen(ask, timeout=60) as answer:
        return answer.read()


def cell(value):
    return str(value or "").replace("|", "\\|").replace("\n", " ").strip()


def table(rows):
    out = ["| Drug | Company | For | Trial | Phase | Source |", "|---|---|---|---|---|---|"]
    for row in rows:
        company = cell(row["company"]) + (f" ({row['ticker']})" if row.get("ticker") else "")
        label = cell(row.get("trial"))
        if row.get("nct"):
            label = (label + " [" + row["nct"] + "](https://clinicaltrials.gov/study/" + row["nct"] + ")").strip()
        out.append(f"| [{cell(row['drug'])}]({row['url']}) | {company} | {cell(row['for'])} | {label} | {cell(row['phase'])} | [{row['announced_on']}]({row['source_url']}) |")
    return "\n".join(out)


def shortlist_line(rows):
    url = shortlist_url(rows)
    if url:
        n = len(rows)
        noun = "result" if n == 1 else "results"
        return f"[Open {'this result' if n == 1 else f'these {n} {noun}'} as a shortlist]({url}) to copy a team link, download Excel, or follow by email."
    late = [r for r in rows if r.get("pivotal") or str(r.get("phase") or "").startswith("3")]
    late_url = shortlist_url(late)
    if late_url:
        n = len(late)
        noun = "result" if n == 1 else "results"
        return f"[Open the {n} Phase 3 or pivotal {noun} as a shortlist]({late_url}) to copy a team link, download Excel, or follow by email."
    return None


def main():
    feed = json.loads(read())
    rows = feed["expected_results"]
    if len(rows) < 150 or not all(row.get("drug") and row.get("company") and row.get("source_url") and row.get("expected") for row in rows):
        sys.exit("The feed looks incomplete, so nothing was written.")

    # A stale cache or an incomplete response must not erase already verified registry matches.
    latest = DATA / "expected-trial-results.json"
    if latest.exists():
        previous = json.loads(latest.read_text(encoding="utf-8"))
        if feed["read_on"] < previous["read_on"] or ("registry_note" in previous and "registry_note" not in feed):
            sys.exit("Keeping the newer verified calendar until the live feed catches up.")

    DATA.mkdir(exist_ok=True)
    sheet = io.StringIO()
    writer = csv.DictWriter(sheet, fieldnames=FIELDS, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(flatten(row) for row in rows)
    (DATA / "expected-trial-results.csv").write_text(sheet.getvalue(), encoding="utf-8")
    (DATA / "expected-trial-results.json").write_text(json.dumps(feed, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    waiting = [row for row in rows if row["status"] == "waiting"]
    read_on = dt.date.fromisoformat(feed["read_on"])
    companies = len({row["company"] for row in waiting})
    parts = [f"**{len(waiting)} trial results that {companies} companies expect.** Reports last read on {read_on:%B} {read_on.day}, {read_on.year}."]
    linked = [row["registry"] for row in waiting if (row.get("registry") or {}).get("primary_completion")]
    distinct = {item["nct"]: item for item in linked}
    if distinct:
        after = sum(int(t["primary_completion"][:4]) > 2027 for t in distinct.values())
        parts.append(f"{len(linked)} upcoming announcements have a primary completion date across {len(distinct)} trials. "
                     f"Of these trials, {after} list primary completion in 2028 or later. A company can release early results "
                     "before it finishes collecting data for the main outcome. "
                     "[Compare the dates and filter by trial](https://newscience.ac/expected-trial-results/primary-completion-dates?utm_source=github&utm_medium=readme&utm_campaign=trial_dates).")
    # The feed is in the order of time, so the first row of each time says where its table goes.
    for when in dict.fromkeys(row["expected"] for row in waiting):
        section_rows = [row for row in waiting if row["expected"] == when]
        link_line = shortlist_line(section_rows)
        block = [f"### Expected {when}"]
        if link_line:
            block.append(link_line)
        block.append(table(section_rows))
        parts.append("\n\n".join(block))
    readme = HERE / "README.md"
    text = readme.read_text(encoding="utf-8")
    head, rest = text.split(START)[0], text.split(END)[1]
    readme.write_text(head + START + "\n" + "\n\n".join(parts) + "\n" + END + rest, encoding="utf-8")
    print(len(waiting), "expected results written")


if __name__ == "__main__":
    main()
