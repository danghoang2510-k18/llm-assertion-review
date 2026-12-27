"""Helpers shared by the experiment scripts (Python 3.10+, standard library only)."""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = Path("com/lekhoi/smart_warehouse/service")
ORIGINAL = ROOT / "dataset" / "tests-original" / PKG
EDITED = ROOT / "dataset" / "tests-edited" / PKG
MAIN = ROOT / "backend" / "src" / "main" / "java"


def load_labels():
    with open(ROOT / "dataset" / "labels.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def method_span(source, method):
    """Return (start, end) character offsets of a test method, from its first annotation to its closing brace."""
    lines = source.splitlines(keepends=True)
    decl = [i for i, line in enumerate(lines) if re.search(r"\bvoid %s\(" % re.escape(method), line)]
    if len(decl) != 1:
        raise ValueError(f"{method}: found {len(decl)} declarations")
    first = decl[0]
    while lines[first - 1].strip().startswith("@"):
        first -= 1
    indent = re.match(r" *", lines[decl[0]]).group()
    last = decl[0]
    while lines[last].rstrip("\r\n") != indent + "}":
        last += 1
    start = sum(map(len, lines[:first]))
    return start, start + sum(map(len, lines[first:last + 1])), first + 1, last + 1
