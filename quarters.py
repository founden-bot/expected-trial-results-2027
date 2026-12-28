"""Write one release per part of 2027: which Phase 3 and Phase 2 trial results drug companies expect in it.

Reads data/expected-trial-results.json, which update.py wrote just before. Python 3.9 or newer, no packages.

    python quarters.py                          prints the pages
    GITHUB_TOKEN=... python quarters.py         writes them (what the daily workflow does)
"""
import datetime as dt
import json
import os
import pathlib
import re
import urllib.request

from update import cell

API = f"https://api.github.com/repos/{os.environ.get('GITHUB_REPOSITORY', 'founden-bot/expected-trial-results-2027')}/releases"
SITE = "https://newscience.ac"
# The words a company's own time is told in, by the part of the year they can mean.
PARTS = [
    ("2027-q1", "Phase 3 readouts around Q1 2027", "or around the first quarter of 2027",
     ["around the end of 2026 or early in 2027", "in January 2027", "in February 2027", "in March 2027", "early in 2027", "in the first quarter of 2027"],
     ("first half", ["in the first half of 2027"])),
    ("2027-q2", "Phase 3 readouts around Q2 2027", "the second quarter or the middle of 2027",
     ["in April 2027", "in May 2027", "in June 2027", "in the second quarter of 2027", "in the middle of 2027"],
     ("first half", ["in the first half of 2027"])),
    ("2027-second-half", "Phase 3 readouts in the second half of 2027 (Q3 and Q4)", "the second half of 2027",
     ["in July 2027", "in August 2027", "in September 2027", "in the third quarter of 2027", "in the second half of 2027", "in October 2027",
      "in November 2027", "in December 2027", "in the fourth quarter of 2027", "late in 2027"], None),
]


def github(method, url, body=None):
    ask = urllib.request.Request(url, json.dumps(body).encode() if body else None, method=method, headers={
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(ask, timeout=60) as answer:
        return json.load(answer)


def table(rows):
    out = ["| Expected | Company | Drug and trial | Phase | For | Source |", "|---|---|---|---|---|---|"]
    for r in rows:
        company = cell(r["company"]) + (f" ({r['ticker']})" if r.get("ticker") else "")
        when = r["expected"][:1].upper() + r["expected"][1:]
        trial = f", {cell(r['trial'])}" if r.get("trial") else ""
        if r.get("nct"):
            trial += f" [{r['nct']}](https://clinicaltrials.gov/study/{r['nct']})"
        out.append(f"| {when} | {company} | [{cell(r['drug'])}]({r['url']}){trial} | {cell(r['phase'])} | {cell(r['for'])} | [company report]({r['source_url']}) |")
    return "\n".join(out)


def main():
    feed = json.loads((pathlib.Path(__file__).resolve().parent / "data" / "expected-trial-results.json").read_text(encoding="utf-8"))
    waiting = [r for r in feed["expected_results"] if r["status"] == "waiting"]
    read_on = dt.date.fromisoformat(feed["read_on"])
    write = "GITHUB_TOKEN" in os.environ
    there = {r["tag_name"]: r for r in github("GET", API + "?per_page=100")} if write else {}
    # These two earlier editions of the calendar are referenced directly. Refresh them from the same data.
    q1 = [t for t in PARTS[0][3] if t not in ("around the end of 2026 or early in 2027", "early in 2027")]
    q2 = [t for t in PARTS[1][3] if t != "in the middle of 2027"]
    first = q1 + q2 + PARTS[0][4][1]
    editions = PARTS + [
        ("first-quarter", "Clinical trial results expected in Q1 2027", "the first quarter of 2027", q1, None),
        ("phase-3-first-half", "Phase 3 results expected in the first half of 2027", "the first half of 2027", first, None),
    ]
    for tag, title, label, times, wider in editions:
        order = lambda r: (times.index(r["expected"]) if r["expected"] in times else 99, r["company"].lower())
        rows = sorted((r for r in waiting if r["expected"] in times), key=order)
        late, early = [r for r in rows if "3" in r["phase"]], [r for r in rows if "3" not in r["phase"]]
        if tag == "phase-3-first-half":
            early = []
        if not late:
            continue
        sizes = f"{len(late)} Phase 3 results"
        if early:
            sizes += f" and {len(early)} results from earlier phases"
        body = [f"Companies expect **{sizes}** in {label}. We checked the announcements on "
                f"{read_on:%B} {read_on.day}, {read_on.year}. Phase 3 includes combined Phase 2/3 trials. Each row keeps the time window the company gave.", "",
                "## Phase 3", "", table(late)]
        if tag == "first-quarter":
            body[0] += " This count requires a named month or quarter. [The broader list](https://github.com/founden-bot/expected-trial-results-2027/releases/tag/2027-q1) also covers estimates around the start of the year."
        elif tag == "2027-q1":
            body[0] += " This includes early 2027 and estimates crossing the year boundary. [See only named months or quarters](https://github.com/founden-bot/expected-trial-results-2027/releases/tag/first-quarter)."
        elif tag == "phase-3-first-half":
            body[0] += " We include explicit months, quarters and the first half, excluding estimates given only as early or midyear."
        if early:
            body += ["", "## Phase 2 and earlier", "", table(early)]
        if wider:
            more = sorted((r for r in waiting if r["expected"] in wider[1] and "3" in r["phase"]), key=lambda r: r["company"].lower())
            if more:
                body += ["", f"## Phase 3 results the company only placed in the {wider[0]} of 2027", "", table(more)]
        if tag == "2027-second-half":
            crossing = [r for r in waiting if r["expected"] == "in late 2027 or early 2028"]
            if crossing:
                body += ["", "## Results that could also come in early 2028", "", table(crossing)]
        body += ["", "[Compare company forecasts with primary completion dates](https://github.com/founden-bot/expected-trial-results-2027/tree/main/analysis).", "",
                 f"Every result with the company's own sentence, and an email when one is reported, moved or stopped: [{SITE[8:]}/expected-trial-results]({SITE}/expected-trial-results). "
                 f"FDA decisions by month: [PDUFA calendar](https://github.com/founden-bot/pdufa-calendar). To see only your own companies, [paste your tickers]({SITE}/biotech-watchlist). [Researcher Pro]({SITE}/pricing) gives every list whole as a file and an email the same day an FDA or trial date moves. Try it for 21 days without a card. Continuing costs $49 a month.", "",
                 "Refreshed every day. Data: CC BY 4.0. This is not investment advice."]
        body, title = "\n".join(body), f"{title} by drug and company"
        if not write:
            print(f"# {title} ({len(body)} characters)\n\n{body[:1500]}\n\n")
            continue
        old = there.get(tag)
        plain = lambda text: re.sub(r"\s+", " ", text or "")
        if old and old["name"] == title and plain(old["body"]) == plain(body):
            print(tag, "the same already")
            continue
        sent = {"tag_name": tag, "name": title, "body": body, "make_latest": "false"}
        done = github("PATCH", f"{API}/{old['id']}", sent) if old else github("POST", API, {**sent, "target_commitish": "main"})
        print(tag, done["html_url"])


if __name__ == "__main__":
    main()
