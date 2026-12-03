#!/usr/bin/env python3
"""Part 2 register edit: RV-38's status cell.

Appends the 2026-12-03 ruling (D-61, D-62, AM-16) to RV-38's status cell in
docs/project/RISK-REGISTER.md, following the register's own convention of dated
accumulation inside the status cell (R-D). Nothing else in the file changes.

Guarded: refuses to write unless the file is byte-identical to the state the
edit was written against, the anchor occurs exactly once, the new text is not
already present, and the result differs from the original on exactly one line.
"""
import hashlib
import pathlib
import sys

PATH = pathlib.Path("docs/project/RISK-REGISTER.md")
EXPECT_SHA = "4bb13ca2186ad3fff7955877cd553d61ba3a301ee0453ec4e18f7e67d9cb0f27"
EXPECT_LINES = 66

ANCHOR = "exists nowhere but here. |"

NEW = (
    "exists nowhere but here. "
    "**2026-12-03: RULED and CLOSED.** Taken at Part 2 of the weekly review and adopted as "
    "**D-61**, with **D-62** settling that the overrun clause reads **logged** hours; recorded as "
    "**AM-16**. The criterion now reads *does the critical path fit the hours available before the "
    "v1.0.0 target of Sat 2 Jan 2027, at the rate ruled at the weekly review, with every C3 item "
    "scheduled and Phase IX's 48 h intact?* NO-GO row 1 is ANSWERED (4E green, 2026-11-22) and "
    "\"> 1 working day\" reads as \"> 8.5 h\"; **row 2's remedy is REPLACED** - a Phase II overrun "
    "above 1.5x its 20.5 h box routes to the weekly review for a scope-or-date decision under "
    "RV-21; row 3 stands, naming no units. Stage 06 items 6C and 6E now produce hours, worked days "
    "and real calendar dates, keeping the M0-M15 identifiers. **Two corrections to this row.** "
    "F196: it described the defect as retired units, which is the smaller half - row 2's prescribed "
    "shifts of a day or less stood against an overrun of fifteen worked days, Phase II having "
    "opened WD6 19 November and logged **121.0 h against a 20.5 h box, 5.9x**, by the sum of the "
    "fourteen stated day totals WD6-WD19; and the dead units also sat inside stage 06's own items "
    "6C and 6E, so without part 3 of D-61 they would have been written into two new tracked "
    "documents. F191: the mitigation cell of this row states that the plan-file corrections list "
    "records this as the sixth place the upload contradicts an approved decision and is read beside "
    "the upload - **it does not.** That file carries four corrections and names neither the fifth "
    "nor the sixth, so a reader following the mitigation finds nothing about gate 06 and this row "
    "was the defect's only record; adding corrections 5 and 6 to that list is owed. The plan-file "
    "upload itself still carries the retired wording and is never re-issued (RV-24), so AM-16 is "
    "where the live criterion lives and it outranks the upload's text. **Stage 06 is UNBLOCKED.** |"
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

if original.count(ANCHOR) != 1:
    fail("anchor found %d times, expected exactly 1." % original.count(ANCHOR))

if "2026-12-03: RULED and CLOSED." in original:
    fail("the new text is already present - this edit has already been applied.")

if original.count("\n| RV-38 ") != 1:
    fail("found %d RV-38 rows, expected exactly 1." % original.count("\n| RV-38 "))

updated = original.replace(ANCHOR, NEW, 1)

if updated == original:
    fail("replacement produced no change.")
if updated.count("2026-12-03: RULED and CLOSED.") != 1:
    fail("new text appears %d times after the edit, expected 1."
         % updated.count("2026-12-03: RULED and CLOSED."))
if ANCHOR in updated.replace(NEW, ""):
    fail("the anchor survived outside the replacement.")

o_lines, u_lines = original.split("\n"), updated.split("\n")
if len(o_lines) != len(u_lines):
    fail("line count changed from %d to %d - the edit must stay inside one line."
         % (len(o_lines), len(u_lines)))
if len(o_lines) != EXPECT_LINES + 1:
    fail("expected %d lines (plus the trailing newline), found %d."
         % (EXPECT_LINES, len(o_lines) - 1))

changed = [i for i, (a, b) in enumerate(zip(o_lines, u_lines), start=1) if a != b]
if changed != [64]:
    fail("changed lines are %s, expected exactly [64] (RV-38's row)." % changed)

PATH.write_text(updated, encoding="utf-8")

print("WROTE %s" % PATH)
print("  lines           : %d -> %d (unchanged)" % (len(o_lines) - 1, len(u_lines) - 1))
print("  bytes           : %d -> %d (+%d)"
      % (len(original.encode()), len(updated.encode()),
         len(updated.encode()) - len(original.encode())))
print("  changed line    : 64 (RV-38)")
print("  RV-38 rows      : 1")
print("  new text copies : 1")
print("ALL GUARDS PASSED")
