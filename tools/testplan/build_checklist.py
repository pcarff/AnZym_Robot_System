#!/usr/bin/env python3
"""Generate the interactive checklist page from a Markdown test plan.

    python3 tools/testplan/build_checklist.py docs/testing/CORVUS_BRINGUP_TEST_PLAN.md \
        tools/testplan/corvus_checklist.html

Plan format (see docs/testing/CORVUS_BRINGUP_TEST_PLAN.md):
    # <plan title>
    ## <Section letter>. <section title>
    ### <ID> <test title> [safety]
    Steps: ...
    Expect: ...
    Record: ...            (optional: a measured value to note)

Test IDs are the result keys in the page's store (results/<id>): never renumber them.
Edit the Markdown, rerun this script, and republish the page to the same URL.
"""
import datetime
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SECTION_RE = re.compile(r"^##\s+([A-Z])\.\s+(.+?)\s*$")
TEST_RE = re.compile(r"^###\s+([A-Z]\d+\.\d+)\s+(.+?)\s*$")
FIELD_RE = re.compile(r"^(Steps|Expect|Record):\s*(.*)$")


def parse(md: str) -> dict:
    title, sections, test = None, [], None
    seen = set()
    for raw in md.splitlines():
        line = raw.rstrip()
        if line.startswith("# ") and title is None:
            title = line[2:].strip()
            continue
        m = SECTION_RE.match(line)
        if m:
            sections.append({"key": m.group(1), "title": m.group(2), "tests": []})
            test = None
            continue
        m = TEST_RE.match(line)
        if m:
            if not sections:
                raise ValueError(f"test {m.group(1)} before any section")
            tid, ttl = m.group(1), m.group(2)
            if not tid.startswith(sections[-1]["key"]):
                raise ValueError(f"test {tid} is under section {sections[-1]['key']}")
            if tid in seen:
                raise ValueError(f"duplicate test id {tid}")
            seen.add(tid)
            safety = "[safety]" in ttl.lower()
            ttl = re.sub(r"\s*\[safety\]\s*", " ", ttl, flags=re.I).strip()
            test = {"id": tid, "title": ttl, "safety": safety, "steps": "", "expect": "", "record": ""}
            sections[-1]["tests"].append(test)
            continue
        m = FIELD_RE.match(line)
        if m and test is not None:
            test[m.group(1).lower()] = m.group(2).strip()
            continue
        if test is not None and line.strip() and not line.startswith("#"):
            # continuation of the previous field
            for k in ("record", "expect", "steps"):
                if test[k]:
                    test[k] += " " + line.strip()
                    break
    if not title:
        raise ValueError("plan has no '# title' line")
    for s in sections:
        for t in s["tests"]:
            if not t["steps"] or not t["expect"]:
                raise ValueError(f"test {t['id']} needs Steps: and Expect:")
    return {"title": title, "sections": [s for s in sections if s["tests"]]}


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    plan = parse(src.read_text(encoding="utf-8"))
    plan["source"] = src.name
    plan["generated"] = datetime.date.today().isoformat()
    template = (HERE / "checklist_template.html").read_text(encoding="utf-8")
    if "/*__PLAN__*/null" not in template:
        raise SystemExit("template is missing the /*__PLAN__*/null placeholder")
    payload = json.dumps(plan, ensure_ascii=False).replace("</", "<\\/")
    out.write_text(template.replace("/*__PLAN__*/null", payload), encoding="utf-8")
    n = sum(len(s["tests"]) for s in plan["sections"])
    k = sum(t["safety"] for s in plan["sections"] for t in s["tests"])
    print(f"{out}: {n} tests in {len(plan['sections'])} sections, {k} safety-critical")
    return 0


if __name__ == "__main__":
    sys.exit(main())
