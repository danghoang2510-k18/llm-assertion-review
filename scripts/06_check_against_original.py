"""Compare the rebuilt labels with the original answer key and the parsed review labels with the original label table.

Also reruns the original metrics.py in a temporary folder and compares its tables with the ones saved on 12 December 2026.
"""
import csv
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from common import ROOT, load_labels

ORIGINAL = ROOT / "results" / "original-analysis"


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


key_rows = read(ORIGINAL / "labels_vs_answer_key.csv")
key = {r["test_id"]: (r["exp_S"], r["exp_C"]) for r in key_rows}
rebuilt = {r["id"]: (r["specificity"], r["completeness"]) for r in load_labels()}
labels_ok = key == rebuilt

original = {(r["model"], r["prompt"], r["test_id"]): (r["S"], r["C"]) for r in read(ORIGINAL / "labels_all_runs.csv")}
parsed = {(m, p, r["id"]): (r[f"{m}_{p}_S"], r[f"{m}_{p}_C"])
          for r in read(ROOT / "results" / "parsed_labels.csv")
          for m in ("ChatGPT", "Gemini") for p in ("P1", "P2")}
reviews_ok = original == parsed

with tempfile.TemporaryDirectory() as tmp:
    (Path(tmp) / "analysis").mkdir()
    shutil.copy(ORIGINAL / "labels_vs_answer_key.csv", tmp)
    subprocess.run([sys.executable, str(ORIGINAL / "analysis" / "metrics.py")], cwd=tmp, check=True, stdout=subprocess.DEVNULL)
    tables = {name: read(Path(tmp) / "analysis" / name) == read(ORIGINAL / "analysis" / name)
              for name in ("metrics_all.csv", "agreement.csv", "mcnemar.csv")}

print(f"Reference labels: {sum(key[t] == rebuilt.get(t) for t in key)}/{len(key)} match the original answer key")
print(f"Review labels: {sum(original[k] == parsed.get(k) for k in original)}/{len(original)} match the original table")
for name, ok in tables.items():
    print(f"{name}: {'same' if ok else 'DIFFERENT'}")
sys.exit(0 if labels_ok and reviews_ok and all(tables.values()) else 1)
