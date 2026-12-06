#!/usr/bin/env python3
"""
6A second pass - guarded edit of docs/project/IMPLEMENTATION-PLAN.md to revision 2.
Revision 2 of the script itself, 2026-12-05, after builder review.

WHY THIS EXISTS
  Stage 06 item 6A's second pass decomposes stages 07-16, 19, 20, 23-32 into work
  packages and appends them as sections 8 to 12, plus a section 13 whose APPENDIX
  PLACEMENT IS APPROVED (builder's ruling of 2026-12-05, option B) and whose TECHNICAL
  METHOD REMAINS UNAPPROVED AND UNVERIFIED - the placement ruling says only where that
  material lives, approves none of the method, validates none of it, and closes none of
  its findings. It also discharges the 18F/18G VERIFY tag and corrects a stale
  conversion figure (F216).

EXCLUSIVE EDITING - REQUIRED WHILE THIS SCRIPT RUNS
  R15 re-reads the target immediately before replacing it, but that is a
  time-of-check to time-of-use check and NOT a cure for a concurrent writer: a
  process that writes between R15's read and the os.replace() will have its change
  overwritten, and os.replace() cannot be made conditional on the destination's
  content. The window is closed by procedure, not by code. Before running:
    - close docs/project/IMPLEMENTATION-PLAN.md in every editor, and make sure no
      editor holds an unsaved buffer for it. VS Code connected to WSL can autosave
      and can run a formatter on save; either would be a concurrent writer.
    - run no git command in this repository concurrently - no checkout, restore,
      stash, pull, rebase, merge or hook-triggering command.
    - run no other script, watcher, formatter or linter over docs/project/.
    - run this from ONE terminal, with the builder present, as the only command.
WHAT THE CONTROLS DO AND DO NOT DO - stated plainly, because an earlier draft of this
file claimed more than is true
  R15 NARROWS the exposure window from the whole script runtime to the interval
      between its own read and the os.replace(). Its stat arm additionally catches an
      active writer whose bytes happened to match. It does NOT close the window.
  A write landing INSIDE that window is overwritten and leaves NO TRACE. The file
      afterwards is exactly the expected candidate, so R16 PASSES, and a later
      `git diff` shows only baseline -> candidate. The lost write appears nowhere.
      It is neither detectable by this script nor recoverable from the repository.
  R16 detects only a divergence present AFTER the replacement - that is, a write
      that landed after the rename, or a failed write. It cannot detect a write the
      rename destroyed.
  The procedural controls above therefore REDUCE THE PROBABILITY that a concurrent
      writer exists at all. They do not detect one, and they do not recover from one.
      That is the whole of the protection, and it is why the procedure is a
      precondition rather than a recommendation.

REFUSAL CONDITIONS - any one of these stops the run with nothing written
  R0  target or sections file contains a carriage return, is not valid UTF-8, or
      does not round-trip decode->encode byte-for-byte. Every integrity figure in
      this script is computed from RAW BYTES, never from decoded text, because
      Path.read_text() silently translates line endings
  R1  target or sections file missing
  R2  not inside a git work tree
  R3  target's HEAD blob is not the reviewed baseline
  R4  target's working-tree blob is not the reviewed baseline
  R5  target has uncommitted modifications
  R6  sections file's sha256 is not the reviewed one
  R7  sections file's line count is not the reviewed one
  R8  any replacement's old text does not occur exactly once
  R9  candidate result's sha256 / blob / line count is not the reviewed one
  R10 git's deletion count is not exactly 21, or the hunk headers disagree
  R11 any deleted line falls outside the approved sections
  R12 any protected region is not byte-identical before and after
  R13 any of the four protected stage totals changed
  R14 the STAGED TEMP FILE does not hash to the expected value (checked BEFORE the
      replacement; the temp file is deleted and the target is never touched)
  R15 the target changed while this script was running (checked immediately before the
      replacement; the temp file is deleted and the target is never touched)
  R16 post-replacement confirmation failed - content, line count or MODE. This is the
      ONE case where the target HAS been modified. The message says so, preserves a
      copy of the file OUTSIDE the repository, and explicitly WARNS AGAINST running
      `git checkout`, `git restore` or `git stash` before investigation, because any
      of them would discard the working tree, which in that failure mode is the
      evidence. It names no restoring command
  R18 the target's uid/gid could not be re-applied to the staged temp file - chown
      needs CAP_CHOWN for uid, and for gid needs the target gid to be one of the
      caller's supplementary groups. mkstemp takes the PROCESS's gid unless the
      directory is setgid, so running as the file's owner does NOT guarantee the
      original GROUP survives. Checked and refused BEFORE the replacement
  R19 the target carries extended attributes or a POSIX ACL. os.replace() carries
      NEITHER, and this script does not copy them, so it refuses rather than
      dropping them silently. A non-trivial ACL appears as the xattr
      `system.posix_acl_access`, so listxattr detects both. For a plain working-tree
      file the expected result is an empty list
  R20 a finding identifier at or above F207 is mentioned in either file but has no
      row in the findings table. F235's structural remedy
  R17 the target's mode could not be re-applied to the staged temp file (checked
      BEFORE the replacement; the temp file is deleted and the target is never
      touched). mkstemp creates 0600 and os.replace() would make that the target's
      mode silently - git tracks only the executable bit, so `git status` shows
      nothing. F190 was this project's last mode defect.
      R17 is checked TWICE: once right after the chmod, and again AFTER R18 has
      restored ownership, because chown() CLEARS setuid/setgid on Linux. The SECOND
      reading is the binding one and is the one printed

EVERY CHECK RUNS IN MEMORY BEFORE ANYTHING IS WRITTEN. The write itself is a
temp-file-plus-atomic-replace, so the target is never in a half-written state.

RUN
  cd <repo root>
  python3 scripts/maintenance/6a_rev2.py
"""

import difflib
import hashlib
import os
import re
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

TARGET = Path("docs/project/IMPLEMENTATION-PLAN.md")
SECTIONS = Path("scripts/maintenance/6a_rev2_sections.md")

# --- reviewed before-state of the target ------------------------------------
EXPECTED_BLOB = "d214b1a4257fb4e7fbd027ed9ea108f5ad45a7e7"
EXPECTED_MD5 = "517e37f0dd09d4727af270e973d63de8"
EXPECTED_LINES = 212

# --- reviewed sections file -------------------------------------------------
EXPECTED_SECTIONS_SHA256 = "1816fb9b95681c933dbfceda6cbc9e5ff1b547c06678a8c30537130e329d23a6"
EXPECTED_SECTIONS_LINES = 680

# --- reviewed result -------------------------------------------------------
EXPECTED_AFTER_SHA256 = "d3e0ad5e8d6d95150eb19dbdafe499842df82fccae236d79642046590bb81385"
EXPECTED_AFTER_BLOB = "e57f900a8b5d8f9decb82907c793e3590a941855"
EXPECTED_AFTER_LINES = 944

EXPECTED_DELETIONS = 21

# Sections in which a deleted line is permitted. Anything else is R11.
APPROVED_DELETION_SECTIONS = {"(preamble)", "0", "1.3", "3.2", "5", "7"}

# Regions that must be byte-identical before and after (R12).
PROTECTED_REGIONS = [
    ("1.1 the 4E band",    r"^### 1\.1",            r"^### 1\.2"),
    ("1.2 F199",           r"^### 1\.2",            r"^### 1\.3"),
    ("2 control C11",      r"^## 2 - Control",      r"^## 3 - Work breakdown"),
    ("3.1 stage 17",       r"^### 3\.1",            r"^### 3\.2"),
    ("3.3 stage 21",       r"^### 3\.3",            r"^### 3\.4"),
    ("3.4 stage 22",       r"^### 3\.4",            r"^### 3\.5"),
    ("4 contingent pkgs",  r"^## 4 - Contingent",   r"^## 5 - Estimate"),
]

# Stage totals that must be unchanged (R13).
PROTECTED_TOTALS = ["Stage 17 total", "Stage 18 total", "Stage 21 total", "Stage 22 total"]

# ---------------------------------------------------------------- replacements
EDITS = []

# K.1 - revision header
EDITS.append((
    "K.1 revision header",
    "Produced by stage 06 item 6A. **Revision 1 · 2026-12-04 · FIRST PASS, PARTIAL.**",
    "Produced by stage 06 item 6A. **Revision 2 · 2026-12-04 · SECOND PASS — PROPOSAL COMPLETE.**\n"
    "**Proposal complete** means the work breakdown is written for every stage. It does NOT\n"
    "mean any estimate is validated, any assumption tested, or any gate passed. Every hour in\n"
    "this file is a plan box or engineering judgement; the `Measured` column is empty on all\n"
    "158 packages.",
))

# K.2 - coverage paragraph
EDITS.append((
    "K.2 coverage paragraph",
    "**Complete in this revision:** the work breakdown and estimates for the four kernel\n"
    "stages - **17 (K1 Triton), 18 (K1 CUDA C++), 21 (K3 Triton), 22 (K3 CUDA C++)** -\n"
    "which hold **142 h** of the plan's 382 h and **142 of the 230 h core**.",
    "**Complete in this revision:** the work breakdown and estimates for **all 22 remaining\n"
    "stages, 07-32**, in **158 work packages** - the 32 packages for the four kernel stages\n"
    "**17, 18, 21, 22** written at the first pass and **carried forward unchanged**, plus\n"
    "**126 packages** added at the second pass. The four kernel stages still hold **142 h** of\n"
    "the plan's 382 h and **142 of the 230 h core**; **no figure in them has moved.**",
))

# K.3 - pending paragraph. Count corrected to 21 of 26 (F233); enumeration in section 12.1.
EDITS.append((
    "K.3 pending paragraph",
    "**Pending, and listed here rather than omitted:** stages **07-16, 19, 20, 23-32**.\n"
    "Their sub-stage boxes have not been read out of the plan file, so no work-package\n"
    "decomposition is offered for them and none should be inferred from this file. They\n"
    "are decomposed at 6A's second pass, alongside 6B.",
    "**The second pass, and what reading the plan file established.** Stages **07-16, 19, 20,\n"
    "23-32** - **22 stages** - are decomposed in sections 8 to 11. Their stage boxes were read\n"
    "out of the plan file on 2026-12-04 and every phase subtotal was reconciled against them\n"
    "independently of the plan's own summary (section 12). **Of the 26 stages 07-32, 21 carry\n"
    "no sub-stage hour figures at all; only 17, 18, 21, 22 and 26 do** - enumerated stage by\n"
    "stage in section 12.1. **So 21 of the 22 stages decomposed at the second pass have\n"
    "packages that are ALLOCATIONS of a read stage box rather than read figures** - finding\n"
    "F207, and the reason every such row carries Basis `judgement`. Stage 26 is the one\n"
    "exception and its five read figures carry `plan box`.",
))

# K.4 - F216 stale conversion figure
EDITS.append((
    "K.4 F216 stale conversion figure",
    "cumulative conversion rate of 14.6 % (22 boxed h / 150.5 logged h) was measured\n"
    "entirely on document and governance stages and is not carried onto code work here.",
    "cumulative conversion rate of **13.8 % (22 boxed h / 159.5 logged h), as measured on\n"
    "2026-12-04**, was measured entirely on document and governance stages and is not carried\n"
    "onto code work here. **The figure is dated because it moves: it has declined at every one\n"
    "of eleven consecutive readings, and an undated rate in a tracked document goes stale\n"
    "invisibly (F216).**",
))

# K.5 - 18F VERIFY discharged
EDITS.append((
    "K.5 18F basis and work cell",
    "| 18F | Optimization box, only after 18E is green (C11) | **UNVERIFIED** | 4.0 | - |",
    "| 18F | Optimization box, only after 18E is green (C11). Block size, half2/float4 vectorized loads, rows per block for small d; occupancy recorded for each config | plan box | 4.0 | - |",
))

# K.6 - 18G VERIFY discharged + thin cell filled
EDITS.append((
    "K.6 18G basis and work cell",
    "| 18G | First run | **UNVERIFIED** | 4.0 | - |",
    "| 18G | Four-way K1 run: B1, B2, B3, B4, guard-admitted | plan box | 4.0 | - |",
))

# K.7 - VERIFY block replaced by its discharge
EDITS.append((
    "K.7 VERIFY block to discharge",
    "**[VERIFY: 18F and 18G.** Their boxes were not read out of the plan file. 18A's 8 h\n"
    "plus the 16 h correctness box leaves 8 h across the two, and 17F/17G, 21F/21G and\n"
    "22F/22G are all 4 + 4, which makes 4 + 4 near-certain - **but it is an inference and\n"
    "is not to be treated as confirmed.** Read both items out of the plan file at 6B and\n"
    "reconcile stage 18's total.**]**",
    "**VERIFY DISCHARGED 2026-12-04.** 18F and 18G were read out of the plan file:\n"
    "`18F Optimization box (only after 18E is green) <= 4 h` and `18G Four-way K1 run:\n"
    "B1 - B2 - B3 - B4, guard-admitted <= 4 h`. **The inference of 4 + 4 recorded above was\n"
    "correct, and it was confirmed by reading rather than adopted.** Stage 18 reconciles\n"
    "exactly: 18A 8.0 + the 18B-18E correctness box 16.0 + 18F 4.0 + 18G 4.0 = **32.0**,\n"
    "against the plan's `<= 32 h`. No residual, no overlap. The same reconciliation holds for\n"
    "stage 17 (6 + 24 + 4 + 4 = 38), stage 21 (4 + 28 + 4 + 4 = 40) and stage 22\n"
    "(6 + 18 + 4 + 4 = 32).",
))

# K.8 - one-day rule sentence appended to section 3.5
EDITS.append((
    "K.8 one-day rule across all 158",
    "tightest compliant package, with 0.5 h of headroom.",
    "tightest compliant package, with 0.5 h of headroom.\n"
    "\n"
    "**Across all 158 packages the largest LIVE package is still 8.0 h** - 21B and 21D, both\n"
    "written at the first pass. Of the 126 packages added at the second pass the largest is\n"
    "**25F at 7.0 h**, the technical report. **The largest package across all 158 is 8.50 h** -\n"
    "contingent packages 18A-1 and 22A-1 in section 4, which meet the one working day with\n"
    "equality and do not exceed it. **Only two sub-stages in the whole remaining plan breached\n"
    "the rule after decomposition, 26B and 26D at 16 h each**, and both are divided in\n"
    "section 10.",
))

# K.9 - section 5 labels. Hours unchanged.
EDITS.append((
    "K.9 estimate-total labels",
    "| Stages 19, 20, 23 - plan boxes, not yet decomposed | 40.0 |\n"
    "| Phase VIII, stages 24-25 - plan boxes, not yet decomposed | 48.0 |",
    "| Stages 19, 20, 23 - decomposed at the second pass | 40.0 |\n"
    "| Phase VIII, stages 24-25 - decomposed at the second pass | 48.0 |",
))

# K.10 - findings rows appended to section 6's table, after the F201 row.
# F207 and F208 carry their AUTHORITATIVE statuses, established before this round and
# not overturned by it. F218-F233 are OPEN: a remedy written into a document is not
# verification evidence.
F201_ROW = (
    "| F201 | MED | Item 6F's amber branch would raise 18A to 12.0 h and 22A to 9.0 h, both "
    "breaching the 8.5 h working day that 6A item 1 requires. Two of stage 06's own items "
    "contradict each other, invisibly while the band is green | CLOSED by section 4 - "
    "contingent packages, split rather than exceeding the constraint |"
)
NEW_FINDING_ROWS = "\n".join([
    "| F207 | HIGH | 6A's instruction to read sub-stage boxes cannot be executed for **21 of the 26 stages 07-32**, because they carry none. Only 17, 18, 21, 22 and 26 give hours below the stage line (enumerated in section 12.1), so the other 21 are allocations of a read stage box | **CLOSED BY DISCLOSURE.** The absence is a property of the approved plan file, not a repairable defect, so disclosure IS the complete remedy: sections 0 and 12.1 state it and every affected row carries Basis `judgement`. The disclosure is load-bearing for gate 06. **This closure rests on revision 2's content; if revision 2 is not committed the closure is void** |",
    "| F208 | LOW | Stage 26's sub-boxes sum to 46 h against its 48 h stage box. Sub-stage 26F carries no figure, so 2 h sat unattributed inside the one stage gate 06 requires to be intact as a buffer | **CLOSED.** Section 10 records 26F at 2.00 h with Basis `derived` and the arithmetic shown, so Phase IX's 48 h is fully attributed. **This closure rests on revision 2's content; if revision 2 is not committed the closure is void** |",
    "| F216 | MED | Section 1.3 of this document stated the cumulative conversion rate as 14.6 % (22 boxed h / 150.5 logged h). That figure was already superseded when the file was committed - WD20's hours were stated after the write - and it carried no date, so a reader could not tell staleness from error. A tracked governance document stating a stale derived number is the R-G class | **CLOSED by this revision.** K.4 replaces it with 13.8 % (22 / 159.5) **as measured on 2026-12-04**, with the date attached and the reason for the date stated, because the figure has declined at eleven consecutive readings. **This closure rests on revision 2's content; if revision 2 is not committed the closure is void** |",
    "| F218 | MED | The plan file attributes the TU117 die to this GPU on the strength of the product name. A spec attributed to the wrong die gives wrong SM counts, L2 and memory type, and F2 - the tensor-core question - rests on it | OPEN, owner 07A. 07A establishes the die from three device-reported sources before any published spec is attributed; disagreement means F2 stays [UNKNOWN] and no tensor-core statement appears anywhere (C9) |",
    "| F219 | LOW | The six oracles have an internal order the plan file does not state. O1's acceptance rule needs a kernel of known duration above the timer floor, which is O2 calibrated against O4 | OPEN, owner 08D. Section 13.4 states the order |",
    "| F220 | MED | The nvcc compile-only CI job has no specified toolkit or host-compiler provisioning, and RV-28's zero-headroom GCC ceiling applies to the runner as much as to the dev box. A runner image bump is a second, independent route to the same failure | OPEN, owner 15C. Provisioning specified in section 8.9; two items inside it remain unresolved pending reads of ADR-0005 and the 4G record |",
    "| F221 | MED | The number of stages awaiting decomposition was stated as 20. The correct figure is 22: stages 07-16 (ten), 19 and 20 (two), 23-32 (ten). The wrong count appeared in the project state file and was repeated by the mentor, and this document's own pending paragraph carried it | **PARTIALLY CLOSED.** This document's instances are corrected: section 0 now reads 22 and section 12.1 enumerates the stage IDs with a reproducible method. **The project state file still carries the wrong count in two places and that half remains OPEN, owner the registers pass.** No hour figure was ever affected - the stage LIST was correct throughout |",
    "| F222 | MED | The proposed fp64 tolerance inheritance would have let an UNVALIDATED shape pass a test and be counted as validated. A pass against a tolerance derived at a different shape is not evidence about that shape | OPEN. Inheritance WITHDRAWN; section 8.10's 16C row carries the replacement. **Closure requires implementation and verification evidence, not a written remedy** |",
    "| F223 | MED | `k` was defined against O4's empty-event floor where 8A's empty-kernel GPU-timing floor is the correct input. The two measure different quantities, and CUDA-event timing does not measure CPU submission cost at all | OPEN. Three quantities named apart in section 8.2 and section 13.1 |",
    "| F224 | MED | The oracle set measures no host timer resolution, while BOTH of O1's arms are host-timed | OPEN, owner 08D. `F_host` is first in the order and its measurement procedure is section 13.1.1 |",
    "| F225 | MED | 26D-2's acceptance criterion conflated two quantization precisions' outputs, implying INT4 and INT8 should agree | OPEN. Section 10 gives each precision its own independent reference and tolerance, with quantization error measured and reported rather than used as a pass threshold |",
    "| F226 | MED | O1's no-sync arm converges on the sync arm once the async queue saturates, and BOTH regimes are flat in L_hat, so flatness cannot detect saturation. Duration scaling does not exclude a duration-independent limit either | OPEN. Section 13.3 requires three complementary checks and yields a CLASSIFICATION, never a proof |",
    "| F227 | MED | The proposed atol formula was not derived and relied on the approximation abs(Y_dt) approximately abs(Y_64) | OPEN. Section 8.10's 16C row carries the exact triangle-inequality pair with the e_ref < 1 condition and REFERENCE-UNUSABLE behaviour |",
    "| F228 | MED | The proposed REGRESSION-ONLY tier depended on e_ref, which only the fp64 oracle produces, so a shape with no oracle could not use it | OPEN, owner 16C. A frozen working-dtype baseline with a reproducibility-measured threshold is the proposed remedy; the baseline mechanism is NOT yet written into this file |",
    "| F229 | MED | The proposed regression baseline had no environment binding, so a library or device change would be absorbed into the run-to-run reproducibility threshold and blind the check permanently | OPEN, owner 16C. Manifest binding, BASELINE-STALE and C10's side-by-side rule are proposed; a field absent from capture.sh must make the comparison UNDETERMINED, never a match, and what capture.sh captures is [UNKNOWN] until read |",
    "| F230 | MED | The saturation discriminator rested on an untested queueing model. The claim that a saturation-limited plateau sits near D is WITHDRAWN and is not restated | OPEN. Section 13.3 replaces it with three required complementary checks and the CLASSIFIED-UNSATURATED label, which travels into L_submit, F2, O1 and gate 08. X1 and X2 share T_nosync and are NOT independent evidence |",
    "| F231 | MED | The hardened O1 and L_submit design may not fit 08D's 2.00 h allocation. The design became more rigorous and more expensive across nine review rounds and the box did not move | OPEN, owner 08D. The stage 08 box of 6 h is NOT moved and the 08D allocation is PROVISIONAL; if the work cannot fit, execution STOPS for an explicit allocation or scope decision - no silent transfer from 08A or 08B and no increase to the 382 h baseline |",
    "| F232 | LOW | The mentor predicted 23 deleted lines for revision 2's edit from prose; the real diff deletes 20, because three of section 7's lines are repeated verbatim in their replacement and git treats them as context. **Third instance of P-34 by the mentor after F189 and F202** | OPEN. The guarded edit now asserts the deletion count against the real diff and refuses on any other value, so the count can no longer be stated from prose. Outcome is strictly better: three more lines of section 7 survive byte-for-byte than planned |",
    "| F233 | MED | The stage counts were wrong in two places and mutually inconsistent: the pending paragraph said 20 stages lacked sub-stage hours, F207 said 22 of 26, and the named exception list (17, 18, 21, 22, 26) implies 21. 26 - 5 = 21, so neither figure was right | OPEN. Section 12.1 enumerates both quantities stage by stage with a reproducible method: 22 stages decomposed at the second pass, and 21 of the 26 stages 07-32 lacking sub-stage hours. **No hour figure was affected - the stage LIST was correct throughout** |",
    "| F234 | MED | The command prescribed for the deletion-count proof, `grep -c '^-[^-]'`, cannot count a deleted BLANK line: the pattern needs a non-dash character after the '-', so a deleted empty line renders as a bare '-' and is never matched. The real count is 21, not 20 - original line 12, the blank between the coverage and pending paragraphs. An instrument blind to a whole class of change was serving as the preservation proof | OPEN, mine. The guarded edit now takes the count from `git diff --numstat`, which is git's own figure and involves no pattern matching, and locates deleted lines from the HUNK HEADERS rather than by matching line bodies, so a blank line cannot hide. Rule 2's class: the check could not fail on a defect it was supposed to catch |",
    "| F235 | MED | **The mentor raised a finding and left it in chat rather than recording it, for the SECOND time in one session.** F232 was raised on 2026-12-04, omitted from this document's findings table, and added only after the builder found it missing. F234 was then raised on 2026-12-05 and omitted the same way - mentioned in a code comment reading 'Finding F234 records that', which reads as though it were recorded somewhere. The accompanying claim that F191-F234 were all preserved was FALSE | OPEN, mine. **Remedied structurally rather than by another row: refusal condition R20 in `6a_rev2.py` scans both files for every finding identifier at or above F207 and refuses unless each one has a row in this table.** A mentioned-but-unrecorded finding can no longer be shipped. F232's remedy was to add F232; that did not change the behaviour, so the remedy this time is a check |",
])
_row_ids = [int(m.group(1)) for m in re.finditer(r"\| F(\d+) \|", NEW_FINDING_ROWS)]
assert _row_ids == sorted(_row_ids), "findings rows are not in ascending ID order: %s" % _row_ids

EDITS.append((
    "K.10 findings rows",
    F201_ROW,
    F201_ROW + "\n" + NEW_FINDING_ROWS,
))

# K.11 - section 7, owed items 1 and 2 discharged, item 4 added
EDITS.append((
    "K.11 what 6A still owes",
    "   sub-stage boxes are read out of the plan file. 6A second pass, with 6B.\n"
    "2. **18F and 18G's boxes**, read rather than inferred, and stage 18's total reconciled\n"
    "   against them (section 3.2's VERIFY tag).\n"
    "3. The `Measured` columns, filled from execution as each package completes. A measured",
    "   sub-stage boxes are read out of the plan file. 6A second pass, with 6B.\n"
    "   **DISCHARGED 2026-12-04** at the second pass; 126 packages added in sections 8 to 11.\n"
    "   The sub-stage boxes did not exist for 21 of the 26 stages, which is finding F207.\n"
    "2. **18F and 18G's boxes**, read rather than inferred, and stage 18's total reconciled\n"
    "   against them (section 3.2's VERIFY tag).\n"
    "   **DISCHARGED 2026-12-04**: both read at `<= 4 h`, the inference confirmed by reading,\n"
    "   stage 18 reconciled at 32.0.\n"
    "3. The `Measured` columns, filled from execution as each package completes. **STILL OWED,\n"
    "   and the only one of the three that is.** A measured",
))


# ------------------------------------------------------------------- helpers
def sh(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout.strip()


def blob_of_bytes(data):
    """git's blob hash, computed from the RAW BYTES. Never from decoded text."""
    h = hashlib.sha1()
    h.update(b"blob %d\0" % len(data))
    h.update(data)
    return h.hexdigest()


def sha256_of_bytes(data):
    return hashlib.sha256(data).hexdigest()


def read_and_check_bytes(path, code):
    """Read raw bytes, refuse on any carriage return, decode strictly as UTF-8.

    R0. Every integrity figure in this script is computed from these bytes. A CR
    would mean the file no longer round-trips decode->encode byte-for-byte, which is
    the assumption the protected-region hashes rest on, so a CR is refused rather
    than normalised away. `Path.read_text()` would have translated it silently."""
    data = path.read_bytes()
    if b"\r" in data:
        n = data.count(b"\r")
        fail(code, "%s contains %d carriage return(s). This document is LF-only.\n"
                   "  Something upstream changed its line endings. Refusing rather than\n"
                   "  normalising, because every hash here is computed from raw bytes." % (path, n))
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        fail(code, "%s is not valid UTF-8: %s" % (path, exc))
    if text.encode("utf-8") != data:
        fail(code, "%s does not round-trip decode->encode byte-for-byte" % path)
    return data, text


def fail(code, msg):
    print("\nREFUSED [%s]: %s" % (code, msg), file=sys.stderr)
    print("Nothing was written by this script. The target is as this script found it.",
          file=sys.stderr)
    sys.exit(1)


def section_map(lines):
    """For each line index, the section id it falls under."""
    out = []
    cur = "(preamble)"
    for line in lines:
        m = re.match(r"^#{2,3} (\d+(?:\.\d+)?) - ", line)
        if m:
            cur = m.group(1)
        out.append(cur)
    return out


def grab(lines, start_pat, end_pat):
    s = e = None
    for i, line in enumerate(lines):
        if s is None and re.match(start_pat, line):
            s = i
        elif s is not None and re.match(end_pat, line):
            e = i
            break
    if s is None or e is None:
        return None
    return "\n".join(lines[s:e])


# ---------------------------------------------------------------------- main
def main():
    # R1
    if not TARGET.exists():
        fail("R1", "target not found: %s (run from the repository root)" % TARGET)
    if not SECTIONS.exists():
        here = sorted(p.name for p in SECTIONS.parent.iterdir()) if SECTIONS.parent.is_dir() else []
        fail("R1", "sections file not found at %s\n"
                   "  The filename must be exactly '6a_rev2_sections.md'. A download prefix\n"
                   "  or suffix will not be matched.\n"
                   "  Present in %s: %s" % (SECTIONS, SECTIONS.parent, here or "(directory missing)"))

    # R2
    try:
        sh("git", "rev-parse", "--is-inside-work-tree")
    except Exception:
        fail("R2", "not inside a git work tree")

    original_bytes, original = read_and_check_bytes(TARGET, "R0")
    wt_blob = blob_of_bytes(original_bytes)
    md5 = hashlib.md5(original_bytes).hexdigest()
    lines_before = original_bytes.count(b"\n")

    st0 = os.stat(TARGET)
    orig_mode = stat.S_IMODE(st0.st_mode)
    orig_uid, orig_gid = st0.st_uid, st0.st_gid
    orig_ident = (st0.st_ino, st0.st_mtime_ns, st0.st_size)

    # R19 - extended attributes and POSIX ACLs. os.replace() installs the temp file's
    # inode, so NEITHER is carried over. A non-trivial POSIX ACL is stored as the
    # xattr `system.posix_acl_access`, so listxattr detects both cases. Copying them
    # correctly is more machinery than a one-file markdown edit warrants, so the
    # script REFUSES rather than silently dropping them. For a plain git working-tree
    # file the expected result is an empty list and this is a no-op.
    # LIMIT, stated not assumed: on some filesystems listxattr may not report every
    # `system.*` attribute to an unprivileged caller. If certainty is needed, confirm
    # with `getfacl` and `lsattr` before running.
    try:
        xattrs = sorted(os.listxattr(TARGET))
    except OSError as exc:
        fail("R19", "could not list extended attributes on %s: %s" % (TARGET, exc))
    if xattrs:
        fail("R19", "%s carries extended attributes: %s\n"
                    "  os.replace() would NOT carry them to the new file, and this script does\n"
                    "  not copy them. A `system.posix_acl_access` entry means a POSIX ACL.\n"
                    "  Resolve this before editing; nothing has been written." % (TARGET, xattrs))

    print("TARGET   %s" % TARGET)
    print("  working-tree blob : %s" % wt_blob)
    print("  mode              : %04o  (captured; re-applied to the new file)" % orig_mode)
    print("  uid:gid           : %d:%d  (captured; re-applied and verified)" % (orig_uid, orig_gid))
    print("  xattrs / ACLs     : none  (listxattr returned an empty list)")
    print("  md5               : %s" % md5)
    print("  lines             : %d" % lines_before)

    # R3
    try:
        head_blob = sh("git", "rev-parse", "HEAD:%s" % TARGET)
    except Exception:
        fail("R3", "target is not tracked at HEAD")
    print("  HEAD blob         : %s" % head_blob)
    if head_blob != EXPECTED_BLOB:
        fail("R3", "HEAD blob %s is not the reviewed baseline %s" % (head_blob, EXPECTED_BLOB))

    # R4
    if wt_blob != EXPECTED_BLOB:
        fail("R4", "working-tree blob %s is not the reviewed baseline %s.\n"
                   "  The file may already carry revision 2, or something else changed it."
                   % (wt_blob, EXPECTED_BLOB))
    if md5 != EXPECTED_MD5 or lines_before != EXPECTED_LINES:
        fail("R4", "md5 or line count differs from the reviewed baseline")

    # R5
    porcelain = sh("git", "status", "--porcelain", "--", str(TARGET))
    if porcelain:
        fail("R5", "target has uncommitted modifications:\n  %s" % porcelain)
    print("  git status         : clean")

    # R6 / R7
    sections_bytes, sections = read_and_check_bytes(SECTIONS, "R0")
    sec_sha = sha256_of_bytes(sections_bytes)
    sec_lines = sections_bytes.count(b"\n")
    print("SECTIONS %s" % SECTIONS)
    print("  sha256            : %s" % sec_sha)
    print("  lines             : %d" % sec_lines)
    if sec_sha != EXPECTED_SECTIONS_SHA256:
        fail("R6", "sections sha256 %s is not the reviewed %s" % (sec_sha, EXPECTED_SECTIONS_SHA256))
    if sec_lines != EXPECTED_SECTIONS_LINES:
        fail("R7", "sections line count %d is not the reviewed %d" % (sec_lines, EXPECTED_SECTIONS_LINES))

    # R8 - apply every edit in memory
    print("EDITS")
    text = original
    for label, old, new in EDITS:
        n = text.count(old)
        if n != 1:
            fail("R8", "edit '%s' matched %d times, expected exactly 1" % (label, n))
        text = text.replace(old, new, 1)
        print("  applied %s" % label)

    if not text.endswith("\n"):
        text += "\n"
    candidate = text + "\n" + sections
    print("  appended sections with a single blank separator line")

    # R9 - every figure from the bytes that will actually be written
    candidate_bytes = candidate.encode("utf-8")
    cand_sha = sha256_of_bytes(candidate_bytes)
    cand_blob = blob_of_bytes(candidate_bytes)
    cand_lines = candidate_bytes.count(b"\n")
    print("CANDIDATE")
    print("  sha256            : %s" % cand_sha)
    print("  blob              : %s" % cand_blob)
    print("  lines             : %d" % cand_lines)
    if cand_sha != EXPECTED_AFTER_SHA256:
        fail("R9", "candidate sha256 %s is not the reviewed %s" % (cand_sha, EXPECTED_AFTER_SHA256))
    if cand_blob != EXPECTED_AFTER_BLOB or cand_lines != EXPECTED_AFTER_LINES:
        fail("R9", "candidate blob or line count is not the reviewed one")

    # R10 / R11 - deletions, counted and located BY GIT ITSELF.
    #
    # Git is the authority here, not difflib, for two reasons. First, the builder's own
    # verification uses git, so the script must assert the same number the builder will
    # see. Second, the two algorithms genuinely disagree by one on this edit: git counts
    # the blank line at original line 12 as deleted-and-reinserted where difflib aligns
    # it as context. Finding F234 records that, and records that the earlier command
    # `grep -c '^-[^-]'` could not count a deleted BLANK line at all, because it needs a
    # non-dash character after the '-'. The count is read from `--numstat`, which is
    # git's own figure and involves no pattern matching.
    ob = original.split("\n")
    ca = candidate.split("\n")
    smap = section_map(ob)

    da = db = None
    try:
        fd_a, pa = tempfile.mkstemp(prefix=".6a_a.", suffix=".md")
        os.write(fd_a, original_bytes)
        os.close(fd_a)
        fd_b, pb = tempfile.mkstemp(prefix=".6a_b.", suffix=".md")
        os.write(fd_b, candidate_bytes)
        os.close(fd_b)
        da, db = pa, pb

        ns = subprocess.run(
            ["git", "diff", "--no-index", "--numstat", "--", da, db],
            capture_output=True, text=True,
        ).stdout.strip().split("\t")
        git_deletions = int(ns[1])

        raw = subprocess.run(
            ["git", "diff", "--no-index", "-U0", "--", da, db],
            capture_output=True, text=True,
        ).stdout.split("\n")
    finally:
        for p in (da, db):
            if p and os.path.exists(p):
                os.unlink(p)

    # Deleted original line numbers, taken from the hunk headers, not from a regex on
    # the line bodies - so a deleted blank line cannot hide.
    deleted = []
    for line in raw:
        m = re.match(r"^@@ -(\d+)(?:,(\d+))? \+", line)
        if m:
            start = int(m.group(1))
            count = int(m.group(2)) if m.group(2) is not None else 1
            for i in range(start, start + count):
                idx = i - 1
                if 0 <= idx < len(ob):
                    deleted.append((i, smap[idx], ob[idx]))

    print("DELETIONS  %d  (git --numstat: %d)" % (len(deleted), git_deletions))
    for ln, sec, body in deleted:
        shown = body[:62] if body else "(blank line)"
        print("  line %-4d section %-11s %s" % (ln, sec, shown))
    if git_deletions != EXPECTED_DELETIONS:
        fail("R10", "git's deletion count %d is not the reviewed %d"
                    % (git_deletions, EXPECTED_DELETIONS))
    if len(deleted) != EXPECTED_DELETIONS:
        fail("R10", "hunk-header deletion count %d is not the reviewed %d"
                    % (len(deleted), EXPECTED_DELETIONS))
    bad = [(ln, sec) for ln, sec, _ in deleted if sec not in APPROVED_DELETION_SECTIONS]
    if bad:
        fail("R11", "deleted lines outside the approved sections: %s" % bad)
    print("  all deletions are inside %s" % sorted(APPROVED_DELETION_SECTIONS))

    # R20 - every finding identifier at or above F207 that is mentioned ANYWHERE in
    # this script or the sections file must have a row in the findings table. F235
    # exists because the mentor twice raised a finding and left it in chat; a remedy
    # that is itself a row did not change the behaviour, so the remedy is this check.
    # The F207 threshold also sidesteps the R-E namespace collision: F2 through F11 are
    # brief section 22 FACT items, not findings, and are correctly excluded.
    mentioned = set()
    for blob_text in (Path(__file__).read_text(encoding="utf-8"), sections):
        for fid in re.findall(r"\bF(\d{3})\b", blob_text):
            if int(fid) >= 207:
                mentioned.add("F" + fid)
    rowed = set(re.findall(r"^\| (F\d+) \|", candidate, re.M))
    missing = sorted(mentioned - rowed, key=lambda s: int(s[1:]))
    print("FINDINGS SELF-CHECK")
    print("  mentioned at or above F207 : %d" % len(mentioned))
    print("  with a row in the table    : %d" % len(mentioned & rowed))
    if missing:
        fail("R20", "these findings are MENTIONED but have no row in the findings table: %s\n"
                    "  A finding mentioned in prose or in a comment is not a recorded finding.\n"
                    "  This is F235's mechanism. Add the row, or stop mentioning it." % missing)
    print("  missing rows               : none")

    # R12 - protected regions byte-identical
    print("PROTECTED REGIONS")
    for name, s_pat, e_pat in PROTECTED_REGIONS:
        rb = grab(ob, s_pat, e_pat)
        ra = grab(ca, s_pat, e_pat)
        if rb is None or ra is None:
            fail("R12", "protected region '%s' could not be located" % name)
        hb = sha256_of_bytes(rb.encode("utf-8"))[:16]
        ha = sha256_of_bytes(ra.encode("utf-8"))[:16]
        print("  %-20s %s  %s  %s" % (name, hb, ha, "identical" if hb == ha else "CHANGED"))
        if hb != ha:
            fail("R12", "protected region '%s' is not byte-identical" % name)

    # R13 - protected stage totals
    print("PROTECTED STAGE TOTALS")
    for pat in PROTECTED_TOTALS:
        rb = [l for l in ob if pat in l]
        ra = [l for l in ca if pat in l]
        if rb != ra or not ra:
            fail("R13", "stage total row '%s' changed or is missing" % pat)
        print("  %s" % ra[0].strip())

    # ---- every in-memory check passed. Write to a temp file in the same directory,
    # ---- verify the TEMP FILE ON DISK, and only then atomically replace the target.
    #
    # R14 runs BEFORE os.replace(). Until that call, the target is untouched: the only
    # thing on disk is a dot-prefixed temp file beside it. Any R14 failure therefore
    # unlinks the temp file and leaves the original byte-for-byte as it was, and the
    # refusal message can truthfully say so.
    fd, tmp = tempfile.mkstemp(dir=str(TARGET.parent), prefix=".6a_rev2.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(candidate_bytes)
            fh.flush()
            os.fsync(fh.fileno())

        # R14 - verify the temp file by its RAW BYTES as they landed on disk. Opened
        # "wb" and read with read_bytes(), so no newline translation is possible in
        # either direction. Catches a short write or a truncated flush.
        # R17 - mkstemp creates the temp file 0600. Left alone, os.replace() would make
        # that the target's mode, silently. git tracks only the executable bit, so
        # `git status` would show NOTHING: a 0644 -> 0600 change is invisible to it.
        # F190 was this project's last mode defect; this is the same class, so the
        # original mode is captured, re-applied, and verified on both sides.
        os.chmod(tmp, orig_mode)
        staged_mode = stat.S_IMODE(os.stat(tmp).st_mode)
        if staged_mode != orig_mode:
            os.unlink(tmp)
            fail("R17", "the staged temp file's mode is %04o, not the target's %04o.\n"
                        "  The temp file has been deleted and the target was never touched."
                        % (staged_mode, orig_mode))

        # R18 - ownership. os.replace() installs the temp file's inode, so the new
        # file carries the TEMP FILE's uid and gid. mkstemp uses the process's
        # effective uid, and its gid comes from the process unless the directory has
        # the setgid bit - so running as the file's owner does NOT guarantee the
        # original GROUP is retained. Changing uid needs CAP_CHOWN; changing gid is
        # permitted to the owner only if the target gid is one of its supplementary
        # groups. Where neither holds, the script REFUSES before replacement.
        ts = os.stat(tmp)
        if (ts.st_uid, ts.st_gid) != (orig_uid, orig_gid):
            try:
                os.chown(tmp, orig_uid, orig_gid)
            except OSError as exc:
                os.unlink(tmp)
                fail("R18", "the temp file is %d:%d but the target is %d:%d, and ownership\n"
                            "  cannot be restored without privileges: %s\n"
                            "  Do NOT re-run this under sudo - that would change the owner to\n"
                            "  root. Resolve the ownership mismatch first.\n"
                            "  The temp file has been deleted and the target was never touched."
                            % (ts.st_uid, ts.st_gid, orig_uid, orig_gid, exc))
        ts = os.stat(tmp)
        if (ts.st_uid, ts.st_gid) != (orig_uid, orig_gid):
            os.unlink(tmp)
            fail("R18", "ownership is still %d:%d after chown, not the target's %d:%d.\n"
                        "  The temp file has been deleted and the target was never touched."
                        % (ts.st_uid, ts.st_gid, orig_uid, orig_gid))

        # R17 AGAIN, and this is the binding check - chown() CLEARS the setuid and setgid
        # bits on Linux. So the R17 verification above, which ran BEFORE R18's chown, does
        # not guarantee the mode the file will actually carry into os.replace(). The mode is
        # therefore re-applied and re-verified AFTER ownership is settled, and it is this
        # second reading that is printed and that binds. Both checks are kept: the first
        # catches a chmod that cannot take effect at all, the second catches a mode silently
        # cleared by the chown between them.
        os.chmod(tmp, orig_mode)
        staged_mode = stat.S_IMODE(os.stat(tmp).st_mode)
        if staged_mode != orig_mode:
            os.unlink(tmp)
            fail("R17", "after restoring ownership the staged temp file's mode is %04o, not\n"
                        "  the target's %04o. chown() clears setuid/setgid on Linux and the mode\n"
                        "  could not be re-applied.\n"
                        "  The temp file has been deleted and the target was never touched."
                        % (staged_mode, orig_mode))

        staged_bytes = Path(tmp).read_bytes()
        s_sha = sha256_of_bytes(staged_bytes)
        s_blob = blob_of_bytes(staged_bytes)
        s_lines = staged_bytes.count(b"\n")
        print("STAGED TEMP FILE (verified before any replacement)")
        print("  path              : %s" % tmp)
        print("  sha256            : %s" % s_sha)
        print("  blob              : %s" % s_blob)
        print("  lines             : %d" % s_lines)
        print("  mode              : %04o  (matches the target's captured mode)" % staged_mode)
        print("  uid:gid           : %d:%d  (matches the target's captured ownership)"
              % (ts.st_uid, ts.st_gid))
        if (s_sha, s_blob, s_lines) != (
            EXPECTED_AFTER_SHA256, EXPECTED_AFTER_BLOB, EXPECTED_AFTER_LINES
        ):
            os.unlink(tmp)
            fail("R14", "the staged temp file does not match the reviewed result.\n"
                        "  expected sha256 %s\n  staged   sha256 %s\n"
                        "  The temp file has been deleted and the target was never touched."
                        % (EXPECTED_AFTER_SHA256, s_sha))

        # R15 - re-read the target immediately before the replacement, by content AND
        # by stat identity (inode, mtime, size). The stat arm catches an active writer
        # that R15's content check alone would miss: an editor saving a buffer whose
        # bytes happen to be identical changes mtime without changing the blob, and
        # that is evidence a writer is live in this directory right now.
        #
        # WHAT R15 CANNOT DO. It cannot close the race. A write landing between this
        # check and the os.replace() below is overwritten, and os.replace() cannot be
        # made conditional on the destination's content on any filesystem this project
        # uses. Such a write leaves NO trace: the file afterwards is exactly the
        # expected candidate, so R16 PASSES, and a later `git diff` shows only
        # baseline -> candidate. The lost write never appears anywhere.
        # See WHAT THE CONTROLS DO AND DO NOT DO in the docstring.
        pre_bytes = TARGET.read_bytes()
        st1 = os.stat(TARGET)
        pre_ident = (st1.st_ino, st1.st_mtime_ns, st1.st_size)
        if blob_of_bytes(pre_bytes) != EXPECTED_BLOB:
            os.unlink(tmp)
            fail("R15", "the target's CONTENT changed while this script was running; it is no\n"
                        "  longer the reviewed baseline. The temp file has been deleted and this\n"
                        "  script did not touch the target.")
        if pre_ident != orig_ident:
            os.unlink(tmp)
            fail("R15", "the target's content still matches the baseline, but its inode, mtime\n"
                        "  or size changed during this run:\n"
                        "    at start : ino=%d mtime_ns=%d size=%d\n"
                        "    now      : ino=%d mtime_ns=%d size=%d\n"
                        "  Something rewrote this file. A writer is live in this directory, so the\n"
                        "  exclusive-editing precondition does not hold. The temp file has been\n"
                        "  deleted and this script did not touch the target."
                        % (orig_ident + pre_ident))

        os.replace(tmp, str(TARGET))
        tmp = None
    finally:
        if tmp is not None and os.path.exists(tmp):
            os.unlink(tmp)

    # R16 - post-replacement confirmation. By here the target HAS been replaced, so a
    # failure message must NOT claim otherwise. It names the recovery command instead.
    final_bytes = TARGET.read_bytes()
    f_sha = sha256_of_bytes(final_bytes)
    f_blob = blob_of_bytes(final_bytes)
    f_lines = final_bytes.count(b"\n")
    fst = os.stat(TARGET)
    f_mode = stat.S_IMODE(fst.st_mode)
    f_own = (fst.st_uid, fst.st_gid)
    print("TARGET AFTER REPLACEMENT")
    print("  sha256            : %s" % f_sha)
    print("  blob              : %s" % f_blob)
    print("  lines             : %d" % f_lines)
    print("  mode              : %04o  (captured mode %04o)" % (f_mode, orig_mode))
    print("  uid:gid           : %d:%d  (captured %d:%d)" % (f_own + (orig_uid, orig_gid)))
    if (f_sha, f_blob, f_lines) != (
        EXPECTED_AFTER_SHA256, EXPECTED_AFTER_BLOB, EXPECTED_AFTER_LINES
    ) or f_mode != orig_mode or f_own != (orig_uid, orig_gid):
        # The target HAS been replaced. Preserve what is on disk NOW, before anything
        # else can touch it, and do NOT suggest a restoring command: `git checkout --`
        # would discard whatever is in the working tree, including a concurrent
        # writer's changes, which in this failure mode is precisely what must be
        # examined. Recovery is decided after investigation, never before.
        stamp = time.strftime("%Y%m%dT%H%M%S")
        keep = os.path.join(
            tempfile.gettempdir(), "IMPL-PLAN-R16-%s-%d.md" % (stamp, os.getpid())
        )
        preserved = None
        try:
            with open(keep, "wb") as kf:
                kf.write(final_bytes)
            preserved = keep
        except OSError as exc:
            print("  (could not write a preservation copy: %s)" % exc, file=sys.stderr)

        print("\nFAILED [R16]: the target WAS replaced and does not match the reviewed "
              "result.", file=sys.stderr)
        print("  expected sha256 %s" % EXPECTED_AFTER_SHA256, file=sys.stderr)
        print("  on disk  sha256 %s" % f_sha, file=sys.stderr)
        print("", file=sys.stderr)
        print("  THE TARGET HAS BEEN MODIFIED. Nothing was staged, committed or pushed.",
              file=sys.stderr)
        print("  DO NOT run `git checkout`, `git restore`, `git stash` or any other",
              file=sys.stderr)
        print("  restoring command yet. Any of them would discard what is now in the",
              file=sys.stderr)
        print("  working tree - which, in this failure mode, is the evidence.",
              file=sys.stderr)
        print("", file=sys.stderr)
        if preserved:
            print("  A copy of the file as it stands has been preserved OUTSIDE the",
                  file=sys.stderr)
            print("  repository at:", file=sys.stderr)
            print("    %s" % preserved, file=sys.stderr)
            print("    sha256 %s" % f_sha, file=sys.stderr)
        print("", file=sys.stderr)
        print("  Do this, in order, and bring all of it to the review:", file=sys.stderr)
        print("    1. git diff -- %s | head -200" % TARGET, file=sys.stderr)
        print("    2. git hash-object %s" % TARGET, file=sys.stderr)
        print("    3. git status --porcelain", file=sys.stderr)
        print("    4. ls -la %s" % TARGET.parent, file=sys.stderr)
        print("  Recovery is decided after investigation, not before it.", file=sys.stderr)
        sys.exit(1)

    print("\nOK - revision 2 written and verified. Nothing staged, committed or pushed.")


if __name__ == "__main__":
    main()
