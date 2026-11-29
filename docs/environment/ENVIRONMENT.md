# ENVIRONMENT — the host state a rebuild does not reproduce

Owner stage: 05 · condition C1 of gate 04 · re-read at every gate that measures anything
Status: **BASELINED at stage 5E, 2026-11-29.** Changes need a dated amendment.
Baseline date: 2026-11-29 · first written 2026-11-24

**This baseline follows a rebuild that ran against it and found twelve defects in it.**
Section 3 was rewritten whole on 2026-11-29 in dependency order, because five of the
twelve were one defect — a step needing software the procedure installed later or never.
Two packages were missing outright. **The corrected section 3 has not itself been run**, so
the claim in its own premise — that the stack rebuilds from this file and from nothing else
— remains untested in this form and belongs to the external-validation rung (D-11, F114).
All four host-state rows were read and compared, each recorded with the step it was read at,
in `docs/project/VERIFICATION-LOG.md`.

## What this file is, and is not

Stage 5D rebuilds this project's stack on a fresh Ubuntu installation **from this file and from
nothing else**. What belongs here is therefore exactly what that rebuild will *not* reproduce by
itself: state that lives on the Windows host, or in apt outside the hash-pinned lock.

**This file pins no version numbers.** Those have owners:

| What | Owner | Why not here |
|---|---|---|
| Python, torch, Triton, CUDA toolkit, host compiler pins | `docs/architecture/adr/ADR-0001-env-pins.md` | One fact, one home. A second copy goes stale and is then two claims |
| Python package versions and hashes | `env/requirements.lock`, from stage 5C | Generated, not written |
| Device facts — SM count, VRAM, L2, compute capability | `docs/environment/SUPPORT-MATRIX.md` | That file is the repository's home for them |

**No row below is a performance claim.** No timing number exists in this project yet; the harness
is built at stage 08.

---

## 1 · Host-state rows (class established by AM-08 / CR-11; row 1 refined by AM-09 / CR-13)

Each row carries the pinned value, the command that reads it, and the consequence of a mismatch.
Gate 05's rebuild criterion reads **every** row on the fresh distribution and compares.

### Row 1 · Enforced GPU power ceiling — and the Windows power state that accompanies it

| Field | Value |
|---|---|
| **Pinned** | `Current Power Limit` = **30.00 W**, against Requested 50.00 W, Default 50.00 W, Max 50.00 W, Min 1.00 W |
| **Accompanying host state, all pinned together** | Power source **AC (mains)** · Windows power plan **Balanced** (`381b4222-f694-41f0-9685-ff5bb260df2e`) · NitroSense Mode tab **AC**, plan **Balance**, Fan Control **Auto**, CoolBoost **off** |
| **Read how** | **Under sustained load, never at idle.** `.venv/bin/python spikes/4L/sample_power.py <label>` — read the line `Current Power Limit distinct set, load window`. Context read, idle: `nvidia-smi -q -d POWER` |
| **Mismatch means** | A run whose distinct-value set across the run has **more than one member is invalid, not adjusted**. Any loaded reading other than 30.00 W is invalid. A run is comparable only to a roofline denominator measured under the same ceiling (AM-09) |
| **Evidence** | `results/env/4L_balance.txt` · `results/env/4L_high-performance.txt` · `results/env/4K_power_under_load.txt` |

**Why under load.** At idle this reading is not stable: `enforced.power.limit` returned 50 W and
then 30 W inside one twenty-second window on 2026-11-23 with the mains adapter untouched. Pinning
an idle value gives a criterion that cannot *pass*. Under sustained load it is exact.

**Why this profile, measured rather than assumed.** On 2026-11-24 the same 140-sample protocol was
run under NitroSense **Balance** and **High-Performance**, changing nothing else. Both produced
`Current Power Limit` = `['30.00']` across the load window, 0 samples disagreeing out of 140 each.
**NitroSense does not control this ceiling.** Balance is pinned because it is the state every
measurement in this repository was taken under, and the alternative was shown to buy nothing.
The two runs were **not** thermally matched (36.3 °C against 47.3 °C at start), so their clock
medians — 1035 MHz and 998 MHz — are not comparable and no conclusion is drawn from them (F34).

**Known unknown, recorded rather than hidden.** What moves the ceiling between 50 W and 30 W is
unexplained. Both `nvidia-smi` query forms agree with each other in 280 samples, so the 50 W
reading was `Current Power Limit` genuinely being 50 W, not a different quantity. Nothing this
project controls induces that state; `nvidia-smi -pl` is refused even as root under WSL2. The
distinct-set rule catches a run taken in it without needing the mechanism.

**This part is power-limited, not thermally limited.** The device reports Slowdown 94 °C,
Shutdown 99 °C, Target Specification 87 °C. Peak observed under 120 s of 100 % load: 60 °C and
63 °C, with draw at 94–98 % of the 30 W cap throughout.

### Row 2 · GPU performance-counter permission

| Field | Value |
|---|---|
| **Pinned** | **RESTRICTED** — "Restrict access to the GPU performance counters to admin users only (recommended)", the Windows default |
| **Set where** | Windows NVIDIA Control Panel → Desktop/Developer → Manage GPU Performance Counters. Not readable from inside WSL |
| **Read how** | Run Nsight Compute against any kernel and observe the refusal. `nsys status -e` does **not** check this and is silent on it |
| **Mismatch means** | Counters becoming available is a host-state change that alters what evidence this project is permitted to hold. It is recorded as a change, never silently accepted. **No hardware-counter data appears anywhere in this project** (D-32). Nsight Systems tracing is unaffected and works |
| **Evidence** | `results/env/4C_cell11_profilers.txt:73` — `ERR_NVGPUCTRPERM - The user does not have permission to access NVIDIA GPU Performance Counters on the target device 0` |

Stage 26C is **blocked by evidence, not cut**: one setting reverses it, and a cut is not reversible.

### Row 3 · Nsight packages — installed by apt, outside the lock

| Field | Value |
|---|---|
| **Pinned** | **Five** packages: `cuda-nsight-13-2` 13.2.86-1 · `cuda-nsight-compute-13-2` 13.2.2-1 · `cuda-nsight-systems-13-2` 13.2.2-1 · `nsight-compute-2026.1.1` 2026.1.1.2-1 · `nsight-systems-2025.6.3` 2025.6.3.541-256337736014v0 |
| **Read how** | `dpkg -l \| grep -i nsight` — **then read every line returned.** `ubuntu-insights` matches this pattern because `ubuntu-i·nsight·s` contains the letters, and it is not an Nsight package (F27). **Readable at section 3 step 4**, not later: all five arrive as dependencies of `cuda-toolkit-13-2`, at these exact versions — measured on an independent distribution 2026-11-29 (F117) |
| **Mismatch means** | These are system-wide apt packages that no `requirements.lock` will ever mention, which is why they are pinned here. **Corrected 2026-11-29 (F117):** the earlier wording said a rebuild that stops after the Python environment has no profiler at all. That is false — the CUDA toolkit metapackage brings all five in. What remains true is that nothing in the lock pins them, so a version drift here is invisible to `--require-hashes`, and REQ-S13's Nsight Systems half depends on them. **`ncu` is not placed on `PATH`** by the install; only `nsys` and `nsys-ui` get alternatives |

### Row 4 · WSL memory and swap allocation

| Field | Value |
|---|---|
| **Pinned** | `[wsl2]` · `memory=5GB` · `swap=8GB`, in `%USERPROFILE%\.wslconfig` on the Windows host |
| **Read how** | `cat /mnt/c/Users/*/.wslconfig` for the setting; **`free -h` for the effect.** Verify the effect, never the file (§5.5 Rule 1) |
| **Mismatch means** | On WSL's default allocation (50 % of an 8 GB host = 3.5 GiB), a single `nvcc` compiling `torch/extension.h` was **OOM-killed**. **The CUDA arm of this project — which the charter forbids cutting — is unbuildable on the default host configuration** (D-34, RV-34) |
| **Reversal trigger** | If Windows becomes unresponsive during builds, lower to `memory=4GB`, which still clears the measured requirement. Any build peaking above 4.0 GiB, or any OOM kill, reopens RV-34 |

The file carries its own reason and reversal trigger as comments. **Every host-state row should
copy that pattern:** a pinned value that does not say why it is pinned gets changed by someone who
does not know what it protects.

---

## 2 · Shell environment

| Variable | Pinned | Read how | Mismatch means |
|---|---|---|---|
| `TMPDIR` | `$HOME/.tmp` | `echo "$TMPDIR"` — the **value in a live shell**, not the line in `~/.bashrc` | `/tmp` on this distribution is a tmpfs sized from the WSL memory allocation — **measured 2.5 GB on 2026-11-29**, not the 1.8 GB recorded here before, because D-34 raised that allocation to 5 GB on 2026-11-22 and nobody re-read the figure the pin rests on (F134). With `TMPDIR` unset, `pip install torch` fails with "No space left on device" while the disk has over 900 GB free (D-17). **Section 3 step 7 sources this environment before the install for that reason**; the previous ordering installed first (F133) |
| `CUDA_HOME` | `/usr/local/cuda-13.2` | `echo "$CUDA_HOME"` | `torch.utils.cpp_extension` cannot locate `nvcc`; the CUDA arm does not build |
| `TRITON_DEFAULT_FP_FUSION` | **Deliberately unset in the shell.** Set to `1` per-run, inside each spike's own environment | `grep -n TRITON_DEFAULT_FP_FUSION spikes/*/*.py` | See the scope note below — an exported value here would be the wrong fix |
| `CC` and `CXX` | **Both unset in the interactive shell, deliberately.** The host compiler is named by the build file, not by shell state | `echo "CC=[$CC] CXX=[$CXX]"` - both must print empty brackets | `torch.utils.cpp_extension` reads `CXX` for C++ translation units and defaults to the unversioned `c++` (`cpp_extension.py:271`), and passes `-ccbin` to nvcc from **`CC`** only, and only when the extension's own flags do not already set one (lines 939 and 942). Unset therefore selects the alias silently - 15.2.0 today, whatever apt installs tomorrow. Exporting them is the wrong fix for the same reason as the fp-fusion variable below: it makes which compiler built a run depend on whose shell launched it. The stage-15 build file is the authority; ADR-0001 reversal trigger 4 is the check (F42) |
| `TORCH_DONT_CHECK_COMPILER_ABI` | **Never set, in any shell or script of this project** | `echo "[$TORCH_DONT_CHECK_COMPILER_ABI]"` must print `[]` | Set to any of `ON 1 YES TRUE Y` it disables **both** of torch's build-time guards at once: the ABI-compatibility check (`cpp_extension.py:170`) and the CUDA-version and compiler-bound check (line 235). Those are the only automatic compiler guards this stack has, and on CUDA 13.2 the second already does nothing - see section 5 item 10 |

### The fp-fusion scope, stated exactly, because "pinned to 1" is misleading on its own

Triton 3.9.0 reads this variable at `knobs.py:499` as `env_bool("TRITON_DEFAULT_FP_FUSION", True)`.
**Unset therefore means fusion ENABLED**, identical in arithmetic to `=1`, and 3.9 warns that the
default flips to DISABLED in 3.10 (R22). The pin is real but **scoped**, as ADR-0001 states: until
the harness exists at stage 08, each spike that runs a Triton kernel sets it in that spike's own
environment and the setting is visible in that spike's evidence file. `spikes/4I/test_fp64.py:32`
and `spikes/4J/tl_dot_sm75.py:42` both do. From stage 08 the harness sets it and records it in run
metadata; the stage-16 environment test asserts it.

Exporting it in `~/.bashrc` would be the wrong fix: it would make a run's arithmetic depend on
whose shell launched it, which is the opposite of recording it per run.

**Open:** which process sets it for a GPU-less CI run, where no harness runs, is undecided
(owner 15C/16).

### The WSL clock runs in UTC

Not a variable, but it changes how every record is read. `date` here returns UTC, roughly 5½ hours
behind local time. Two consequences:

1. `capture.sh` (5C) labels every timestamp UTC explicitly, so a reader never has to guess.
2. **Git stamps commits in UTC.** Work done between 00:00 and 05:30 IST is dated the *previous*
   calendar day in git history, while the status log is keyed by local worked day. A day's commit
   count therefore comes from an explicit range — `git rev-list --count <base>..HEAD` — never from
   a date filter. This is the same rule RV-25 already forces on gate checks.

---

## 3 · The rebuild procedure stage 5D follows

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
   sudo apt-get install -y python3 python3-venv python3-dev build-essential g++-15 \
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
   `mkdir -p ~/projects && cd ~/projects && git clone https://github.com/Aparna-Shaji/fusiongap.git`.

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
   .venv/bin/pip install --require-hashes --resume-retries 20 --retries 10 --timeout 60 \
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
   grep -oE '^[A-Za-z0-9._-]+==' env/requirements.lock | sed 's/==$//' \
        | tr 'A-Z_.' 'a-z--' | sort -u > "$T/locked.txt"
   echo "locked $(wc -l < "$T/locked.txt") · installed $(wc -l < "$T/installed.txt")"
   echo "--- in the lock but NOT installed · MUST BE EMPTY ---"
   comm -23 "$T/locked.txt" "$T/installed.txt"
   echo "--- installed but NOT in the lock · expect only pip, setuptools, wheel ---"
   comm -13 "$T/locked.txt" "$T/installed.txt"
   ```

     A non-empty first list is a **failed install**, whatever the exit code said. Record both
     lists in step 13.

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
    `spikes/4B/` **first, because gate 05's criterion names it explicitly** — both halves, the
    Triton smoke and `compile_smoke.py`, which is also the `torch.compile` path V20 concerns →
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

## 4 · What gate 05 checks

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
*"Undocumented manual step found → Add it to ENVIRONMENT; repeat 5D."*

---

## 5 · Open items and known gaps, recorded rather than omitted

| # | Item | Owner |
|---|---|---|
| 1 | What moves the enforced ceiling between 50 W and 30 W is **unexplained**. NitroSense is ruled out by measurement; the Windows power plan has **not** been tested as the cause (R21, narrowed) | 07 |
| 2 | **Thermal ordering is a confound for every later timing comparison.** Arms run as consecutive blocks start progressively hotter and clock lower, and the difference reads as a kernel result. Logging temperature does not remove the bias; interleaved or randomised arm ordering plus a stated starting-temperature precondition does (RV-39) | 07 · 08 |
| 3 | **120 s does not reach steady state.** The SM clock was still falling across thirds in both 4L runs (1065→1005 and 1005→982 MHz). Measured ceilings need longer runs | 07 |
| 4 | `spikes/4L/sample_power.py` has **no cool-down between runs**, so consecutive runs are not thermally matched and their clock medians are not comparable (F34). **CLOSED for new work 2026-11-28:** `scripts/env/capture.sh` cools down to a floor-relative target on **two** dimensions - temperature and SM clock, because the card holds its boosted clock after work stops (RV-33) - with the timeout as a failure rather than a silent continue, invoked by `run` before any sampling (F103). `sample_power.py` itself is unchanged and still has none, which is why step 9 runs it as a comparison only | closed |
| 5 | `results/env/4K_power_under_load.txt` was produced by an uncommitted command and cannot be regenerated. `spikes/4L/sample_power.py` is the committed replacement (F32) | closed |
| 6 | **CLOSED 2026-11-28: all three 5C artefacts exist.** `env/requirements.lock` (2026-11-26), `scripts/env/setup.sh` (2026-11-27) and `scripts/env/capture.sh` (2026-11-28). Note the path - `scripts/env/`, not `env/`; this row carried the wrong one until today (F76) | closed |
| 7 | Which process sets `TRITON_DEFAULT_FP_FUSION` for a GPU-less CI run is undecided (F33) | 15C · 16 |
| 8 | Build-memory peaks recorded in GiB may be decimal GB mislabelled — 2785948 kB is 2.79 GB or **2.66 GiB**. The direction is favourable, more headroom than recorded (F23) | next docs pass |
| 9 | `pre-commit` is installed inside the venv only, so gate 05's criterion must check that **the hook fires**, not that the command exists (RV-29) | gate 05 |
| 10 | PyTorch defines **no host-compiler version bounds for CUDA 13.2**: `CUDA_GCC_VERSIONS` ends at 13.0, so `_check_cuda_version` logs *There are no g++ version bounds defined for CUDA version 13.2* and continues. **That warning is expected output of every CUDA build here, not a defect.** The only ceiling in force is nvcc's own `crt/host_config.h` above GCC major 15 (V22, RV-28) | recorded |
| 11 | **Installing `g++-15` does not select it.** The C++ path reads `CXX` and defaults to `c++`; the nvcc path takes `-ccbin` from `CC` and only when the build's own flags do not set one. The stage-15 build file must name `-ccbin /usr/bin/g++-15` explicitly and set `CXX`, because a shell variable is lost the moment a build runs without it (F42) | 15 |
| 12 | **MEASURED 2026-11-27: 19.53 GiB**, four components by two agreeing routes (F45). Section 3 step 1 is the single home for the figure; this row is a pointer. Against the 2026-11-28 reading of 69.04 GiB free the rebuild leaves about 49.5 GiB, **above** RV-30's 45 GB trigger - reversing the conclusion that held on 2026-11-27. **Two parts stay open:** the apt download peak, mitigated by the `apt-get clean` steps rather than measured (F78), and **F77 is ANSWERED NEGATIVE on 2026-11-29**: 3,068,910,861 bytes of pip cache deleted returned **zero** bytes to `C:`, with three readings over forty seconds all moving down by kilobytes. A WSL2 virtual disk does not shrink without compaction, so unregistering the distribution is the only space recovery and the old step 11 has been deleted as a test of a settled question. The dated free-space series lives in project memory, not here (F115) | 5D — CLOSED |
| 13 | **The project has two CUDA stacks and the record pins the one that does the least work** (F121). Build: `nvcc` and `-L/usr/local/cuda-13.2/lib64`, the pinned versioned path. Standalone `ldd` on the built extension: `/usr/local/cuda/targets/.../lib` — the `update-alternatives` symlink, in **auto mode**, which would move if another toolkit were installed. Inside a torch process: `.venv/.../nvidia/cu13/lib/`, because torch maps the pip stack first and both expose soname `.so.13`. Two components differ — `nvidia-nvjitlink` 13.5.37 against apt's 13.2.86, and `nvidia-cuda-cccl` 13.3.5.0.6 against 13.2.86 — so **a reproduction from ADR-0001 reproduces the compiler, not the runtime.** All measured 2026-11-29 | ADR-0001 second pass |
| 14 | **`nvidia-smi` is deprecating two fields this project's telemetry reads.** Its output now states that `Driver Version` and `CUDA Version` will be removed in CUDA 14.0, in favour of `KMD Version` and `CUDA UMD Version`. ADR-0003 and D-31 pin `nvidia-smi` as the source of every telemetry number, so two field names it depends on have a removal date | 07 · ADR-0003 |
| 15 | **`nvcc` is not on `PATH` after the toolkit install, and Windows interop puts CUDA 11.8's `nvcc.exe` there instead.** ADR-0001's stated pin check is bare `nvcc --version`, which therefore cannot run on a rebuilt environment. A bare `nvcc` does not resolve to a `.exe`, so this fails loudly rather than silently using 11.8 — the safe direction, by luck rather than design (F136) | ADR-0001 second pass |
