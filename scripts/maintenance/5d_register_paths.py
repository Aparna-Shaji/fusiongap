#!/usr/bin/env python3
"""
scripts/maintenance/5d_register_paths.py  --  NEW FILE

WHY THIS EXISTS
    F131, ruled by the builder 2026-11-29. D-42 forbids AI attribution in this
    project "in any form", and docs/project/RISK-REGISTER.md carries four
    references to a vendor-named directory path in project memory. The
    attribution guard flagged them on the 2026-11-29 commit, passed the commit,
    and asked for each line to be accounted for; the accounting was given and
    the builder ruled that the documentation lines are replaced by descriptions.

    A second argument settles it independently of D-42: those paths are useless
    to the reader they are written for. A stranger cannot open them. Describing
    the document instead removes the D-42 question AND partly discharges
    gate-03 finding C4-F11, which is the open finding that these records cite
    files a public reader cannot reach.

    SCOPE, exactly as ruled -- nothing else is touched:
      - docs/project/RISK-REGISTER.md : paths replaced by descriptions.
      - scripts/hooks/attribution_guard.sh : LEFT ALONE. It must name what it
        blocks, and POLICY-ATTRIBUTION.md states the policy publicly anyway.
      - scripts/maintenance/*.py : LEFT ALONE. They are committed evidence of
        what was applied, and editing evidence is the reasoning that ruled
        F110 DO-NOT-FIX. The exception is recorded rather than hidden.

GUARANTEES
    Every anchor must occur exactly once in the original; each edit refuses if
    its own output is already present; nothing is written unless all validate;
    atomic write with rollback; read back and re-checked; counts derived from
    the file. No git command is run.
"""

import os
import re
import sys

REG = "docs/project/RISK-REGISTER.md"

EDITS = [
    dict(
        id="scope-sentence",
        traces="F131 · two paths in the identifier-coverage note",
        anchor="plus full reads of `claude/PLAN-FILE-CORRECTIONS.md` and "
               "`claude/G03-C4-FINDINGS.md`.",
        replacement="plus full reads of the two review documents held in project memory — the "
                    "plan-file corrections list (RV-24) and the gate-03 condition-C4 findings "
                    "record. Those two are not files in this repository, so they are described "
                    "here rather than cited by path: a reader outside the project cannot open "
                    "them either way (C4-F11).",
    ),
    dict(
        id="rv-15-mitigation",
        traces="F131 · the REQ-F3 tier relabel's mitigation",
        anchor="The relabel is recorded in `claude/PLAN-FILE-CORRECTIONS.md` §2, read beside "
               "the upload (RV-24).",
        replacement="The relabel is recorded in §2 of the plan-file corrections list held in "
                    "project memory, read beside the upload (RV-24).",
    ),
    dict(
        id="rv-38-mitigation",
        traces="F131 · pre-existing from the 5A pass, 2026-11-25",
        anchor="Until then `claude/PLAN-FILE-CORRECTIONS.md` records it as the sixth place the "
               "plan-file upload contradicts an approved decision, and is read beside the upload.",
        replacement="Until then the plan-file corrections list held in project memory records it "
                    "as the sixth place the upload contradicts an approved decision, and is read "
                    "beside the upload.",
    ),
]


def main():
    path = os.path.join(os.getcwd(), REG)
    if not os.path.isfile(path):
        print(f"FAIL: not found: {REG}\nRun this from the repository root.", file=sys.stderr)
        return 2

    with open(path, encoding="utf-8") as fh:
        original = fh.read()

    def vendor_lines(text):
        return [i + 1 for i, line in enumerate(text.splitlines())
                if re.search(r"claude", line, re.I)]

    before_lines = vendor_lines(original)

    failures, verified = [], 0
    for e in EDITS:
        if e["replacement"] in original:
            failures.append(f"  {e['id']:<18} ALREADY APPLIED  [traces: {e['traces']}]")
            continue
        n = original.count(e["anchor"])
        if n != 1:
            failures.append(f"  {e['id']:<18} anchor matched {n} times (need exactly 1)  "
                            f"[traces: {e['traces']}]")
        else:
            verified += 1

    if failures:
        print("VALIDATION FAILED — NOTHING WRITTEN\n")
        print("\n".join(failures))
        print(f"\n{len(failures)} of {len(EDITS)} checks bad. The file was not touched.")
        return 1

    updated = original
    for e in EDITS:
        updated = updated.replace(e["anchor"], e["replacement"], 1)

    tmp = path + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(updated)
        os.replace(tmp, path)
    except Exception as exc:                                    # noqa: BLE001
        if os.path.exists(tmp):
            os.unlink(tmp)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(original)
        print(f"WRITE FAILED: {exc}\nRolled back. The file is unchanged.", file=sys.stderr)
        return 3

    with open(path, encoding="utf-8") as fh:
        readback = fh.read()
    bad = [e["id"] for e in EDITS if e["replacement"] not in readback]
    if bad:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(original)
        print(f"READ-BACK FAILED for: {', '.join(bad)}\nRolled back.", file=sys.stderr)
        return 4

    after_lines = vendor_lines(readback)
    print("5D REGISTER PATHS — APPLIED")
    print(f"  anchors_verified        {verified} of {len(EDITS)}")
    print(f"  vendor_name_lines       {len(before_lines)} -> {len(after_lines)}"
          f"   (lines {before_lines} -> {after_lines or 'none'})")
    print(f"  files_changed           1   {REG}")
    print("  left_alone              scripts/hooks/attribution_guard.sh (must name what it "
          "blocks)")
    print("  left_alone              scripts/maintenance/*.py (committed evidence, F110's rule)")
    print("  committed               no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
