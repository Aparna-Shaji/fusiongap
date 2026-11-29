#!/usr/bin/env python3
"""
scripts/maintenance/5d_registers.py  --  NEW FILE

WHY THIS EXISTS
    The registers pass ruled by the builder on 2026-11-29. It edits three public
    records and nothing else:

        docs/project/RISK-REGISTER.md   8 identifier restorations (F105)
                                        1 scope-sentence rewrite (F128)
                                        14 dated status-cell updates
        docs/project/STATUS-LOG.md      1 correction to the 2026-11-26 row (F68)
                                        3 new rows: 27, 28, 29 Nov (29 PROVISIONAL)
        docs/project/AMENDMENTS.md      3 new entries: AM-11, AM-12, AM-13

    VERIFICATION-LOG.md is deliberately NOT touched (builder's ruling).

    Every edit carries a `traces` field naming the inventory item it comes from.
    Nothing is changed that does not trace to one.

TWO CORRECTIONS TO THE INVENTORY, BOTH APPLIED HERE
    1. The 14 status changes APPEND a dated clause inside the status cell; they do
       not replace it. R-B ("a status change rewrites its row, never appends")
       governs STATE.md only -- STATE.md section 0 says so. This register's own
       convention, visible in RV-21/22/23/30/36, is dated accumulation, and R-D
       (nothing is deleted) requires it of a public record.
    2. "Add the 13 Nov missing STATUS-LOG row" is DROPPED. F127 was withdrawn:
       the log carries a combined `2026-11-12/13` row, and the finding came from a
       date regex that matched only the `2026-11-12` prefix (section 5.5 Rule 3).

GUARANTEES
    - Every anchor is checked against the ORIGINAL file text and must occur
      exactly once. Anchors are non-overlapping by construction.
    - Nothing is written unless every anchor in every file validates.
    - Writes go to a temp file and are moved into place atomically; if any write
      fails, files already written are restored from the in-memory originals.
    - Files are re-read from disk afterwards and every replacement re-checked.
    - All counts in the summary are computed from the structures being modified
      or from the files themselves. None is hard-coded (P-34).
    - No git command is run. Nothing is committed or staged.
"""

import os
import re
import sys

REG = "docs/project/RISK-REGISTER.md"
LOG = "docs/project/STATUS-LOG.md"
AMD = "docs/project/AMENDMENTS.md"

UNK = "[UNKNOWN] — never written; owed at the next full register review"
RESTORED_EXISTENCE = (
    "RESTORED 2026-11-29 (F105), existence only — no statement, trigger, owner or "
    "mitigation was found by the searches recorded in this register's scope note. "
    "Individual status is not recoverable; the scope note carries the collective record."
)


def unknown_row(rid):
    """A D-44 restoration row for an identifier with no recoverable source.
    Column order and wording copied from the existing RV-05 row, not paraphrased."""
    return (
        f"| {rid} | [UNKNOWN] | {UNK} | {UNK} | [UNKNOWN] | {UNK} | {RESTORED_EXISTENCE} |"
    )


# --------------------------------------------------------------------------
# The edits. Each is an exact-substring replacement; `anchor` must occur
# exactly once in the original file.
# --------------------------------------------------------------------------

EDITS = []


def edit(eid, path, category, traces, anchor, replacement):
    EDITS.append(
        dict(id=eid, path=path, category=category, traces=traces,
             anchor=anchor, replacement=replacement)
    )


# ---- 1. RISK-REGISTER scope sentence (F128) ------------------------------

SCOPE_OLD = (
    "No RV-17 row appears in this register, and a repository-wide search of "
    "`docs/` on 2026-11-25 found no RV-17 record anywhere; its provenance and "
    "status are unresolved."
)
SCOPE_NEW = (
    "**Identifier coverage, as searched on 2026-11-29.** RV-01 through RV-40 and "
    "R1 through R22 all have rows, except RV-17. Eight identifiers were restored on "
    "2026-11-29 (F105): RV-04, RV-12, RV-15 and RV-16 from recovered sources, and "
    "RV-01, RV-13, RV-14 and RV-19 under D-44's form because no source was found. "
    "The searches were a repository-wide `grep` over every tracked file for each of "
    "the nine identifiers, plus full reads of `claude/PLAN-FILE-CORRECTIONS.md` and "
    "`claude/G03-C4-FINDINGS.md`. Project memory records the status of the eight "
    "collectively as MONITOR x1, DONE x3, CLOSED x2, SUPERSEDED x1, RETIRED x1 and "
    "does not assign them individually; that is why four rows above carry a status "
    "they cannot name. **RV-17 has no row and no record was found on either date "
    "searched, 2026-11-25 or 2026-11-29; its provenance and status remain "
    "unresolved.** Search results are dated here rather than written in the present "
    "tense, because the earlier form of this sentence stated a 2026-11-25 result as "
    "a timeless fact (F128)."
)
edit("scope", REG, "scope", "F128 + F105",
     SCOPE_OLD, SCOPE_NEW)


# ---- 2. RISK-REGISTER restorations (F105) --------------------------------

A_RV02 = "| RV-02 | HIGH | K3 reference logits precision"
edit("RV-01", REG, "restore_unknown", "F105",
     A_RV02, unknown_row("RV-01") + "\n" + A_RV02)

RV04_ROW = (
    "| RV-04 | [UNKNOWN] | Day-1 order: 4A toolchain → 4B Triton go/no-go → stage 01 "
    f"→ stage 02 | {UNK} | WD0–WD1 | Run that order as a plan-review condition before "
    "any stage-01 work | **DONE** — executed WD0–WD1 and adopted as part of decision "
    "D-06 (2026-11-09). **PROVENANCE IS NON-PUBLIC:** the only source found for this "
    "row's statement is `STATE.md`, which is Project-knowledge memory and not a file "
    "in this repository — the defect gate-03 finding C4-F11 is about. Recorded this "
    "way under the builder's explicit ruling of 2026-11-29, in preference to leaving "
    "the row empty. Restored 2026-11-29 (F105) |"
)
A_RV05 = "| RV-05 | MED | Python readiness |"
edit("RV-04", REG, "restore_recovered", "F105 + builder ruling 2026-11-29",
     A_RV05, RV04_ROW + "\n" + A_RV05)

RV12_ROW = (
    "| RV-12 | [UNKNOWN] | The manylinux / compiled-wheel distribution route: if taken, "
    "`auditwheel` adds `fusiongap.libs/` at the wheel root, which a wheel-contents "
    f"allowlist must permit explicitly or it fires on a valid wheel | {UNK} | 4F · "
    "ADR-0004 | Name `fusiongap.libs/` in ADR-0006's reversal-trigger allowlist if the "
    "route is ever taken | **SUPERSEDED 2026-11-22** by decision D-35: ADR-0004 took "
    "option (d), a pure-Python published artefact, so this route is not taken and "
    "`auditwheel` never runs. Restored 2026-11-29 (F105) from public repository "
    "evidence — `docs/architecture/adr/ADR-0004-distribution.md`, "
    "`docs/architecture/TECH-STACK.md`, `docs/requirements/REQUIREMENTS.md`, "
    "`results/env/4F_packaging.md`, and gate-03 finding C4-F2 |"
)
RV15_ROW = (
    "| RV-15 | [UNKNOWN] | REQ-F3 (K2 fused SiLU·mul, both languages) is labelled "
    "OPTIONAL in the plan-file upload; brief §20 and the charter §4 place it in the "
    f"STRONGLY EXPECTED tier | {UNK} | REQ-F3 · gate 23 | The relabel is recorded in "
    "`claude/PLAN-FILE-CORRECTIONS.md` §2, read beside the upload (RV-24). A "
    "strongly-expected line ends DONE with evidence or CUT by a dated amendment, and "
    "is never relabelled | **DONE** — the relabel is recorded and the corrections file "
    "is the standing mitigation; RV-24 stays open until the upload is re-issued. "
    "Restored 2026-11-29 (F105) from public repository evidence — "
    "`docs/requirements/REQUIREMENTS.md` |"
)
RV16_ROW = (
    "| RV-16 | [UNKNOWN] | A Python version rule is required: which version, and under "
    f"what authority it may change | {UNK} | 03 · ADR-0001 | ADR-0001 part 1 supplies "
    "the rule — Python 3.14.4, changeable only by a dated amendment | **CLOSED "
    "2026-11-20** by decision D-26 part 1 plus ADR-0001, not by self-certification. "
    "Gate-03 finding C4-F8 records the residual: the rule is a sentence in a document "
    "until `tests/test_environment.py` exists at stage 16, and nothing enforces it "
    "before then. Restored 2026-11-29 (F105) from public repository evidence — "
    "`docs/architecture/adr/ADR-0001-env-pins.md`, `docs/architecture/TECH-STACK.md` |"
)
A_RV18 = "| RV-18 | LOW | Plan file name mismatch |"
edit("RV-12..16", REG, "restore_block", "F105",
     A_RV18,
     "\n".join([RV12_ROW, unknown_row("RV-13"), unknown_row("RV-14"),
                RV15_ROW, RV16_ROW, A_RV18]))

A_RV20 = "| RV-20 | HIGH | In a shape sweep"
edit("RV-19", REG, "restore_unknown", "F105",
     A_RV20, unknown_row("RV-19") + "\n" + A_RV20)


# ---- 3. RISK-REGISTER status updates (append a dated clause) -------------

def status(rid, anchor, clause):
    edit(rid, REG, "status_update", "14 status updates",
         anchor, anchor + " " + clause)


status("RV-03",
       "PARTIAL: hook blocks a planted fake key (2026-11-14)",
       "2026-11-28: both hook types confirmed installed and firing across four "
       "commits, and the full-history secret scan ran clean over all 70 commits "
       "across both refs — the first since the 2026-11-24 repack (light audit A3 "
       "PASS). 2026-11-29: the rebuilt environment's hook test is NOT YET RUN; see "
       "RV-29.")

status("RV-08",
       "OPEN · NOT WAIVABLE. The 4E item is a hard condition on gate 05.",
       "**The 4E item is DISCHARGED 2026-11-28 — PASS**, reconstructed from a blank "
       "file with six independent divergences from the original. D-48 moved "
       "explain-backs into the review's Part 1, which precedes the gate. 2026-11-29: "
       "finding F80 raises a conflict for the 4L item between this row's "
       "one-hour-per-phase cap and B9's one-phase staleness rule; gate 05 rules it.")

status("RV-09",
       "ADOPTED; run 14, 21, 22, 23, 24 Nov.",
       "2026-11-28: run again as Part 1 of the review under D-48 — **A1, A3 and A5 "
       "all PASS**, three findings, none blocking. A1's register extension, added "
       "2026-11-24 because A1 had missed F43, fired on its first run and produced "
       "F105.")

status("RV-10",
       "OPEN: home paths in one spike log, accepted until stage 13",
       "2026-11-28: finding F39, the git author identity, left this family — CLOSED "
       "by decision D-47, the global noreply address, verified behaviourally rather "
       "than by a config read-back. **F110 joins at LOW and is ruled DO-NOT-FIX:** "
       "`results/env/4B2_output_code.log` carries five `/home/aparna/...` paths, the "
       "username is already public through every commit's author field, and the file "
       "is auto-generated evidence committed under control C8 — editing it alters "
       "evidence. Forward action: stage 08's run records emit relative paths.")

status("RV-21",
       "Holding the 2027-02-28 tripwire needs ≈ 41 logged h/week against a measured "
       "mean of ≈ 22.8",
       "2026-11-29: week 2 (16–22 Nov) closed COMPLETE at **36.5 h** stage over five "
       "worked days and is the divisor D-29 names. Week 3 (23–29 Nov) stands at "
       "**37.0 h over five days** with 28 and 29 November unstated, and it closes "
       "tonight. Finding F113: D-29's divisor therefore changes according to which "
       "calendar day Part 2 is held on, and the higher of the two rates is the one "
       "produced by the weeks RV-23 flags. Change request owed at Part 2.")

status("RV-22",
       "Reversal trigger: a stage 05 or 06 overrun above 1.5x carrying no gate "
       "conditions and no rework reopens the box estimates",
       "2026-11-29: **stage 05 has consumed ≈ 23 h against a ≤ 2 h box** with "
       "5.5–7.25 h still to run, so its final multiple will be ≈ 15x. Finding F41 "
       "holds that this row's reversal trigger cannot fire on stage 05 at all; the "
       "change request is owed at Part 2.")

status("RV-23",
       "Whether the rate is sustainable is that review's question and not this row's",
       "2026-11-28: 27 November's stage total is **5.0 h**, so the measured series is "
       "7.0 → 8.0 → 5.0 and stage hours **FELL** — this row's trigger reads **FALSE** "
       "for 27 November. The TRUE previously recorded for that date was read from "
       "*stated availability* rising 12 h → 16 h, a proxy standing in for the quantity "
       "the clause names (F79, which is F70's mechanism one day later and in project "
       "memory rather than in a record). The 25 November TRUE stands; it was measured. "
       "28 and 29 November totals are unstated. Part 2 rules on the corrected series.")

status("RV-29",
       "exist on the rebuilt environment and that each one fires",
       "2026-11-28: both hook types confirmed installed and firing on the **working** "
       "distribution across four commits — which is not this row's test. 2026-11-29: "
       "the rebuilt environment is a clone, so both `pre-commit install` and "
       "`pre-commit install --hook-type commit-msg` are required after it, and "
       "`pre-commit` itself arrives at 5D step 5 — so this check **cannot run between "
       "steps 2 and 4**, where F112's remedy placed it (F120). The clone also has no "
       "git identity at all, because a second WSL distribution has its own home and "
       "its own `~/.gitconfig` (F119), so a repository-local identity is required "
       "before any test commit.")

status("RV-30",
       "a 3 GB wander across eleven hours, which is the noise this row exists to "
       "describe",
       "**2026-11-28 and 2026-11-29, exact bytes only (F56).** 2026-11-27 ~00:00 "
       "65,658,793,984 · 11-28 11:55 74,134,622,208 (a 7.89 GiB rise overnight with "
       "no recorded cause) · 11-28 12:51 74,023,084,032 · 11-28 13:15 72,543,985,664 "
       "after the base rootfs, which cost 1.378 GiB · 11-29 ~01:40 60,061,122,560 "
       "after the CUDA toolkit · 11-29 11:04 60,456,968,192 read from the working "
       "distribution · 11-29 ~11:40 60,472,508,416 · 11-29 ~12:25 60,444,712,960. "
       "**NOT TRIGGERED:** the lowest reading is 60.06e9 bytes against a 45 GB "
       "trigger. The 5D rebuild budget is 19.53 GiB measured (V28), of which the "
       "toolkit's 4.8 GiB and Nsight's 2.4 GiB are now installed and both reproduce "
       "the budget exactly. Readings taken minutes apart from the two distributions "
       "differ by tens of megabytes, which is consistent with Windows noise and gives "
       "no evidence of a reporting offset between them.")

status("RV-33",
       "Three independent observations of a boost hold that no fixed settle interval "
       "can bound.",
       "2026-11-28: the mitigation is delivered at 5C rather than deferred to 08 — "
       "`scripts/env/capture.sh`'s precondition is **two-dimensional**, temperature "
       "and SM clock, because a temperature-only precondition passes a cool but still "
       "boosted card. Contract-test cases 6 and 7 prove both one-dimensional versions "
       "are refused. The idle SM clock was measured at 300 MHz with zero variance "
       "across 24 samples, a 3.3x separation from the ~1000 MHz loaded median.")

status("RV-36",
       "importing torch that day emitted `UserWarning: Failed to initialize NumPy: "
       "No module named 'numpy'`",
       "2026-11-29: the lock install is running on the fresh distribution and numpy "
       "2.5.5 is one of its 82 packages, so this pin is being exercised for the first "
       "time since it was written.")

status("RV-38",
       "recorded in the corrections file the same day and in this register 2026-11-25. "
       "Change request owed at the 2026-11-28 review",
       "— **NOT taken there.** The 2026-11-28 review held Part 1 only, which under "
       "D-48 covers the explain-back and the light audit; this change request belongs "
       "to Part 2 and is still owed. 2026-11-29: finding F129 records that **this row, "
       "not D-48, is what forces Part 2 to precede stage 06.** D-48 binds Part 2 only "
       "to opening stage 07, so the ordering that keeps stage 06 out of an unevaluable "
       "gate criterion exists nowhere but here.")

status("RV-39",
       "Related to RV-33 and F34",
       "2026-11-28: **the 5C mitigation is DELIVERED.** `scripts/env/capture.sh` has a "
       "floor-relative two-dimensional precondition, a cool-down whose timeout is a "
       "failure rather than a silent continue, and an interleaved arm sequence "
       "generated in one place. Targets are floor-relative because an absolute 40 °C "
       "target is unsatisfiable on this machine: the idle floor measured 42.4 °C and "
       "moved to 45 °C within two hours of ordinary non-GPU work, which is larger than "
       "the whole 2.0 °C tolerance.")

status("RV-40",
       "7.7.0 installed and verified by a functional resolve, not by `--version`",
       "2026-11-29: 5D step 5 installs the lock, which pins pip itself at 26.3 "
       "alongside pip-tools 7.7.0, so the coupling this row is about is exercised on "
       "independent state for the first time.")


# ---- 4. STATUS-LOG: correct the 2026-11-26 row (F68) --------------------

LOG26_OLD = (
    "Fourteen findings (F54 to F67), three process notes (P-29 to P-31), one decision "
    "(D-45), one risk (RV-40). Four commits"
)
LOG26_NEW = (
    "Fourteen findings (F54 to F67), three process notes (P-29 to P-31), one decision "
    "(D-45), one risk (RV-40). **Five commits, not four.** This row named four and "
    "omitted `23a7ebd`, *docs: bring the three public registers current to "
    "2026-11-26* — so the commit this row left out is the one that updated the "
    "registers. Corrected 2026-11-29 against `git log` on an unshallowed clone (F68). "
    "**F68 records that this row understates the day in four ways. Only this one is "
    "enumerated in any record; the other three are written down nowhere and stay "
    "owed.**"
)
edit("log-26nov", LOG, "log_correction", "F68",
     LOG26_OLD, LOG26_NEW)


# ---- 5. STATUS-LOG: three new rows --------------------------------------

ROW_27 = (
    "| 2026-11-27 Fri | WD14 | One commit, `0f6b343`: `scripts/env/setup.sh` and its "
    "ten-assertion contract test, 136 insertions, written in the CORE order — "
    "derivation, then tests seen to fail, then implementation. Four of section 2's "
    "seven pinned shell items are **absences**, and the script refuses to be executed "
    "rather than sourced, because an executed copy exits 0 having changed nothing "
    "(D-46, V27). F45's components all measured: the 5D rebuild budget is **19.53 "
    "GiB** by two agreeing routes (V28). The mentor began cloning and reading the "
    "public repository at session start, which produced F76 within minutes. D-42's "
    "hooks passed in production with no hand-verification | 5B's reading → 5D | "
    "**5.0 h** stage and **0.0 h** parallel, both stated 2026-11-28. Row added "
    "2026-11-29; no row existed for this day |"
)

ROW_28 = (
    "| 2026-11-28 Sat ★ | WD15 | The longest session of the project. **Four commits:** "
    "`c7127f2` `capture.sh`, `capture.py` and a 17-assertion contract test seen to "
    "fail at case 0 with both artefacts absent · `2f14303` all six decision records "
    "carried to `accepted` with fourteen blocking fixes, applied by a guarded script "
    "and read back out of the files before committing · `8148598` `run` wired to its "
    "own preflight after F103, nineteen assertions green · `d6895c9` `ENVIRONMENT.md` "
    "brought current before the rebuild runs on it. **Review Part 1 held under CR-14 "
    "/ D-48:** the 4E explain-back **PASSED** — prose phase NOT YET on three gaps, "
    "then PASS after a targeted re-read, then the implementation phase PASS from a "
    "blank file, reconstructed rather than transcribed on the evidence of six "
    "independent divergences from the original — and the **light audit ran, A1 · A3 · "
    "A5 all PASS**, with the full-history secret scan clean over all 70 commits across "
    "both refs, the first since the 2026-11-24 repack. **5C CLOSED**, three artefacts "
    "of three. **5B's blocking pass CLOSED:** six records read against "
    "`ADR-TEMPLATE.md`'s ten sections and four acceptance rules, every record passing "
    "both, 10 of 10 and 4 of 4 in every case. **5D started:** the second distribution "
    "exists, `Ubuntu` stayed default, and the CUDA repository was configured from the "
    "working machine's own apt state rather than from vendor instructions. Thirty-four "
    "findings (F79–F112), two rulings (D-47 the global git email, after eight asks; "
    "D-48 the two-part review), one change request adopted (CR-14). **Thirty of the "
    "thirty-four findings were the mentor's own**, six of them against artefacts the "
    "mentor had written or cards it had issued that same day | 5D steps 3–12 | **NOT "
    "STATED.** Availability given as 13 h at 13:12 and revised at 17:10 to \"till 12 "
    "am\"; the session spanned 11:49 → 22:50, 11.0 h elapsed, and elapsed is not "
    "worked (P-19). Apportionment owed at Part 2 on D-38's precedent. Row added "
    "2026-11-29; no row existed for this day |"
)

ROW_29 = (
    "| 2026-11-29 Sun | WD16 | **PROVISIONAL — THE DAY IS NOT OVER. This row is "
    "finalised at CLOSE SESSION and must not be read as a complete account.** No "
    "commits yet. **5D step 3 CLOSED:** the CUDA toolkit installed with the version "
    "pinned explicitly to `13.2.2-1`, because the wsl-ubuntu repository retains older "
    "point releases and a bare install would drift the day the candidate moves; 3345 "
    "MB fetched at 2201 kB/s in 25 min 19 s; `du` reads **4.8G** on the toolkit and "
    "**2.4G** on `/opt/nvidia`, both exact matches for the budget's components (V28). "
    "**Host-state row 3 PASS** — all five Nsight packages at their exact pinned "
    "versions, readable at step 3 rather than step 7 because the toolkit metapackage "
    "installs them (F117), with `ubuntu-insights` returned as a sixth grep line "
    "exactly as the row warns (F27). **F108 CLOSED:** both `config-common` packages "
    "resolve to 13.3.29-1, matching the working machine. **The apt-package comparison "
    "is identical across both distributions** — 68 rows, md5 "
    "`09535e42b2f8335100f034887e8b6c9e` on each. Repository cloned into the fresh "
    "distribution (F112) at `d6895c9`, 90 tracked files. **Step 4 CLOSED**, virtual "
    "environment on Python 3.14.4 confirmed from its own interpreter. **Step 5 FAILED "
    "once and is running again:** the first attempt died on `incomplete-download` at "
    "16.0 MB of a 404.9 MB wheel; sixty-second probes then measured PyPI at 171 kB/s "
    "against NVIDIA's CDN at 1948 kB/s **within the same minute**, so the link is "
    "sound and the route to PyPI is not. **CR-15 ADOPTED:** `--no-cache-dir` is "
    "dropped for a rebuild on a fresh distribution, whose own cache is empty and is "
    "recorded empty as a precondition, and the step gains `--resume-retries`, "
    "`--retries` and `--timeout`. Findings F113–F129, of which **F127 was raised and "
    "withdrawn the same day** | 5D steps 6–12 → `ENVIRONMENT.md` pass → 5E → gate 05 "
    "| **NOT STATED — PROVISIONAL.** Two sittings, 00:56–01:45 and 11:04 onward; "
    "elapsed is not worked (P-19). Finding F113: week 3 closes tonight, so D-29's "
    "divisor changes according to which day Part 2 is held on |"
)

A_NOTES = "\n## Notes\n"
edit("log-new-rows", LOG, "log_rows_added", "3 new rows; 29 Nov PROVISIONAL",
     A_NOTES, "\n" + "\n".join([ROW_27, ROW_28, ROW_29]) + "\n" + A_NOTES)


# ---- 6. AMENDMENTS: three new entries -----------------------------------

AM_NEW = """
## AM-11 · 2026-11-28 · The git author identity is set globally to the GitHub noreply address (D-47)
- **What:** `user.email` is set **globally** on this machine to the GitHub noreply address, not only repository-locally. Every repository on this machine, now and later, commits with it by default, including the fresh clone made at 5D.
- **Why:** option (a) of three, ruled by the builder after the question had been asked eight times. (b) leave it global-unset and set repository-local by hand after every clone — correct only as long as nobody forgets, and 5D is the first of many clones. (c) unset it entirely — git then refuses to commit, which is loud but fails at the commit rather than before it. This amendment extends D-43's rule that git identity settings are never changed without the builder's explicit approval.
- **Evidence:** verified **behaviourally, never by reading the setting**: a throwaway `git init` plus an empty commit returned the noreply address on both `%ae` and `%ce`, and `GIT_AUTHOR_EMAIL` and `GIT_COMMITTER_EMAIL` are confirmed unset — an environment override is the one mechanism a config read-back cannot see. Finding F39 CLOSED. Corroborated 2026-11-29: option (c)'s behaviour was observed directly on the fresh distribution, which has no identity and refuses to commit (F119), and that also establishes that a global setting does **not** cross a WSL distribution boundary.
- **DoD impact:** none. No CORE line changes. D-42's attribution policy is unaffected and is enforced by two pre-commit hooks.

## AM-12 · 2026-11-28 · The weekly review becomes two parts, holdable on different days (CR-14)
- **What:** **Part 1, gate inputs** — the phase's explain-back and the light audit A1/A3/A5 — **must precede the gate.** **Part 2, governance** — the forecast and its divisor, change requests, the RV-23 ruling and hours apportionment — **may follow the gate, and is a hard condition on opening the next stage.**
- **Why:** the concrete failure it prevents is a gate that cannot be reached without also holding a 2–3 hour governance session the same day, so schedule pressure on the governance half propagates into the gate, and the observed response is to move the whole review and silently take two gate inputs with it. That was four minutes from happening on 2026-11-27. The alternative was to keep them coupled, which every one of the 27 remaining gates would inherit, making every gate day a review day.
- **Evidence:** Part 1 was held under this rule on 2026-11-28 — the 4E explain-back PASSED and the light audit ran A1/A3/A5 all PASS — which is the only reason gate 05 is reachable without a full review day.
- **DoD impact:** none on CORE. One ordering caveat recorded 2026-11-29 as finding F129: this amendment binds Part 2 to opening stage **07**, while RV-38 independently requires Part 2 before stage **06**, because gate 06's own GO criterion is written in the retired day calendar and cannot be evaluated until that change request is ruled. The ordering lives in RV-38's row, not here.

## AM-13 · 2026-11-29 · `--no-cache-dir` is dropped for a rebuild on a fresh distribution (CR-15)
- **What:** `ENVIRONMENT.md` §3 step 5 installs the hash-pinned lock **without** `--no-cache-dir` when the rebuild runs on a fresh WSL distribution, and records as a precondition that the distribution's own pip cache is absent (`test ! -d ~/.cache/pip`, result written down). `--no-cache-dir` remains **required** for any rebuild on a distribution that has installed this project before. The step also gains `--resume-retries`, `--retries` and `--timeout`, which it previously did not specify at all (F123).
- **Why:** measured on 2026-11-29. With no cache and no resumption, every timeout discards the partial transfer and restarts the wheel from zero; the 404.9 MB cuBLAS wheel died at 16.0 MB. Five wheels in this lock exceed 200 MB and torch is 539.2 MB, which at the measured PyPI rate of 171 kB/s is 1 h 35 min of uninterrupted connection for one file. The step had no completion guarantee on this link. The flag's primary stated reason — that a rebuild warmed by the old machine's cache is not a fresh-distribution rebuild — **does not apply on a fresh distribution**, whose cache is its own and empty; the distribution boundary already provides that isolation, and an explicit emptiness check proves it where the flag merely declined to read it. The secondary reason, keeping 2.85 GiB out of the footprint, is a disk argument against 56.29 GiB free, and step 11 already deletes that cache as part of F77's test.
- **Evidence:** the failed install and its `error: incomplete-download`; sixty-second probes measuring PyPI at 171 kB/s against `developer.download.nvidia.com` at 1948 kB/s within the same minute; the download total measured at 3,063,595,812 bytes across 82 of 82 packages, matched to the lock by sha256 and agreeing with V26's independently computed figure to 414 bytes. Precondition recorded on the run: *PRECONDITION OK: no pip cache on this distribution*.
- **DoD impact:** none on CORE. One consequence worth recording: under the original `--no-cache-dir`, `~/.cache/pip` was never created, so step 11's F77 test would have deleted nothing and measured nothing — a test that passes on an empty input (F124). With the cache enabled the test has 2.85 GiB of real cache to delete and can produce an answer.
"""

edit("amendments", AMD, "amendments_added", "3 owed amendments including CR-15",
     "", AM_NEW)   # empty anchor = append to end of file; handled specially


# --------------------------------------------------------------------------
# Machinery
# --------------------------------------------------------------------------

def row_count(text, pattern):
    return len(re.findall(pattern, text, re.M))


def main():
    root = os.getcwd()
    for p in (REG, LOG, AMD):
        if not os.path.isfile(os.path.join(root, p)):
            print(f"FAIL: not found: {p}", file=sys.stderr)
            print("Run this from the repository root.", file=sys.stderr)
            return 2

    originals = {}
    for p in {e["path"] for e in EDITS}:
        with open(os.path.join(root, p), encoding="utf-8") as fh:
            originals[p] = fh.read()

    before = {
        "register_rows": row_count(originals[REG], r"^\| *(?:RV-\d+|R\d+) *\|"),
        "log_rows": row_count(originals[LOG], r"^\| 20\d\d-"),
        "amendments": row_count(originals[AMD], r"^## AM-\d+ "),
    }

    # --- validate every anchor against the ORIGINAL text ---
    failures = []
    verified = 0
    for e in EDITS:
        # re-run guard: refuse any edit whose own output is already in the file
        if e["replacement"] and e["replacement"] in originals[e["path"]]:
            failures.append(f"  {e['id']:<12} in {e['path']}: ALREADY APPLIED — its "
                            f"replacement text is already present  [traces: {e['traces']}]")
            continue
        if e["anchor"] == "":
            verified += 1          # append-to-end needs no anchor
            continue
        n = originals[e["path"]].count(e["anchor"])
        if n != 1:
            failures.append(f"  {e['id']:<12} in {e['path']}: anchor matched {n} times "
                            f"(need exactly 1)  [traces: {e['traces']}]")
        else:
            verified += 1

    if failures:
        print("ANCHOR VALIDATION FAILED — NOTHING WRITTEN\n")
        print("\n".join(failures))
        print(f"\n{len(failures)} of {len(EDITS)} anchors bad. No file was touched.")
        return 1

    # --- build all new contents in memory ---
    updated = dict(originals)
    for e in EDITS:
        if e["anchor"] == "":
            updated[e["path"]] = updated[e["path"]].rstrip("\n") + "\n" + e["replacement"]
        else:
            updated[e["path"]] = updated[e["path"]].replace(e["anchor"], e["replacement"], 1)

    # --- write atomically; roll back anything written if one fails ---
    written = []
    try:
        for p, text in updated.items():
            full = os.path.join(root, p)
            tmp = full + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                fh.write(text)
            os.replace(tmp, full)
            written.append(p)
    except Exception as exc:                                    # noqa: BLE001
        for p in written:
            with open(os.path.join(root, p), "w", encoding="utf-8") as fh:
                fh.write(originals[p])
        print(f"WRITE FAILED: {exc}\nRolled back {len(written)} file(s). "
              "Repository is unchanged.", file=sys.stderr)
        return 3

    # --- read back from disk and re-check every replacement ---
    readback = {}
    for p in updated:
        with open(os.path.join(root, p), encoding="utf-8") as fh:
            readback[p] = fh.read()

    bad = [e["id"] for e in EDITS if e["replacement"] not in readback[e["path"]]]
    if bad:
        for p in written:
            with open(os.path.join(root, p), "w", encoding="utf-8") as fh:
                fh.write(originals[p])
        print(f"READ-BACK FAILED for: {', '.join(bad)}\nRolled back. "
              "Repository is unchanged.", file=sys.stderr)
        return 4

    after = {
        "register_rows": row_count(readback[REG], r"^\| *(?:RV-\d+|R\d+) *\|"),
        "log_rows": row_count(readback[LOG], r"^\| 20\d\d-"),
        "amendments": row_count(readback[AMD], r"^## AM-\d+ "),
    }

    cat = {}
    for e in EDITS:
        cat[e["category"]] = cat.get(e["category"], 0) + 1

    print("5D REGISTERS PASS — APPLIED")
    print(f"  anchors_verified      {verified} of {len(EDITS)}")
    print(f"  rows_restored         {after['register_rows'] - before['register_rows']}"
          f"   ({before['register_rows']} -> {after['register_rows']}),"
          f" from {cat.get('restore_unknown', 0) + cat.get('restore_recovered', 0) + cat.get('restore_block', 0)}"
          f" insert edits")
    print(f"  rows_updated          {cat.get('status_update', 0)}")
    print(f"  scope_sentences       {cat.get('scope', 0)}")
    print(f"  log_rows_added        {after['log_rows'] - before['log_rows']}"
          f"   ({before['log_rows']} -> {after['log_rows']})")
    print(f"  log_rows_corrected    {cat.get('log_correction', 0)}")
    print(f"  amendments_recorded   {after['amendments'] - before['amendments']}"
          f"   ({before['amendments']} -> {after['amendments']})")
    print(f"  files_changed         {len(updated)}   {', '.join(sorted(updated))}")
    print("  committed             no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
