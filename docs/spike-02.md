# SPIKE-02 · the schedule-premise spike

**Adopted:** D-75, 2026-12-08. **Opened:** 2026-12-09 (WD26).
**Question:** how many hours, from zero, to one fp64-gradcheck-green Triton K1
forward and backward?

**Hard constraints.** 8.0 h hard stop. Code in `spikes/02/`, never imported by
`src/`. **No timing and no speedup number** - `PROTOCOL` and `PREDICTIONS` are
not frozen until gate 10 and control C1 forbids results before the tag.
Correctness by `torch.autograd.gradcheck` in fp64 against a plain PyTorch
composition. The kernel is thrown away; stage 17 rewrites it against
`DESIGN-K1.md`.

**Decision rule - OPERATIVE FORM, two-valued (D-87, 2026-12-10).**
- **Green by 8.0 h** -> record the measured elapsed time; code multiple near
  1-2x; re-baseline the schedule in months.
- **Not green at 8.0 h** -> record the result as exactly `NOT GREEN IN 8 HOURS`
  and raise a scope change request against the brief. Evidence-led, not a
  capitulation.

The rule is read once, on the figure this file records, and it cannot move
afterwards.

**Superseded wording, preserved - do not treat as operative (F347, D-87).**
As fixed on 2026-12-08, before any run, the rule read:

> - <= 8 h  -> code multiple near 1-2x; re-baseline in months.
> - 8-16 h  -> 2-4x; scope survives whole, the date moves hard.
> - > 16 h, or not green -> a scope change request against the brief is the
>   correct answer, evidence-led rather than a capitulation.

**Why it was superseded.** The 8.0 h hard stop above makes the `8-16 h` band
and the `> 16 h` clause unreachable: no elapsed figure above 8.0 h can ever be
measured, so two of the three branches could not fire. The rule as drafted read
as though the clock could run to 16 h while its own hard constraint stopped it
at 8. That is the inverse-defect class this project already records twenty
members of - a check whose branches exclude the cases that could satisfy them.

The builder ruled on 2026-12-10: keep the hard stop, make the rule two-valued,
and keep this wording visible rather than rewriting the 2026-12-08 decision
silently. **The information loss is accepted explicitly: a kernel that would
have gone green at hour 9 is recorded identically to one that never goes green.**
That cost buys a strictly bounded measurement.

## Hours ledger - this file is the only home for the spike's own hour count (D-81)

| Date | Hours this sitting | Cumulative | What was done |
|---|---|---|---|
| 2026-12-09 | 0.0 | 0.0 | step 2 scaffolding supplied by the mentor — not spike time (D-83 b) |
| 2026-12-10 | 7.33 | 7.33 | clock start 14:10:26 IST to SITTING 1 STOP GREEN 21:30:25 IST, one sitting. Forward, backward, autograd wrapper, six-shape validation, suite 8/8 green |

**Not spike time:** reading the derivation, the fp64 capability probe, reading
the learning resources, preparing the editor and environment, defining the
clock instrument, and any review of this document.

### Clock record (D-83 b: the clock starts at the first line of Triton)

Wall-clock times are machine readings from `date -Iseconds`, transcribed from an
untracked append-only log, never recalled. Elapsed is computed from the
timestamps, not counted. Rows are written at EVENTS, to a resolution of 0.25 h -
not on a fixed interval, because a row every 15 minutes would spend about 6 % of
the measurement recording the measurement.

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
zone-aware one did not.

| Event | Wall clock (IST) | Elapsed (h) |
|---|---|---|
| Clock start - first Triton line written | 2026-12-10T14:10:26+05:30 | 0.00 |
| Hard stop falls at (start + 8.0 h) | 2026-12-10T22:10:26+05:30 | 8.00 |
| SITTING 1 STOP GREEN | 2026-12-10T21:30:25+05:30 | 7.33 |

Elapsed is derived from the log's own timestamps by `k1_audit.py`, never counted
or transcribed. The complete twenty-event log is preserved at
`spikes/02/evidence/k1_clock.log`, sha256
`bb80b55d19774009121330961ef71ab484759724765e7bfa280ae35778d021fd`, byte-identical
to the source verified with `cmp`. This table carries only the boundary events,
because hand-copying a machine record into a table is how a figure stops
agreeing with its artefact. Two logs aborted during setup, before any Triton
existed, are preserved outside the repository as `~/k1_clock.log.aborted` and
`~/k1_clock.log.aborted2` and form no part of the measurement.

Events that earn a row: clock start · each assistance intervention · each test
run and its verdict · forward agreeing with the oracle · backward agreeing ·
gradcheck passing · an automatic **HEARTBEAT** once per hour · the stop.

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
not yet have one. It was never exercised.

### Assistance log (D-88, 2026-12-10)

**The builder is the kernel author.** Assistance is permitted and the clock
never pauses for it. Permitted: teaching Triton concepts, explaining syntax,
diagnosing errors, interpreting test failures, suggesting debugging approaches,
and reviewing code the builder has written. **Not permitted: writing or
supplying the complete kernel implementation.** The final figure is labelled
ASSISTED and the clock is never adjusted to exclude assistance time.

**Nine asks across five logged intervals. ASSISTED.**

An interval opens at the first ask and closes at the logged return to the editor
(F356); asks inside an open interval are one continuous assisted stretch.

| # | Interval (IST) | Asks | Logged window (not assistance duration) | What was supplied |
|---|---|---|---|---|
| 1 | 14:48:22 -> 15:05:43 | 14:48:22 build order for the kernel | 17 min 21 s | Four-stage build order; the Triton concept table; the eps-as-pointer gotcha; the scratch-comparator suggestion |
| 2 | 15:08:01 -> 15:10:21 | 15:08:01 T1.1 scaffold verification and comparator setup | 2 min 20 s | The `_k1_fwd` skeleton - parameter list plus nine numbered placeholder comments - and `scratch.py`. **Logged after the guidance, so the timestamp records when it was written down, not when it was asked** |
| 3 | 15:11:20 -> 15:39:36 | 15:11:20 reference-module import and fp64 probe · 15:32:17 review of steps 1-6 and step 7 | 28 min 16 s | Confirmation that steps 1-3 matched the skeleton; the `other=0.0` count check and why masked lanes are undefined rather than zero. **Ask 2 logged after the guidance** |
| 4 | 15:42:27 -> 19:15:23 | 15:42:27 and 15:43:52 stride correction and forward-wrapper guidance · 19:10:31 expand validation to the remaining five shapes | 3 h 32 min 56 s | **F355** - the stride constraint applied to the loads and not the stores; the wrapper specification (`empty_like`, `BLOCK`, the launch line, the contiguity assert). **This window contains 3 h 26 min 39 s between its own asks 2 and 3, with no ask and no exchange at all. It is overwhelmingly solo work and must not be read as assistance (F357)** |
| 5 | 19:22:27 -> no resume logged | 19:22:27 negative-control validation and F355 verification · 19:25:38 backward derivation and implementation review | **UPPER BOUND, at most 2 h 07 min 58 s, bounded by the stop at 21:30:25 - NOT a confirmed duration** | The negative-control command that proved the comparator could fail; the backward equations restated; the `[M,N]` partial-buffer layout; the `_k1_bwd` skeleton (nine numbered comments); the `_K1TritonFunction` skeleton; three gotchas - `.contiguous()` on incoming gradients, `g_h` never `None`, padded lanes already safe; the test order |

**Cumulative logged-window duration across intervals 1-4: 4 h 20 min 53 s.**
Including interval 5's upper bound, the sum of all five logged windows is **at
most 6 h 28 min 51 s**, bounded by the stop.

**That total is NOT time receiving assistance and must never be quoted as one.**
The windows absorb solo work, by F357, and interval 4 is the proof: 3 h 26 min
39 s of its 3 h 32 min 56 s has no ask in it. Two intervals also record that
their ask was logged after the guidance, so the ask timestamps mark when an
entry was written, not when a question was put.

**The defensible assistance figures are the count - nine asks across five logged
intervals - and the "what was supplied" column.** No duration is reported as
time receiving assistance, and no resume event was invented to close interval 5.

A substantive intervention is any exchange that changes what the builder writes
next. Reading a resource is not an intervention; being handed a corrected line
is. Time spent is wall-clock from ask to resumption, to 0.25 h.

## Result

**GREEN at 7.33 h elapsed, ASSISTED.**

Decision rule, operative form (D-87): green by 8.0 h -> code multiple near
1-2x; re-baseline the schedule in months.

**The measurement.** Clock start `2026-12-10T14:10:26+05:30`, at the first line
of Triton (D-83 b). `SITTING 1 STOP GREEN` logged `2026-12-10T21:30:25+05:30`.
Elapsed 7 h 19 min 59 s = **7.33 h**. Margin under the 8.00 h hard stop:
40 min 01 s.

**What establishes time-to-green, and what does not.**
- **7.33 h - LOGGED, and the figure of record.** The `SITTING 1 STOP GREEN`
  event, derived from the clock log by `k1_audit.py`.
- **approximately 7.21 h - TRANSCRIPT CORROBORATION.** The 8/8 result was
  reported in session at 21:23 IST. That message carries minute precision only,
  so the elapsed figure at that point lies between 7 h 12 min 34 s and
  7 h 13 min 33 s. It establishes that green had occurred by then. Evidence from
  outside the clock log, recorded as exactly that.
- **20:51:59 IST - [UNKNOWN], and NOT USED.** A terminal timestamp appears in
  the same report. **Its relation to the suite run is not established, so it
  cannot establish time-to-green and no elapsed figure is derived from it.**

The logged stop and the transcript corroboration both place green before the
8.00 h hard stop. No clock event was added retroactively, and the unknown
timestamp is recorded for completeness only.

**Recorded as ASSISTED (D-83 c, as amended by CR-103 and D-92).** The LOWER
BOUND classification is withdrawn: its stated justification was that a genuinely
unaided K1 would take longer, which is a claim about unmeasured work, and its
stated basis was a three-way decision rule that D-87 had made two-valued the
same day. The bias direction stays visible by naming the supplied material and
the mechanism, with no inequality asserted against an unaided run.
This is a measurement of an **ASSISTED**
implementation. **It is not an estimate of unaided implementation time, and no
such estimate is made or implied here.** What the label records is that material
which would otherwise have had to be produced was supplied or omitted: the
step-1 derivation; the test suite with its six wrong kernels; the forward and
backward kernel skeletons, each a parameter list plus nine numbered placeholder
comments; the `_K1TritonFunction` wrapper structure; the `scratch.py`
comparator; and the second reduction kernel, omitted entirely in favour of
`dw_part.sum(dim=0)` (D-85), so this kernel performs no cross-row reduction at
all. **Authorship, stated to what the record establishes (F366, 2026-12-11).**
The computation statements in both kernel bodies were written by the builder
against supplied numbered comments. **Two exceptions are on the record:** the
forward's store index expressions were corrected on instruction (F355), which
this document's own definition of a substantive intervention counts as being
handed a corrected line; and the backward body was written from equations
restated in the same exchange that supplied its skeleton. Beyond those, no
line-level attribution is established, because the assistance log records what
was supplied, not who typed each line. Nine asks
across five logged intervals; see the assistance log. Whether an unaided
implementation would differ, and by how much, is not measured here and is not
inferred.

**Evidence.**
- `spikes/02/k1_triton.py` sha256
  `117c32bc090e5f7a8230be2332427ba567eb6eeab254d95654fd3eb02bc50127`, mode 644
- `spikes/02/evidence/suite_green.txt` sha256
  `6c57416088cc5a11d76000237b5034237c76423ebbd42cc77d65fd0724a9f5e0`
- `spikes/02/evidence/k1_clock.log` sha256
  `bb80b55d19774009121330961ef71ab484759724765e7bfa280ae35778d021fd`
- Post-stop verification run (D-91): `PASSED 8/8 SECTIONS`, exit 0. Not spike
  time - the clock was already closed and could not be affected.
- Section E: six shapes within 1e-10, worst actual discrepancy ~2.0e-14;
  `gradcheck True`; `dw` bit-for-bit identical across two runs.
- Environment: torch 2.15.0+cu132, triton 3.9.0, CUDA True, GTX 1650, SM_75.
  fp64 throughout, no dtype casts (D-84).
- NumPy absent (F342). PyTorch warns on import; nothing else is affected, and no
  package was installed inside or after the measurement window (D-82).

Exactly one of three forms, and no other wording (D-87, D-89):

1. **Green at `H.HH` h** elapsed, ASSISTED. Decision rule -> code multiple near
   1-2x; re-baseline the schedule in months.
2. **`NOT GREEN IN 8 HOURS`**, ASSISTED. Decision rule -> scope change request
   against the brief.
3. **`INTERRUPTED - NO MEASUREMENT`** at `H.HH` h, ASSISTED. **The decision rule
   is NOT invoked**: it reads a completed measurement and an interrupted run
   produces none. Spike SUSPENDED, resumes with the remaining budget. Valid only
   at or before 7.0 h elapsed, and only with clock-log evidence of free space
   below 48,318,382,080 bytes at the stopping event, or a literal out-of-space
   error. Two sittings maximum.

**Form 1 was taken.** `H.HH` resolves to **7.33**. This block is preserved as
the pre-registration it was - written before the run and kept unedited, so that
the wording of every possible result was fixed in advance of knowing which one
occurred.

No estimate of how much longer a non-green run needed is recorded. That estimate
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
stride parameter, with at least one test on a non-contiguous input.

## Environment, measured 2026-12-09 (WD26) - before the clock started

`env/requirements.lock` holds **82** hash-pinned names. This working
distribution has **71** packages installed by name, and **14** locked names are
absent. **F368: 82 - 14 = 68 locked names present, so the 71 includes three
installed packages the lock does not name, and those three are `[UNKNOWN]`.** Of
the 14,
freeze` omits `pip` by default). **At most 13 genuinely absent, and this is a
bound rather than a point** - the exact figure needs the lock's own
instrument, whose prescribed form cannot pass (F171).

Absent: `pytest` `iniconfig` `pluggy` (test runner) · `mypy`
`mypy-extensions` `pathspec` (type checking) · `ruff` (linting) · `numpy`
(RV-36, off-GPU kernel testing) · `jaraco-classes` `jaraco-context`
`jaraco-functools` (transitive) · `ast-serialize` `librt` (`[UNKNOWN]`).

**F342.** Gate 05 proved the stack can be rebuilt from `ENVIRONMENT.md` on a
fresh distribution, and its 82-of-82 byte-identical lock evidence came from
that distribution, which step 14 destroyed. It never claimed the WORKING
distribution matches its lock, and nothing since has checked.

**D-82.** This spike's tests run as a plain `python3` script, not pytest.
Installing thirteen packages now would change the environment inside a
measurement window and put an environment repair inside the spike's hour
count. The gap is repaired at `ENVIRONMENT.md`'s correction pass, already a
hard condition on opening stage 15 (D-57).
