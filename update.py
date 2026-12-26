"""Write the clinical trial results that drug companies expect in 2027 into this repository.

Reads the open feed of NewScience (or a saved copy of it), then writes
data/expected-trial-results.csv, data/expected-trial-results.json and the tables in README.md.
Python 3.9 or newer, no packages.

    python update.py             read the live feed
    python update.py feed.json   read a saved copy
"""
import csv
import datetime as dt
import io
import json
import pathlib
import sys
import urllib.request

FEED = "https://newscience.ac/api/v1/expected-readouts"
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
FIELDS = ["drug", "company", "ticker", "for", "trial", "phase", "pivotal", "expected", "status", "quote", "source_url", "announced_on", "url"]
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
        out.append(f"| [{cell(row['drug'])}]({row['url']}) | {company} | {cell(row['for'])} | {cell(row.get('trial'))} | {cell(row['phase'])} | [{row['announced_on']}]({row['source_url']}) |")
    return "\n".join(out)


def main():
    feed = json.loads(read())
    rows = feed["expected_results"]
    if len(rows) < 150 or not all(row.get("drug") and row.get("company") and row.get("source_url") and row.get("expected") for row in rows):
        sys.exit("The feed looks incomplete, so nothing was written.")

    DATA.mkdir(exist_ok=True)
    sheet = io.StringIO()
    writer = csv.DictWriter(sheet, fieldnames=FIELDS, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    (DATA / "expected-trial-results.csv").write_text(sheet.getvalue(), encoding="utf-8")
    (DATA / "expected-trial-results.json").write_text(json.dumps(feed, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    waiting = [row for row in rows if row["status"] == "waiting"]
    read_on = dt.date.fromisoformat(feed["read_on"])
    companies = len({row["company"] for row in waiting})
    parts = [f"**{len(waiting)} trial results that {companies} companies expect.** Reports last read on {read_on:%B} {read_on.day}, {read_on.year}."]
    # The feed is in the order of time, so the first row of each time says where its table goes.
    for when in dict.fromkeys(row["expected"] for row in waiting):
        parts.append(f"### Expected {when}\n\n{table([row for row in waiting if row['expected'] == when])}")
    readme = HERE / "README.md"
    text = readme.read_text(encoding="utf-8")
    head, rest = text.split(START)[0], text.split(END)[1]
    readme.write_text(head + START + "\n" + "\n\n".join(parts) + "\n" + END + rest, encoding="utf-8")
    print(len(waiting), "expected results written")


if __name__ == "__main__":
    main()
