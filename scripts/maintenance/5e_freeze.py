#!/usr/bin/env python3
"""
scripts/maintenance/5e_freeze.py  --  NEW FILE

WHY THIS EXISTS
    Stage 5E, as the plan file defines it:

        5E · Freeze
           - TECH-STACK v1.0 · ENVIRONMENT · FEASIBILITY-REPORT baselined

    Three documents get a baseline marker. The six decision records need no
    change: TECH-STACK section 6's own table already records 05 as their frozen
    stage, and all six reached `accepted` on 2026-11-28.

    The freeze is NOT a date stamp. Each marker states what the document is
    baselined ON, and where it is known to be incomplete, because a frozen
    document that hides a gap is worse than a draft that shows one.

    FEASIBILITY-REPORT.md carries a condition this rebuild finally tested:

        C1 ENVIRONMENT.md - 5D rebuilds the stack from it and from nothing else

    Gate 04 closed C1 by producing the document. The test itself has now run and
    the answer is NO -- the CUDA repository configuration, the clone, the
    corrected toolkit-path check, gitleaks and python3-dev all came from the
    session rather than from the file (F114, F146). Gate 04 is not reopened; the
    document was the deliverable it took. But this report cannot be baselined
    with a conditions section implying a test passed that never ran in that
    form, so C1's measured result is recorded beside it.

GUARANTEES
    Every anchor must occur exactly once in the original; each edit refuses if
    its own output is already present; nothing is written unless all validate;
    atomic writes with rollback across all three files; files read back and every
    replacement re-checked; **and each file is asserted to end in exactly one
    newline**, which is the repository's own end-of-file convention and the thing
    the previous script got wrong (P-39). Counts derived from the files.
    No git command is run.
"""

import os
import sys

TECH = "docs/architecture/TECH-STACK.md"
ENVF = "docs/environment/ENVIRONMENT.md"
FEAS = "docs/project/FEASIBILITY-REPORT.md"

BASELINE = "2026-11-29"

EDITS = []


def edit(eid, path, traces, anchor, replacement):
    EDITS.append(dict(id=eid, path=path, traces=traces,
                      anchor=anchor, replacement=replacement))


# ---- TECH-STACK.md: v1.0, no longer provisional --------------------------

edit("tech-title", TECH, "5E · plan file names TECH-STACK v1.0",
     "# FusionGap · Technology stack (provisional)",
     "# FusionGap · Technology stack v1.0")

edit("tech-status", TECH, "5E · baseline marker",
     "Status: draft (stage 03) · updated at 04 · frozen at 05\nDate: 2026-11-19",
     f"Status: **v1.0 — BASELINED at stage 5E, {BASELINE}.** Drafted at 03, updated at 04, frozen\n"
     "here. Changes from this point need a dated amendment, not an edit.\n"
     "Baseline date: " + BASELINE + " · first drafted 2026-11-19\n"
     "\n"
     "**What this baseline rests on.** Every cell in section 3 is closed by evidence or fixed by a\n"
     "recorded decision. The six decision records of section 6 all reached `accepted` on\n"
     "2026-11-28 against `ADR-TEMPLATE.md`'s ten sections and four acceptance rules, every record\n"
     "passing both. The environment pins were re-measured on an independently built Ubuntu 26.04\n"
     "distribution on 2026-11-29 and reproduced exactly — 68 apt packages at an identical\n"
     "checksum, and `tl.dot`'s three error figures to four significant digits (V36, V43).\n"
     "\n"
     "**What it does not rest on, stated here rather than left to be discovered.** Section 6's\n"
     "records carry fifteen deferred findings from the 5B review, and ADR-0001 owes a fourth\n"
     "column across twenty-two pin rows — both are conditions on opening stage 07, not on this\n"
     "freeze. And the pin table describes the **apt** CUDA toolkit, while every runtime number\n"
     "this project produces will come from the **pip** stack under `.venv`, which the table does\n"
     "not name: a reproduction from ADR-0001 reproduces the compiler, not the runtime (V44, F121).")

# ---- ENVIRONMENT.md: baselined --------------------------------------------

edit("env-status", ENVF, "5E · baseline marker",
     "Owner stage: 05 · condition C1 of gate 04 · re-read at every gate that measures anything\n"
     "Date: 2026-11-24",
     "Owner stage: 05 · condition C1 of gate 04 · re-read at every gate that measures anything\n"
     f"Status: **BASELINED at stage 5E, {BASELINE}.** Changes need a dated amendment.\n"
     "Baseline date: " + BASELINE + " · first written 2026-11-24\n"
     "\n"
     "**This baseline follows a rebuild that ran against it and found twelve defects in it.**\n"
     "Section 3 was rewritten whole on " + BASELINE + " in dependency order, because five of the\n"
     "twelve were one defect — a step needing software the procedure installed later or never.\n"
     "Two packages were missing outright. **The corrected section 3 has not itself been run**, so\n"
     "the claim in its own premise — that the stack rebuilds from this file and from nothing else\n"
     "— remains untested in this form and belongs to the external-validation rung (D-11, F114).\n"
     "All four host-state rows were read and compared, each recorded with the step it was read at,\n"
     "in `docs/project/VERIFICATION-LOG.md`.")

# ---- FEASIBILITY-REPORT.md: baselined, with C1's real result -------------

edit("feas-title", FEAS, "5E · baseline marker; the report had no status line",
     "# FEASIBILITY REPORT - stage 04 spikes",
     "# FEASIBILITY REPORT - stage 04 spikes\n"
     "\n"
     f"Status: **BASELINED at stage 5E, {BASELINE}.** This report records stage 04 as it happened\n"
     "and is not revised afterwards; anything learned later is recorded where it was learned, not\n"
     "backfilled here. Changes need a dated amendment.")

edit("feas-c1", FEAS, "F146 · C1 states a test gate 04 closed with a document",
     "  C1 ENVIRONMENT.md - 5D rebuilds the stack from it and from nothing else",
     "  C1 ENVIRONMENT.md - 5D rebuilds the stack from it and from nothing else\n"
     "     RESOLVED AT GATE 04 by producing the document (commit 7a87923). The TEST this\n"
     "     condition names ran on " + BASELINE + " and its answer is NO: the CUDA repository\n"
     "     configuration, the clone, the corrected toolkit-path check, gitleaks and python3-dev\n"
     "     all came from the session rather than from the file. All five are now written into\n"
     "     section 3, which has not been run in its corrected form. What the rebuild did\n"
     "     establish is that the pins reproduce on independent state and that the environment\n"
     "     builds and passes both smokes the gate names. Recorded rather than left implied\n"
     "     (F114, F146); the from-the-file run belongs to the external-validation rung (D-11)")


def main():
    root = os.getcwd()
    paths = sorted({e["path"] for e in EDITS})
    for p in paths:
        if not os.path.isfile(os.path.join(root, p)):
            print(f"FAIL: not found: {p}\nRun this from the repository root.", file=sys.stderr)
            return 2

    originals = {}
    for p in paths:
        with open(os.path.join(root, p), encoding="utf-8") as fh:
            originals[p] = fh.read()

    failures, verified = [], 0
    for e in EDITS:
        if e["replacement"] in originals[e["path"]]:
            failures.append(f"  {e['id']:<14} ALREADY APPLIED  [traces: {e['traces']}]")
            continue
        n = originals[e["path"]].count(e["anchor"])
        if n != 1:
            failures.append(f"  {e['id']:<14} in {e['path']}: anchor matched {n} times "
                            f"(need exactly 1)  [traces: {e['traces']}]")
        else:
            verified += 1

    if failures:
        print("VALIDATION FAILED — NOTHING WRITTEN\n")
        print("\n".join(failures))
        print(f"\n{len(failures)} of {len(EDITS)} checks bad. No file was touched.")
        return 1

    updated = dict(originals)
    for e in EDITS:
        updated[e["path"]] = updated[e["path"]].replace(e["anchor"], e["replacement"], 1)

    # the repository's end-of-file convention: exactly one trailing newline
    eof_bad = [p for p, t in updated.items() if not t.endswith("\n") or t.endswith("\n\n")]
    if eof_bad:
        print("END-OF-FILE CHECK FAILED — NOTHING WRITTEN\n")
        for p in eof_bad:
            print(f"  {p}: must end in exactly one newline")
        print("\nThis is the repository's own convention, enforced by end-of-file-fixer (P-39).")
        return 1

    written = []
    try:
        for p, text in updated.items():
            full = os.path.join(root, p)
            tmp = full + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                fh.write(text)
            os.replace(tmp, full)
            written.append(p)
    except Exception as exc:                                    # noqa: BLE001
        for p in written:
            with open(os.path.join(root, p), "w", encoding="utf-8") as fh:
                fh.write(originals[p])
        print(f"WRITE FAILED: {exc}\nRolled back {len(written)} file(s).", file=sys.stderr)
        return 3

    readback = {}
    for p in paths:
        with open(os.path.join(root, p), encoding="utf-8") as fh:
            readback[p] = fh.read()
    bad = [e["id"] for e in EDITS if e["replacement"] not in readback[e["path"]]]
    if bad:
        for p in written:
            with open(os.path.join(root, p), "w", encoding="utf-8") as fh:
                fh.write(originals[p])
        print(f"READ-BACK FAILED for: {', '.join(bad)}\nRolled back.", file=sys.stderr)
        return 4

    baselined = sum(1 for p in paths if f"BASELINED at stage 5E, {BASELINE}" in readback[p])
    provisional = sum(t.lower().count("(provisional)") for t in readback.values())

    print("5E FREEZE — APPLIED")
    print(f"  anchors_verified        {verified} of {len(EDITS)}")
    print(f"  documents_baselined     {baselined} of {len(paths)}"
          f"   (marker counted in each file, not assumed)")
    print(f"  provisional_markers     {provisional}   (TECH-STACK is v1.0; must be 0)")
    print(f"  end_of_file_check       pass   (exactly one trailing newline in each)")
    print(f"  adr_records             unchanged — TECH-STACK section 6 already records 05 as")
    print(f"                          their frozen stage, and all six are `accepted` 2026-11-28")
    for p in paths:
        print(f"  changed                 {p}")
    print("  committed               no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
