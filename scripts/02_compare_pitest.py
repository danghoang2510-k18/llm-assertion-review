"""Compare per-test killed mutants between the original and the edited tests (labels validation, Table III).

Input : backend/build/{original,edited}/reports/pitest/mutations.xml (full mutation matrix) if both exist,
        otherwise the archived reports in results/pitest/.
Output: results/pitest_validation.csv
"""
import csv
import gzip
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict

from common import ROOT, load_labels

KEY = ("mutatedClass", "mutatedMethod", "methodDescription", "lineNumber", "mutator", "indexes", "blocks", "description")


FRESH = {v: ROOT / "backend" / "build" / v / "reports" / "pitest" / "mutations.xml" for v in ("original", "edited")}
USE_FRESH = all(p.exists() for p in FRESH.values())
print("Reading", "fresh reports from backend/build" if USE_FRESH else "archived reports from results/pitest")


def kills(variant):
    if USE_FRESH:
        root = ET.parse(FRESH[variant]).getroot()
    else:
        with gzip.open(ROOT / "results" / "pitest" / f"{variant}-mutations.xml.gz") as f:
            root = ET.parse(f).getroot()
    result, total = defaultdict(set), 0
    for m in root:
        total += 1
        key = tuple("".join(m.find(tag).itertext()) for tag in KEY)
        for test in (m.findtext("killingTests") or "").split("|"):
            name = re.search(r"\[method:(\w+)\(", test)
            cls = re.search(r"\[class:[\w.]*\.(\w+)\]", test)
            if name and cls:
                result[cls.group(1), name.group(1)].add(key)
    return result, total


before, n_before = kills("original")
after, n_after = kills("edited")
print(f"Mutants: original={n_before}, edited={n_after}")

rows, failures = [], 0
for row in load_labels():
    test = (row["test_class"], row["test_method"])
    b, a = before[test], after[test]
    seeded = "1" in (row["specificity"], row["completeness"])
    ok = len(a) < len(b) and bool(b - a) if seeded else bool(b) and a == b
    failures += not ok
    paper = f"{row['paper_kills_before']}->{row['paper_kills_after']}" if row["paper_kills_before"] else "identical"
    here = f"{len(b)}->{len(a)}" if seeded else ("identical" if a == b else f"{len(b)}->{len(a)}")
    rows.append([row["id"], row["specificity"], row["completeness"], len(b), len(a), len(b - a), len(a - b),
                 "valid" if ok else "INVALID", paper, "yes" if here == paper else "no"])

with open(ROOT / "results" / "pitest_validation.csv", "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(["id", "S", "C", "kills_before", "kills_after", "lost", "gained", "label_rule", "paper", "matches_paper"])
    writer.writerows(rows)
for r in rows:
    print(*r, sep="\t")
print(f"{len(rows) - failures}/{len(rows)} methods satisfy the validation rule; "
      f"{sum(r[-1] == 'yes' for r in rows)}/{len(rows)} match the kill counts printed in the paper")
sys.exit(1 if failures else 0)
