#!/usr/bin/env python3
"""
scripts/maintenance/5d_verification.py  --  NEW FILE

WHY THIS EXISTS
    ENVIRONMENT.md section 3 step 13: "Record the whole comparison in
    docs/project/VERIFICATION-LOG.md: all four host-state rows, each with the
    step at which it was read." That is a gate-05 input.

    This appends:
      - a HOST-STATE COMPARISON block, which is step 13's actual requirement;
      - V27-V33, determined before today and owed in the public log;
      - V34-V49, the 2026-11-29 rebuild's results;
      - a correction note on V26, whose ambiguity reasoning is wrong (F125) and
        whose --no-cache-dir sentence is superseded by CR-15.

    It touches nothing else. Each edit refuses if its own output is present,
    every anchor must match exactly once, the write is atomic with rollback,
    the file is read back, and the row count is derived from the file.
    No git command is run.
"""

import os
import re
import sys

VLOG = "docs/project/VERIFICATION-LOG.md"

TAIL_ANCHOR = "| 5C (F45); completed when ENVIRONMENT.md section 3 is costed |"

V26_OLD = (
    "**5D installs with `--no-cache-dir`**, which removes 2.85 GiB and is correct in any case, "
    "because a rebuild warmed by the old machine's cache is not a fresh-distribution rebuild."
)
V26_NEW = (
    "**Two corrections, 2026-11-29.** (a) The `--no-cache-dir` instruction is SUPERSEDED by "
    "CR-15 / AM-13: on a fresh distribution the cache is its own and empty, the distribution "
    "boundary already provides the isolation the flag was protecting, and an explicit emptiness "
    "precondition proves it where the flag merely declined to look. (b) The ambiguity reasoning "
    "above is WRONG (F125): it records three ambiguous packages, all of them a pure-Python "
    "fallback competing with a compiled wheel, so that \"the maximum is the correct reading\". "
    "Measured against pip's own choices, the dominant ambiguity is free-threaded CPython "
    "(`cp314t`) against standard (`cp314`), where the free-threaded wheel is often LARGER and pip "
    "takes the smaller one — so taking the maximum is wrong for those. The NUMBER survives: a "
    "rule validated against the 82 filenames pip actually selected gives 3,063,595,812 bytes, "
    "**414 bytes** from this row's figure in 3.06 GB. The rule is what a future reader would "
    "apply when the lock changes, and it is the part that does not hold."
)

NEW_BLOCK = r"""

---

## Host-state comparison on the 5D fresh-distribution rebuild, 2026-11-29

Required by `ENVIRONMENT.md` section 3 step 13 and read by gate 05. **Every row carries the step
at which it was read**, so a later reader can tell a deferred reading from a missing one — which is
the defect F106 was raised about. Distribution `Ubuntu-26.04`, user `aparnashaji`, created
2026-11-28, never used for anything but this rebuild.

| Host-state row | Read at | Result | Evidence |
|---|---|---|---|
| **1 · accompanying Windows power state** — mains AC · plan Balanced `381b4222-…` · NitroSense Mode AC / plan Balance / Fan Auto / CoolBoost off | step 2 (2026-11-28) | **PASS** | All four NitroSense values and the Windows plan re-verified by **screenshot**, not transcription (§5.5 Rule 4). Windows-side, so a fresh distribution cannot change them |
| **1 · enforced GPU power ceiling, 30.00 W** | **step 12** | **PASS** | `enforced.power.limit` distinct set over the **load window**: `['30.00']`, one member, so D-39's invalidity condition does not fire and the run is **valid, not adjusted**. `Current Power Limit` agrees and the two query forms disagreed on **0 of 140** samples, reproducing V19's falsification. Requested / Default / Max all 50.00 W; the 50 W mechanism stays `[UNKNOWN]`. Compared **by hand** because the script computes the condition and never fails on it (F81) · `results/env/4L_rebuild.csv`, `4L_rebuild.txt` |
| **2 · GPU performance-counter permission, RESTRICTED** | step 2 (setting, 2026-11-28) | **PASS** | NVIDIA Control Panel value re-verified by screenshot. Host-side |
| **2 · its effect** | **step 11** | **PASS by refusal** | `/opt/nvidia/nsight-compute/2026.1.1/ncu` against a CUDA matmul returned `==ERROR== ERR_NVGPUCTRPERM - The user does not have permission to access NVIDIA GPU Performance Counters on the target device 0` — the same string as `results/env/4C_cell11_profilers.txt:73`. **The refusal is the pass** (D-32); profiling succeeding would be the mismatch |
| **3 · five Nsight packages at exact pinned versions** | **step 4** | **PASS** | `cuda-nsight-13-2` 13.2.86-1 · `cuda-nsight-compute-13-2` 13.2.2-1 · `cuda-nsight-systems-13-2` 13.2.2-1 · `nsight-compute-2026.1.1` 2026.1.1.2-1 · `nsight-systems-2025.6.3` 2025.6.3.541-256337736014v0. All five arrive as dependencies of `cuda-toolkit-13-2`, which is why the read point is step 4 and not a later one (F117). `ubuntu-insights` returned as a sixth line, exactly as row 3 warns (F27) |
| **4 · WSL memory and swap, `memory=5GB` / `swap=8GB`** | **step 2** | **PASS** | Setting read from `.wslconfig`; **effect** read from `free -h` — `Mem: 4.8Gi`, `Swap: 8.0Gi`, **not** WSL's 3.5Gi default, which is the configuration under which an `nvcc` was OOM-killed and the CUDA arm was unbuildable (D-34, RV-34). Verify the effect, never the file |

**All four rows PASS. No mismatch was found, so none needed ruling.**

**What this rebuild does NOT establish, recorded rather than omitted (F114).** Gate 05's criterion
asks whether a fresh distribution recreates the stack **from `ENVIRONMENT.md` alone**. This run was
file-plus-chat: the CUDA repository configuration, the clone, the corrected toolkit-path check,
`gitleaks` and `python3-dev` all came from the session rather than from the file. The file has since
been corrected for all five, **and nobody has run the corrected file.** What the run does establish
is that the pins reproduce on independent state and that the environment builds and passes the
smokes. The from-the-file run belongs to the later external-validation rung (D-11).

## Platform verification items, continued

| ID | Item | Status | Evidence · date | Settled at |
|---|---|---|---|---|
| V27 | `scripts/env/setup.sh` satisfies section 2's shell contract | VERIFIED | Ten assertions, proved to fail with the script absent and 4 of 10 against a naive version. **Explicitly NOT proved:** that a toolkit exists at the path `CUDA_HOME` names — the contract checks only that the variable is *set*. F109 is that gap and section 3 now carries two checks for it, the literal path at install and the binding at step 7 · 2026-11-27 | 5C; reproduced at 5D as V39 |
| V28 | The 5D rebuild's disk cost, bottom-up and top-down | VERIFIED, then REVISED | 2026-11-27: **19.53 GiB** by two agreeing routes. **Revised 2026-11-29** once all 82 packages were installed: the Python component measures **5.6 GiB** rather than the 5.4 GiB estimate, so the total is **≈ 19.7 GiB**, and the **2.86 GiB pip cache is additional and permanent** for the life of the distribution (CR-15, F142). Components measured individually: toolkit 4.8 GiB, Nsight 2.4 GiB, base rootfs 1.378 GiB | 5C · 5D |
| V29 | `universe` is enabled on a fresh Ubuntu 26.04 WSL rootfs | VERIFIED (yes) | ADR-0001 part 1's `[VERIFY at 5D]`, open since 2026-11-23, answered: `python3-venv` installed from `resolute/universe` with no component added. `gitleaks` likewise came from `resolute/universe` on 2026-11-29 · 2026-11-28 | 5D |
| V30 | The apt package version and the interpreter version disagree | VERIFIED | `apt-cache policy python3` reports 3.14.3-0ubuntu2 while `python3 --version` reports **3.14.4**, because `python3` is a metapackage and the binary belongs to `python3.14-minimal`. F19's trap reproduced exactly on independent state, and **ADR-0001 part 1's pin PASSES on the interpreter**, which is the check it names. Re-confirmed 2026-11-29 on the dev headers: `python3-dev` resolves 3.14.3-0ubuntu2 while `python3.14-dev` resolves 3.14.4-1ubuntu0.2; the check that matters is the header file, not either version string · 2026-11-28 | 5D |
| V31 | `g++-15` and `gcc-15` on the fresh distribution | VERIFIED | Both 15.2.0-16ubuntu1, an exact match for the working machine. nvcc 13.2 hard-errors above GCC major 15, so there is **zero headroom** (RV-28) · 2026-11-28 | 5D |
| V32 | The CUDA pins reproduce from the vendor repository | VERIFIED | `cuda-toolkit-13-2` candidate **13.2.2-1**, `cuda-nvcc-13-2` candidate **13.2.86-1**, both from `wsl-ubuntu`. The repository **retains older point releases** — 13.2.0-1, 13.2.1-1, 13.2.51-1, 13.2.78-1 — so the install pins the version explicitly rather than taking the candidate, and the pin survives the candidate moving on · 2026-11-28, installed 2026-11-29 | 5D |
| V33 | `scripts/env/capture.sh` satisfies its contract | VERIFIED | Nineteen assertions over twelve CSV replay fixtures; **seen to fail at case 0 with both artefacts absent**; three cases expect success (P-31); cases 6 and 7 prove both one-dimensional preconditions are refused; cases 16 and 17 prove the assembly, which the first seventeen cases had not (F103) · 2026-11-28 | 5C |
| V34 | The toolkit footprint reproduces | VERIFIED | `du -sh /usr/local/cuda-13.2` → **4.8G** and `du -sh /opt/nvidia` → **2.4G**, both exact matches for V28's components, by the same commands on independent state. **Apt's own `After this operation` figure understates the measured footprint by over a gigabyte**, so it cannot be used for budgeting — a maintainer's declared size is an estimate (§5.5 Rule 1) · 2026-11-29 | 5D |
| V35 | What `cuda-toolkit-config-common` resolves to | VERIFIED | **13.3.29-1**, and `cuda-toolkit-13-config-common` likewise, matching the working machine. A third, `cuda-toolkit-13-2-config-common`, resolves to 13.2.86-1 and had never been recorded. **F108 CLOSED.** The same package name is also published by Ubuntu's own `resolute/multiverse` at 13.1.80-0ubuntu2, both sources at apt priority 500 — NVIDIA's won on version number alone, and nothing pins the source · 2026-11-29 | 5D; the source question → ADR-0001 |
| V36 | The apt package set is identical across both distributions | VERIFIED | The same query over `*-13-2`, `*config-common` and `nsight-*` on each machine: **68 rows, md5 `09535e42b2f8335100f034887e8b6c9e` on both.** Four of the 68 are known-but-not-installed names printed with an empty version by `dpkg-query -W` on a glob, so the installed count is 64 — a count read off that output naively is 6 % wrong. The agreement holds **because both installs drew from the same repository snapshot a week apart**, which is evidence the repository is stable over days, not evidence the pin constrains the components it does not name (F116) · 2026-11-29 | 5D |
| V37 | The toolkit download, measured | VERIFIED | **3345 MB of archives fetched at 2201 kB/s in 25 min 19 s** from `developer.download.nvidia.com`. 110 packages, 1 upgraded and 109 newly installed. This is the measurement F78 called for and was previously mitigated by `apt-get clean` rather than measured · 2026-11-29 | 5D |
| V38 | The hash-pinned lock installs on a fresh distribution | VERIFIED | **82 of 82 packages**, 1152 hashes, `--require-hashes`, resolved from PyPI alone (D-45). Installed footprint **5.6G**. The wheel list pip actually chose is recorded at md5 `0af105caa29368c90ec462005288972a` and the installed set at `865b2e1d97d5eece6dbc4d6fef2254d4`. **F52's residue is settled in the affirmative**: the bytes installed are the artefacts the lock names, because `--require-hashes` is all-or-nothing and the install completed. A first attempt crashed mid-download and left **no partial state** — `pip list` held only the venv's own pip, which is F40's property observed under a real failure · 2026-11-29 | 5C (F52) · 5D |
| V39 | `setup.sh`'s contract holds on independent state | VERIFIED | All **ten** assertions pass on the fresh distribution, including the four that plant a variable before sourcing and prove the script unsets it. Section 2's two assignments read correctly and all four absences read empty. **F109's binding check also passes** — `test -x "$CUDA_HOME/bin/nvcc"` succeeds, which is the claim V27 explicitly did not make · 2026-11-29 | 5D |
| V40 | PyPI is roughly 11× slower than NVIDIA's CDN from this host | VERIFIED | Two sixty-second probes **within the same minute**: `files.pythonhosted.org` **171 kB/s** (10,255,013 of 404,870,805 bytes), `developer.download.nvidia.com` **1948 kB/s** (31.1 MB in 16 s). The link is sound; the route to PyPI is not. The **sustained** average across the whole 2.85 GB transfer was about **398 kB/s**, so a single spot probe understates a long transfer by more than twice. Bears on D-45's cost side, not on its correctness · 2026-11-29 | 5D; recorded against D-45 |
| V41 | Both pre-commit hook types fire on a rebuilt environment | VERIFIED | `pre-commit install` and `pre-commit install --hook-type commit-msg` both wired; a clean commit passed all four hooks; **a message carrying an attribution trailer was REFUSED** — `attribution guard - commit message (D-42) … Failed`, exit 1, `BLOCK - attribution form in commit message`, and `git log` unchanged. **RV-29 is satisfied by a refusal, not by a green tick** (§5.5 Rule 2). Required a repository-local git identity, because a second WSL distribution has its own `~/.gitconfig` and D-47's global setting does not cross (F119) · 2026-11-29 | **RV-29 DISCHARGED** |
| V42 | `gitleaks` fails CLOSED when absent | VERIFIED | Before installation the hook refused every commit with `Executable gitleaks not found` and the commit did not land. Had it been written to skip a missing executable, **every commit on a rebuilt environment would have passed with no secret scanning at all, silently.** This is a check shown to fail on the defect it guards against, proved on a machine that genuinely lacked the tool. Installed at **8.16.0-1build2**, verified by `dpkg -s` because `gitleaks version` prints no version (C4-F4) · 2026-11-29 | 5D (F135) |
| V43 | The committed spikes pass on the rebuilt environment | VERIFIED | **4I: 6 of 6**, including `gradcheck fp64, planted wrong backward (coeff 3) must FAIL` — the negative control that makes the other five mean anything. **4J: `tl.dot` within tolerance in fp16 and fp32, reproducing V11's three error figures IDENTICALLY** — 2.664e-07, 2.427e-04 and 2.938e-07 to four significant digits on an independently built environment. **4E: 9 of 9**, build 102.2 s, including `n=0 (no launch)` and all three invariant rejections. **4B: both halves PASS** — the Triton add kernel at four sizes and `torch.compile` matching eager, first call 8.1 s. Exit codes read with `${PIPESTATUS[0]}`, because a pipe into `tee` reports `tee`'s status (F140); all three spikes return 2 on a fatal build failure · 2026-11-29 | 5D; gate 05 criterion parts 2–3 |
| V44 | Which CUDA libraries this project actually uses | VERIFIED — **three paths, two stacks** | **Build:** `nvcc` from `/usr/local/cuda-13.2/bin`, linked `-L/usr/local/cuda-13.2/lib64 -lcudart` — the pinned versioned path, and **no `-ccbin`**, so nvcc took its default host compiler and the build passed because the distribution default happens to be GCC 15.2.0 (F138). **Standalone `ldd`:** `/usr/local/cuda/targets/x86_64-linux/lib/libcudart.so.13` — the `update-alternatives` symlink, in **auto mode**, which would move if another toolkit were installed. **Inside a torch process,** read from `/proc/self/maps` after a CUDA matmul: every one of cublas, cublasLt, cudart, nvJitLink, nvrtc and nvrtc-builtins resolves under `.venv/…/nvidia/cu13/lib/`, because torch maps the pip stack first and both stacks expose soname `.so.13`. **Two components differ:** `nvidia-nvjitlink` 13.5.37 against apt's 13.2.86, and `nvidia-cuda-cccl` 13.3.5.0.6 against 13.2.86. **Consequence: a reproduction from ADR-0001 reproduces the compiler, not the runtime** (F121) · 2026-11-29 | ADR-0001 second pass |
| V45 | Deleting files inside the WSL filesystem returns space to `C:` | VERIFIED (**no**) | **3,068,910,861 bytes** of pip cache deleted; three `df --block-size=1 /mnt/c` readings over forty seconds — 51,314,917,376 then 51,314,872,320 then 51,314,806,784 — all moving **down** by kilobytes. **Zero bytes returned.** A WSL2 virtual disk grows on write and does not shrink without compaction. **F77 ANSWERED.** Two consequences: unregistering the distribution is the only space recovery that exists, and every upward movement in RV-30's dated series is host-side rather than anything this project did · 2026-11-29 | 5D (F77); RV-30 |
| V46 | `nvidia-smi` is deprecating two fields this project's telemetry reads | VERIFIED | Its own output states that `Driver Version` and `CUDA Version` are deprecated and **will be removed in CUDA 14.0**, in favour of `KMD Version` and `CUDA UMD Version`. ADR-0003 and D-31 pin `nvidia-smi` as the source of every telemetry number, so two field names the instrument depends on now carry a removal date · 2026-11-29 | 07 · ADR-0003 |
| V47 | `nvcc` is not on `PATH`, and Windows interop supplies CUDA 11.8's | VERIFIED | `command -v nvcc` → not found; `command -v nvcc.exe` → `/mnt/c/Program Files/NVIDIA GPU Computing Toolkit/CUDA/v11.8/bin/nvcc.exe`. Nothing in section 2 adds `$CUDA_HOME/bin` to `PATH`, so **ADR-0001's stated pin check, bare `nvcc --version`, cannot run on a rebuilt environment.** A bare `nvcc` does not resolve to a `.exe`, so this fails loudly rather than silently using 11.8 — the safe direction, by luck rather than design (F136) · 2026-11-29 | ADR-0001 second pass |
| V48 | `spikes/4B` records the fp-fusion setting it runs under | VERIFIED (**no**) | Both 4B scripts emitted `UserWarning: TRITON_DEFAULT_FP_FUSION is unset: defaulting to FP fusion ENABLED … will change to DISABLED in Triton 3.10`. Section 2 requires every Triton-running spike to set the knob in its own environment **and make it visible in that spike's evidence file**; `spikes/4I` does so at line 32 and `spikes/4J` at line 42, and **4B does neither**. The arithmetic is correct today — unset equals ENABLED in 3.9.0 — so this is not a wrong result but an **unrecorded** one, and R22 exists because the default flips. `compile_smoke.py` is also the `torch.compile` path V20's open question concerns (F144) · 2026-11-29 | 08 harness; R22 |
| V49 | A build failure can be reported as a device verdict | VERIFIED (**the defect exists**) | With `Python.h` absent, `spikes/4J` printed `RESULT: tl.dot is unusable on this device -> ADR-0009 cuBLAS branch` — a routing decision for K3's GEMM strategy. Line 117 branches on `if not compiled_any`, which is "nothing compiled", while the message claims the device cannot do it. **The same script, after one apt package, reported all dtypes within tolerance.** One flag, two possible causes, and it defaults to the one that changes the project's architecture. Unattended at stage 20 this would have routed K3 on a missing header (F141) · 2026-11-29 | 08 harness; ADR-0009 |
"""


def main():
    path = os.path.join(os.getcwd(), VLOG)
    if not os.path.isfile(path):
        print(f"FAIL: not found: {VLOG}\nRun this from the repository root.", file=sys.stderr)
        return 2

    with open(path, encoding="utf-8") as fh:
        original = fh.read()

    def counts(t):
        return {
            "rows": len(re.findall(r"^\| (?:F|V)\d+ \|", t, re.M)),
            "v_rows": len(re.findall(r"^\| V\d+ \|", t, re.M)),
            "host_rows": len(re.findall(r"^\| \*\*[1-4] · ", t, re.M)),
            "lines": t.count("\n") + 1,
        }

    before = counts(original)

    edits = [
        dict(id="v26-correction", traces="F125 + CR-15", anchor=V26_OLD, replacement=V26_NEW),
        dict(id="append-block", traces="step 13 + V27-V49",
             anchor=TAIL_ANCHOR, replacement=TAIL_ANCHOR + NEW_BLOCK),
    ]

    failures, verified = [], 0
    for e in edits:
        if e["replacement"] in original:
            failures.append(f"  {e['id']:<16} ALREADY APPLIED  [traces: {e['traces']}]")
            continue
        n = original.count(e["anchor"])
        if n != 1:
            failures.append(f"  {e['id']:<16} anchor matched {n} times (need exactly 1)  "
                            f"[traces: {e['traces']}]")
        else:
            verified += 1

    if failures:
        print("VALIDATION FAILED — NOTHING WRITTEN\n")
        print("\n".join(failures))
        print(f"\n{len(failures)} of {len(edits)} checks bad. The file was not touched.")
        return 1

    updated = original
    for e in edits:
        updated = updated.replace(e["anchor"], e["replacement"], 1)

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

    with open(path, encoding="utf-8") as fh:
        readback = fh.read()
    bad = [e["id"] for e in edits if e["replacement"] not in readback]
    if bad:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(original)
        print(f"READ-BACK FAILED for: {', '.join(bad)}\nRolled back.", file=sys.stderr)
        return 4

    after = counts(readback)
    vnums = [int(m) for m in re.findall(r"^\| V(\d+) \|", readback, re.M)]
    contiguous = (sorted(vnums) == list(range(1, max(vnums) + 1))) if vnums else False

    print("5D VERIFICATION LOG — APPLIED")
    print(f"  anchors_verified        {verified} of {len(edits)}")
    print(f"  total_rows              {before['rows']} -> {after['rows']}")
    print(f"  V_rows                  {before['v_rows']} -> {after['v_rows']}"
          f"   (highest V{max(vnums)}, "
          f"{'contiguous V1..V' + str(max(vnums)) if contiguous else 'GAPS OR DUPLICATES'})")
    print(f"  host_state_rows         {before['host_rows']} -> {after['host_rows']}"
          f"   (step 13 requires all four rows and their sub-readings)")
    print(f"  v26_corrected           yes   (F125 reasoning, CR-15 supersession)")
    print(f"  file_lines              {before['lines']} -> {after['lines']}")
    print(f"  files_changed           1   {VLOG}")
    print("  committed               no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
