#!/usr/bin/env python3
"""scripts/maintenance/5d_step2_ordering.py - F106, 2026-11-28.

Section 3 step 2 demanded all four section-1 host-state rows be read "before
installing anything else". Three of the four name a command needing software
this procedure installs later: row 1's ceiling needs torch and a sustained load
(step 9), row 3 needs the Nsight packages (step 7), row 2's effect needs Nsight
and a kernel (step 8). Only row 4, and row 1's Windows-side accompanying state,
are readable at step 2.

A builder reaching step 2 would report three ordering artefacts as mismatches,
or defer them silently - and silent deferral is what gate 05's criterion forbids.
Section 4 is unchanged: every row is still read and compared. The procedure now
says where.

Same all-or-nothing guard. Run from the repository root.
"""
import sys
from pathlib import Path

ENV = Path("docs/environment/ENVIRONMENT.md")
EDITS = []


def edit(tag, old, new):
    EDITS.append({"id": tag, "old": old, "new": new})


edit("step2 ordering (F106)",
     """2. **Before installing anything else, read every row of section 1 and compare.** Record each
   result, pass or fail. A mismatch is recorded, never silently accepted (AM-08).""",
     """2. **Read every host-state row of section 1 and compare - each at the earliest point it CAN
   be read, which is not all at this step** (F106, 2026-11-28). Three of the four rows name a
   command that needs software this procedure has not installed yet, so "before installing
   anything else" was unsatisfiable for them. A builder reaching this step would either report
   three mismatches that are artefacts of ordering, or defer them silently - and silent
   deferral is exactly what section 4 forbids.

   **Readable NOW, before anything is installed:**
   - **Row 4 in full** - `cat /mnt/c/Users/*/.wslconfig` for the setting, `free -h` for the
     effect. Verify the effect, never the file.
   - **Row 1's accompanying host state** - power source AC, Windows power plan Balanced,
     NitroSense Mode tab AC / plan Balance / Fan Auto / CoolBoost off. All Windows-side and
     independent of this distribution, so a fresh distro cannot change them.
   - **Row 2's setting** - the Windows NVIDIA Control Panel value is host-side. Its *effect*
     check needs a kernel and is confirmed after step 8.

   **Readable only later. Recorded here so the deferral is explicit rather than silent:**
   - **Row 3**, the five Nsight packages - `dpkg -l | grep -i nsight` returns nothing on a fresh
     distribution, which is expected and is not a mismatch. Read **after step 7**, and read
     every line returned: `ubuntu-insights` matches this pattern on its letters alone and is
     not an Nsight package (F27).
   - **Row 1's 30.00 W ceiling** - needs torch and a sustained load, so it is read **at step 9**
     and never at idle. At idle it returned 50 W and then 30 W inside one twenty-second window.
   - **Row 2's effect** - needs Nsight and a kernel, so it is confirmed **after step 8**.

   Record every result, pass or fail, **with the step at which it was read**. A mismatch is
   recorded and ruled, never silently accepted (AM-08).""")

edit("step10 record all four (F106)",
     "10. Record the whole comparison in `docs/project/VERIFICATION-LOG.md`.",
     """10. Record the whole comparison in `docs/project/VERIFICATION-LOG.md`: **all four host-state
    rows, each with the step at which it was read**, so a later reader can tell a deferred
    reading from a missing one. Gate 05's criterion is section 4 - every row read and compared,
    each comparison recorded, a mismatch ruled rather than accepted. A rebuild that reproduces
    the Python environment and skips section 1 has not tested the thing this file exists for.""")


def main():
    if not ENV.exists():
        print("FATAL: run from the repository root")
        return 1
    body = ENV.read_text(encoding="utf-8")
    problems, applied = [], []
    for e in EDITS:
        if e["new"] in body:
            problems.append("%s: ALREADY APPLIED" % e["id"])
            continue
        n = body.count(e["old"])
        if n != 1:
            problems.append("%s: target occurs %d times (need exactly 1)" % (e["id"], n))
            continue
        body = body.replace(e["old"], e["new"], 1)
        applied.append(e["id"])
    if problems:
        print("NOTHING WRITTEN. %d of %d failed:\n" % (len(problems), len(EDITS)))
        for pr in problems:
            print("  " + pr)
        return 1
    ENV.write_text(body, encoding="utf-8")
    print("ALL %d EDITS APPLIED\n" % len(applied))
    for a in applied:
        print("  " + a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
