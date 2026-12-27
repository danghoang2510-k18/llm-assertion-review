"""Check the reconstruction: do the line ranges cited in the 100 raw reviews match the rebuilt test files?

The reviewers saw the edited test with its line numbers, so the ranges they cite are evidence of the lost files.
"""
import re

from common import EDITED, ORIGINAL, ROOT, load_labels, method_span

matched = 0
for row in load_labels():
    cited = set()
    for path in (ROOT / "results" / "raw").glob(f"*/*_{row['id']}_*/*.txt"):
        cited |= {(int(a), int(b)) for a, b in re.findall(r"[Ll]ines? (\d+)[–-](\d+)", path.read_text(encoding="utf-8"))}
    spans = []
    for folder in (EDITED, ORIGINAL):
        source = (folder / f"{row['test_class']}.java").read_text(encoding="utf-8")
        spans.append(method_span(source, row["test_method"])[2:])
    ok = spans[0] in cited
    matched += ok
    print(row["id"], f"edited {spans[0]}: {'cited' if ok else 'NOT cited'}",
          f"original {spans[1]}: {'cited' if spans[1] in cited else 'not cited'}", sep="\t")
print(f"{matched}/25 rebuilt methods have exactly the line range cited by the reviewers")
