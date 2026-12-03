#!/usr/bin/env python3
"""Correct the 2026-11-29 (WD16) row of docs/project/STATUS-LOG.md.

The row was written mid-session on 2026-11-29 and never finalised. It opens with a
PROVISIONAL banner, states "No commits yet" for a day that landed six commits, closed
5D and 5E and returned gate 05's first NO-GO, and leaves its hours column
"NOT STATED - PROVISIONAL". That is finding F183, the standing violation of R-G.
This replaces that one row in place and touches nothing else.

Guarded. Revision 2: revision 1 tested for the bare word "PROVISIONAL" in the
replacement and refused, because the replacement names the banner it is correcting.
A substring test for a word is a claim about a pattern, not about a concept (Rule 3).
The checks below name the three exact wrong clauses, and assert that the one
permitted mention of the word sits inside the correction note and nowhere else.
"""
import hashlib
import pathlib
import sys

PATH = pathlib.Path("docs/project/STATUS-LOG.md")
EXPECT_SHA = "0948fccc220e70eef06e39592f9c6c31f30de785f987f216da67fd58440dec21"
EXPECT_LINES = 31
ROW_INDEX = 26  # zero-based; line 27

ROW_PREFIX = "| 2026-11-29 Sun | WD16 |"

# The three clauses that must leave the row. Written with \u2014 (em dash) rather
# than the character itself so this source stays pure ASCII and cannot be mangled
# by a paste.
BANNER = "PROVISIONAL \u2014 THE DAY IS NOT OVER"
NO_COMMITS = "No commits yet"
HOURS_BANNER = "NOT STATED \u2014 PROVISIONAL"

# The single mention of the word that the replacement is allowed to carry.
PERMITTED_MENTION = "had carried a PROVISIONAL banner"

NEW_ROW = (
    "| 2026-11-29 Sun | WD16 | **Six commits. 5D ran and CLOSED, 5E CLOSED, and gate 05's "
    "first run returned NO-GO.** 5D step 3 CLOSED: the CUDA toolkit installed with the version "
    "pinned explicitly to `13.2.2-1`, because the wsl-ubuntu repository retains older point "
    "releases and a bare install would drift the day the candidate moves; 3345 MB fetched at "
    "2201 kB/s in 25 min 19 s; `du` reads **4.8G** on the toolkit and **2.4G** on `/opt/nvidia`, "
    "both exact matches for the budget's components (V28). **Host-state row 3 PASS** - all five "
    "Nsight packages at their exact pinned versions, readable at step 3 rather than step 7 because "
    "the toolkit metapackage installs them (F117), with `ubuntu-insights` returned as a sixth grep "
    "line exactly as the row warns (F27). **F108 CLOSED:** both `config-common` packages resolve "
    "to 13.3.29-1, matching the working machine. **The apt-package comparison is identical across "
    "both distributions** - 68 rows, md5 `09535e42b2f8335100f034887e8b6c9e` on each. Repository "
    "cloned into the fresh distribution (F112) at `d6895c9`, 90 tracked files. **Step 4 CLOSED**, "
    "virtual environment on Python 3.14.4 confirmed from its own interpreter. **Step 5 failed "
    "once and then succeeded:** the first attempt died on `incomplete-download` at 16.0 MB of a "
    "404.9 MB wheel; sixty-second probes then measured PyPI at 171 kB/s against NVIDIA's CDN at "
    "1948 kB/s **within the same minute**, so the link is sound and the route to PyPI is not. "
    "**CR-15 ADOPTED** (D-49, AM-13): `--no-cache-dir` is dropped for a rebuild on a fresh "
    "distribution, whose own cache is empty and is recorded empty as a precondition, and the step "
    "gains `--resume-retries`, `--retries` and `--timeout`. **GATE 05 RUN 1 = NO-GO** on five "
    "firing gaps, which is what D-50's full 5D repeat answers. **Six rulings D-49 to D-54. Forty "
    "findings F113-F152, of which F127 was raised and withdrawn the same day.** The weekly "
    "conversion figure at this review was 16 %. **The run-1 distribution was unregistered the same "
    "evening and the recovery measured: 22,612,504,576 bytes (21.06 GiB), free space "
    "51,072,143,360 to 73,684,647,936 - the reading later identified as V50.** Its draft text "
    "carried an attribution that was never measured: 21.06 GiB recovered against a 14.18 GiB "
    "installed footprint leaves 6.88 GiB, of which the pip cache accounts for 2.86 and **4.02 GiB "
    "is unaccounted and tagged `[UNKNOWN]`** (F155's class). **V51 is not recoverable** and is "
    "written under D-44's form rather than renumbered over. | Gate 05's remedy, then D-50's full "
    "5D repeat as run 2 | **11.0 h stage, 0.0 h parallel - STATED.** Two sittings, 00:56-01:45 and "
    "11:04 onward, plus a 40-minute sprint not added; elapsed is not worked (P-19). **Row "
    "corrected 2026-12-04**, five days late: it had carried a PROVISIONAL banner, declared itself "
    "not a complete account, stated that the day had produced no commits, and left its hours "
    "column unstated. That is finding **F183**, the standing violation of R-G, and this correction "
    "discharges it for this row. Finding F113 - which week the forecast divides by - was ruled "
    "2026-12-03 as **D-59**: the mean of the two most recently completed weeks. |"
)

def fail(msg):
    print("REFUSED - %s" % msg)
    print("Nothing was written.")
    sys.exit(1)

if not PATH.exists():
    fail("%s not found. Run this from the repository root." % PATH)

original = PATH.read_text(encoding="utf-8")

sha = hashlib.sha256(original.encode("utf-8")).hexdigest()
if sha != EXPECT_SHA:
    fail("file sha256 is %s, expected %s. The file is not in the state this edit "
         "was written against." % (sha, EXPECT_SHA))

lines = original.split("\n")
if len(lines) != EXPECT_LINES + 1:
    fail("expected %d lines, found %d." % (EXPECT_LINES, len(lines) - 1))
if sum(1 for ln in lines if ln.startswith(ROW_PREFIX)) != 1:
    fail("the WD16 row is not unique in this file.")
if not lines[ROW_INDEX].startswith(ROW_PREFIX):
    fail("line %d does not start the WD16 row." % (ROW_INDEX + 1))

old_row = lines[ROW_INDEX]
for name, clause in (("the PROVISIONAL banner", BANNER),
                     ("the 'No commits yet' claim", NO_COMMITS),
                     ("the unstated-hours banner", HOURS_BANNER)):
    if clause not in old_row:
        fail("the row does not contain %s - it may already have been corrected." % name)

if "Row corrected 2026-12-04" in original:
    fail("the correction is already present - this edit has already been applied.")

# -- the three clauses must leave the replacement, and the word may appear once,
#    only inside the correction note. This is the concept, not the substring.
for name, clause in (("the PROVISIONAL banner", BANNER),
                     ("the 'No commits yet' claim", NO_COMMITS),
                     ("the unstated-hours banner", HOURS_BANNER)):
    if clause in NEW_ROW:
        fail("the replacement still contains %s." % name)
if NEW_ROW.count("PROVISIONAL") != 1:
    fail("the replacement mentions PROVISIONAL %d times; exactly 1 is permitted, "
         "inside the correction note." % NEW_ROW.count("PROVISIONAL"))
if NEW_ROW.count(PERMITTED_MENTION) != 1:
    fail("the replacement's single PROVISIONAL mention is not the permitted one "
         "(%r)." % PERMITTED_MENTION)

lines[ROW_INDEX] = NEW_ROW
updated = "\n".join(lines)

if len(updated.split("\n")) != len(original.split("\n")):
    fail("line count changed - the edit must replace exactly one line.")
changed = [i for i, (a, b) in enumerate(zip(original.split("\n"), updated.split("\n")), start=1)
           if a != b]
if changed != [ROW_INDEX + 1]:
    fail("changed lines are %s, expected exactly [%d]." % (changed, ROW_INDEX + 1))

# -- whole-file counts: the concept-level assertion
if original.count("PROVISIONAL") != 2 or updated.count("PROVISIONAL") != 1:
    fail("whole-file PROVISIONAL count went %d -> %d, expected 2 -> 1."
         % (original.count("PROVISIONAL"), updated.count("PROVISIONAL")))
if original.count(NO_COMMITS) != 1 or updated.count(NO_COMMITS) != 0:
    fail("whole-file 'No commits yet' count went %d -> %d, expected 1 -> 0."
         % (original.count(NO_COMMITS), updated.count(NO_COMMITS)))

PATH.write_text(updated, encoding="utf-8")

print("WROTE %s" % PATH)
print("  lines                      : %d -> %d (unchanged)"
      % (len(original.split("\n")) - 1, len(updated.split("\n")) - 1))
print("  bytes                      : %d -> %d (%+d)"
      % (len(original.encode()), len(updated.encode()),
         len(updated.encode()) - len(original.encode())))
print("  changed line               : %d (WD16)" % (ROW_INDEX + 1))
print("  banner / No commits yet    : gone from the row")
print("  PROVISIONAL, whole file    : 2 -> 1 (the correction note only)")
print("ALL GUARDS PASSED")
