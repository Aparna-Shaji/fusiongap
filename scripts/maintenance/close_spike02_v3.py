#!/usr/bin/env python3
"""
close_spike02_v3.py - SPIKE-02 closeout patch for docs/spike-02.md

v3 adds three things over v2 and changes no content: the nine edits and the
resulting bytes are identical.
  1. RESULT_SHA pre-write guard. The patched bytes are hashed BEFORE any file
     is created; a mismatch refuses with nothing written. This binds this
     script version to this exact outcome: if the edits are ever altered, the
     baseline guard still passes but this one does not.
  2. Directory fsync after the rename, so the new directory entry is durable
     and not merely visible. Failure semantics are explained at that point in
     the code and printed at runtime.
  3. --dry-run, which performs every check and reports the result hash and
     line count WITHOUT writing. A verification step must not be able to
     perform the action it verifies.

Run from the repository root:   python3 close_spike02_v2.py
Or from anywhere:               python3 close_spike02_v2.py /path/to/docs/spike-02.md

Refuses unless the target file's sha256 is exactly the baseline below, and
unless every anchor matches exactly one line. A second run therefore refuses,
because the first run changes the hash.

This script is pure ASCII on purpose: a payload that must survive a paste
carries no character that a chat channel can substitute.
"""
import hashlib
import sys

BASE_SHA   = "a86317da8a4bf3859bd9e435a9b47613ab4c68ecf05c2b94f1a4c82fa5d53ce4"
RESULT_SHA = "b79d54f2466d438df992ad87ede1a4f20202308ebd66aa07cd640d2f7f2ebbed"
DEFAULT_TARGET = "docs/spike-02.md"

# ---------------------------------------------------------------- operations
# ("after", anchor, text)          insert text after the one line matching anchor
# ("repl",  anchor, n, text)       replace n lines starting at the matching line

C1 = """\
| 2026-12-10 | 7.33 | 7.33 | clock start 14:10:26 IST to SITTING 1 STOP GREEN 21:30:25 IST, one sitting. Forward, backward, autograd wrapper, six-shape validation, suite 8/8 green |"""

C2 = """
**Instrument defect found at closeout (F365, 2026-12-11).** Fourteen of the
twenty logged events are stamped `+05:30`. **Six are stamped `+00:00`** - the
`ASSIST` events from 15:42:27 IST onward. Every event up to 15:39:36 IST is
correct; every `ASSIST` event after it is UTC; and the interleaved `HEARTBEAT 2`,
`HEARTBEAT 3`, `HEARTBEAT 4` and `SITTING 1 STOP GREEN` are all correct. So the
background heartbeat kept its pinned zone while the command used to log
assistance events changed at 15:42:27 and was never corrected. What that
command was is `[UNKNOWN]`. The log is append-only and is NOT edited; the defect is
recorded here instead.

**What it does not affect.** `CLOCK START` and `SITTING 1 STOP GREEN` are both
stamped `+05:30`, so the 7.33 h figure is untouched. Every IST value in the
assistance log below was re-derived from the raw offsets at closeout and all six
conversions are correct.

**Why the validator passed it.** `k1_audit.py` rejects a timestamp with no UTC
offset. `+00:00` IS an offset, so all six passed: the check tests the presence of
a zone, not its value. Remedy owed: the validator asserts the offset equals
`+05:30`. Note also that the raw timestamp strings are NOT monotonic while the
instants are, so a plain string-order check would have caught this and a
zone-aware one did not."""

C3 = """\
The heartbeat is written by a background timer, not by the builder, and it does
not pause the clock. Its purpose is to carry a free-space reading once an hour
so that a long stretch with no other event is visibly a worked stretch rather
than missing data.

**The free-space column is two volumes, not one (F365).** Fourteen readings lie
between 70,773,702,656 and 72,021,581,824 bytes and are the Windows C: volume,
whose total capacity is 254,975,930,368 bytes. **The six UTC-stamped events
report between 1,001,448,194,048 and 1,001,448,509,440 bytes - about 933 GiB,
which C: cannot hold - so those six read a different filesystem.** Measured at
closeout: the WSL root filesystem `/` holds 1,081,101,176,832 bytes with
1,001,612,558,336 available, which is within 164,048,896 bytes of the highest
logged value, so **the six readings are `/`, not C:**. The disk risk (RV-30,
F348) therefore gains a
**fourteen-point** intra-session series, not a twenty-point one, and the six
gaps do not look like gaps: they look like readings 900 GB higher. The
`INTERRUPTED` form below requires clock-log evidence of free space below a
threshold at the stopping event; that form needs a single-valued column and does
not yet have one. It was never exercised."""

C4 = """\
**Recorded as ASSISTED (D-83 c, as amended by CR-103 and D-92).** The LOWER
BOUND classification is withdrawn: its stated justification was that a genuinely
unaided K1 would take longer, which is a claim about unmeasured work, and its
stated basis was a three-way decision rule that D-87 had made two-valued the
same day. The bias direction stays visible by naming the supplied material and
the mechanism, with no inequality asserted against an unaided run.
This is a measurement of an **ASSISTED**"""

C5 = """\
`dw_part.sum(dim=0)` (D-85), so this kernel performs no cross-row reduction at"""

C6 = """\
all. **Authorship, stated to what the record establishes (F366, 2026-12-11).**
The computation statements in both kernel bodies were written by the builder
against supplied numbered comments. **Two exceptions are on the record:** the
forward's store index expressions were corrected on instruction (F355), which
this document's own definition of a substantive intervention counts as being
handed a corrected line; and the backward body was written from equations
restated in the same exchange that supplied its skeleton. Beyond those, no
line-level attribution is established, because the assistance log records what
was supplied, not who typed each line. Nine asks"""

C7 = """
**Form 1 was taken.** `H.HH` resolves to **7.33**. This block is preserved as
the pre-registration it was - written before the run and kept unedited, so that
the wording of every possible result was fixed in advance of knowing which one
occurred."""

C8 = """\
distribution has **71** packages installed by name, and **14** locked names are
absent. **F368: 82 - 14 = 68 locked names present, so the 71 includes three
installed packages the lock does not name, and those three are `[UNKNOWN]`.** Of
the 14,"""

C9 = """\
is exactly the information D-87 accepted the loss of; writing it down takes it
back.

### Defect found in the kernel at closeout (F367, CONFIRMED 2026-12-11)

`_k1_fwd` receives one `stride_m` and indexes **X, R, H and OUT** with it.
`k1_fwd_only` validates the inputs - `r.stride(0) == x.stride(0)`, and
`stride(1) == 1` on both - then creates `h = torch.empty_like(x)` and
`out = torch.empty_like(x)` and passes `x.stride(0)`. **`torch.empty_like`
preserves input strides only for an input that is non-overlapping AND dense.**
Measured on this machine's torch 2.15.0: a column slice of shape `(4, 8)` with
stride `(16, 1)` returns an `empty_like` whose stride is `(8, 1)`. For such an
input the kernel reads X and R correctly and writes H and OUT at the wrong
offsets.

**The suite cannot see it.** Every test shape is `torch.randn(M, N)`, which is
contiguous, so all four row strides equal `N`. This is F355's class one level up
- one expression standing for several quantities, verified only on the subset
that happens to agree - and it shows F355's remedy to be partial: its assert
covers the column stride, not the row-stride equality between inputs and
outputs.

**No code change is made here.** The kernel is thrown away at stage 17 (D-75)
and this record is closed as measured. **Stage 17 carries the obligation:** a
contiguity contract over every tensor the kernel indexes, rather than a single
stride parameter, with at least one test on a non-contiguous input."""

OPS = [
    ("after", "| 2026-12-09 | 0.0 | 0.0 |", C1),
    ("after", "the measurement recording the measurement.", C2),
    ("repl",  "The heartbeat is written by a background timer, not by the builder", 5, C3),
    ("repl",  "**Recorded as a LOWER BOUND (D-83 c).**", 1, C4),
    ("repl",  "`torch.sum(dim=0)` (D-85), so this kernel performs no cross-row", 1, C5),
    ("repl",  "all. **Every computation line in", 1, C6),
    ("after", "   error. Two sittings maximum.", C7),
    ("repl",  "distribution has **71** installed by name, with **14** locked names absent,", 2, C8),
    ("repl",  "is exactly the information D-87 accepted the loss of", 2, C9),
]


def fail(msg):
    print("REFUSED: " + msg)
    sys.exit(1)


def main():
    dry = "--dry-run" in sys.argv[1:]
    paths = [a for a in sys.argv[1:] if not a.startswith("--")]
    target = paths[0] if paths else DEFAULT_TARGET
    if dry:
        print("MODE          : --dry-run, nothing will be written")
    try:
        raw = open(target, "rb").read()
    except OSError as e:
        fail("cannot read %s (%s)" % (target, e))

    got = hashlib.sha256(raw).hexdigest()
    print("target        : %s" % target)
    print("baseline sha  : %s" % BASE_SHA)
    print("file sha      : %s" % got)
    if got != BASE_SHA:
        fail("the file is not the baseline this patch was derived against. "
             "If it has already been patched, this is the expected refusal.")
    print("baseline MATCHES")

    text = raw.decode("utf-8")
    if not text.endswith("\n"):
        fail("the baseline ends without a newline; this patch assumes one")
    lines = text[:-1].split("\n")
    print("baseline lines: %d" % len(lines))

    for op in OPS:
        kind, anchor = op[0], op[1]
        hits = [i for i, ln in enumerate(lines) if anchor in ln]
        if len(hits) != 1:
            fail("anchor matched %d lines, want exactly 1: %r" % (len(hits), anchor))
        i = hits[0]
        if kind == "after":
            new = op[2].split("\n")
            lines[i + 1:i + 1] = new
            print("  OK  insert %2d line(s) after  %r" % (len(new), anchor[:48]))
        else:
            n, new = op[2], op[3].split("\n")
            if i + n > len(lines):
                fail("replace runs past end of file at anchor %r" % anchor)
            lines[i:i + n] = new
            print("  OK  replace %d with %2d line(s) at  %r" % (n, len(new), anchor[:48]))

    out = ("\n".join(lines) + "\n").encode("utf-8")
    out_sha = hashlib.sha256(out).hexdigest()
    print("expected result sha: %s" % RESULT_SHA)
    print("computed result sha: %s" % out_sha)
    if out_sha != RESULT_SHA:
        fail("the patched content does not hash to the expected result. "
             "NOTHING WAS WRITTEN and no temporary file was created. This means "
             "the edits in this script differ from the ones that were audited.")
    print("result hash MATCHES the audited value")

    if dry:
        print("dry run        : no file created, no file replaced")
        print("would write    : %s" % target)
        print("result lines   : %d" % len(lines))
        print("result bytes   : %d" % len(out))
        return

    # Atomic replace: write a sibling temp file, fsync it, copy the target's
    # mode onto it, then rename over the target. A crash cannot leave a
    # half-written governance file. No backup is written into the repository,
    # because that would add an untracked file immediately before a commit
    # whose porcelain count is checked.
    import os
    import tempfile
    d = os.path.dirname(os.path.abspath(target)) or "."
    mode = os.stat(target).st_mode & 0o7777
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".spike02-closeout-", suffix=".tmp")
    renamed = False
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(out)
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp, mode)
        os.replace(tmp, target)
        renamed = True
    except BaseException:
        # Pre-rename failure only: the target is untouched, so remove the
        # temp file. After a successful rename this branch must never delete
        # anything, because the target now holds the correct new content.
        if not renamed:
            try:
                os.unlink(tmp)
            except OSError:
                pass
        raise
    print("written       : %s (atomic rename, mode %04o preserved)" % (target, mode))

    # The rename is now VISIBLE but not necessarily DURABLE: the new directory
    # entry may still be in the page cache. Fsyncing the directory persists it.
    #
    # Failure behaviour, which is the part that matters: if this fsync raises,
    # the rename has ALREADY happened and the target already holds the correct
    # content. Nothing is deleted and nothing is rolled back - doing either
    # would destroy the good result. The only thing left unguaranteed is
    # survival of a power loss or a hard WSL kill in the seconds that follow.
    # The script reports it and exits 3 so the operator cannot miss it; the
    # remedy is to re-run `sync` or simply to commit, which writes the content
    # into git's object store and makes the question moot. Some filesystems do
    # not support directory fsync at all (drvfs under /mnt/c is one), which is
    # why this is reported rather than treated as corruption.
    try:
        dfd = os.open(d, os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
        print("durability    : directory fsynced, rename is on disk")
    except OSError as e:
        print("durability    : DIRECTORY FSYNC FAILED (%s)" % e)
        print("                The file is CORRECT and COMPLETE. Do not revert it.")
        print("                Run `sync`, then commit. Exiting 3 to flag this.")
        print("result sha    : %s" % out_sha)
        print("result lines  : %d" % len(lines))
        sys.exit(3)

    print("result sha    : %s" % hashlib.sha256(out).hexdigest())
    print("result lines  : %d" % len(lines))
    print("result bytes  : %d" % len(out))
    print("non-ASCII in this script: %s" % ("none" if all(ord(c) < 128 for c in open(__file__, encoding="utf-8").read()) else "PRESENT"))


if __name__ == "__main__":
    main()
