#!/usr/bin/env python3
"""
scripts/maintenance/5d_environment_md.py  --  NEW FILE

WHY THIS EXISTS
    The ENVIRONMENT.md pass ruled for 2026-11-29, after the 5D rebuild ran steps
    1-11 on a fresh distribution and produced twelve findings against this file.

    Section 3 is REPLACED WHOLE rather than patched, because five of the twelve
    are one defect -- a step that needs software the procedure installs later or
    never -- and fixing those means reordering the procedure:

        F106  host-state rows demanded before the software three of them need
        F120  both hook types demanded before pre-commit arrives at step 5
        F133  the lock install runs before the shell environment it needs
        F135  the secret scan demanded, with gitleaks installed NOWHERE
        F139  the spikes demanded, with python3-dev installed NOWHERE

    The remaining seven are addressed in place or inside the new section 3:

        F107  the CUDA repository named with no steps to configure it
        F109  step 3's toolkit check read $CUDA_HOME, which step 6 sets
        F112  no step cloned the repository that steps 5-10 reference
        F115  step 1 carried a disk reading that goes stale every session
        F117  row 3 and step 7 said Nsight needs its own install; it does not
        F123  step 5 specified hashes and caching and no network policy
        F124  step 11's F77 test could not run under step 5's cache policy
        F134  section 2 said /tmp is 1.8 GB; measured 2.5 GB after D-34
        F137  step 8's first spike exists only on the unmerged spike/ci branch
        F142  AM-13 implied step 11 reclaims the cache; measured, it reclaims 0

    It also lands two results measured 2026-11-29:

        F77   ANSWERED NEGATIVE. 3,068,910,861 bytes deleted inside the WSL
              filesystem returned ZERO bytes to C:. Three readings over 40 s all
              moved down by kilobytes. Step 11 is therefore DELETED -- a step
              that re-tests a settled question is noise -- and unregistering the
              distribution becomes the only space recovery.
        F121  three paths, two stacks. Build uses /usr/local/cuda-13.2; a
              standalone ldd resolves /usr/local/cuda (the moveable alternatives
              link); inside a torch process the pip stack under .venv wins,
              because torch maps it first and both expose soname .so.13.

GUARANTEES
    - Section 3 is located by two markers, each of which must occur exactly once,
      with the start before the end. Every other edit is an exact-substring
      replacement whose anchor must occur exactly once in the ORIGINAL text.
    - Nothing is written unless every anchor and both markers validate.
    - Each edit refuses if its own output is already present (re-run guard).
    - Atomic write via a temp file, with rollback from the in-memory original.
    - The file is re-read from disk afterwards and every replacement re-checked.
    - Counts are computed from the file, not hard-coded (P-34).
    - No git command is run. Nothing is committed or staged.
"""

import os
import re
import sys

ENV = "docs/environment/ENVIRONMENT.md"

S3_START = "## 3 · The rebuild procedure stage 5D follows"
S3_END = "## 4 · What gate 05 checks"

# --------------------------------------------------------------------------
# The replacement for the whole of section 3
# --------------------------------------------------------------------------

SECTION_3 = """## 3 · The rebuild procedure stage 5D follows

Performed on a **fresh Ubuntu 26.04 WSL2 distribution on the same Windows host**. The host state
of section 1 is not reinstalled by this procedure — it is *compared against*, because it belongs
to Windows or to apt, not to the distribution image. **The working environment is never at risk,
so this procedure needs no safe-exit plan and is not time-of-day sensitive.**

**The steps are in dependency order, and that is load-bearing.** The 2026-11-29 run found five
separate instances of one defect in the previous ordering: a step that needed software the
procedure installed later, or never installed at all. Two packages were missing entirely —
`python3-dev`, without which **every GPU arm of this project fails to compile**, and `gitleaks`,
without which the secret-scanning hook refuses every commit. Do not reorder these steps.

### What the 2026-11-29 run measured about disk

**Deleting files inside the WSL filesystem returns NOTHING to `C:`.** Measured: 3,068,910,861
bytes of pip cache deleted, three `df` readings over forty seconds, free space moving **down** by
kilobytes throughout. A WSL2 virtual disk grows on write and does not shrink without compaction
(F77, answered negative). Two consequences:

- **The only space recovery available is unregistering the distribution** (the last step). There
  is no in-place remedy, and any advice that says "delete the cache to free space" is void.
- **Project activity moves `C:` in one direction only.** Upward movements in the dated series —
  including the 7.89 GiB that appeared overnight on 2026-11-28 — are host-side: Windows Update,
  hibernation, shadow copies. RV-30's noise is entirely Windows'.

Numbered lines in this section are **steps and nothing else**, so that a citation like "step 4"
has exactly one referent.

**Read exact bytes, never `-h`.** `df --block-size=1 /mnt/c`. The human-readable form rounds in
ways that hid gigabyte-scale movement earlier in the project.

**The budget, measured and now complete.** 4.8 GiB CUDA toolkit (`du /usr/local/cuda-13.2`) ·
2.4 GiB Nsight (`du /opt/nvidia` — **outside** the toolkit directory, so the footprints add) ·
**5.6 GiB** Python environment (`du .venv`, measured 2026-11-29 with all 82 packages; V26's
5.28 GiB was measured on 72 of them) · 1.378 GiB base rootfs · **2.86 GiB pip cache, which is
permanent for the life of the distribution** (F142). The dated free-space series lives in project
memory, which is its single home — this file does not carry a reading (F115).

### The steps

1. **Install a fresh Ubuntu 26.04.1 LTS WSL2 distribution.** `wsl --install Ubuntu-26.04` creates
   it under that name beside an existing `Ubuntu`, needs no `--name` flag, and does **not** change
   the default distribution — confirmed by `--list --verbose` before and after. Record free space
   on `C:` in exact bytes before and after.

2. **Read the host-state rows of section 1 that can be read before anything is installed, and
   record each with its read point.** Three of the four need software this procedure installs
   later, so they are deferred *explicitly* — a silent deferral is what section 4 forbids.

   **Readable now:**
   - **Row 4 in full** — `cat /mnt/c/Users/*/.wslconfig` for the setting, `free -h` for the
     effect. Verify the effect, never the file. Expect about **4.8Gi** total and **8.0Gi** swap,
     not WSL's 3.5Gi default. The ~200 MiB gap below the nominal 5 GiB is kernel reservation,
     and it reproduces identically on an independent distribution.
   - **Row 1's accompanying host state** — mains AC, Windows plan Balanced, NitroSense Mode AC /
     plan Balance / Fan Auto / CoolBoost off. All Windows-side, so a fresh distribution cannot
     change them. **Evidenced by screenshot, never by transcription** (§5.5 Rule 4).
   - **Row 2's setting** — the NVIDIA Control Panel value is host-side. Screenshot likewise.

   **Deferred, and to which step:** row 3 → step 4 · row 2's effect → step 11 · row 1's ceiling
   → step 12.

3. **Configure NVIDIA's apt repository** (F107). The correct source is the working distribution's
   own apt configuration, **not** NVIDIA's current instructions — those install today's toolkit,
   not the pinned 13.2.2-1. Copy two things across:
   - `/etc/apt/sources.list.d/cuda-wsl-ubuntu-x86_64.list`, one line:
     `deb [signed-by=/usr/share/keyrings/cuda-archive-keyring.gpg] https://developer.download.nvidia.com/compute/cuda/repos/wsl-ubuntu/x86_64/ /`
   - `/usr/share/keyrings/cuda-archive-keyring.gpg`, 1134 bytes.

   Then `sudo apt-get update`. A fresh Ubuntu 26.04 WSL rootfs already has `universe` enabled
   (V29), so no extra component is needed. **Known limitation:** this reproduces *this*
   environment by copying the keyring. The from-scratch path — a stranger obtaining NVIDIA's
   keyring themselves — remains untested and belongs to a later external-validation rung (D-11).

4. **Install every apt prerequisite, by explicit name.** Nothing here comes from
   `requirements.lock`, and two of them were missing from this list until 2026-11-29:

   ```
   sudo apt-get install -y python3 python3-venv python3-dev build-essential g++-15 \\
                           gitleaks=8.16.0-1build2
   sudo apt-get install -y cuda-toolkit-13-2=13.2.2-1
   sudo apt-get clean
   ```

   - **`python3-dev` is not optional.** Without `Python.h` the CUDA extension build fails at
     `torch/extension.h`, and Triton fails compiling its own `driver.c` — so **both** GPU arms of
     this project are dead. Measured on 2026-11-29: all three spikes failed on one missing header
     (F139). The metapackage resolves 3.14.3 while `python3.14-dev` resolves 3.14.4; both land,
     and the check is the header file, not either version string.
   - **`gitleaks` is not optional either.** Without it the pre-commit hook refuses every commit
     with `Executable gitleaks not found` (F135). It **fails closed**, which is the right design
     and was proved on a machine that genuinely lacked the tool. Verify it by the packaging
     database — `dpkg -s gitleaks | grep '^Version:'` — because `gitleaks version` prints
     *version is set by build process* and no version at all (C4-F4).
   - **`g++-15` by explicit name, never the bare `gcc`/`g++` alias** (RV-28): nvcc 13.2
     hard-errors above GCC major 15 and the distribution default is 15.2.0, so there is zero
     headroom. **Installing it does not select it.** `torch.utils.cpp_extension` reads `CXX` for
     C++ translation units and takes `-ccbin` for nvcc from **`CC`** only. Measured 2026-11-29:
     the 4E spike sets `CXX` and never passes `-ccbin`, so nvcc used its default host compiler
     and the build passed because the distribution default happens to match (F138). The stage-15
     build file names `-ccbin /usr/bin/g++-15` explicitly.
   - **The toolkit version is pinned explicitly**, because the wsl-ubuntu repository retains
     older point releases — 13.2.0-1 and 13.2.1-1 sit beside 13.2.2-1 — so a bare install drifts
     the day the candidate moves on.
   - **`apt-get clean`** because apt stages every `.deb` before installing (F78).
   - **Check the toolkit at its LITERAL path**, not through a variable nothing has set yet:
     `test -x /usr/local/cuda-13.2/bin/nvcc`. Step 7 re-checks it *through* `$CUDA_HOME`, which
     tests the binding. Two checks, two claims (F109).
   - **Nsight arrives here, not at a later step.** `cuda-toolkit-13-2` installs all five of row
     3's packages as dependencies, at the exact pinned versions (F117). **So read row 3 now** and
     record step 4 as its read point. Read every line `dpkg -l | grep -i nsight` returns:
     `ubuntu-insights` matches this pattern on its letters alone and is not an Nsight package
     (F27).
   - **`nvcc` is not on `PATH`** after this step, and nothing in section 2 puts it there. Meanwhile
     Windows interop puts CUDA **11.8**'s `nvcc.exe` on `PATH`. ADR-0001's stated pin check, bare
     `nvcc --version`, therefore cannot run here; use the full path (F136).

5. **Clone the repository** (F112). Nothing from step 8 onward can run without it — steps 8, 9,
   11, 12 and 13 all reference repository-relative paths. Clone into the Linux home, **never under
   `/mnt/c`**, where git is slow and permissions are mangled:
   `mkdir -p ~/projects && cd ~/projects && git clone <repo url>`.

   **The clone has no git identity**, because a second WSL distribution has its own home and its
   own `~/.gitconfig` — D-47's global setting does not cross the boundary, and git refuses to
   commit rather than guessing (F119). Step 9 needs a commit, so set a **repository-local**
   identity here and never a global one (D-43).

6. **Create the virtual environment on the pinned interpreter.** Check it with
   **`python3 --version`** and **`.venv/bin/python --version`**, and require that they agree.
   Never check the apt package version: `apt-cache policy python3` reports 3.14.3 while the
   interpreter reports 3.14.4, because `python3` is a metapackage and the binary belongs to
   `python3.14-minimal` (F19, reproduced on the fresh distribution as V30). A pin checked against
   the package can never detect an interpreter change.

7. **Apply the shell environment of section 2 by sourcing it, never executing it, and do it
   BEFORE the next step.** `. scripts/env/setup.sh`.

   **The ordering is the fix for F133.** The working machine carries `TMPDIR` in `~/.bashrc`, so
   every shell has it. A fresh distribution has no such line, and `pip install torch` with
   `TMPDIR` unset fails with *No space left on device* while the disk has hundreds of gigabytes
   free (D-17). The previous ordering ran the install first, in a shell that had never sourced
   this script.

   The script refuses to be executed rather than sourced, because an executed copy exits 0 having
   changed nothing — this project's most-repeated failure mode (D-46). **Four of section 2's six
   pinned variables are absences**, so a script that exports `TMPDIR` and `CUDA_HOME` and stops
   has done a third of the job and looks finished. Then:
   - `test -x "$CUDA_HOME/bin/nvcc"` — this is the **binding** check, F109's second claim.
   - `bash scripts/env/test_setup_contract.sh` — ten assertions, four of which plant a variable
     and prove the script unsets it. All ten passed on the fresh distribution (V27 reproduced).

8. **Install from the hash-pinned lock.** 82 packages, 1152 hashes, resolved from PyPI alone
   (D-45) against `env/measured.txt` so it reproduces what was measured rather than what is
   newest (F62).

   ```
   test ! -d ~/.cache/pip && echo "PRECONDITION OK: no pip cache on this distribution"
   .venv/bin/pip install --require-hashes --resume-retries 20 --retries 10 --timeout 60 \\
                         -r env/requirements.lock
   ```

   - **`--no-cache-dir` is NOT used on a fresh distribution** (CR-15, AM-13). Its stated reason
     was that a rebuild warmed by the old machine's cache is not a fresh rebuild — but a fresh
     distribution's cache is its own and empty, so the distribution boundary already provides
     that isolation, and the explicit emptiness check above *proves* it where the flag merely
     declined to look. The flag remains **required** for a rebuild on a distribution that has
     installed this project before.
   - **The network flags are not optional** (F123). Measured 2026-11-29: the 404.9 MB cuBLAS
     wheel timed out at 16.0 MB and, with no cache and no resumption, every byte was discarded.
     Five wheels exceed 200 MB and torch is 539.2 MB. The step had no completion guarantee.
   - **The transfer is 3,063,595,812 bytes (2.85 GiB) across all 82 packages**, verified by
     matching every file to the lock by sha256 and agreeing with V26's independently computed
     figure to 414 bytes.
   - **PyPI is roughly 11× slower than NVIDIA's CDN from this host.** Measured within one minute
     of each other: 171 kB/s against 1948 kB/s. The sustained average across the whole transfer
     was about 398 kB/s, so a single spot probe understates it by more than twice. Budget 25–90
     minutes and do not predict it from one sample.
   - Hash checking is all-or-nothing across every requirement and transitive dependency (F40), so
     one failure fails the whole install — intended behaviour, not an obstacle. A crash leaves
     **no partial state**: after the 2026-11-29 failure `pip list` held only the venv's own pip.
   - **The cache costs 2.86 GiB permanently**, not transiently — see the disk note above (F142).

9. **Install both pre-commit hook types and prove each one fires** (RV-29, F120). `pre-commit`
   arrives with the lock, so this cannot be done any earlier — which is what the previous
   ordering got wrong.

   ```
   .venv/bin/pre-commit install
   .venv/bin/pre-commit install --hook-type commit-msg
   ```

   `pre-commit install` wires only the pre-commit stage; D-42's commit-message guard needs the
   second command, and without it the most common form of attribution breach goes unchecked
   (F63). **Then prove them, in both directions:** a clean commit must pass all four hooks, and a
   message carrying an attribution trailer must be **refused** with a non-zero exit. A hook that
   fires and passes is weak evidence; §5.5 Rule 2 requires a check shown to fail on the defect it
   guards against. Both halves passed on 2026-11-29.

10. **Verify Nsight rather than install it** (F117). The five packages came in at step 4. Confirm
    they are present *and that the binaries run* — the effect, not the packaging database alone
    (§5.5 Rule 1). `nsys --version` works through an alternatives link. **`ncu` is NOT on `PATH`**:
    the install registers alternatives for `nsys` and `nsys-ui` only, so use the full path,
    `/opt/nvidia/nsight-compute/<version>/ncu`.

11. **Run the committed spikes as smoke tests, in this order, and keep every output:**
    `spikes/4I/` (fp64 `gradcheck`, carrying a planted-wrong control that **must be rejected** —
    a run where everything passes is a failed test) → `spikes/4J/` (`tl.dot` against two derived
    bars) → `spikes/4E/` (the CUDA extension, about 100 s for one translation unit).

    - **`spikes/4G/test_triton_interpret.py` is NOT available** and this step no longer names it.
      It exists only on the `spike/ci` branch, which D-20 deliberately does not merge, so a clone
      of `main` cannot run it (F137). V7's claim was always about the GitHub runner rather than
      this machine. With numpy now installed, a local interpreter test becomes possible for the
      first time and belongs to the stage-16 environment test, not to this procedure.
    - The build prints *There are no g++ version bounds defined for CUDA version 13.2*. That is
      **expected output of every CUDA build in this project**, not a defect (section 5 item 10).
    - **Read exit codes from the right end of a pipe.** `cmd | tee file; echo $?` reports `tee`'s
      status, not the spike's. All three spikes `return 2` on a fatal build failure; use
      `${PIPESTATUS[0]}` (F140).
    - **A build failure is not a device verdict.** `spikes/4J` prints *tl.dot is unusable on this
      device → ADR-0009 cuBLAS branch* whenever nothing compiled, which on 2026-11-29 was a
      missing `Python.h`. One flag, two possible causes, and it picks the one that changes the
      project's architecture (F141). Stage 08's harness must name the exception class and reserve
      a device verdict for a condition only a device can produce.
    - **Then read row 2's effect:** run Nsight Compute against any kernel and observe the refusal.
      `ERR_NVGPUCTRPERM` **is row 2 passing** — the counters are pinned RESTRICTED (D-32) and
      being refused is the pinned behaviour. Profiling *succeeding* is the mismatch.

12. **Run the power sample and compare row 1's ceiling by hand.**
    `.venv/bin/python spikes/4L/sample_power.py rebuild`.

    **Compare by hand and do not read the exit code as the answer.** The script computes D-39's
    invalidity condition — the distinct set of `enforced.power.limit` over the **load window** —
    prints it, and does **not** make a multi-member set a failure, so a run whose ceiling wobbled
    exits 0 with a plausible summary (F81). D-39's rule is that such a run is **invalid, not
    adjusted**. `scripts/env/capture.py` enforces it by construction from 5C; this spike has not
    been given the same three lines.

    The reading must be a single-member set containing **30.00**. Requested, Default and Max
    reading 50.00 W is expected and separate; the 50 W mechanism remains `[UNKNOWN]`.

13. **Record the whole comparison in `docs/project/VERIFICATION-LOG.md`: all four host-state rows,
    each with the step at which it was read**, so a later reader can tell a deferred reading from
    a missing one. Gate 05's criterion is section 4 — every row read and compared, each comparison
    recorded, a mismatch ruled rather than accepted. A rebuild that reproduces the Python
    environment and skips section 1 has not tested the thing this file exists for.

    **Copy every output off the distribution first.** It is the only copy, and the next step
    destroys it.

14. **Unregister the test distribution**, which returns the whole footprint. **This is the only
    space recovery that exists**, because deletions inside the WSL filesystem return nothing
    (F77) — so it is the load-bearing mitigation for RV-30 rather than a tidy-up. RV-30 reads
    session-start values, so a peak inside one session never produces two consecutive low
    readings, but a distribution left registered does.

    Unregistering is **irreversible**: confirm the name against `wsl --list -v` first, take the
    free-space reading afterwards, and do not run it until step 13's outputs are safely off the
    machine.

**A sanitizer run from stage 17 onward disables the caching allocator or it is not a sanitizer
run:** `compute-sanitizer` reported 0 errors on a kernel writing 200 floats out of bounds, and
205 errors once `PYTORCH_NO_CUDA_MEMORY_CACHING=1` was set.

---

"""

# --------------------------------------------------------------------------
# In-place edits outside section 3
# --------------------------------------------------------------------------

EDITS = []


def edit(eid, traces, anchor, replacement):
    EDITS.append(dict(id=eid, traces=traces, anchor=anchor, replacement=replacement))


# ---- Row 3: Nsight is a dependency of the toolkit (F117) -----------------

edit("row3-readhow", "F117",
     "| **Read how** | `dpkg -l \\| grep -i nsight` — **then read every line returned.** "
     "`ubuntu-insights` matches this pattern because `ubuntu-i·nsight·s` contains the letters, "
     "and it is not an Nsight package (F27) |",
     "| **Read how** | `dpkg -l \\| grep -i nsight` — **then read every line returned.** "
     "`ubuntu-insights` matches this pattern because `ubuntu-i·nsight·s` contains the letters, "
     "and it is not an Nsight package (F27). **Readable at section 3 step 4**, not later: all "
     "five arrive as dependencies of `cuda-toolkit-13-2`, at these exact versions — measured on "
     "an independent distribution 2026-11-29 (F117) |")

edit("row3-mismatch", "F117",
     "| **Mismatch means** | These are system-wide apt packages that no `requirements.lock` will "
     "ever mention. A rebuild that installs the locked Python environment and stops has no "
     "profiler at all, and REQ-S13's Nsight Systems half becomes unsatisfiable |",
     "| **Mismatch means** | These are system-wide apt packages that no `requirements.lock` will "
     "ever mention, which is why they are pinned here. **Corrected 2026-11-29 (F117):** the "
     "earlier wording said a rebuild that stops after the Python environment has no profiler at "
     "all. That is false — the CUDA toolkit metapackage brings all five in. What remains true is "
     "that nothing in the lock pins them, so a version drift here is invisible to "
     "`--require-hashes`, and REQ-S13's Nsight Systems half depends on them. **`ncu` is not "
     "placed on `PATH`** by the install; only `nsys` and `nsys-ui` get alternatives |")

# ---- Section 2: the tmpfs is 2.5 GB, not 1.8 (F134) ---------------------

edit("tmpfs-size", "F134",
     "`/tmp` on this distribution is a **1.8 GB tmpfs**. With `TMPDIR` unset, `pip install torch` "
     "fails with \"No space left on device\" while the disk has over 900 GB free (D-17)",
     "`/tmp` on this distribution is a tmpfs sized from the WSL memory allocation — **measured "
     "2.5 GB on 2026-11-29**, not the 1.8 GB recorded here before, because D-34 raised that "
     "allocation to 5 GB on 2026-11-22 and nobody re-read the figure the pin rests on (F134). "
     "With `TMPDIR` unset, `pip install torch` fails with \"No space left on device\" while the "
     "disk has over 900 GB free (D-17). **Section 3 step 7 sources this environment before the "
     "install for that reason**; the previous ordering installed first (F133)")

# ---- Section 5: close item 12, add the new ones --------------------------

OLD_12_TAIL = (
    "and whether deleting the pip cache returns anything to `C:` at all, which step 11 tests "
    "(F77) | 5D |"
)
NEW_12_TAIL = (
    "and **F77 is ANSWERED NEGATIVE on 2026-11-29**: 3,068,910,861 bytes of pip cache deleted "
    "returned **zero** bytes to `C:`, with three readings over forty seconds all moving down by "
    "kilobytes. A WSL2 virtual disk does not shrink without compaction, so unregistering the "
    "distribution is the only space recovery and the old step 11 has been deleted as a test of a "
    "settled question. The dated free-space series lives in project memory, not here (F115) | "
    "5D — CLOSED |\n"
    "| 13 | **The project has two CUDA stacks and the record pins the one that does the least "
    "work** (F121). Build: `nvcc` and `-L/usr/local/cuda-13.2/lib64`, the pinned versioned path. "
    "Standalone `ldd` on the built extension: `/usr/local/cuda/targets/.../lib` — the "
    "`update-alternatives` symlink, in **auto mode**, which would move if another toolkit were "
    "installed. Inside a torch process: `.venv/.../nvidia/cu13/lib/`, because torch maps the pip "
    "stack first and both expose soname `.so.13`. Two components differ — `nvidia-nvjitlink` "
    "13.5.37 against apt's 13.2.86, and `nvidia-cuda-cccl` 13.3.5.0.6 against 13.2.86 — so **a "
    "reproduction from ADR-0001 reproduces the compiler, not the runtime.** All measured "
    "2026-11-29 | ADR-0001 second pass |\n"
    "| 14 | **`nvidia-smi` is deprecating two fields this project's telemetry reads.** Its output "
    "now states that `Driver Version` and `CUDA Version` will be removed in CUDA 14.0, in favour "
    "of `KMD Version` and `CUDA UMD Version`. ADR-0003 and D-31 pin `nvidia-smi` as the source of "
    "every telemetry number, so two field names it depends on have a removal date | 07 · ADR-0003 "
    "|\n"
    "| 15 | **`nvcc` is not on `PATH` after the toolkit install, and Windows interop puts CUDA "
    "11.8's `nvcc.exe` there instead.** ADR-0001's stated pin check is bare `nvcc --version`, "
    "which therefore cannot run on a rebuilt environment. A bare `nvcc` does not resolve to a "
    "`.exe`, so this fails loudly rather than silently using 11.8 — the safe direction, by luck "
    "rather than design (F136) | ADR-0001 second pass |"
)
edit("item-12-and-new", "F77 · F115 · F121 · F136 · nvidia-smi deprecation",
     OLD_12_TAIL, NEW_12_TAIL)


# --------------------------------------------------------------------------
# Machinery
# --------------------------------------------------------------------------

def main():
    root = os.getcwd()
    path = os.path.join(root, ENV)
    if not os.path.isfile(path):
        print(f"FAIL: not found: {ENV}\nRun this from the repository root.", file=sys.stderr)
        return 2

    with open(path, encoding="utf-8") as fh:
        original = fh.read()

    def step_numbers(text):
        """Step numbers at the left margin inside section 3 only, read from the
        document's own numbering. Returns (count, max) so the two can be compared:
        for a contiguous 1..N they are equal, and a mismatch means broken numbering."""
        if S3_START not in text or S3_END not in text:
            return (0, 0)
        sec = text[text.index(S3_START):text.index(S3_END)]
        nums = [int(m) for m in re.findall(r"^(\d+)\. ", sec, re.M)]
        return (len(nums), max(nums) if nums else 0)

    before = {
        "lines": original.count("\n") + 1,
        "steps": step_numbers(original),
        "s5_rows": len(re.findall(r"^\| \d+ \|", original, re.M)),
    }

    failures = []
    verified = 0

    # --- validate the section-3 markers ---
    n_start, n_end = original.count(S3_START), original.count(S3_END)
    if n_start != 1 or n_end != 1:
        failures.append(f"  section-3 markers: start matched {n_start}, end matched {n_end} "
                        "(need exactly 1 each)")
    else:
        i, j = original.index(S3_START), original.index(S3_END)
        if i >= j:
            failures.append("  section-3 markers: start is not before end")
        elif SECTION_3 in original:
            failures.append("  section-3: ALREADY APPLIED — the new text is already present")
        else:
            verified += 1

    # --- validate every substring anchor against the ORIGINAL ---
    for e in EDITS:
        if e["replacement"] in original:
            failures.append(f"  {e['id']:<18} ALREADY APPLIED — its replacement is already "
                            f"present  [traces: {e['traces']}]")
            continue
        n = original.count(e["anchor"])
        if n != 1:
            failures.append(f"  {e['id']:<18} anchor matched {n} times (need exactly 1)  "
                            f"[traces: {e['traces']}]")
        else:
            verified += 1

    total_checks = 1 + len(EDITS)
    if failures:
        print("VALIDATION FAILED — NOTHING WRITTEN\n")
        print("\n".join(failures))
        print(f"\n{len(failures)} of {total_checks} checks bad. The file was not touched.")
        return 1

    # --- build the new content in memory ---
    i, j = original.index(S3_START), original.index(S3_END)
    updated = original[:i] + SECTION_3 + original[j:]
    for e in EDITS:
        updated = updated.replace(e["anchor"], e["replacement"], 1)

    # --- atomic write with rollback ---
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

    # --- read back and re-check ---
    with open(path, encoding="utf-8") as fh:
        readback = fh.read()
    bad = [e["id"] for e in EDITS if e["replacement"] not in readback]
    if SECTION_3 not in readback:
        bad.append("section-3")
    if bad:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(original)
        print(f"READ-BACK FAILED for: {', '.join(bad)}\nRolled back. The file is unchanged.",
              file=sys.stderr)
        return 4

    after = {
        "lines": readback.count("\n") + 1,
        "steps": step_numbers(readback),
        "s5_rows": len(re.findall(r"^\| \d+ \|", readback, re.M)),
    }

    print("5D ENVIRONMENT.md PASS — APPLIED")
    print(f"  checks_verified       {verified} of {total_checks}")
    print(f"  section_3             replaced whole")
    cnt, mx = after["steps"]
    agree = "contiguous" if cnt == mx else f"BROKEN: {cnt} steps but highest number is {mx}"
    print(f"  section_3_steps       {before['steps'][0]} -> {cnt}   (highest number {mx}, {agree})")
    print(f"  section_5_items       {before['s5_rows']} -> {after['s5_rows']}")
    print(f"  in_place_edits        {len(EDITS)}")
    print(f"  file_lines            {before['lines']} -> {after['lines']}")
    print(f"  files_changed         1   {ENV}")
    print("  committed             no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
