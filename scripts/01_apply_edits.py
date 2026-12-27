"""Create dataset/tests-edited from dataset/tests-original by applying the 22 seeded edits (18 methods)."""
import json
import shutil

from common import EDITED, ORIGINAL, ROOT, load_labels, method_span

methods = {row["id"]: row for row in load_labels()}
edits = json.loads((ROOT / "dataset" / "edits.json").read_text(encoding="utf-8"))

for row in methods.values():
    kinds = {e["kind"] for e in edits if e["id"] == row["id"]}
    expected = {k for k, col in (("S", "specificity"), ("C", "completeness")) if row[col] == "1"}
    assert kinds == expected, f"{row['id']}: labels {expected} but edits {kinds}"

shutil.rmtree(EDITED, ignore_errors=True)
EDITED.mkdir(parents=True)
sources = {p.name: p.read_text(encoding="utf-8") for p in ORIGINAL.glob("*.java")}
for edit in edits:
    row = methods[edit["id"]]
    name = row["test_class"] + ".java"
    start, end, *_ = method_span(sources[name], row["test_method"])
    body = sources[name][start:end]
    assert body.count(edit["old"]) == 1, f"{edit['id']}-{edit['kind']}: {body.count(edit['old'])} matches"
    sources[name] = sources[name][:start] + body.replace(edit["old"], edit["new"]) + sources[name][end:]
for name, text in sources.items():
    (EDITED / name).write_text(text, encoding="utf-8", newline="\n")
print(f"Applied {len(edits)} edits to {len({e['id'] for e in edits})} methods -> {EDITED.relative_to(ROOT)}")
