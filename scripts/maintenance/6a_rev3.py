#!/usr/bin/env python3
"""
6A revision 3 - guarded edit of docs/project/IMPLEMENTATION-PLAN.md.
Authored 2026-12-06 after the builder's final diff review of revision 2.

WHY THIS EXISTS
  Revision 2's introduction and section 0 each enumerated TWO Basis categories where
  the document uses THREE. Counted from the 26 package tables: judgement 138 rows,
  plan box 15, derived 1 (26F, finding F208) = 154. The introduction also asserted an
  empty `Measured` column for all 158 packages, but section 4's four contingent
  packages have no Basis column and no Measured column at all, so there is no column
  to be empty for 4 of the 158. The document's own line 633 states the partition:
  28 + 51 + 32 + 11 + 32 = 154, and 154 + 4 = 158.

  This script makes exactly two string replacements, both approved verbatim by the
  builder on 2026-12-06. It appends nothing and takes no sections input.

WHAT IT WRITES, AND WHAT IT NEVER DOES
  Exactly ONE file in the repository is modified: docs/project/IMPLEMENTATION-PLAN.md.
  No other repository file is created, changed or removed.

  Three temporary-file artifacts are used. The staging file is created inside the
  repository, in the target's own directory. The two diff-input files and the optional
  R16 preservation copy are created outside the repository, in the system temporary
  directory.
    1. THE STAGING FILE, created by mkstemp in the TARGET'S OWN DIRECTORY as
       `docs/project/.6a_rev3.<random>.tmp`. It holds the candidate bytes, is fsynced
       and verified on disk (R14, R17, R18), and then becomes the target through a
       single os.replace(). It is dot-prefixed, so it is invisible to a plain `ls`,
       and git ignores dotfiles only if configured to - but it never survives: a
       finally: block unlinks it on every path where the replace did not consume it.
       If the run is killed between mkstemp and the replace, this one file can be left
       behind; `ls -a docs/project/` would show it and it is safe to delete.
    2. TWO DIFF-INPUT FILES, created by mkstemp in the SYSTEM TEMP DIRECTORY as
       `.6a3_a.<random>.md` and `.6a3_b.<random>.md`. They exist only so that
       `git diff --no-index` can count and locate the deletions (R10, R11) without
       touching the repository, and a finally: block unlinks both immediately
       afterwards. They are never inside the repository and never become the target.
    3. ONE PRESERVATION COPY, written to the SYSTEM TEMP DIRECTORY as
       `IMPL-PLAN-R16-<timestamp>-<pid>.md`, and ONLY on the R16 failure path. It is
       deliberately NOT deleted: it is the evidence. It is outside the repository so
       that no git command can discard it.

  It runs NO git command that mutates anything - the only git calls are rev-parse,
  status and diff, all read-only. It NEVER stages, commits, pushes, checks out,
  restores, stashes or tags.

HOW IT HANDLES FAILURE
  Every check up to and including R22 runs IN MEMORY, before anything is written: a
  failure there writes nothing at all and the target is untouched.
  R14, R15, R17 and R18 run against the staging file, still before os.replace(): a
  failure there unlinks the staging file and the target is untouched.
  R16 is the ONE path where the target has already been replaced. Its message says so
  plainly, preserves whatever bytes are available outside the repository, and
  deliberately names NO restoring command - `git checkout`, `git restore` and
  `git stash` would each discard the working tree, which in that failure mode is the
  evidence.
  AFTER the replace, NOTHING is allowed to escape as an ordinary traceback. Reading the
  target back and stat-ing it are both wrapped: an OSError there routes into the same
  R16 reporting path, which still states that the target HAS been replaced. A bare
  traceback at that point would leave the builder unable to tell whether the file had
  been written, which is the one question that matters. Where the bytes cannot be read
  at all, the report says plainly that no preservation copy could be made.
  The staging file is unlinked by a finally: block on every exit path.

BASELINE - revision 2's UNCOMMITTED working-tree result
  Revision 2 is deliberately not committed, so HEAD still carries revision 1's blob and
  the working tree carries revision 2's. R5 is therefore INVERTED relative to revision
  2's script: it REQUIRES the target to be modified. That is not a weakening. Revision
  2's R5 tested "clean" only as a proxy for "the content is the reviewed baseline"; here
  R4 tests the content directly by sha256 AND blob AND line count, which is strictly
  stronger than the proxy it replaces. R5 additionally pins the whole status set.

EXCLUSIVE EDITING - REQUIRED WHILE THIS SCRIPT RUNS
  R15 re-reads the target immediately before replacing it, but that is a
  time-of-check to time-of-use check and NOT a cure for a concurrent writer: a process
  that writes between R15's read and the os.replace() will have its change
  overwritten, and os.replace() cannot be made conditional on the destination's
  content. The window is closed by procedure, not by code. Before running:
    - close docs/project/IMPLEMENTATION-PLAN.md in every editor, and make sure no
      editor holds an unsaved buffer for it. VS Code connected to WSL can autosave
      and can run a formatter on save; either would be a concurrent writer.
    - run no git command in this repository concurrently - no checkout, restore,
      stash, pull, rebase, merge or hook-triggering command.
    - run no other script, watcher, formatter or linter over docs/project/.
    - run this from ONE terminal, with the builder present, as the only command.

WHAT THE CONTROLS DO AND DO NOT DO
  R15 NARROWS the exposure window from the whole script runtime to the interval
      between its own read and the os.replace(). Its stat arm additionally catches an
      active writer whose bytes happened to match. It does NOT close the window.
  A write landing INSIDE that window is overwritten and leaves NO TRACE. The file
      afterwards is exactly the expected candidate, so R16 PASSES, and a later
      `git diff` shows only baseline -> candidate. The lost write appears nowhere.
  R16 detects only a divergence present AFTER the replacement - that is, a write that
      landed after the rename, or a failed write. It cannot detect a write the rename
      destroyed.
  The procedural controls above therefore REDUCE THE PROBABILITY that a concurrent
      writer exists at all. They do not detect one and they do not recover from one.

REFUSAL CONDITIONS - any one of these stops the run
  R0  target contains a carriage return, is not valid UTF-8, or does not round-trip
      decode->encode byte-for-byte. Every integrity figure here is computed from RAW
      BYTES, never from decoded text, because Path.read_text() translates line endings
  R1  target missing
  R2  not inside a git work tree
  R3  target's HEAD blob is not revision 1's blob (revision 2 is uncommitted)
  R4  target's working-tree sha256, blob or line count is not revision 2's result
  R5  `git status --porcelain=v1 -uall` is not EXACTLY the three approved entries - no
      additional entry, no missing entry, nothing staged.
      INVERTED from revision 2: the target MUST be modified. A STAGED change refuses,
      because the target's status code must be ' M' and not 'M '. --untracked-files=all
      is mandatory: plain --porcelain COLLAPSES a wholly untracked directory to one
      entry such as '?? scripts/', which would defeat an entry-by-entry comparison
  R8  either replacement's old text does not occur exactly once
  R9  candidate result's sha256, blob, md5, line count or byte count is not the
      approved one
  R10 git's deletion count is not exactly 3, or the hunk headers disagree
  R11 any deleted line falls outside the approved sections
  R12 any of the TEN protected regions is not byte-identical before and after, or does
      not match its pinned sha256. The tenth region is sections 8 to 13, whose pinned
      hash is the sections file's own sha256, independently verified by the builder
  R13 the 26 stage-total rows changed, or the four named stage totals changed
  R14 the STAGED TEMP FILE does not hash to the expected value (before the replacement;
      the temp file is deleted and the target is never touched)
  R15 the target changed while this script was running (before the replacement; the
      temp file is deleted and the target is never touched)
  R16 post-replacement confirmation failed. This is the ONE case where the target HAS
      been modified. The message says so, preserves a copy OUTSIDE the repository, and
      names no restoring command
  R17 the target's mode could not be re-applied to the staged temp file. mkstemp
      creates 0600 and os.replace() would make that the target's mode silently - git
      tracks only the executable bit, so `git status` would show nothing.
      R17 is checked TWICE: once right after the chmod, and again AFTER R18 has
      restored ownership, because chown() CLEARS setuid/setgid on Linux. The SECOND
      reading is the binding one and is the one printed
  R18 the target's uid/gid could not be re-applied to the staged temp file - chown
      needs CAP_CHOWN for uid, and for gid needs the target gid to be one of the
      caller's supplementary groups. mkstemp takes the PROCESS's gid unless the
      directory is setgid, so running as the file's owner does NOT guarantee the
      original GROUP survives. Checked and refused BEFORE the replacement
  R19 the target carries extended attributes or a POSIX ACL. os.replace() carries
      NEITHER, and this script does not copy them, so it refuses rather than dropping
      them silently. A non-trivial ACL appears as the xattr `system.posix_acl_access`,
      so listxattr detects both
  R20 a finding identifier at or above F207 is mentioned in this script or in the
      candidate but has no row in the findings table. Carried over from revision 2,
      where it was F235's structural remedy. NO EXEMPTION LIST EXISTS: this script
      deliberately mentions no finding identifier that lacks a row in the target
  R21 the numeric token sequence differs anywhere other than the single approved
      exception - index 6, '158' -> '154' - or that exception is not exactly that.
      2516 tokens before and after. This is the direct guard on the builder's
      constraint that no hour, allocation, total or percentage may move
  R22 any of the 24 findings rows changed

RUN
  This script must live OUTSIDE the work tree, or R5's three-entry test refuses the run
  because git reports the script itself as a fourth untracked entry.

  cp <this file> /tmp/6a_rev3.py
  cd <repo root>
  python3 /tmp/6a_rev3.py
"""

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

# --- baseline: revision 2's UNCOMMITTED working-tree result -----------------
EXPECTED_HEAD_BLOB = "d214b1a4257fb4e7fbd027ed9ea108f5ad45a7e7"
EXPECTED_BEFORE_SHA256 = "d3e0ad5e8d6d95150eb19dbdafe499842df82fccae236d79642046590bb81385"
EXPECTED_BEFORE_BLOB = "e57f900a8b5d8f9decb82907c793e3590a941855"
EXPECTED_BEFORE_LINES = 944

# --- approved result --------------------------------------------------------
EXPECTED_AFTER_SHA256 = "0cb4f1d1f20feb0b31df629bff0dae716670ca47959999d64e428f5c92548a48"
EXPECTED_AFTER_BLOB = "07d45e6b4b0bbc49f3894d749d8313769b8121f7"
EXPECTED_AFTER_MD5 = "3b607795de31befd171b1eea02592464"
EXPECTED_AFTER_LINES = 944
EXPECTED_AFTER_BYTES = 99459

EXPECTED_DELETIONS = 3
APPROVED_DELETION_SECTIONS = {"(preamble)", "0"}

# R5 - the exact status set. Note the leading space in ' M': unstaged. A staged
# change renders as 'M ' and refuses.
# EXACTLY these three entries, and nothing else. There is no allowance for any further
# entry, including this script's own: it is run from OUTSIDE the work tree, as
# `python3 /tmp/6a_rev3.py` from the repository root, so git never sees it.
# The first entry's leading space is significant and is not a typo: porcelain v1 puts
# the index state in column 1 and the work-tree state in column 2, so ' M' is an
# UNSTAGED modification and 'M ' is a STAGED one. A staged target therefore refuses.
EXPECTED_STATUS = {
    " M docs/project/IMPLEMENTATION-PLAN.md",
    "?? scripts/maintenance/6a_rev2.py",
    "?? scripts/maintenance/6a_rev2_sections.md",
}

# R21 - the one approved numeric change, and the pinned after-sequence.
APPROVED_NUMERIC_INDEX = 6
APPROVED_NUMERIC_FROM = "158"
APPROVED_NUMERIC_TO = "154"
EXPECTED_NUMERIC_COUNT = 2516
EXPECTED_NUMERIC_AFTER_SHA256 = \
    "723abe0b20e8da5cfac884307ceb76f31805a5e6e7e343a478a0d601b33866f2"

# R13 / R22 - pinned row sets.
EXPECTED_TOTALS_SHA256 = "559e4f2a1780f75ac55c241f7bc33038f3431dffe202254fb524f134c1c8014d"
EXPECTED_TOTALS_ROWS = 26
EXPECTED_FINDINGS_SHA256 = "48c0dc307adff722aa9a2f48c86412b8638fb1237e783b30cd0ec1496abe8fc0"
EXPECTED_FINDINGS_ROWS = 24
PROTECTED_TOTALS = ["Stage 17 total", "Stage 18 total", "Stage 21 total", "Stage 22 total"]

# R12 - ten protected regions: every section of the document except the three lines
# being edited. The last region's hash is the sections file's own sha256.
PROTECTED_REGIONS = [
    ("1.1 the 4E band",   r"^### 1\.1", r"^### 1\.2",
     "d07206ebb864b979923bb860c57108ab4876c4115d1bb211554380a775d36659"),
    ("1.2 F199",          r"^### 1\.2", r"^### 1\.3",
     "4adc1992ff42901377aab6d6f17f64eaa288ff72f6ea2c6bec9661ce4d6c85bc"),
    ("1.3 conversion",    r"^### 1\.3", r"^## 2 - Control",
     "dc55e8dbe2573adc126482568d0cc8534b628856f3b6f6dbc78cb269f751d24a"),
    ("2 control C11",     r"^## 2 - Control", r"^## 3 - Work breakdown",
     "a5d2c5a0d33908a786f4e6cae0ea845068b64769c94fddff2a02a2a03cd2e25d"),
    ("3 whole breakdown", r"^## 3 - Work breakdown", r"^## 4 - Contingent",
     "f709ae9ffd8f25b0a8764d63bcdc3ee46904b83325d9b1f125cad5dae883cdf3"),
    ("4 contingent pkgs", r"^## 4 - Contingent", r"^## 5 - Estimate",
     "26cc23b617dfbd56fe666ea3d63dbfcae76d7ff22b1e3ce44a56a2dd5005b4bf"),
    ("5 estimate total",  r"^## 5 - Estimate", r"^## 6 ",
     "4fff71e23370e43b69de31b91e274a851ff0b6a58d796e85b4131fe6a2060b2e"),
    ("6 findings",        r"^## 6 ", r"^## 7 ",
     "8672bc90c74d09597bf1f09f6ecf219d63555d591a8f13579d687776b52f825b"),
    ("7 what 6A owes",    r"^## 7 ", r"^## 8 - ",
     "4ad1e307887d69c55b7d3451a02ca85140d16cb46e241e9cdc90a5cc556b0230"),
    ("8-13 appended",     r"^## 8 - ", None,
     "1816fb9b95681c933dbfceda6cbc9e5ff1b547c06678a8c30537130e329d23a6"),
]

# ---------------------------------------------------------------- replacements
# Both approved verbatim by the builder, 2026-12-06. The wording of the two
# sentences is deliberately ALIGNED on the three Basis labels as they literally
# appear in the 154 package rows: `plan box`, `judgement`, `derived`.
EDITS = [
    (
        "E1 introduction - three Basis categories, and 154 not 158",
        "this file is a plan box or engineering judgement; the `Measured` column is empty on all\n"
        "158 packages.",
        "this file is a plan box, a judgement or a derived residual; the `Measured` column is empty on all\n"
        "154 packages that have one.",
    ),
    (
        "E2 section 0 - three Basis categories, wording aligned with E1",
        "is a plan box or an engineering-judgement estimate, labelled as such. The `Measured`",
        "is a plan box, a judgement or a derived residual, labelled as such. The `Measured`",
    ),
]


# ------------------------------------------------------------------- helpers
def fail(code, msg):
    print("\nREFUSED [%s]: %s" % (code, msg), file=sys.stderr)
    print("Nothing was written by this script. The target is as this script found it.",
          file=sys.stderr)
    sys.exit(1)


def sh(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout.strip()


def git_status_lines():
    """`git status --porcelain=v1 -uall`, split WITHOUT stripping leading whitespace.

    This must not go through sh(). Porcelain v1 encodes the index state in column 1 and
    the work-tree state in column 2, so an unstaged modification is ' M path' with a
    LEADING SPACE. A .strip() on the output removes that space from the first line, and
    the entry then reads 'M path' - which is the code for a STAGED modification. The
    first version of this script did exactly that and refused a legitimate state while
    reporting a staged change that did not exist. Only the trailing newline is removed,
    and each line is kept verbatim."""
    out = subprocess.run(["git", "status", "--porcelain=v1", "-uall"],
                         check=True, capture_output=True, text=True).stdout
    return [l for l in out.rstrip("\n").split("\n") if l != ""]


def blob_of_bytes(data):
    """git's blob hash, computed from the RAW BYTES. Never from decoded text."""
    h = hashlib.sha1()
    h.update(b"blob %d\0" % len(data))
    h.update(data)
    return h.hexdigest()


def sha256_of_bytes(data):
    return hashlib.sha256(data).hexdigest()


def read_and_check_bytes(path, code):
    """R0. Read raw bytes, refuse on any CR, decode strictly, assert round-trip."""
    data = path.read_bytes()
    if b"\r" in data:
        fail(code, "%s contains %d carriage return(s). This document is LF-only.\n"
                   "  Something upstream changed its line endings. Refusing rather than\n"
                   "  normalising, because every hash here is computed from raw bytes."
                   % (path, data.count(b"\r")))
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        fail(code, "%s is not valid UTF-8: %s" % (path, exc))
    if text.encode("utf-8") != data:
        fail(code, "%s does not round-trip decode->encode byte-for-byte" % path)
    return data, text


def fail_after_replace(reason, data, detail_lines=()):
    """The ONE reporting path for any failure AFTER os.replace() has succeeded.

    Used by R16's content/mode/ownership mismatch and by every post-replacement I/O
    failure. Nothing after the replace may escape as an ordinary traceback: a traceback
    would leave the builder unable to tell whether the file had been written, which is
    the one question that matters at that moment. This function therefore always states
    that the target HAS been replaced, never that it was untouched; preserves whatever
    bytes are available OUTSIDE the repository, or says plainly that none could be
    preserved; and names NO restoring command."""
    preserved = None
    preserve_error = None
    if data is not None:
        stamp = time.strftime("%Y%m%dT%H%M%S")
        keep = os.path.join(tempfile.gettempdir(),
                            "IMPL-PLAN-R16-%s-%d.md" % (stamp, os.getpid()))
        try:
            with open(keep, "wb") as kf:
                kf.write(data)
            preserved = keep
        except OSError as exc:
            preserve_error = str(exc)

    e = sys.stderr
    print("\nFAILED [R16]: %s" % reason, file=e)
    for line in detail_lines:
        print("  %s" % line, file=e)
    print("", file=e)
    print("  THE TARGET HAS BEEN REPLACED. Nothing was staged, committed or pushed.", file=e)
    print("  DO NOT run `git checkout`, `git restore`, `git stash` or any other", file=e)
    print("  restoring command yet. Any of them would discard what is now in the", file=e)
    print("  working tree - which, in this failure mode, is the evidence.", file=e)
    print("", file=e)
    if preserved:
        print("  A copy of the file as it stands has been preserved OUTSIDE the", file=e)
        print("  repository at:", file=e)
        print("    %s" % preserved, file=e)
        print("    sha256 %s" % sha256_of_bytes(data), file=e)
    elif data is not None:
        print("  NO preservation copy could be written: %s" % preserve_error, file=e)
        print("  The file's bytes were read successfully but could not be saved, so", file=e)
        print("  copy it out by hand before doing anything else.", file=e)
    else:
        print("  NO preservation copy could be made: the target's bytes could not be", file=e)
        print("  read at all after the replacement. Do not assume the file is absent,", file=e)
        print("  intact or corrupt - establish which, with step 4 below, first.", file=e)
    print("", file=e)
    print("  Do this, in order, and bring all of it to the review:", file=e)
    print("    1. git diff -- %s | head -200" % TARGET, file=e)
    print("    2. git hash-object %s" % TARGET, file=e)
    print("    3. git status --porcelain=v1 -uall", file=e)
    print("    4. ls -la %s" % TARGET.parent, file=e)
    print("  Recovery is decided after investigation, not before it.", file=e)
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
    """The region from start_pat up to end_pat, or to end of file when end_pat is None."""
    s = e = None
    for i, line in enumerate(lines):
        if s is None and re.match(start_pat, line):
            s = i
        elif s is not None and end_pat is not None and re.match(end_pat, line):
            e = i
            break
    if s is None:
        return None
    if end_pat is not None and e is None:
        return None
    return "\n".join(lines[s:(e if e is not None else len(lines))])


def numeric_tokens(text):
    """Every number in the document, in order. R21's instrument."""
    return re.findall(r"\d+\.\d+|\d+", text)


def totals_rows(lines):
    return [l for l in lines if "total**" in l]


def findings_rows(lines):
    return [l for l in lines if re.match(r"^\| F\d+ \|", l)]


# ---------------------------------------------------------------------- main
def main():
    # R1
    if not TARGET.exists():
        fail("R1", "target not found: %s (run from the repository root)" % TARGET)

    # R2
    try:
        sh("git", "rev-parse", "--is-inside-work-tree")
    except Exception:
        fail("R2", "not inside a git work tree")

    original_bytes, original = read_and_check_bytes(TARGET, "R0")
    wt_blob = blob_of_bytes(original_bytes)
    wt_sha = sha256_of_bytes(original_bytes)
    lines_before = original_bytes.count(b"\n")

    st0 = os.stat(TARGET)
    orig_mode = stat.S_IMODE(st0.st_mode)
    orig_uid, orig_gid = st0.st_uid, st0.st_gid
    orig_ident = (st0.st_ino, st0.st_mtime_ns, st0.st_size)

    # R19 - extended attributes and POSIX ACLs. os.replace() installs the temp file's
    # inode, so NEITHER is carried over.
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
    print("  working-tree sha256 : %s" % wt_sha)
    print("  working-tree blob   : %s" % wt_blob)
    print("  lines               : %d" % lines_before)
    print("  mode                : %04o  (captured; re-applied and verified twice)" % orig_mode)
    print("  uid:gid             : %d:%d  (captured; re-applied and verified)" % (orig_uid, orig_gid))
    print("  xattrs / ACLs       : none  (listxattr returned an empty list)")

    # R3 - HEAD still carries revision 1, because revision 2 is uncommitted.
    try:
        head_blob = sh("git", "rev-parse", "HEAD:%s" % TARGET)
    except Exception:
        fail("R3", "target is not tracked at HEAD")
    print("  HEAD blob           : %s  (revision 1 - revision 2 is uncommitted)" % head_blob)
    if head_blob != EXPECTED_HEAD_BLOB:
        fail("R3", "HEAD blob %s is not revision 1's %s.\n"
                   "  If revision 2 has been committed, this script's baseline no longer\n"
                   "  applies and its R5 inversion is wrong. Stop and re-review."
                   % (head_blob, EXPECTED_HEAD_BLOB))

    # R4 - the working tree must be revision 2's result, checked three ways.
    if wt_sha != EXPECTED_BEFORE_SHA256:
        fail("R4", "working-tree sha256 %s is not revision 2's result %s.\n"
                   "  Either revision 2 was not applied, or something changed the file since."
                   % (wt_sha, EXPECTED_BEFORE_SHA256))
    if wt_blob != EXPECTED_BEFORE_BLOB:
        fail("R4", "working-tree blob %s is not revision 2's %s" % (wt_blob, EXPECTED_BEFORE_BLOB))
    if lines_before != EXPECTED_BEFORE_LINES:
        fail("R4", "line count %d is not revision 2's %d" % (lines_before, EXPECTED_BEFORE_LINES))

    # R5 - INVERTED. --untracked-files=all is mandatory: plain --porcelain collapses a
    # wholly untracked directory to a single entry such as '?? scripts/'.
    status = set(git_status_lines())
    print("GIT STATUS  (--porcelain=v1 -uall)")
    for l in sorted(status):
        print("  %r" % l)
    if status != EXPECTED_STATUS:
        unexpected = sorted(status - EXPECTED_STATUS)
        missing = sorted(EXPECTED_STATUS - status)
        staged = [l for l in sorted(status) if re.match(r"^[MARCD]", l)]
        msg = "the repository is not in the approved pre-edit state.\n"
        if unexpected:
            msg += "  UNEXPECTED entries : %s\n" % unexpected
        if missing:
            msg += "  MISSING entries    : %s\n" % missing
        if staged:
            msg += ("  At least one entry is STAGED (index column is not a space): %s\n"
                    "  Nothing may be staged before this edit. Unstage it and re-run.\n" % staged)
        if any(l.startswith("?? ") and "6a_rev3" in l for l in unexpected):
            msg += ("  This script itself is inside the work tree. Run it from OUTSIDE:\n"
                    "    cp <this file> /tmp/6a_rev3.py && python3 /tmp/6a_rev3.py\n")
        msg += ("  Required, exactly these three and nothing else:\n    %s"
                % "\n    ".join(repr(x) for x in sorted(EXPECTED_STATUS)))
        fail("R5", msg)
    print("  matches the approved three-entry set exactly")

    # R8 - apply both edits in memory.
    print("EDITS")
    text = original
    for label, old, new in EDITS:
        n = text.count(old)
        if n != 1:
            fail("R8", "edit '%s' matched %d times, expected exactly 1.\n"
                       "  %s" % (label, n,
                                 "The anchor text is absent - the file is not what was reviewed."
                                 if n == 0 else
                                 "The anchor text is duplicated - a replacement would be ambiguous."))
        text = text.replace(old, new, 1)
        print("  applied %s" % label)

    candidate = text
    candidate_bytes = candidate.encode("utf-8")

    # R9 - every figure from the bytes that will actually be written.
    cand_sha = sha256_of_bytes(candidate_bytes)
    cand_blob = blob_of_bytes(candidate_bytes)
    cand_md5 = hashlib.md5(candidate_bytes).hexdigest()
    cand_lines = candidate_bytes.count(b"\n")
    print("CANDIDATE")
    print("  sha256              : %s" % cand_sha)
    print("  blob                : %s" % cand_blob)
    print("  md5                 : %s" % cand_md5)
    print("  lines               : %d" % cand_lines)
    print("  bytes               : %d" % len(candidate_bytes))
    if cand_sha != EXPECTED_AFTER_SHA256:
        fail("R9", "candidate sha256 %s is not the approved %s" % (cand_sha, EXPECTED_AFTER_SHA256))
    if cand_blob != EXPECTED_AFTER_BLOB:
        fail("R9", "candidate blob %s is not the approved %s" % (cand_blob, EXPECTED_AFTER_BLOB))
    if cand_md5 != EXPECTED_AFTER_MD5:
        fail("R9", "candidate md5 %s is not the approved %s" % (cand_md5, EXPECTED_AFTER_MD5))
    if cand_lines != EXPECTED_AFTER_LINES:
        fail("R9", "candidate line count %d is not the approved %d" % (cand_lines, EXPECTED_AFTER_LINES))
    if len(candidate_bytes) != EXPECTED_AFTER_BYTES:
        fail("R9", "candidate byte count %d is not the approved %d"
                   % (len(candidate_bytes), EXPECTED_AFTER_BYTES))

    ob = original.split("\n")
    ca = candidate.split("\n")
    smap = section_map(ob)

    # R10 / R11 - deletions, counted and located BY GIT ITSELF. The count comes from
    # --numstat, which is git's own figure and involves no pattern matching, and the
    # LOCATIONS come from the hunk headers rather than from a regex on the line
    # bodies, so a deleted BLANK line cannot hide. Revision 2's finding F234 was
    # exactly that failure: `grep -c '^-[^-]'` needs a non-dash character after the
    # '-' and cannot match a deleted empty line.
    da = db = None
    try:
        fd_a, pa = tempfile.mkstemp(prefix=".6a3_a.", suffix=".md")
        os.write(fd_a, original_bytes)
        os.close(fd_a)
        fd_b, pb = tempfile.mkstemp(prefix=".6a3_b.", suffix=".md")
        os.write(fd_b, candidate_bytes)
        os.close(fd_b)
        da, db = pa, pb
        ns = subprocess.run(["git", "diff", "--no-index", "--numstat", "--", da, db],
                            capture_output=True, text=True).stdout.strip().split("\t")
        git_added, git_deletions = int(ns[0]), int(ns[1])
        raw = subprocess.run(["git", "diff", "--no-index", "-U0", "--", da, db],
                             capture_output=True, text=True).stdout.split("\n")
    finally:
        for p in (da, db):
            if p and os.path.exists(p):
                os.unlink(p)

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

    print("DELETIONS  %d  (git --numstat: %d added, %d deleted)"
          % (len(deleted), git_added, git_deletions))
    for ln, sec, body in deleted:
        print("  line %-4d section %-11s %s" % (ln, sec, body[:60] if body else "(blank line)"))
    if git_deletions != EXPECTED_DELETIONS:
        fail("R10", "git's deletion count %d is not the approved %d"
                    % (git_deletions, EXPECTED_DELETIONS))
    if len(deleted) != EXPECTED_DELETIONS:
        fail("R10", "hunk-header deletion count %d is not the approved %d"
                    % (len(deleted), EXPECTED_DELETIONS))
    bad = [(ln, sec) for ln, sec, _ in deleted if sec not in APPROVED_DELETION_SECTIONS]
    if bad:
        fail("R11", "deleted lines outside the approved sections: %s" % bad)
    print("  all deletions are inside %s" % sorted(APPROVED_DELETION_SECTIONS))

    # R21 - the numeric guard. This is the direct test of the builder's constraint that
    # no hour, allocation, total or percentage may move. It is not a sample: it is every
    # number in the document, in order.
    n_before = numeric_tokens(original)
    n_after = numeric_tokens(candidate)
    print("NUMERIC TOKENS")
    print("  before / after      : %d / %d" % (len(n_before), len(n_after)))
    if len(n_before) != EXPECTED_NUMERIC_COUNT:
        fail("R21", "the baseline holds %d numeric tokens, not the reviewed %d"
                    % (len(n_before), EXPECTED_NUMERIC_COUNT))
    if len(n_after) != EXPECTED_NUMERIC_COUNT:
        fail("R21", "the candidate holds %d numeric tokens, not the reviewed %d.\n"
                    "  A number was added or removed, which no approved edit does."
                    % (len(n_after), EXPECTED_NUMERIC_COUNT))
    diffs = [(i, a, b) for i, (a, b) in enumerate(zip(n_before, n_after)) if a != b]
    for i, a, b in diffs:
        print("  index %-5d          : %r -> %r" % (i, a, b))
    if len(diffs) != 1:
        fail("R21", "%d numeric tokens differ; exactly 1 is approved.\n"
                    "  differing: %s\n"
                    "  The only approved numeric change is index %d, %r -> %r."
                    % (len(diffs), diffs[:12], APPROVED_NUMERIC_INDEX,
                       APPROVED_NUMERIC_FROM, APPROVED_NUMERIC_TO))
    i, a, b = diffs[0]
    if (i, a, b) != (APPROVED_NUMERIC_INDEX, APPROVED_NUMERIC_FROM, APPROVED_NUMERIC_TO):
        fail("R21", "the single numeric change is index %d, %r -> %r, but the approved\n"
                    "  change is index %d, %r -> %r."
                    % (i, a, b, APPROVED_NUMERIC_INDEX,
                       APPROVED_NUMERIC_FROM, APPROVED_NUMERIC_TO))
    after_seq_sha = sha256_of_bytes(",".join(n_after).encode("utf-8"))
    if after_seq_sha != EXPECTED_NUMERIC_AFTER_SHA256:
        fail("R21", "the resulting numeric sequence hashes to %s, not the approved %s"
                    % (after_seq_sha, EXPECTED_NUMERIC_AFTER_SHA256))
    print("  sequence sha256     : %s  (approved)" % after_seq_sha)

    # R22 - findings rows byte-identical.
    fr_b, fr_a = findings_rows(ob), findings_rows(ca)
    fr_sha = sha256_of_bytes("\n".join(fr_a).encode("utf-8"))
    print("FINDINGS ROWS  %d before, %d after" % (len(fr_b), len(fr_a)))
    if len(fr_a) != EXPECTED_FINDINGS_ROWS:
        fail("R22", "the candidate holds %d findings rows, not the reviewed %d"
                    % (len(fr_a), EXPECTED_FINDINGS_ROWS))
    if fr_b != fr_a:
        changed = [x for x in fr_a if x not in fr_b]
        fail("R22", "a findings row changed. First difference:\n  %s" % (changed[:1] or "(order)"))
    if fr_sha != EXPECTED_FINDINGS_SHA256:
        fail("R22", "the findings rows hash to %s, not the approved %s"
                    % (fr_sha, EXPECTED_FINDINGS_SHA256))
    print("  byte-identical, sha256 %s" % fr_sha)

    # R12 - ten protected regions: byte-identical before and after, AND equal to the
    # pinned hash. The pin is the stronger half: identical-but-both-wrong would pass a
    # before/after comparison alone.
    print("PROTECTED REGIONS")
    for name, s_pat, e_pat, pin in PROTECTED_REGIONS:
        rb = grab(ob, s_pat, e_pat)
        ra = grab(ca, s_pat, e_pat)
        if rb is None or ra is None:
            fail("R12", "protected region '%s' could not be located" % name)
        hb = sha256_of_bytes(rb.encode("utf-8"))
        ha = sha256_of_bytes(ra.encode("utf-8"))
        state = "identical" if hb == ha else "CHANGED"
        print("  %-19s %s  %s" % (name, hb[:16], state))
        if hb != ha:
            fail("R12", "protected region '%s' is not byte-identical" % name)
        if hb != pin:
            fail("R12", "protected region '%s' hashes to %s, not the pinned %s.\n"
                        "  The region is unchanged by this edit but was already not the\n"
                        "  reviewed content." % (name, hb, pin))
    print("  all ten identical and equal to their pinned hashes")

    # R13 - stage totals.
    tr_b, tr_a = totals_rows(ob), totals_rows(ca)
    tr_sha = sha256_of_bytes("\n".join(tr_a).encode("utf-8"))
    print("STAGE TOTAL ROWS  %d before, %d after" % (len(tr_b), len(tr_a)))
    if len(tr_a) != EXPECTED_TOTALS_ROWS:
        fail("R13", "the candidate holds %d stage-total rows, not the reviewed %d"
                    % (len(tr_a), EXPECTED_TOTALS_ROWS))
    if tr_b != tr_a:
        fail("R13", "a stage-total row changed")
    if tr_sha != EXPECTED_TOTALS_SHA256:
        fail("R13", "the stage-total rows hash to %s, not the approved %s"
                    % (tr_sha, EXPECTED_TOTALS_SHA256))
    for pat in PROTECTED_TOTALS:
        rb = [l for l in ob if pat in l]
        ra = [l for l in ca if pat in l]
        if rb != ra or not ra:
            fail("R13", "stage total row '%s' changed or is missing" % pat)
        print("  %s" % ra[0].strip())

    # R20 - every finding identifier at or above F207 mentioned in this script or in
    # the candidate must have a row in the findings table. Carried over from revision
    # 2, where it was F235's structural remedy. There is NO exemption list: this
    # script deliberately mentions no finding identifier that lacks a row in the
    # target. The F207 threshold also sidesteps the namespace collision with the
    # brief's section 22 FACT items F2 through F11, which are not findings.
    mentioned = set()
    for blob_text in (Path(__file__).read_text(encoding="utf-8"), candidate):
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

    # ---- every in-memory check passed. Write to a temp file in the same directory,
    # ---- verify the TEMP FILE ON DISK, and only then atomically replace the target.
    fd, tmp = tempfile.mkstemp(dir=str(TARGET.parent), prefix=".6a_rev3.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(candidate_bytes)
            fh.flush()
            os.fsync(fh.fileno())

        # R17, first check. mkstemp creates the temp file 0600. Left alone,
        # os.replace() would make that the target's mode, silently: git tracks only the
        # executable bit, so `git status` would show NOTHING for 0644 -> 0600.
        os.chmod(tmp, orig_mode)
        staged_mode = stat.S_IMODE(os.stat(tmp).st_mode)
        if staged_mode != orig_mode:
            os.unlink(tmp)
            fail("R17", "the staged temp file's mode is %04o, not the target's %04o.\n"
                        "  The temp file has been deleted and the target was never touched."
                        % (staged_mode, orig_mode))

        # R18 - ownership. os.replace() installs the temp file's inode, so the new file
        # carries the TEMP FILE's uid and gid. mkstemp uses the process's effective uid,
        # and its gid comes from the process unless the directory has the setgid bit -
        # so running as the file's owner does NOT guarantee the original GROUP survives.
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

        # R17 AGAIN, and this is the binding check - chown() CLEARS the setuid and
        # setgid bits on Linux. So the R17 verification above, which ran BEFORE R18's
        # chown, does not guarantee the mode the file will actually carry into
        # os.replace(). The mode is therefore re-applied and re-verified AFTER
        # ownership is settled, and it is this second reading that is printed and that
        # binds. Both checks are kept: the first catches a chmod that cannot take
        # effect at all, the second catches a mode silently cleared by the chown.
        os.chmod(tmp, orig_mode)
        staged_mode = stat.S_IMODE(os.stat(tmp).st_mode)
        if staged_mode != orig_mode:
            os.unlink(tmp)
            fail("R17", "after restoring ownership the staged temp file's mode is %04o, not\n"
                        "  the target's %04o. chown() clears setuid/setgid on Linux and the mode\n"
                        "  could not be re-applied.\n"
                        "  The temp file has been deleted and the target was never touched."
                        % (staged_mode, orig_mode))

        # R14 - verify the temp file by its RAW BYTES as they landed on disk. Opened
        # "wb" and read with read_bytes(), so no newline translation is possible in
        # either direction. Catches a short write or a truncated flush.
        staged_bytes = Path(tmp).read_bytes()
        s_sha = sha256_of_bytes(staged_bytes)
        s_blob = blob_of_bytes(staged_bytes)
        s_lines = staged_bytes.count(b"\n")
        print("STAGED TEMP FILE (verified before any replacement)")
        print("  path                : %s" % tmp)
        print("  sha256              : %s" % s_sha)
        print("  blob                : %s" % s_blob)
        print("  lines               : %d" % s_lines)
        print("  mode                : %04o  (binding second reading, after chown)" % staged_mode)
        print("  uid:gid             : %d:%d" % (ts.st_uid, ts.st_gid))
        if (s_sha, s_blob, s_lines) != (
            EXPECTED_AFTER_SHA256, EXPECTED_AFTER_BLOB, EXPECTED_AFTER_LINES
        ):
            os.unlink(tmp)
            fail("R14", "the staged temp file does not match the approved result.\n"
                        "  expected sha256 %s\n  staged   sha256 %s\n"
                        "  The temp file has been deleted and the target was never touched."
                        % (EXPECTED_AFTER_SHA256, s_sha))

        # R15 - re-read the target immediately before the replacement, by content AND
        # by stat identity (inode, mtime, size). The stat arm catches an active writer
        # that the content check alone would miss: an editor saving a buffer whose bytes
        # happen to be identical changes mtime without changing the blob, and that is
        # evidence a writer is live in this directory right now.
        #
        # WHAT R15 CANNOT DO. It cannot close the race. A write landing between this
        # check and the os.replace() below is overwritten, and os.replace() cannot be
        # made conditional on the destination's content on any filesystem this project
        # uses. Such a write leaves NO trace: the file afterwards is exactly the
        # expected candidate, so R16 PASSES, and a later `git diff` shows only
        # baseline -> candidate. See WHAT THE CONTROLS DO AND DO NOT DO above.
        pre_bytes = TARGET.read_bytes()
        st1 = os.stat(TARGET)
        pre_ident = (st1.st_ino, st1.st_mtime_ns, st1.st_size)
        if sha256_of_bytes(pre_bytes) != EXPECTED_BEFORE_SHA256:
            os.unlink(tmp)
            fail("R15", "the target's CONTENT changed while this script was running; it is no\n"
                        "  longer revision 2's result. The temp file has been deleted and this\n"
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
    # failure message must NOT claim otherwise, and must name no restoring command.
    # Both reads are wrapped: after the replace, an OSError must not escape as an
    # ordinary traceback, because a traceback would leave it unclear whether the file
    # had been written. Both route into fail_after_replace, which always says it was.
    final_bytes = None
    try:
        final_bytes = TARGET.read_bytes()
    except OSError as exc:
        fail_after_replace(
            "the target was replaced, but it could NOT BE READ BACK.",
            None,
            ["the replacement itself returned success, so the new content is in place",
             "unless something removed or locked the file immediately afterwards",
             "read error: %s" % exc,
             "expected sha256 %s" % EXPECTED_AFTER_SHA256])
    f_sha = sha256_of_bytes(final_bytes)
    f_blob = blob_of_bytes(final_bytes)
    f_lines = final_bytes.count(b"\n")
    try:
        fst = os.stat(TARGET)
    except OSError as exc:
        fail_after_replace(
            "the target was replaced and read back, but its STAT INFORMATION could not "
            "be obtained.",
            final_bytes,
            ["content sha256 %s" % f_sha,
             "content %s the approved result"
             % ("MATCHES" if f_sha == EXPECTED_AFTER_SHA256 else "DOES NOT MATCH"),
             "mode and ownership are therefore UNVERIFIED",
             "stat error: %s" % exc])
    f_mode = stat.S_IMODE(fst.st_mode)
    f_own = (fst.st_uid, fst.st_gid)
    print("TARGET AFTER REPLACEMENT")
    print("  sha256              : %s" % f_sha)
    print("  blob                : %s" % f_blob)
    print("  lines               : %d" % f_lines)
    print("  mode                : %04o  (captured mode %04o)" % (f_mode, orig_mode))
    print("  uid:gid             : %d:%d  (captured %d:%d)" % (f_own + (orig_uid, orig_gid)))
    if (f_sha, f_blob, f_lines) != (
        EXPECTED_AFTER_SHA256, EXPECTED_AFTER_BLOB, EXPECTED_AFTER_LINES
    ) or f_mode != orig_mode or f_own != (orig_uid, orig_gid):
        fail_after_replace(
            "the target WAS replaced and does not match the approved result.",
            final_bytes,
            ["expected sha256 %s" % EXPECTED_AFTER_SHA256,
             "on disk  sha256 %s" % f_sha,
             "expected blob   %s" % EXPECTED_AFTER_BLOB,
             "on disk  blob   %s" % f_blob,
             "expected lines  %d, on disk %d" % (EXPECTED_AFTER_LINES, f_lines),
             "expected mode   %04o, on disk %04o" % (orig_mode, f_mode),
             "expected owner  %d:%d, on disk %d:%d"
             % (orig_uid, orig_gid, f_own[0], f_own[1])])

    print("\nOK - revision 3 written and verified. Nothing staged, committed or pushed.")


if __name__ == "__main__":
    main()
