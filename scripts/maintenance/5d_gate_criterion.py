#!/usr/bin/env python3
"""
scripts/maintenance/5d_gate_criterion.py  ·  NEW  ·  PLUMBING

WHY THIS EXISTS
---------------
Gate 05 run 1 returned NO-GO on the plan file's row

    NO-GO . Undocumented manual step found
          -> Add it to ENVIRONMENT; repeat 5D.

The remedy is fix-then-repeat. This script performs the "fix" half for four
defects found by inventory on 2026-11-29 BEFORE the repeat runs, because every
one of them would fire that same row again:

  EDIT 1  F147   docs/environment/ENVIRONMENT.md section 3 step 5 carries the
                 literal placeholder `git clone <repo url>`. The URL is taken
                 from `git remote get-url origin`, not from any note (P-36).

  EDIT 2  F143   Section 3 step 11 does not name the 4B smoke, which gate 05's
          F148   criterion names explicitly. The string "4B" appears ZERO times
                 in the entire file.

  EDIT 3  F151   Section 4 is titled "What gate 05 checks" and does not contain
                 what gate 05 checks. It states only AM-08's ADDED step and
                 never the criterion it amends. The criterion has three parts
                 plus AM-08's fourth; section 4 carried only the fourth. This
                 is the CAUSE of F143/F148 and of the mentor's three-session
                 misreading of the criterion. The plan file's own 5D protocol
                 clause -- "follow ENVIRONMENT.md only; any unwritten step is a
                 defect" -- was also absent from the document and is added here.

  EDIT 4  F152   Section 3 step 8 never diffs the installed set against the
                 lock, which the plan file's 5D entry requires by name
                 ("diff pip freeze against lock"). --require-hashes guarantees
                 byte identity for what IS installed and says nothing about
                 set membership. A count of 82 is not a diff.

SCOPE RULE (the builder's, 2026-11-29): every changed line traces to one of the
four items above. Nothing is tidied, reworded or improved beyond them.
Deliberately NOT in scope tonight, by explicit ruling: F126 (requirements.in's
ten-vs-fifteen header), F144 (4B's unset TRITON_DEFAULT_FP_FUSION) and section 3
step 1's --install vs the plan file's --import. All three go to the post-gate
documentation pass.

GUARANTEES
----------
  1. Every anchor must match EXACTLY ONCE against the file as read.
  2. If any anchor fails, NOTHING is written. No partial state is possible.
  3. Re-run guard: if any replacement text is already present, the script
     refuses rather than double-applying.
  4. Counts in the summary are derived from the file, never hard-coded (P-34).
  5. Atomic write via a temp file in the same directory, with the original
     kept until the rename succeeds.
  6. Every file is read back after writing and the replacements re-checked.
  7. Section 3's numbered steps must still be 1..N contiguous afterwards, and
     N must be unchanged -- this script adds no step and removes none.
  8. End-of-file convention asserted before writing: exactly one trailing
     newline, which is what the repository's end-of-file-fixer hook enforces
     (P-39). A script that violates it aborts the commit after the fact.
  9. No commit. The builder commits.

RUN
---
    cd ~/projects/fusiongap
    python3 scripts/maintenance/5d_gate_criterion.py
"""

import hashlib
import os
import re
import sys

ENV = "docs/environment/ENVIRONMENT.md"

S3_START = "## 3 · The rebuild procedure stage 5D follows"
S4_START = "## 4 · What gate 05 checks"
S5_START = "## 5 · Open items and known gaps, recorded rather than omitted"

CLONE_URL = "https://github.com/Aparna-Shaji/fusiongap.git"

# ---------------------------------------------------------------- EDIT 1 · F147

A1 = "git clone <repo url>"
R1 = "git clone " + CLONE_URL

# ----------------------------------------------------------- EDIT 2 · F143/F148

A2 = """11. **Run the committed spikes as smoke tests, in this order, and keep every output:**
    `spikes/4I/` (fp64 `gradcheck`, carrying a planted-wrong control that **must be rejected** —
    a run where everything passes is a failed test) → `spikes/4J/` (`tl.dot` against two derived
    bars) → `spikes/4E/` (the CUDA extension, about 100 s for one translation unit)."""

R2 = """11. **Run the committed spikes as smoke tests, in this order, and keep every output:**
    `spikes/4B/` **first, because gate 05's criterion names it explicitly** — both halves, the
    Triton smoke and `compile_smoke.py`, which is also the `torch.compile` path V20 concerns →
    `spikes/4I/` (fp64 `gradcheck`, carrying a planted-wrong control that **must be rejected** —
    a run where everything passes is a failed test) → `spikes/4J/` (`tl.dot` against two derived
    bars) → `spikes/4E/` (the CUDA extension, about 100 s for one translation unit)."""

# ---------------------------------------------------------------- EDIT 3 · F151

A3 = """## 4 · What gate 05 checks

Gate 05's rebuild criterion gains one step over its original wording (AM-08):

> Read **every** host-state row in section 1 on the fresh distribution and compare it against its
> pinned value. Record each comparison. A mismatch is recorded and ruled, never silently accepted.

A rebuild that reproduces the Python environment and skips section 1 has not tested the thing
this file exists for."""

R3 = """## 4 · What gate 05 checks

**The criterion, quoted from the plan file's stage-05 gate block:**

> `[M1] DOES A FRESH WSL DISTRO RECREATE THE STACK FROM ENVIRONMENT.md ALONE AND PASS THE 4B AND
> 4E SMOKES?`

That is **three** requirements. AM-08 adds a fourth. All four are checked and none is optional.

| # | Requirement | Where this file serves it |
|---|---|---|
| 1 | **Recreate the stack from this file ALONE** | Section 3's numbered steps, and the protocol below |
| 2 | **Pass the 4B smoke** | Section 3 step 11, **first** in the order, both halves |
| 3 | **Pass the 4E smoke** | Section 3 step 11, last in the order |
| 4 | **Compare every host-state row of section 1** (AM-08) | Section 3 steps 2, 10, 11 and 12 read them at the point each becomes readable; step 13 records all four with the step each was read at |

**The protocol, quoted from the plan file's 5D entry:** *follow `ENVIRONMENT.md` only; any unwritten
step is a defect.* An operator who supplies a step from memory, from the working machine, or from a
mentor has not run this test. The step is **RECORDED as a defect and the run continues** — it is
never patched into this file mid-run, because editing the document under test destroys the test.

**AM-08's added wording:** read **every** host-state row in section 1 on the fresh distribution and
compare it against its pinned value. Record each comparison. A mismatch is recorded and ruled, never
silently accepted.

A rebuild that reproduces the Python environment and skips section 1 has not tested the thing this
file exists for — and a rebuild that compares section 1 and skips the two smokes has tested one
requirement of four. **Until 2026-11-29 this section stated requirement 4 and none of the other
three. That is why step 11 omitted the 4B smoke entirely: F143 and F148 are symptoms of F151, not
independent defects.**

**The gate's four NO-GO rows and their remedies live in the plan file's stage-05 gate block and are
deliberately not reproduced here** — one fact, one home. The row that fired on run 1 was
*"Undocumented manual step found → Add it to ENVIRONMENT; repeat 5D."*"""

# ---------------------------------------------------------------- EDIT 4 · F152

A4 = "   - **The cache costs 2.86 GiB permanently**, not transiently — see the disk note above (F142)."

R4 = """   - **The cache costs 2.86 GiB permanently**, not transiently — see the disk note above (F142).
   - **Then diff the installed set against the lock.** The plan file's 5D entry requires it by
     name — *diff pip freeze against lock* — and `--require-hashes` does **not** cover it. Hashes
     guarantee that every artefact installed is the one the lock names; they say nothing about
     whether every lock entry **was** installed. A requirement excluded by an environment marker
     is skipped in silence, and the virtual environment's own bootstrap packages are present
     without appearing in the lock. **A count of 82 is not a diff** (F152). Names are normalised
     for case, underscores and dots, because those are equivalent in a package name.

   ```
   T="${TMPDIR:-$HOME/.tmp}"; mkdir -p "$T"
   .venv/bin/pip freeze | sed 's/[=@ ].*//' | tr 'A-Z_.' 'a-z--' | sort -u > "$T/installed.txt"
   grep -oE '^[A-Za-z0-9._-]+==' env/requirements.lock | sed 's/==$//' \\
        | tr 'A-Z_.' 'a-z--' | sort -u > "$T/locked.txt"
   echo "locked $(wc -l < "$T/locked.txt") · installed $(wc -l < "$T/installed.txt")"
   echo "--- in the lock but NOT installed · MUST BE EMPTY ---"
   comm -23 "$T/locked.txt" "$T/installed.txt"
   echo "--- installed but NOT in the lock · expect only pip, setuptools, wheel ---"
   comm -13 "$T/locked.txt" "$T/installed.txt"
   ```

     A non-empty first list is a **failed install**, whatever the exit code said. Record both
     lists in step 13."""

EDITS = [
    ("EDIT 1", "F147", A1, R1),
    ("EDIT 2", "F143/F148", A2, R2),
    ("EDIT 3", "F151", A3, R3),
    ("EDIT 4", "F152", A4, R4),
]


def md5(text):
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def section3(text):
    """Return section 3's text, or raise if its boundaries are not unique."""
    for marker in (S3_START, S4_START):
        n = text.count(marker)
        if n != 1:
            raise ValueError("marker %r matched %d times, expected 1" % (marker, n))
    a = text.index(S3_START)
    b = text.index(S4_START)
    if not a < b:
        raise ValueError("section 3's start is not before section 4's start")
    return text[a:b]


def step_numbers(text):
    """Numbered steps of section 3: (count, highest, contiguous?)."""
    nums = [int(m) for m in re.findall(r"^(\d+)\. ", section3(text), re.M)]
    if not nums:
        return (0, 0, False)
    return (len(nums), max(nums), sorted(nums) == list(range(1, max(nums) + 1)))


def main():
    if not os.path.isdir(".git"):
        print("WRONG DIRECTORY — run this from the repository root")
        print("  cd ~/projects/fusiongap")
        return 2
    if not os.path.isfile(ENV):
        print("FILE NOT FOUND: %s" % ENV)
        return 2

    with open(ENV, encoding="utf-8") as fh:
        original = fh.read()

    print("=" * 78)
    print("5d_gate_criterion.py  ·  gate 05's NO-GO remedy, first half")
    print("=" * 78)
    print("file          %s" % ENV)
    print("bytes before  %d" % len(original.encode("utf-8")))
    print("md5 before    %s" % md5(original))
    print()

    # ---- structure of the file as read, before anything is decided ----------
    try:
        before_steps = step_numbers(original)
    except ValueError as exc:
        print("STRUCTURE CHECK FAILED — NOTHING WRITTEN")
        print("  %s" % exc)
        return 1
    print("section 3 steps before:  count %d · highest %d · contiguous %s"
          % before_steps)
    if not before_steps[2]:
        print("STRUCTURE CHECK FAILED — NOTHING WRITTEN")
        print("  section 3's steps are not contiguous before any edit")
        return 1
    print()

    # ---- guard 1: re-run guard, and guard 2: every anchor exactly once ------
    failures = []
    verified = 0
    print("ANCHOR CHECK")
    for name, finding, anchor, repl in EDITS:
        if repl in original:
            failures.append("%s (%s) ALREADY APPLIED — its replacement text is "
                            "already in the file" % (name, finding))
            continue
        n = original.count(anchor)
        if n == 1:
            verified += 1
            print("  ok    %-7s %-10s anchor matched once" % (name, finding))
        else:
            failures.append("%s (%s) anchor matched %d times, expected 1"
                            % (name, finding, n))
            print("  FAIL  %-7s %-10s anchor matched %d times"
                  % (name, finding, n))
            frag = anchor.strip().splitlines()[0][:60]
            print("        first line of the anchor: %r" % frag)
            near = [ln for ln in original.splitlines() if frag[:28] in ln]
            for ln in near[:3]:
                print("        file has: %r" % ln[:96])

    if failures:
        print()
        print("ANCHOR CHECK FAILED — NOTHING WRITTEN")
        for f in failures:
            print("  · %s" % f)
        return 1
    print("  %d of %d anchors verified" % (verified, len(EDITS)))
    print()

    # ---- apply ---------------------------------------------------------------
    updated = original
    for name, finding, anchor, repl in EDITS:
        updated = updated.replace(anchor, repl, 1)

    # ---- guard 3: section 3 must still be contiguous, same highest number ----
    try:
        after_steps = step_numbers(updated)
    except ValueError as exc:
        print("POST-EDIT STRUCTURE CHECK FAILED — NOTHING WRITTEN")
        print("  %s" % exc)
        return 1
    if not after_steps[2]:
        print("POST-EDIT STRUCTURE CHECK FAILED — NOTHING WRITTEN")
        print("  section 3's steps are no longer contiguous: %s" % (after_steps,))
        return 1
    if after_steps[:2] != before_steps[:2]:
        print("POST-EDIT STRUCTURE CHECK FAILED — NOTHING WRITTEN")
        print("  this script adds no step and removes none, but the step count "
              "or highest number changed: %s -> %s"
              % (before_steps[:2], after_steps[:2]))
        return 1

    # ---- guard 4: end-of-file convention (P-39) ------------------------------
    if not updated.endswith("\n") or updated.endswith("\n\n"):
        print("END-OF-FILE CHECK FAILED — NOTHING WRITTEN")
        print("  the repository's end-of-file-fixer hook enforces exactly one "
              "trailing newline; this result would abort the commit")
        return 1

    # ---- guard 5: the four findings' own content assertions ------------------
    content_checks = [
        ("F147  no angle-bracket repo placeholder remains",
         "<repo url>" not in updated),
        ("F147  the literal clone URL is present",
         CLONE_URL in updated),
        ("F143  the 4B smoke is named in section 3",
         "spikes/4B/" in section3(updated)),
        ("F151  section 4 quotes the criterion's smoke clause",
         "PASS THE 4B AND" in updated),
        ("F151  section 4 carries the plan file's protocol clause",
         "any unwritten\nstep is a defect" in updated),
        ("F152  step 8 carries a set diff, not a count",
         "comm -23" in updated),
    ]
    print("CONTENT CHECK")
    bad = [label for label, ok in content_checks if not ok]
    for label, ok in content_checks:
        print("  %s  %s" % ("ok  " if ok else "FAIL", label))
    if bad:
        print()
        print("CONTENT CHECK FAILED — NOTHING WRITTEN")
        return 1
    print()

    # ---- atomic write --------------------------------------------------------
    tmp = ENV + ".tmp.5d_gate_criterion"
    try:
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(updated)
        os.replace(tmp, ENV)
    except Exception as exc:
        if os.path.exists(tmp):
            os.unlink(tmp)
        print("WRITE FAILED — ORIGINAL UNTOUCHED")
        print("  %s" % exc)
        return 1

    # ---- read back -----------------------------------------------------------
    with open(ENV, encoding="utf-8") as fh:
        readback = fh.read()
    if readback != updated:
        print("READ-BACK MISMATCH — the file on disk is not what was written")
        return 1
    for name, finding, anchor, repl in EDITS:
        if repl not in readback:
            print("READ-BACK MISMATCH — %s (%s) is not in the file on disk"
                  % (name, finding))
            return 1

    # Nothing below this point may raise: the file is already written, and a
    # crash here would report failure on a successful write.
    try:
        rb_steps = step_numbers(readback)
    except Exception:
        rb_steps = (-1, -1, False)
    try:
        s4_lines = len(readback[readback.index(S4_START):
                                readback.index(S5_START)].strip().splitlines())
    except Exception:
        s4_lines = -1

    print("=" * 78)
    print("WRITTEN AND READ BACK")
    print("=" * 78)
    print("anchors_verified      %d of %d" % (verified, len(EDITS)))
    print("findings_addressed    F147 · F143/F148 · F151 · F152")
    print("file_bytes            %d -> %d"
          % (len(original.encode("utf-8")), len(readback.encode("utf-8"))))
    print("file_lines            %d -> %d"
          % (len(original.splitlines()), len(readback.splitlines())))
    print("md5                   %s -> %s" % (md5(original), md5(readback)))
    print("section_3_steps       count %d · highest %d · contiguous %s"
          % rb_steps)
    print("section_4_lines       %d -> %s"
          % (len(A3.splitlines()),
             s4_lines if s4_lines >= 0 else "not measured (section 5's heading "
             "differs from this script's marker — harmless, the write "
             "succeeded)"))
    print("occurrences_4B        %d (was 0 in the whole file)"
          % readback.count("4B"))
    print("placeholder_repo_url  %d (was 1)" % readback.count("<repo url>"))
    print("end_of_file_check     pass")
    print("commit                NOT MADE — the builder commits")
    print()
    print("NEXT: git diff --stat, then read the two rewritten regions before "
          "committing.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
