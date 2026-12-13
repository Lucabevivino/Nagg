#!/usr/bin/env python3
"""Distill demo_logs/*.txt into experimental-results data.

The raw joint Hub+Clip captures are dominated by noise: ESP32 boot garbage,
ESP-NOW retransmit noise ("send to … FAIL/OK", "ack …", "wants to connect",
"re-assigned schedule"). This script keeps only the *significant* events that
matter for an adherence experiment and groups them two ways:

  1. Per-session (one log file) summary: TAKEN / MISSED / BOX_OPEN counts,
     battery reads, and an adherence rate (TAKEN / (TAKEN + MISSED)).
  2. A combined table across every session, plus an overall adherence rate.

With --csv it also writes every significant event (timestamp, device,
category, message) to a CSV you can load into a spreadsheet / pandas.

Usage:
    python3 scripts/summarize_adherence.py [demo_logs_dir]
    python3 scripts/summarize_adherence.py --csv results.csv
    python3 scripts/summarize_adherence.py --events              # print the timeline
"""
import argparse
import collections
import csv
import glob
import os
import re
import sys

# Matches the timestamped, device-tagged line format demo_log.py writes.
LINE = re.compile(r"^\d{4}-\d{2}-\d{2}T(\d{2}:\d{2}:\d{2}\.\d{3}) \[(HUB|CLIP)\] (.*)$")

# demo_log.py writes a second device tag on each line ("[hub] …" / "[clip] …").
INNER_TAG = re.compile(r"^\[(?:hub|clip)\]\s+", re.I)

# Noise we deliberately drop before classification (in addition to any line
# that doesn't match LINE above, which already removes the binary garbage).
NOISE = re.compile(
    r"^send to|^ack |wants to connect|re-assigned schedule|ack sent|^queued|event acked",
    re.I,
)

# Significant-event categories (first match wins).
RULES = [
    ("BAD",       re.compile(r"unknown node|send FAIL|add_peer failed|stale node|while asleep|re-opened", re.I)),
    ("TAKEN",     re.compile(r"taken\b", re.I)),
    ("MISSED",    re.compile(r"missed\b", re.I)),
    ("BOX_OPEN",  re.compile(r"box left open|unexpected open|close-box reminder|outside window|box open", re.I)),
    ("CLOSED",    re.compile(r"box closed|confirming|prompting pending|confirmed", re.I)),
    ("OPEN",      re.compile(r"opening|intake time", re.I)),
    ("INTAKE",    re.compile(r"intake (pending|window)|waiting for opening", re.I)),
    ("BATTERY",   re.compile(r"battery \d+ mV", re.I)),
    ("RESYNC",    re.compile(r"re-sync|RTC set|re-assigned", re.I)),
    ("REGISTER",  re.compile(r"registered|assigned node|paired with hub|discovered|removed by hub", re.I)),
    ("DEEPSLEEP", re.compile(r"deep sleep|sleeping|wake cause|wake at", re.I)),
]

# Pill-level adherence outcome (authoritative Hub counter):
#   "A taken (tkn 1, left 29)" / "A missed (now 3)".
# The "(tkn|now)" guard excludes the clip's generic "pill taken" / "intake missed"
# sensor lines, which carry no pill name.
PILL = re.compile(r"^(?P<name>\S+)\s+(?P<outcome>taken|missed)\s*\((?:tkn|now)\b")


def classify(msg):
    if NOISE.search(msg):
        return None
    for name, rx in RULES:
        if rx.search(msg):
            return name
    return None


def parse_pill(msg):
    m = PILL.match(msg)
    if m and classify(msg) in ("TAKEN", "MISSED"):
        return m.group("name"), m.group("outcome")
    return None


def scan_file(path, collect_events=False):
    """Return (session_key, counts, events) for one log file."""
    counts = collections.Counter()
    pills = collections.Counter()          # (name, outcome) -> count
    per_pill = collections.defaultdict(lambda: collections.Counter())
    battery = []
    events = []
    date = os.path.basename(path)[:10]

    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            m = LINE.match(raw.strip())
            if not m:
                continue
            ts, dev, msg = m.groups()
            msg = INNER_TAG.sub("", msg)
            cat = classify(msg)
            if cat is None:
                continue
            counts[cat] += 1
            if cat == "BATTERY":
                b = re.search(r"(\d+) mV", msg)
                if b:
                    battery.append(int(b.group(1)))
            p = parse_pill(msg)
            if p:
                name, outcome = p
                pills[(name, outcome)] += 1
                per_pill[name][outcome] += 1
            if collect_events:
                events.append((date, ts, dev, cat, msg))

    return date, counts, pills, per_pill, battery, events


def pill_adherence(pills):
    """Taken/missed totals keyed by pill name (best-effort: only names with
    at least one 'taken' or 'missed')."""
    by_name = collections.defaultdict(lambda: collections.Counter())
    for (name, outcome), n in pills.items():
        by_name[name][outcome] += n
    return by_name


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("logdir", nargs="?", default=os.path.join(root, "demo_logs"))
    ap.add_argument("--csv", metavar="PATH", help="write significant events to a CSV")
    ap.add_argument("--events", action="store_true", help="print the significant-event timeline")
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(args.logdir, "*.txt")))
    if not files:
        print(f"no logs in {args.logdir}")
        return 1

    rows, all_events = [], []
    tot = collections.Counter()
    all_pills = collections.Counter()

    for path in files:
        date, counts, pills, per_pill, battery, events = scan_file(
            path, collect_events=args.csv or args.events
        )
        rows.append((date, counts, per_pill, battery))
        tot.update(counts)
        all_pills.update(pills)
        all_events.extend(events)

    taken = all_pills[("", "taken")] if False else sum(n for (_, o), n in all_pills.items() if o == "taken")
    missed = sum(n for (_, o), n in all_pills.items() if o == "missed")

    # Per-session table.
    print(f"{'session':<12} {'taken':>6} {'missed':>7} {'adher%':>7} "
          f"{'box_open':>9} {'battery(mV)':>12}")
    for date, counts, per_pill, battery in rows:
        t = sum(c["taken"] for c in per_pill.values())
        m = sum(c["missed"] for c in per_pill.values())
        rate = f"{100 * t / (t + m):.0f}%" if t + m else "—"
        bat = ",".join(str(b) for b in battery) or "—"
        print(f"{date:<12} {t:>6} {m:>7} {rate:>7} "
              f"{counts['BOX_OPEN']:>9} {bat:>12}")

    print("\n== overall ==")
    rate = f"{100 * taken / (taken + missed):.0f}%" if taken + missed else "—"
    print(f"taken={taken}  missed={missed}  adherence={rate}  "
          f"box_open={tot['BOX_OPEN']}  closed={tot['CLOSED']}  "
          f"deep_sleep={tot['DEEPSLEEP']}  bad={tot['BAD']}")

    # Per-pill breakdown when names are distinguishable.
    by_name = pill_adherence(all_pills)
    if len(by_name) > 1 or (by_name and all_pills):
        print("\n== by pill ==")
        for name in sorted(by_name):
            c = by_name[name]
            t, m = c["taken"], c["missed"]
            r = f"{100 * t / (t + m):.0f}%" if t + m else "—"
            print(f"{name:<12} taken={t:<3} missed={m:<3} adherence={r}")

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["date", "time", "device", "category", "message"])
            for date, ts, dev, cat, msg in all_events:
                w.writerow([date, ts, dev, cat, msg])
        print(f"\nwrote {len(all_events)} significant events to {args.csv}")

    if args.events:
        print("\n== significant-event timeline ==")
        for date, ts, dev, cat, msg in all_events:
            print(f"{date}T{ts}  {dev:<4}  {cat:<9}  {msg}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
