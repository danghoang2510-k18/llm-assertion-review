"""Rebuild the 25 review input packages from the edited tests, the service sources and the requirement excerpts.

The packages uploaded on 12 December 2026 were lost. These files follow Table IV of the paper, but they are NOT byte-identical to the uploaded ones: the authors' free-text mapping notes
could not be recovered and are therefore left out.
"""
import json
import re
import shutil

from common import EDITED, MAIN, ROOT, load_labels, method_span

BAR = "=" * 90
SERVICE = {"StockDocumentServiceTest": ("Stock Document", "StockDocumentService"),
           "StocktakeServiceTest": ("Stocktake", "StocktakeService")}
RULES = """1. Treat the SRS and Test Specification excerpts above as the approved expected-behavior sources. Do not invent behavior from implementation details.
2. Production code is context for understanding the implementation and method responsibility; it is not automatically the specification.
3. Consider only the one target test method. Do not use other test methods as evidence; they are not included.
4. Distinguish an existing weak verification (Specificity) from a separate missing required verification (Completeness).
5. Use U when a material source or mapping ambiguity prevents a defensible decision.
6. A Mockito verify/save call verifies interaction with a mock, not actual database persistence.
7. Preserve identifiers, enum constants, file paths and code excerpts."""

req = json.loads((ROOT / "dataset" / "requirements.json").read_text(encoding="utf-8"))
target_dir = ROOT / "dataset" / "input-packages"
shutil.rmtree(target_dir, ignore_errors=True)
target_dir.mkdir()


def numbered(text, first):
    return "\n".join(f"{first + i:4d}  {line}" for i, line in enumerate(text.rstrip("\n").splitlines()))


def scaffold(source, start):
    """Everything in the file header plus the enclosing nested class, without its test methods."""
    nested = source.rfind("    @Nested", 0, start)
    header = source[:source.find("    @Nested")]
    end = re.compile(r"^    }\n", re.M).search(source, nested).end()
    block = source[nested:end]
    for m in reversed(list(re.finditer(r"\bvoid (\w+)\(", block))):
        s, e, *_ = method_span(block, m.group(1))
        if "@Test" in block[s:e] or "@ParameterizedTest" in block[s:e]:
            block = block[:s] + block[e:]
    return header + re.sub(r"\n{3,}", "\n\n", block)


def related(service_source, test_source):
    names = set(re.findall(r"import com\.lekhoi\.smart_warehouse\.((?:domain|repository|util)\.[\w.]+);", service_source + test_source))
    for name in sorted(names):
        path = MAIN / "com/lekhoi/smart_warehouse" / (name.replace(".", "/") + ".java")
        if path.exists():
            yield path


for row in load_labels():
    module, service = SERVICE[row["test_class"]]
    source = (EDITED / f"{row['test_class']}.java").read_text(encoding="utf-8")
    start, end, first, last = method_span(source, row["test_method"])
    ts = ["TS-" + t for t in row["ts_ids"].split(";") if t]
    service_path = MAIN / "com/lekhoi/smart_warehouse/service" / f"{service}.java"
    service_source = service_path.read_text(encoding="utf-8")
    test_path = f"src/test/java/com/lekhoi/smart_warehouse/service/{row['test_class']}.java"
    status = "No direct mapping" if row["mapping_status"] == "None" else row["mapping_status"]
    section = lambda n, title: f"\n\n{BAR}\n{n}. {title}\n{BAR}\n"
    parts = [f"""SE113 - INPUT PACKAGE FOR ONE LLM REVIEW RUN

DATASET TEST ID: {row['id']}
MODULE: {module}
TEST CLASS: com.lekhoi.smart_warehouse.service.{row['test_class']}
TARGET TEST METHOD: {row['test_method']}
TEST SOURCE: {test_path}
LINE RANGE: {first}-{last}
PRODUCTION METHOD: com.lekhoi.smart_warehouse.service.{service}#{row['production_method']}
SOURCE SNAPSHOT: Local research snapshot (base commit ea02bf9)""",
             section(1, "REQUIREMENT MAPPING"), f"Mapping status: {status}\n"]
    for uc in row["use_cases"].split(";"):
        parts.append(f"\nSRS - USE CASE\n" + "\n".join(req["use_cases"][uc]) + "\n")
        parts.append(f"\nSRS - FUNCTIONAL REQUIREMENT\n{req['functional_requirements'][uc.replace('UC', 'FR')]}\n")
    parts.append("\nTEST SPECIFICATION\n" + ("\n".join(req["test_specification"][t] for t in ts) or "No mapped Test Specification row.") + "\n")
    parts += [section(2, "TARGET TEST METHOD"), "```java\n" + numbered(source[start:end], first) + "\n```",
              section(3, "TEST-CLASS CONTEXT (imports, mocks, fixtures, helpers; other tests omitted)"),
              "```java\n" + scaffold(source, start).rstrip() + "\n```",
              section(4, "PRODUCTION SERVICE SOURCE"),
              f"Source path: {service_path.relative_to(ROOT / 'backend').as_posix()}\n```java\n" + numbered(service_source, 1) + "\n```",
              section(5, "RELATED PROJECT TYPES")]
    for path in related(service_source, source):
        parts.append(f"\n--- {path.relative_to(ROOT / 'backend').as_posix()} ---\n```java\n{path.read_text(encoding='utf-8').strip()}\n```\n")
    parts += [section(6, "FRAMEWORK"), "Java 23, Spring Boot 3.5.10, JUnit Jupiter, Mockito (MockitoExtension), Gradle with the JUnit Platform.",
              section(7, "INPUT PACKAGE RULES"), RULES + "\n"]
    (target_dir / f"REVIEW_INPUT_{row['id']}.txt").write_text("".join(parts), encoding="utf-8", newline="\n")
sizes = [p.stat().st_size for p in target_dir.iterdir()]
print(f"{len(sizes)} packages, {min(sizes)}-{max(sizes)} bytes")
