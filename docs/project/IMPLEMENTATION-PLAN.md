# FusionGap · Implementation plan

Produced by stage 06 item 6A, **revision 2 · 2026-12-04 · second pass — proposal complete**, and
extended since: **section 13 appended 2026-12-05** (builder's ruling, placement only — its technical
method is explicitly not approved), **sections 14, 15 and 16 appended 2026-12-08** by items 6B, 6F
and 6C, and **section 12.4's phase ordering corrected 2026-12-08** (F318 → D-72).
**"Revision 2" names 6A's own content; every section after 12 is a later item carrying its own date
(F315).**
**Proposal complete** means the work breakdown is written for every stage. It does NOT
mean any estimate is validated, any assumption tested, or any gate passed. Every hour in
this file is a plan box, a judgement or a derived residual; the `Measured` column is empty on all
154 packages that have one.
Governs the work breakdown and the estimates for stages 07-32. The timeline lives in
`TIMELINE.md` (6E) and the risk baseline in `RISK-REGISTER.md` (6D).

## 0 - Status and scope of this revision

**Complete in this revision:** the work breakdown and estimates for **all 22 remaining
stages, 07-32**, in **158 work packages** - the 32 packages for the four kernel stages
**17, 18, 21, 22** written at the first pass and **carried forward unchanged**, plus
**126 packages** added at the second pass. The four kernel stages still hold **142 h** of
the plan's 382 h and **142 of the 230 h core**; **no figure in them has moved.**

**The second pass, and what reading the plan file established.** Stages **07-16, 19, 20,
23-32** - **22 stages** - are decomposed in sections 8 to 11. Their stage boxes were read
out of the plan file on 2026-12-04 and every phase subtotal was reconciled against them
independently of the plan's own summary (section 12). **Of the 26 stages 07-32, 21 carry
no sub-stage hour figures at all; only 17, 18, 21, 22 and 26 do** - enumerated stage by
stage in section 12.1. **So 21 of the 22 stages decomposed at the second pass have
packages that are ALLOCATIONS of a read stage box rather than read figures** - finding
F207, and the reason every such row carries Basis `judgement`. Stage 26 is the one
exception and its five read figures carry `plan box`.

**This file states no measured result about this project.** Every hour figure below
is a plan box, a judgement or a derived residual, labelled as such. The `Measured`
columns are empty by design and are filled from execution, never from a revised
estimate.

## 1 - The evidence base, and its two limits

6A's instruction is *"WBS + estimates from spike evidence"*, with three parts: work
packages of one day or less; the CUDA boxes scaled by the 4E band and the Triton
boxes by 4B effort; and a separated correctness box and optimization box per kernel
x language (control C11).

One working day is **8.5 h** (AM-05).

### 1.1 - The 4E band: GREEN, so the CUDA boxes are unchanged

4E closed **GREEN** on 2026-11-22 (`STATUS-LOG.md`). Item 6F's rule is *Green -> as
planned*. Stages **18 and 22 therefore stand at 32 h each**, unchanged - a result
read from the band, not a default taken for want of information.

### 1.2 - The 4B scaling cannot be executed (finding F199)

6A requires the Triton boxes to be scaled *"by 4B effort"*. **No measured 4B effort
exists.** `AMENDMENTS.md` records "spikes 4A and 4B ~4.5 h **on estimate**", bundled
across two spikes, and the 2026-11-22 session logged 10.0 h while closing seven
spikes, so no spike in this project has an individually attributed hour figure.
4B was also a smoke test - does Triton run on compute capability 7.5 - rather than a
kernel implementation, so **no mapping from its effort to a 38 h implementation box
is defined even if the hours existed.**

**Consequence, recorded rather than worked around: stages 17 and 21 stand at 38 h and
40 h unscaled.** F199 closes when stage 17's correctness box produces the project's
first measured code-velocity figure.

### 1.3 - What this re-estimate does not establish (finding F200)

**6A re-estimates the plan against the plan.** Of its two scaling inputs, one returned
"no change" (1.1) and one does not exist (1.2). The plan's **382 h total stands, and
the 308 h remaining to v1.0.0 stands.**

That confirms the plan's arithmetic and leaves its **accuracy untested**. These boxes
were written before any kernel existed, and this project holds **no measurement of its
own velocity on code**: `src/` and `tests/` were empty when this file was written. The
cumulative conversion rate of **13.8 % (22 boxed h / 159.5 logged h), as measured on
2026-12-04**, was measured entirely on document and governance stages and is not carried
onto code work here. **The figure is dated because it moves: it has declined at every one
of eleven consecutive readings, and an undated rate in a tracked document goes stale
invisibly (F216).**

**The first measured figure arrives when stage 17's correctness box runs against its
24 h.** Any schedule decision taken before then rests on judgement plus the
document-stage evidence, and must say so.

## 2 - Control C11: correctness and optimization boxes are separated

Verified against the plan file. All four kernel x language pairs carry both boxes,
and every optimization box is gated on its correctness run being green - *"only after
17E is green"*, and the same at 18F, 21F and 22F. **Eight boxes, four pairs,
separation intact.** C11 requires no change from 6A.

## 3 - Work breakdown, stages 17, 18, 21, 22

**Reading the columns.** `Box` is the plan's own figure. `Planned` is this file's
estimate: for a box the plan already sizes, it equals the box; for the sixteen
packages inside the four correctness boxes it is **engineering judgement, derived
from the plan's own item descriptions and from nothing else** - not a measurement and
not derived from any spike. `Measured` is filled from execution.

### 3.1 - Stage 17 - K1 implementation, Triton - box 38 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 17A | Learning budget (C12). Triton model: one program instance = one row; `tl.program_id`, `tl.arange`, masks, load/store, `tl.sum`, `.to(tl.float32)` for accumulation. Read the official layer-norm tutorial; cite, do not copy. Overrun > 50 % -> C2 decision at gate 17 | plan box | 6.0 | - |
| 17B | Package skeleton. `src/fusiongap/{__init__, ops/, triton/, cuda/}`; reference module moved in from 11B; backend dispatch; API-SPEC input checks; `autograd.Function` forward returns (out, h) and saves h + rstd | judgement | 6.0 | - |
| 17C | Forward kernel. Masked loads with `other=0` so padded lanes add nothing to the sum of squares; divide by the true hidden size d, never by BLOCK; h = x + res in fp32 stored in the input dtype, at the same rounding point as B1 (16A); rstd stored fp32; looped row reduction above max BLOCK | judgement | 7.0 | - |
| 17D | Backward kernels (12C formulas). Per row c = mean_row(w . g . h); dh = rstd . w . g - h . rstd^3 . c + g_h; one tensor returned as both dx and dres. dw: per-block partials into a second reduction kernel in fixed order | judgement | 7.0 | - |
| 17E | Correctness run; the correctness box ends here. T-FWD, T-GRAD fp64 (ADR-0007 path), T-GRADW, T-EDGE, T-DET via `run_gpu_tests.sh`. T-AGREE waits for stage 18 | judgement | 4.0 | - |
| | **17B-17E correctness box** | plan box | **24.0** | - |
| 17F | Optimization box, only after 17E is green (C11). `num_warps`, BLOCK, rows per program, autotuned inside the config space frozen at 10A; any addition is a disclosed deviation | plan box | 4.0 | - |
| 17G | First B1-B3 run (M7). Guard-admitted; PROTOCOL grid; B1, B2 both modes, B3. Rows only; nothing scored or interpreted yet | plan box | 4.0 | - |
| | **Stage 17 total** | | **38.0** | - |

### 3.2 - Stage 18 - K1 implementation, CUDA C++ - box 32 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 18A | Learning budget (C12, paired with T2). Thread -> warp -> block -> grid; one block per row; strided loop keeping loads coalesced; warp reduction with `__shfl_down_sync`; shared memory across warps and where `__syncthreads()` must sit; occupancy from registers, shared memory and block size, queried with `cudaOccupancyMaxActiveBlocksPerMultiprocessor` | plan box | 8.0 | - |
| 18B | Extension skeleton. `src/fusiongap/cuda/`: `.cu` templated on `scalar_t`; accumulate in `at::acc_type`; `AT_DISPATCH_FLOATING_TYPES_AND_HALF`; launch on the current stream with a launch check after every kernel; dev via `cpp_extension.load`, release via `BuildExtension` | judgement | 5.0 | - |
| 18C | Forward kernel. Same math and same rounding point for h as 17C | judgement | 4.0 | - |
| 18D | Backward kernels. Per-row dh; dw partials plus a second reduction in fixed order | judgement | 4.0 | - |
| 18E | Correctness run; the correctness box ends here. Full section 8 suite including T-AGREE against K1-Triton | judgement | 3.0 | - |
| | **18B-18E correctness box** | plan box | **16.0** | - |
| 18F | Optimization box, only after 18E is green (C11). Block size, half2/float4 vectorized loads, rows per block for small d; occupancy recorded for each config | plan box | 4.0 | - |
| 18G | Four-way K1 run: B1, B2, B3, B4, guard-admitted | plan box | 4.0 | - |
| | **Stage 18 total** | | **32.0** | - |

**VERIFY DISCHARGED 2026-12-04.** 18F and 18G were read out of the plan file:
`18F Optimization box (only after 18E is green) <= 4 h` and `18G Four-way K1 run:
B1 - B2 - B3 - B4, guard-admitted <= 4 h`. **The inference of 4 + 4 recorded above was
correct, and it was confirmed by reading rather than adopted.** Stage 18 reconciles
exactly: 18A 8.0 + the 18B-18E correctness box 16.0 + 18F 4.0 + 18G 4.0 = **32.0**,
against the plan's `<= 32 h`. No residual, no overlap. The same reconciliation holds for
stage 17 (6 + 24 + 4 + 4 = 38), stage 21 (4 + 28 + 4 + 4 = 40) and stage 22
(6 + 18 + 4 + 4 = 32).

### 3.3 - Stage 21 - K3 implementation, Triton - box 40 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 21A | Learning budget (C12). Stable logsumexp: subtract the row max; online max and sum over V tiles; masked V tail loaded as -inf and never 0, since a 0 would join both the max and the sum. Read the fused-softmax tutorial; cite, do not copy | plan box | 4.0 | - |
| 21B | Orchestration, shared with stage 22. `ops/`: chunk loop over N; chunk buffer allocated once and reused; GEMM into the custom kernel; saves per ADR-0010; nothing N.V-sized is ever saved for backward | judgement | 8.0 | - |
| 21C | Forward kernel. Per row: online max and sum of exp over V tiles into lse; gather Z[y]; loss; ignored rows to 0 | judgement | 7.0 | - |
| 21D | Backward. dZ in place = (exp(Z - lse) - onehot(y)) . grad_out / n_valid, ignored rows to 0; dH_c = dZ W; dW += dZ^T H_c in fp32 | judgement | 8.0 | - |
| 21E | Correctness run; the correctness box ends here. Full suite; agreement with B1 and with the chunked oracle; sanity check that peak memory grows with chunk size and not with N | judgement | 5.0 | - |
| | **21B-21E correctness box** | plan box | **28.0** | - |
| 21F | Optimization box, only after 21E is green (C11). V tile, `num_warps`, default chunk, inside the frozen space | plan box | 4.0 | - |
| 21G | First K3 run: B1, B2 both modes, B3, and B5 if V8. Time and peak memory per PROTOCOL; guard-admitted | plan box | 4.0 | - |
| | **Stage 21 total** | | **40.0** | - |

### 3.4 - Stage 22 - K3 implementation, CUDA C++ - box 32 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 22A | Learning budget (C12, paired with T2). Reuse the 18A block reductions for max and sum; cuBLAS from ATen via `at::cuda::getCurrentCUDABlasHandle()` and `cublasGemmEx` with fp32 output; cuBLAS is column-major, so row-major Z = H.W^T is computed as Z^T = W.H^T by swapping operands - proved on a 3x5 case first | plan box | 6.0 | - |
| 22B | Kernels. Forward row kernel (lse, loss) and in-place dZ kernel; templated; current stream; launch-checked | judgement | 7.0 | - |
| 22C | GEMM calls per ADR-0009. Tiny-shape test against `torch.matmul` before integration | judgement | 4.0 | - |
| 22D | Integration. Plugged into the 21B orchestration as `backend="cuda"` | judgement | 3.0 | - |
| 22E | Correctness run; the correctness box ends here. Full section 8 suite including T-AGREE against K3-Triton; `compute-sanitizer` on tiny shapes where it runs | judgement | 4.0 | - |
| | **22B-22E correctness box** | plan box | **18.0** | - |
| 22F | Optimization box, only after 22E is green (C11). Threads per block, vectorized loads over V, occupancy logged | plan box | 4.0 | - |
| 22G | K3 four-way run: B1, B2, B3, B4, and B5 | plan box | 4.0 | - |
| | **Stage 22 total** | | **32.0** | - |

### 3.5 - The one-day rule

**Largest package: 8.0 h, inside the 8.5 h working day. Twenty-eight packages across
the four stages, no stage total altered.**

Before this decomposition, four boxes breached the rule and they were exactly the four
correctness boxes - 24, 16, 28 and 18 h, or 2.8, 1.9, 3.3 and 2.1 working days. Every
learning, optimization and first-run box already complied. 18A at 8.0 h is the
tightest compliant package, with 0.5 h of headroom.

**Across all 158 packages the largest LIVE package is still 8.0 h** - 21B and 21D, both
written at the first pass. Of the 126 packages added at the second pass the largest is
**25F at 7.0 h**, the technical report. **The largest package across all 158 is 8.50 h** -
contingent packages 18A-1 and 22A-1 in section 4, which meet the one working day with
equality and do not exceed it. **Only two sub-stages in the whole remaining plan breached
the rule after decomposition, 26B and 26D at 16 h each**, and both are divided in
section 10.

## 4 - Contingent packages: the amber branch (finding F201)

Item 6F says *Amber -> 18A/22A learning budgets +50 %, funded from Phase IX*. Applied
to the boxes, that is 18A -> 12.0 h and 22A -> 9.0 h, **both of which breach the 8.5 h
working day that 6A requires of every package.** Two of stage 06's own items
contradict each other, and only the green band hides it.

**Resolved by splitting rather than by exceeding the constraint.** These packages are
**CONTINGENT and not live**: the band is green, so none of them is scheduled.

| Pkg | Condition | Planned | Replaces | Funded from |
|---|---|---|---|---|
| 18A-1 | 4E band re-read as AMBER | 8.5 | 18A's 8.0 h | plan box + Phase IX |
| 18A-2 | 4E band re-read as AMBER | 3.5 | - | Phase IX |
| 22A-1 | 4E band re-read as AMBER | 8.5 | 22A's 6.0 h | plan box + Phase IX |
| 22A-2 | 4E band re-read as AMBER | 0.5 | - | Phase IX |

If the band is ever re-read as amber, the uplift costs **+4.0 h on stage 18 and
+3.0 h on stage 22, 7.0 h in total, drawn from Phase IX's 48 h buffer**, and Phase IX
is no longer intact for the purposes of gate 06's criterion.

**There is a live reason this could fire.** The compiler pin is half-applied: nothing
sets `CC`, which is what torch's nvcc path reads for `-ccbin`, and the build currently
passes only because this distribution's default host compiler sits exactly at nvcc's
hard ceiling with zero headroom (F138, F181, RV-28; owner stage 15).

## 5 - Estimate total

| Scope | Hours |
|---|---|
| Stages 17, 18, 21, 22 - this revision | **142.0** |
| Stages 19, 20, 23 - decomposed at the second pass | 40.0 |
| Phase VIII, stages 24-25 - decomposed at the second pass | 48.0 |
| **Core total, phases VI-VIII** | **230.0** |
| Plan total, all stages | 382.0 |
| Closed - stages 01-05 | 22.0 |
| **Remaining to v1.0.0** | **308.0** |

**No stage total is altered by this revision.** The two scaling instructions returned
"no change" and "input does not exist" respectively (sections 1.1 and 1.2), so there
is no justification on this evidence for moving any box, upward or downward.

## 6 - Findings raised by 6A

| ID | Sev | Statement | Status |
|---|---|---|---|
| F199 | MED | 6A's instruction to scale the Triton boxes "by 4B effort" has neither a measured input nor a defined mapping. No spike in this project has an individually attributed hour figure, and 4B was a smoke test rather than an implementation | OPEN. Stages 17 and 21 stand unscaled. Closes at stage 17's first measured figure |
| F200 | HIGH | Stage 06 cannot reduce this project's conversion-rate unknown. Its two scaling inputs are a categorical band that returned "no change" and an effort measurement that does not exist, so 6A re-estimates the plan against the plan. The first measured code-velocity figure arrives at stage 17's correctness box | OPEN. The scope-or-date decision is taken at the review of 2026-12-05 on the evidence that exists, by builder ruling, and is NOT deferred to gate 17 |
| F201 | MED | Item 6F's amber branch would raise 18A to 12.0 h and 22A to 9.0 h, both breaching the 8.5 h working day that 6A item 1 requires. Two of stage 06's own items contradict each other, invisibly while the band is green | CLOSED by section 4 - contingent packages, split rather than exceeding the constraint |
| F207 | HIGH | 6A's instruction to read sub-stage boxes cannot be executed for **21 of the 26 stages 07-32**, because they carry none. Only 17, 18, 21, 22 and 26 give hours below the stage line (enumerated in section 12.1), so the other 21 are allocations of a read stage box | **CLOSED BY DISCLOSURE.** The absence is a property of the approved plan file, not a repairable defect, so disclosure IS the complete remedy: sections 0 and 12.1 state it and every affected row carries Basis `judgement`. The disclosure is load-bearing for gate 06. **This closure rests on revision 2's content; if revision 2 is not committed the closure is void** |
| F208 | LOW | Stage 26's sub-boxes sum to 46 h against its 48 h stage box. Sub-stage 26F carries no figure, so 2 h sat unattributed inside the one stage gate 06 requires to be intact as a buffer | **CLOSED.** Section 10 records 26F at 2.00 h with Basis `derived` and the arithmetic shown, so Phase IX's 48 h is fully attributed. **This closure rests on revision 2's content; if revision 2 is not committed the closure is void** |
| F216 | MED | Section 1.3 of this document stated the cumulative conversion rate as 14.6 % (22 boxed h / 150.5 logged h). That figure was already superseded when the file was committed - WD20's hours were stated after the write - and it carried no date, so a reader could not tell staleness from error. A tracked governance document stating a stale derived number is the R-G class | **CLOSED by this revision.** K.4 replaces it with 13.8 % (22 / 159.5) **as measured on 2026-12-04**, with the date attached and the reason for the date stated, because the figure has declined at eleven consecutive readings. **This closure rests on revision 2's content; if revision 2 is not committed the closure is void** |
| F218 | MED | The plan file attributes the TU117 die to this GPU on the strength of the product name. A spec attributed to the wrong die gives wrong SM counts, L2 and memory type, and F2 - the tensor-core question - rests on it | OPEN, owner 07A. 07A establishes the die from three device-reported sources before any published spec is attributed; disagreement means F2 stays [UNKNOWN] and no tensor-core statement appears anywhere (C9) |
| F219 | LOW | The six oracles have an internal order the plan file does not state. O1's acceptance rule needs a kernel of known duration above the timer floor, which is O2 calibrated against O4 | OPEN, owner 08D. Section 13.4 states the order |
| F220 | MED | The nvcc compile-only CI job has no specified toolkit or host-compiler provisioning, and RV-28's zero-headroom GCC ceiling applies to the runner as much as to the dev box. A runner image bump is a second, independent route to the same failure | OPEN, owner 15C. Provisioning specified in section 8.9; two items inside it remain unresolved pending reads of ADR-0005 and the 4G record |
| F221 | MED | The number of stages awaiting decomposition was stated as 20. The correct figure is 22: stages 07-16 (ten), 19 and 20 (two), 23-32 (ten). The wrong count appeared in the project state file and was repeated by the mentor, and this document's own pending paragraph carried it | **PARTIALLY CLOSED.** This document's instances are corrected: section 0 now reads 22 and section 12.1 enumerates the stage IDs with a reproducible method. **The project state file still carries the wrong count in two places and that half remains OPEN, owner the registers pass.** No hour figure was ever affected - the stage LIST was correct throughout |
| F222 | MED | The proposed fp64 tolerance inheritance would have let an UNVALIDATED shape pass a test and be counted as validated. A pass against a tolerance derived at a different shape is not evidence about that shape | OPEN. Inheritance WITHDRAWN; section 8.10's 16C row carries the replacement. **Closure requires implementation and verification evidence, not a written remedy** |
| F223 | MED | `k` was defined against O4's empty-event floor where 8A's empty-kernel GPU-timing floor is the correct input. The two measure different quantities, and CUDA-event timing does not measure CPU submission cost at all | OPEN. Three quantities named apart in section 8.2 and section 13.1 |
| F224 | MED | The oracle set measures no host timer resolution, while BOTH of O1's arms are host-timed | OPEN, owner 08D. `F_host` is first in the order and its measurement procedure is section 13.1.1 |
| F225 | MED | 26D-2's acceptance criterion conflated two quantization precisions' outputs, implying INT4 and INT8 should agree | OPEN. Section 10 gives each precision its own independent reference and tolerance, with quantization error measured and reported rather than used as a pass threshold |
| F226 | MED | O1's no-sync arm converges on the sync arm once the async queue saturates, and BOTH regimes are flat in L_hat, so flatness cannot detect saturation. Duration scaling does not exclude a duration-independent limit either | OPEN. Section 13.3 requires three complementary checks and yields a CLASSIFICATION, never a proof |
| F227 | MED | The proposed atol formula was not derived and relied on the approximation abs(Y_dt) approximately abs(Y_64) | OPEN. Section 8.10's 16C row carries the exact triangle-inequality pair with the e_ref < 1 condition and REFERENCE-UNUSABLE behaviour |
| F228 | MED | The proposed REGRESSION-ONLY tier depended on e_ref, which only the fp64 oracle produces, so a shape with no oracle could not use it | OPEN, owner 16C. A frozen working-dtype baseline with a reproducibility-measured threshold is the proposed remedy; the baseline mechanism is NOT yet written into this file |
| F229 | MED | The proposed regression baseline had no environment binding, so a library or device change would be absorbed into the run-to-run reproducibility threshold and blind the check permanently | OPEN, owner 16C. Manifest binding, BASELINE-STALE and C10's side-by-side rule are proposed; a field absent from capture.sh must make the comparison UNDETERMINED, never a match, and what capture.sh captures is [UNKNOWN] until read |
| F230 | MED | The saturation discriminator rested on an untested queueing model. The claim that a saturation-limited plateau sits near D is WITHDRAWN and is not restated | OPEN. Section 13.3 replaces it with three required complementary checks and the CLASSIFIED-UNSATURATED label, which travels into L_submit, F2, O1 and gate 08. X1 and X2 share T_nosync and are NOT independent evidence |
| F231 | MED | The hardened O1 and L_submit design may not fit 08D's 2.00 h allocation. The design became more rigorous and more expensive across nine review rounds and the box did not move | OPEN, owner 08D. The stage 08 box of 6 h is NOT moved and the 08D allocation is PROVISIONAL; if the work cannot fit, execution STOPS for an explicit allocation or scope decision - no silent transfer from 08A or 08B and no increase to the 382 h baseline |
| F232 | LOW | The mentor predicted 23 deleted lines for revision 2's edit from prose; the real diff deletes 20, because three of section 7's lines are repeated verbatim in their replacement and git treats them as context. **Third instance of P-34 by the mentor after F189 and F202** | OPEN. The guarded edit now asserts the deletion count against the real diff and refuses on any other value, so the count can no longer be stated from prose. Outcome is strictly better: three more lines of section 7 survive byte-for-byte than planned |
| F233 | MED | The stage counts were wrong in two places and mutually inconsistent: the pending paragraph said 20 stages lacked sub-stage hours, F207 said 22 of 26, and the named exception list (17, 18, 21, 22, 26) implies 21. 26 - 5 = 21, so neither figure was right | OPEN. Section 12.1 enumerates both quantities stage by stage with a reproducible method: 22 stages decomposed at the second pass, and 21 of the 26 stages 07-32 lacking sub-stage hours. **No hour figure was affected - the stage LIST was correct throughout** |
| F234 | MED | The command prescribed for the deletion-count proof, `grep -c '^-[^-]'`, cannot count a deleted BLANK line: the pattern needs a non-dash character after the '-', so a deleted empty line renders as a bare '-' and is never matched. The real count is 21, not 20 - original line 12, the blank between the coverage and pending paragraphs. An instrument blind to a whole class of change was serving as the preservation proof | OPEN, mine. The guarded edit now takes the count from `git diff --numstat`, which is git's own figure and involves no pattern matching, and locates deleted lines from the HUNK HEADERS rather than by matching line bodies, so a blank line cannot hide. Rule 2's class: the check could not fail on a defect it was supposed to catch |
| F235 | MED | **The mentor raised a finding and left it in chat rather than recording it, for the SECOND time in one session.** F232 was raised on 2026-12-04, omitted from this document's findings table, and added only after the builder found it missing. F234 was then raised on 2026-12-05 and omitted the same way - mentioned in a code comment reading 'Finding F234 records that', which reads as though it were recorded somewhere. The accompanying claim that F191-F234 were all preserved was FALSE | OPEN, mine. **Remedied structurally rather than by another row: refusal condition R20 in `6a_rev2.py` scans both files for every finding identifier at or above F207 and refuses unless each one has a row in this table.** A mentioned-but-unrecorded finding can no longer be shipped. F232's remedy was to add F232; that did not change the behaviour, so the remedy this time is a check |

## 7 - What 6A still owes

1. Work-package decomposition for stages **07-16, 19, 20, 23-32**, after their
   sub-stage boxes are read out of the plan file. 6A second pass, with 6B.
   **DISCHARGED 2026-12-04** at the second pass; 126 packages added in sections 8 to 11.
   The sub-stage boxes did not exist for 21 of the 26 stages, which is finding F207.
2. **18F and 18G's boxes**, read rather than inferred, and stage 18's total reconciled
   against them (section 3.2's VERIFY tag).
   **DISCHARGED 2026-12-04**: both read at `<= 4 h`, the inference confirmed by reading,
   stage 18 reconciled at 32.0.
3. The `Measured` columns, filled from execution as each package completes. **STILL OWED,
   and the only one of the three that is.** A measured
   figure is recorded **beside** its planned figure and never replaces it.

## 8 - Work breakdown, stages 07-16

**Every `Planned` figure in this section is `judgement`.** These ten stages carry no
sub-stage hours in the plan file (finding F207). Each stage box was read out of the plan
file on 2026-12-04 and allocated across the plan file's own named sub-stages, which are
the package boundaries. No sub-stage is invented, merged or dropped.

### 8.1 - Stage 07 - Hardware characterization - box 4 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 07A | Device facts and F2. CC, SM count, L2 size, shared memory per block and per SM, registers per SM, memory clock, bus width - from deviceQuery as reported, never looked up. Includes the 30-minute memory-hierarchy learning block. **F218: the die is established from device evidence BEFORE any published spec is attributed** - nvidia-smi name and PCI device id, deviceQuery SM count and bus width, memory type where reported. If the three do not agree on one die, F2 stays [UNKNOWN] and no tensor-core statement appears anywhere (C9). **D-73, 2026-12-08: RV-26's Nsight branch is ruled in this package.** One `ncu` run on the existing 4E copy kernel establishes whether the profiler can attach, which is F6 - `ncu` reporting version 2026.1.1.0 proves the package is installed, not that it can attach to and profile a kernel (Rule 1). Read against the 2026-11-21 record, where `ncu` was refused hardware counters with `ERR_NVGPUCTRPERM`, the builder ruled the counters stay restricted and F6 = no: if that ruling stands this check confirms rather than establishes the branch. About 15 minutes inside this box. Deliverable: HARDWARE-CHARACTERIZATION device section with the identification evidence | judgement | 0.75 | - |
| 07B | Bandwidth ceiling (F3, R16). Minimal CUDA-event loop, synchronize before and after; D2D copy via `tensor.copy_` and the 4E kernel; sizes from below L2 to well above it; stability bound written before running. Bytes = read + write; 5 repeats or more; median and IQR per size. Ceiling = highest median at sizes well above L2. Accept: the spec figure appears only as a labelled comparison | judgement | 1.00 | - |
| 07C | Compute ceilings (F4, R16). `torch.matmul` fp32 and fp16, square sizes to the largest that fits; FLOPs = 2*M*N*K; labelled achievable cuBLAS ceiling, never hardware peak; fp16 reduced-precision-reduction flag recorded; fp16/fp32 ratio logged as F2 evidence with no conclusion beyond the data | judgement | 0.75 | - |
| 07D | Ridge points. ridge(dtype) = compute ceiling(dtype) / BW ceiling, in FLOP/byte, one per dtype. Accept: the denominator is named in every use | judgement | 0.25 | - |
| 07E | Throttle curve (R7, C14). AC power, fixed plan; sustained GEMM load of 5 minutes or more continued until the SM clock is steady, capped at 20 minutes; telemetry per ADR-0003. **Two acceptance paths, both passes.** Throttle observed: record onset, steady-state clock, recovery time; COOLDOWN = measured recovery; validity band = the steady-state clock band. **No throttle within the cap: adverse but VALID, recorded as a result and not a failed run.** COOLDOWN is still measured - it is recovery from the loaded clock to the idle baseline, which occurs whether or not throttling did (RV-33, reproduced three times); validity band = the clock band across the soak's final third. O5 remains required either way. The soak runs unattended during 07A, so this figure is attended effort only | judgement | 0.75 | - |
| 07F | Publish. Per number: method, byte accounting, dtype, denominator, raw path. README measured ceilings and ridge points; VERIFICATION-LOG F2, F3, F4 and any late 4H results | judgement | 0.50 | - |
| | **Stage 07 total** | | **4.00** | - |

### 8.2 - Stage 08 - Benchmark harness and self-validation - box 6 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 08A | Timed region and cache policy (R19). fwd and fwd+bwd timed separately; inputs and grad_output preallocated; `.grad` set to None outside the timed region. **Cache policy DECIDED, not left open: rotating input sets, not an L2-flush buffer** - a flush needs a second kernel between iterations, adding launches to the measurement whose launch cost is under study. Rotation depth and total footprint recorded; the flush branch fires only if rotation cannot exceed L2 inside the VRAM budget, on a stated numeric trigger. **Overhead-bound threshold, an empty-kernel GPU-timing-floor comparison (F223).** Three quantities kept apart: `F_event` the event-timing resolution from O4; `F_gpu_launch` the interval an empty kernel occupies between two CUDA events, measured here; `L_submit` host submission cost, measured by host clock, NOT an event measurement. phi = F_gpu_launch / T_cell; a cell is overhead-bound when phi > phi_max; k = 1/phi_max is the multiple of the empty-kernel GPU-timing floor below which a cell is labelled overhead-bound. **phi_max = 0.10 proposed; k = 10 follows by definition and is not fixed until F_gpu_launch is measured.** If F_gpu_launch is not well above F_event it is reported as a bound and every phi inherits that label. `L_submit` separately flags a submission-bound condition, reported apart and never folded into k | judgement | 1.00 | - |
| 08B | Harness core (section 9, C8). CUDA events; synchronize before and after; 20 warmup iterations or more discarded; 5 repeats or more; median and IQR; variant order shuffled per repeat with the seed logged; 7E cooldown between groups; `reset_peak_memory_stats()` before and `max_memory_allocated()` after; `mem_get_info()` per row; telemetry across each timed region with the row valid only inside the 7E clock band; invalid rows kept with a reason; compile time taken on the first call and reported separately, never inside a timed region (R6) | judgement | 2.00 | - |
| 08C | Metadata on every row (section 16, REQ-Q5). git SHA and dirty flag (dirty means invalid), device, CC, driver, CUDA, torch, Triton, Python, power source, plan, session id - via `scripts/env/capture.sh` | judgement | 0.50 | - |
| 08D | Oracles O1-O6 (R14), each pass criterion written before it runs. **Measurement order, forced by the discriminator (F226, F230): F_host host timer resolution -> F_event (O4) -> read T_TDR (4D, V4) -> D_prov = T_TDR/10 -> O2 calibrates the spin cycles -> the L_submit sweep -> the transition bracket -> feasibility -> O1.** O2: `clock64()` spin, time proportional to cycles within tolerance. O3: copy kernel reproduces the 7B ceiling inside 7B's IQR. O4: empty region between events; resolution recorded, feeding 08A. O5: heated run started after a soak with cooldown disabled; rows MUST be flagged invalid. O6: logged variant order varies across repeats. **O1 and the L_submit sweep are specified in section 13** | judgement | 2.00 | - |
| 08E | BENCHMARK-METHODOLOGY draft; baselined at gate 10 | judgement | 0.50 | - |
| | **Stage 08 total** | | **6.00** | - |

### 8.3 - Stage 09 - Prior art and positioning - box 3 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 09A | Locate and verify (F8). Liger Kernel, Unsloth kernels, xformers, cut-cross-entropy, PyTorch Inductor docs and design notes, Williams/Waterman/Patterson roofline, Triton paper and tutorials; GPTQ, AWQ and bitsandbytes for 26D only. Accept: each resolves to a real repo or paper; unresolved means removed, never softened | judgement | 0.50 | - |
| 09B | Read the kernels, not the READMEs - 5 sources or more (definition of done). RMSNorm, SwiGLU, fused linear-CE: chunking, backward strategy, accumulation dtype, determinism. Per source what it publishes: devices, baselines, whether torch.compile is compared, consumer and no-tensor-core results - recorded as found, never assumed | judgement | 1.50 | - |
| 09C | Licence and derivation hygiene (R17). Licence column per source; adapted code attributed in THIRD-PARTY-NOTICES; LICENSE chosen compatibly at 15 | judgement | 0.25 | - |
| 09D | Positioning paragraph (brief section 4) into README. Understates novelty; names what FusionGap measures. Accept: pushed before any file exists under `src/fusiongap/` - a C3 never-cut item | judgement | 0.50 | - |
| 09E | VERIFICATION-LOG: F8 status, source and date | judgement | 0.25 | - |
| | **Stage 09 total** | | **3.00** | - |

### 8.4 - Stage 10 - Baselines, protocol and pre-registration - box 3 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 10A | ADR-0008 baselines (R6, V8, V12). B1 eager unfused reference, one shared copy for tests and bench; B2 at mode default AND max-autotune, static shapes, one compiled callable per shape, `TORCH_LOGS=recompiles` so hitting dynamo's limit can never quietly fall back to eager, compile time reported apart; CUDA graphs off for every variant and disclosed; V12 records what max-autotune actually tunes here; B3/B4 autotune configs listed and frozen with search time logged; B5 Liger on K3 if it runs on SM_75, labelled an external reference outside P1-P4 | judgement | 0.75 | - |
| 10B | PROTOCOL. Shape grid per kernel fixed now, bounded by 4 GB, with ragged sizes and V = 32000/128000 where they fit; dtypes fp16 and fp32; passes fwd and fwd+bwd; metrics median, IQR, peak memory, achieved BW on 07 denominators; validity and exclusion rules from 08 with invalid rows kept and excluded from aggregates with the reason shown; OOM boundary per V bisecting B*S for B1-B4 and B5, fresh process per point, `PYTORCH_CUDA_ALLOC_CONF` fixed and logged, free VRAM logged before every point; K3 chunk size swept, never hard-coded | judgement | 1.00 | - |
| 10C | PREDICTIONS made operational (R5). B2 per cell = the better of default and max-autotune, default-only reported as secondary. P1 C = (t_B1 - t_B2)/(t_B1 - t_B3), K1 and K2 if built, fwd+bwd fp16 primary, TRUE iff median C >= 0.70; cells with t_B1 <= t_B3 undefined and counted; more than half undefined means P1 unscorable. P2 M = (m_B1 - m_B2)/(m_B1 - m_B3), peak bytes, K3, TRUE iff median M < 0.20. P3 r = max(t_B3,t_B4)/min(t_B3,t_B4) over memory-bound cells, TRUE iff median r <= 1.20. P4 TRUE iff at least one cell where B3 or B4 median exceeds B2 median with non-overlapping IQRs. Contingencies written for all four | judgement | 0.75 | - |
| 10D | Tag and publish. Precondition: no B2-vs-B3/B4 row exists in `results/raw`. Commit ADR-0008, PROTOCOL, PREDICTIONS, METHODOLOGY; push tag `prereg-v1` to the public remote; optional Software Heritage timestamp | judgement | 0.50 | - |
| | **Stage 10 total** | | **3.00** | - |

### 8.5 - Stage 11 - Architecture and e2e model selection - box 2.5 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 11A | arc42-lite and C4 L1 context. Actors: user code, PyTorch autograd, Inductor, CUDA driver and GPU, PyPI, CI, Kaggle. Quality goals in order - correctness, then measurement validity, then speed; constraints copied from the charter | judgement | 0.50 | - |
| 11B | C4 L2 containers and L3 components. `src/fusiongap` published: `ops/` autograd wrappers, backend dispatch and the shared B1 reference; `triton/`; `cuda/`. `bench/` not published: `hw/`, `harness/`, `oracles/`, `e2e/`. Plus `tests/`, `analysis/`, `results/` append-only raw to derived | judgement | 0.50 | - |
| 11C | Runtime and deployment views. Op call, input checks, launch on the current stream, saved tensors, backward. Harness: shuffle, warmup, timed region, telemetry, row. Deployment: WSL2 dev box with GPU, CPU CI, scripted Kaggle, TestPyPI and PyPI | judgement | 0.50 | - |
| 11D | E2E model selection (R12, V9). Candidates against the 2D criteria; smoke run of stock fwd+bwd, one step, random tokens, chosen config, with peak memory and free VRAM recorded; seams identified - the block calls fused add+norm returning (out, h), LM head and loss to K3, activation to K2 at 26B, switched by a flag with NO fork of the reference code; licence recorded; ADR-0011 drafted | judgement | 1.00 | - |
| | **Stage 11 total** | | **2.50** | - |

### 8.6 - Stage 12 - Interface and detailed design - box 2.5 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 12A | API-SPEC, public surface, SemVer 0.x until 1.0.0. `fused_add_rmsnorm(x, residual, weight, eps, backend) -> (out, h)`; `fused_linear_cross_entropy(hidden, weight, target, *, chunk_size, ignore_index, reduction, backend) -> loss`; `silu_mul(a, b, backend) -> out` only if 26B. fp16/fp32 in, fp32 accumulation; last dim contiguous else an explicit documented `.contiguous()` copy inside timing; device, dtype and shape errors raised in Python before launch; `autograd.Function` plus `torch.library` custom-op registration so a compiled e2e graph can call the kernels, tested at 24 | judgement | 0.50 | - |
| 12B | ADR-0007 fp64 test build (R3). CUDA templated via `AT_DISPATCH` for half, float and double; Triton kernels accept fp64; the 4I fallback if Triton fp64 failed | judgement | 0.25 | - |
| 12C | DESIGN-K1. fwd h = x + res, s = rsqrt(mean(h^2) + eps), y = w * h * s; saved h, also an output, and s per row in fp32; bwd dh = s*w*g - h*s^3*mean_row(w*g*h) + g_h, dx = dres = dh, dw = sum_rows(g*h*s); parallel plan one row per program or block, fp32 row reduction, dw via per-block partials and a second reduction kernel, deterministic, no atomics. **Accept: the derivation verified against an fp64 PyTorch reference versus autograd in 20 minutes or less, before any test or kernel** | judgement | 0.75 | - |
| 12D | DESIGN-K3 draft, baselined at 20. fwd per chunk Z = H_c W^T in fp32 accumulation, m = rowmax(Z), lse = m + log sum exp(Z - m), loss_c = lse - Z[y]; bwd dZ = (softmax(Z) - onehot(y))*scale, dH_c = dZ W, dW += dZ^T H_c in fp32 fixed chunk order (R20); memory model SYMBOLIC ONLY - O(chunk*V) versus O(B*S*V), numbers come from 23; ignore_index rows carry zero loss and zero grad, mean over non-ignored rows | judgement | 0.75 | - |
| 12E | ADR-0009 K3 GEMM boundary draft (R4). cuBLAS per-chunk GEMMs in both arms, `tl.dot` only if 4J passed; custom kernels own rowmax, lse, loss and dZ; the report names exactly what is fused | judgement | 0.25 | - |
| | **Stage 12 total** | | **2.50** | - |

### 8.7 - Stage 13 - Results data and schema - box 1 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 13A | Result row schema, CSV with a JSON sidecar and `schema_version`. Identity: run_id, session_id, timestamp, git_sha, dirty. Environment: device, CC, driver, CUDA, torch, Triton, Python, power source, power plan. Cell: kernel, variant B1-B5, b2_mode, dtype, pass, shape fields, chunk_size, cache policy. Measure: n_warmup, n_iters, repeat, median_ms, q1_ms, q3_ms, peak_mem_bytes, free_vram_before, compile_time_s, recompiles, oom. Telemetry: SM clock min and median, mem clock, temp max, power, throttle reasons, valid, invalid_reason | judgement | 0.40 | - |
| 13B | Other records: telemetry series, GPU test log per SHA, OOM boundary points, Inductor code dumps, profiler traces | judgement | 0.10 | - |
| 13C | Storage rules. `results/raw` append-only, never hand-edited; figures derived only via `analysis/`; file name = date_sha_kernel_session | judgement | 0.10 | - |
| 13D | EVIDENCE-MANIFEST: claim id, raw file, script, figure, report section (C4) | judgement | 0.20 | - |
| 13E | Schema validator in `bench/harness/`; the 08 schema-v0 rows migrated by script with originals kept | judgement | 0.20 | - |
| | **Stage 13 total** | | **1.00** | - |

### 8.8 - Stage 14 - Test strategy and design baseline review - box 2 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 14A | Test levels (brief section 8). T-FWD fwd versus reference per dtype and shape, the reference itself checked against fp64; T-GRAD gradcheck fp64 at small shapes, gradgradcheck not applicable since no second derivatives are used; T-GRADW working-dtype grads versus reference at realistic shapes; T-EDGE zeros, fp16-overflow values, denormals, non-contiguous, ragged tails, batch 1, hidden 1, seq 1, K3 chunk not dividing B*S, ignore_index; T-AGREE Triton versus CUDA within tolerance; T-DET bitwise repeat over N runs else variance reported | judgement | 0.50 | - |
| 14B | Tolerance policy. rtol and atol per dtype and op derived from the PyTorch reference's own measured error versus fp64, by the procedure in 16C. **k is fixed and justified HERE, once, for all ops and dtypes, and is never tuned per case to make a test pass** | judgement | 0.25 | - |
| 14C | Seeded-fault plan, executed at 16. Mutants: tail guard removed, fp16 accumulator, eps dropped, dw sign flipped, h output not written, stride ignored, K3 last chunk skipped, ignore_index ignored. **Accept: every mutant must turn at least one test red** | judgement | 0.50 | - |
| 14D | CI matrix (ADR-0005). CPU: ruff, mypy, sdist build, nvcc compile-only, TRITON_INTERPRET on tiny shapes, reference tests. GPU local: `scripts/run_gpu_tests.sh` to `results/tests/<sha>.log`, committed, read by the C7 guard | judgement | 0.25 | - |
| 14E | Traceability and design baseline review. Matrix filled REQ to design section to test and bench ids; self-review against R1-R20 and brief sections 8 and 9; baseline the set, leaving DESIGN-K3, ADR-0009 and ADR-0011 draft; the weekly review follows the gate | judgement | 0.50 | - |
| | **Stage 14 total** | | **2.00** | - |

### 8.9 - Stage 15 - Engineering foundation - box 4 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 15A | Repository layout (ADR-0006, ARCHITECTURE 11B). `.gitignore` excludes build output and `*.so`, NEVER `results/`; large traces gzipped and kept under GitHub's per-file size limit, checked in GitHub's own docs | judgement | 0.50 | - |
| 15B | Build (ADR-0004). `pyproject.toml` and `setup.py` with BuildExtension; dev install `pip install -e . --no-build-isolation`, because build isolation would fetch a torch other than the pinned one; `TORCH_CUDA_ARCH_LIST="7.5"` locally; MAX_JOBS from 4D. **This package carries the host/device split and the `CC` half of the compiler pin** - nothing currently sets `CC`, which is what torch's nvcc path reads for `-ccbin` (F138, F181, RV-28, zero headroom at nvcc's GCC ceiling) | judgement | 0.75 | - |
| 15C | CI (ADR-0005, 14D, REQ-Q4, R10). `.github/workflows/ci.yml` on every push and PR: ruff, mypy, sdist build, nvcc compile-only, TRITON_INTERPRET tiny-shape tests, CPU reference tests; CPU torch from the CPU wheel index; pip cache enabled. **F220 - toolchain provisioning, specified rather than assumed: pin the runner image to an explicit tag and never `ubuntu-latest`, so an image bump is a deliberate commit; install the toolkit from NVIDIA's repository for that image's Ubuntu release with major.minor matching `torch.version.cuda`; install and invoke `g++-15` explicitly and set BOTH `CC` and `CXX`; assert the host compiler's major version in the job so a GCC bump fails loudly rather than as an opaque CUDA error.** RV-28's zero-headroom ceiling applies to the runner as much as to the dev box. [ASSUMPTION: the pinned image's Ubuntu release has an NVIDIA repository carrying this toolkit version - test: the job's first run; fallback: the container route, which ADR-0005 is believed to record and which must be READ at 15C.] [UNRESOLVED: the free-tier minute cost of a per-push toolkit install, against the 4G record] | judgement | 1.00 | - |
| 15D | Standards. ruff and mypy config, `py.typed`, public API typed per API-SPEC; daily commit and push (C13); one logical change per commit | judgement | 0.50 | - |
| 15E | Legal and community files (R17). LICENSE chosen against the 09 licence column, permissive, with the choice and reason in the commit; CONTRIBUTING with setup pointing at ENVIRONMENT.md, how to run tests and the GPU-log rule; SECURITY with scope stated as a local GPU library with no network code; CHANGELOG Unreleased; issue templates - bug report requires `capture.sh` output, benchmark-discrepancy asks for the result row | judgement | 0.75 | - |
| 15F | Test skeleton and GPU runner. `tests/conftest.py` markers gpu, cpu and slow; dtype and tolerance fixtures read from data files, never hard-coded; `scripts/run_gpu_tests.sh` to `results/tests/<sha>.log`, REFUSES to run on a dirty tree | judgement | 0.50 | - |
| | **Stage 15 total** | | **4.00** | - |

### 8.10 - Stage 16 - Validation infrastructure - box 6 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 16A | References, extending the B1 module written at 10. K1 B1 upcasts to fp32 before squaring, since fp16 h^2 overflows once abs(h) exceeds sqrt(65504), about 256 - the upcast point is the one ADR-0008 fixes, else clarified via C1 BEFORE any timing; fp64 oracle path for every op; K3 B1 = full logits with `F.cross_entropy` plus a pure-PyTorch chunked oracle; K2 silu(a)*b. Module moves to `src/fusiongap/ops/reference.py` at 17B. **Also owns any REFERENCE-UNUSABLE escalation from 16C** | judgement | 1.25 | - |
| 16B | Failing stubs first (brief section 18). Every TEST-PLAN id written as a test, parametrized over dtype, shape and backend in {triton, cuda}; ALL RED until the kernels exist | judgement | 1.00 | - |
| 16C | Tolerance derivation and the validation chain. **Two links: Y_64 validates Y_dt; Y_dt validates Y_kern.** The kernel is compared against the dt reference, never directly against fp64, because its job is to reproduce the reference's behaviour in the working dtype including its rounding points (16A). Procedure per op, dtype and shape: fixed recorded seed to X_64; oracle Y_64 = reference in fp64; Y_dt = reference in dt from the same inputs; compare AFTER upcasting Y_dt to fp64 so the comparison itself is exact. **Norm: r_i = abs(Y_dt_i - Y_64_i) / (abs(Y_64_i) + a_dt), e_ref = MAX over i** - maximum, not mean, because a tolerance must bound the worst element. a_dt = the smallest normal magnitude of dt. [ASSUMPTION: a_dt does not dominate e_ref - test: recompute with a floor an order of magnitude apart and confirm stability; for fp16 this matters.] Three repeats with recorded seeds; e_ref = the MAXIMUM across repeats. **Tolerance, exact by triangle inequality from a_i <= e_ref*(abs(Y_64_i) + a_dt) and abs(Y_64_i) <= abs(Y_dt_i) + a_i, giving a_i*(1 - e_ref) <= e_ref*(abs(Y_dt_i) + a_dt): rtol = k*e_ref/(1 - e_ref), atol = k*e_ref*a_dt/(1 - e_ref).** Both expressed in abs(Y_dt_i), which is the magnitude `allclose` uses. **Requires e_ref < 1.** e_ref >= 1 means the dt reference carries no significant information at some element: NO tolerance is computed, the cell is marked REFERENCE-UNUSABLE, excluded from VALIDATED and from every correctness claim, and escalated to 16A as a defect - the test is not run and is not softened. e_ref above 0.01 is a REVIEW TRIGGER at 16A, not an automatic failure. **k is fixed at 14B and never tuned per case.** Written to the committed tolerance data file: op, dtype, shape, e_ref, rtol, atol, k, a_dt, seeds, and status. **UNVALIDATED shapes - where fp64 cannot run inside 4 GB or the time budget - stay in the suite, and inheritance is WITHDRAWN (F222). Their treatment is NOT YET DEFINED in this document: it is owed at 16C under F228, and until it exists they are EXCLUDED from every correctness claim, from the C3 gradcheck line's evidence and from the section 20 definition-of-done correctness statement.** | judgement | 1.00 | - |
| 16D | Mutation validation (14C). Each mutant a test-only PyTorch backend: tail skipped, fp16 accumulator, eps dropped, dw sign flipped, h not written, stride ignored, K3 last chunk skipped, ignore_index ignored, noise injected for T-DET. **Accept: every mutant turns at least one test red AND the correct reference, plugged in as a backend, stays green** | judgement | 1.75 | - |
| 16E | Harness guard (C7). Refuses to time a kernel and backend without a green `results/tests/<sha>.log` for the current clean SHA. **Accept: timing a mutant backend MUST be refused - the guard is shown to fail on a defect it catches before it is believed (Rule 2, D-58)** | judgement | 0.50 | - |
| 16F | VALIDATION-REPORT v0: tolerance derivations, the validated and regression-tiered shape lists, mutant kill matrix, guard result | judgement | 0.50 | - |
| | **Stage 16 total** | | **6.00** | - |

## 9 - Work breakdown, stages 19, 20, 23, 24, 25

Every `Planned` figure is `judgement`; these five stages carry no sub-stage hours (F207).

### 9.1 - Stage 19 - K1 evaluation and explanation - box 16 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 19A | Full K1 sweep per PROTOCOL. fwd and fwd+bwd, fp16 and fp32, B1, B2 default and max-autotune, B3, B4, 5 repeats or more, shuffled, invalid rows kept with their reason. Accept: guard-admitted rows only; every row carries section 16 metadata | judgement | 3.00 | - |
| 19B | Inductor inspection (brief section 6, F7). `TORCH_LOGS=output_code` or the pinned version's equivalent to `results/inductor/`; read the fwd AND bwd code. How many kernels? add, norm and scale in one? is h written? persistent or looped reduction? accumulation dtype? what did max-autotune change? where did it fuse MORE? Accept: F7's status set from this evidence, and no Inductor claim made until the code is committed | judgement | 3.00 | - |
| 19C | Roofline per variant (REQ-S5). Compulsory bytes fwd = (4*N*d + d)*e; bwd counted the same way; B1's actual traffic from its kernel list; a memory-bound fusion's speed-up ceiling is about B1 bytes over fused bytes at equal achieved bandwidth; achieved BW = compulsory bytes over median time as a percentage of the 7B ceiling; AI against the 7D ridge. **Accept: the denominator appears on every figure**, and the byte model is labelled a model unless ncu confirms it | judgement | 3.00 | - |
| 19D | Profiler traces, one per variant. Kernel count and launch gaps, explaining overhead-bound cells against 08A's threshold | judgement | 1.50 | - |
| 19E | Losses (REQ-S8). Every cell where B1 or B2 beats B3 or B4, with BOTH medians and IQRs. A C3 never-cut item | judgement | 1.00 | - |
| 19F | Analysis pipeline. `analysis/` scripts and `make figures` regenerate every K1 figure from raw rows. Accept: figures are derived only, never hand-made (13C) | judgement | 2.50 | - |
| 19G | Close-out. VALIDATION-REPORT K1 section, CHANGELOG v0.1.0, tag v0.1.0, TestPyPI upload per ADR-0004 as the early packaging check (R9). **Predictions are NOT scored here** - stage 25 needs every cell. T4 narrative drafted | judgement | 2.00 | - |
| | **Stage 19 total** | | **16.00** | - |

### 9.2 - Stage 20 - K3 design freeze and backward strategy - box 8 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 20A | Backward strategy (ADR-0010). N = B*S, each GEMM 2*N*V*d FLOPs. B1 fwd Z, bwd dH and dW: 3 GEMMs. (a) fwd Z, bwd recompute Z, dH, dW: 4 GEMMs. (b) fwd Z, dH, dW: 3 GEMMs. **(a) saves only lse per row and works with or without a backward but pays one extra GEMM, so K3 may be SLOWER than B1 in time while far smaller in memory - a FLOP count, not a timing claim.** (b) avoids recompute but computes grads even in eval, assumes the loss is the graph's terminal scalar, and holds dH and dW until backward. Primary chosen here; the other only via cut C2 #5 | judgement | 2.00 | - |
| 20B | Memory model, SYMBOLIC ONLY. Chunk buffer chunk*V*4 bytes reused in place for dZ; dW accumulator V*d*4 bytes, itself large at V = 128000; dH N*d*e; saved lse N*4; B1 holds N*V logits and their grad. **Accept: no number from this package appears as a result - the numbers come from 23** | judgement | 1.00 | - |
| 20C | Numerics and GEMM boundary (ADR-0009, R4). Logits chunk materialized in fp32. CUDA arm `cublasGemmEx` with fp16 in, fp32 out, fp32 compute. Triton arm `tl.dot` if 4J passed, else an fp32-output matmul path verified on the pinned torch, else upcast the chunk with the cost disclosed. Custom kernels own rowmax, lse, loss and in-place dZ; cuBLAS owns the GEMMs. dW in fp32, fixed chunk order, no atomics (R20) | judgement | 2.00 | - |
| 20D | K3 test additions. chunk not dividing N; V not a tile multiple; huge logits for lse stability; ignore_index rows; an all-ignored batch matching B1's behaviour, with API-SPEC's silence resolved by a C1 amendment. **Accept: the chunked oracle agrees with autograd in fp64 on dZ, dH and dW BEFORE any kernel is written** | judgement | 2.50 | - |
| 20E | Freeze. DESIGN-K3, ADR-0009 and ADR-0010 baselined | judgement | 0.50 | - |
| | **Stage 20 total** | | **8.00** | - |

### 9.3 - Stage 23 - K3 evaluation and OOM boundary - box 16 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 23A | Full K3 sweep. Time and peak memory, fwd and fwd+bwd, fp16 and fp32, B1, B2 both modes, B3, B4 and B5, plus the chunk-size curve | judgement | 3.00 | - |
| 23B | OOM boundary curve (R13, REQ-S7). Per V, bisect N for every variant; FRESH PROCESS per point; `PYTORCH_CUDA_ALLOC_CONF` fixed; free VRAM logged before each point; EVERY boundary point run twice; long sweeps unattended under C14. For B2, record whether the OOM hits at compile or at run time | judgement | 4.00 | - |
| 23C | Demo configuration - the headline. One (N, V) where B1 and B2 fail and B3 and B4 complete, WITH MARGIN ON BOTH SIDES, reproduced in fresh processes. DEMO-SCRIPT: exact commands, expected output, then the roofline figure | judgement | 2.00 | - |
| 23D | Inductor inspection for K3 (F7, P2 evidence). Does B2 still materialize the N*V logits? What did it fuse? To INDUCTOR-ANALYSIS K3 section | judgement | 2.00 | - |
| 23E | Explanation and attribution inside K3. `torch.profiler` split of cuBLAS GEMM time versus custom-kernel time; GEMMs against the 7C ceiling; custom kernels' achieved BW against 7B. **Exploratory and labelled post-registration:** the pure-PyTorch chunked oracle timed and measured, separating chunking from kernel fusion, outside P1-P4 | judgement | 2.50 | - |
| 23F | Losses and close-out. Every cell where a baseline wins, with the number. VALIDATION-REPORT K3 section, CHANGELOG v0.2.0, tag v0.2.0 | judgement | 1.50 | - |
| 23G | Extension scope to ADR-0012. Hours left against remaining core decide what Phase IX holds, STRICTLY in C2 order; each dropped item recorded as dropped, never silently deferred. **This package is where stage 26's PROVISIONAL allocation in section 10 is replaced by a decision** | judgement | 1.00 | - |
| | **Stage 23 total** | | **16.00** | - |

### 9.4 - Stage 24 - End-to-end integration - box 24 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 24A | Fix the training step (ADR-0011). Model and config from 11D; one step = fwd, loss, bwd, optimizer step; same seed, same random token ids, same optimizer for every configuration. Precision mode fixed once: fp32, or fp16 autocast with GradScaler - NO bf16 on Turing - and custom ops declare their autocast behaviour. Seams per 11D | judgement | 5.00 | - |
| 24B | Configurations. S stock eager; C `torch.compile(model)` default; F fusiongap kernels eager, backends T and C; FC fusiongap with compile, only if 12's `torch.library` path works, with graph breaks counted | judgement | 4.00 | - |
| 24C | Equivalence BEFORE timing (C7). First-step loss and every parameter gradient, F versus S, within TEST-PLAN tolerance, plus a short loss trajectory overlaid. Test committed in `tests/`; GPU log per SHA | judgement | 4.00 | - |
| 24D | Measurement. Fresh process per configuration and repeat; warmup steps discarded; 5 repeats or more; shuffled; telemetry; C14. Step time median and IQR, tokens/s = B*S over step time, peak memory, and COMPILE TIME COLD from a fresh Inductor cache dir reported apart from step time. Capacity: the largest (B, S) each configuration fits and its tokens/s there | judgement | 5.00 | - |
| 24E | Attribution (REQ-S6). `torch.profiler` on S for the share f of step time per op family: norm and residual, activation, LM head and loss, attention, other GEMMs, optimizer, other. Amdahl bound per kernel = 1/((1 - f) + f/s), with s the isolated speed-up at the matching shape from 19 and 23; **observed e2e gain reported AGAINST the bound** | judgement | 4.00 | - |
| 24F | K3 in situ. The (B, S, V) where S and C OOM on 4 GB and F completes, recorded exactly and reproduced in fresh processes | judgement | 2.00 | - |
| | **Stage 24 total** | | **24.00** | - |

### 9.5 - Stage 25 - Verification, evaluation and explanation - box 24 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 25A | Core coverage on current code. Every section 20 core result present; **a result stays valid only while its kernel's `src/` files are unchanged since it was measured**, checked by git diff, with stale cells re-run by script. Validator over all of `results/raw`: every row carries section 16 metadata | judgement | 3.00 | - |
| 25B | Prediction scoring, provisional; final at 28. The scoring script applies PREDICTIONS VERBATIM to every cell present; K2 absent means P1 on K1 per its contingency. **One cell per prediction hand-checked against the script.** Wrong predictions reported as wrong; **rules never edited (C1)** | judgement | 3.50 | - |
| 25C | Roofline and portability limit (REQ-S5, REQ-S10). Final roofline per kernel and variant with denominators named. Ridge-point limit drafted for the abstract: this GPU's MEASURED ridge against a datacenter GPU's ridge computed from its vendor spec sheet, cited and LABELLED AS SPEC; the brief's illustrative figures are not reused | judgement | 3.00 | - |
| 25D | Inductor synthesis. Where B2 matched the hand kernels, where it fused more, where it still materialized logits; compile-time cost table; autotune search spaces and chosen configs documented | judgement | 3.00 | - |
| 25E | Losses and limitations. Complete table of cells where a baseline won (REQ-S8), plus known limitations and where we might be wrong | judgement | 2.50 | - |
| 25F | TECHNICAL-REPORT v0, end to end: positioning, method, hardware, correctness, four-way results, roofline, Inductor, e2e and attribution, OOM, predictions, limitations. Target 8-15 pages. **The largest package in the second pass, at 7.0 h against the 8.5 h day** | judgement | 7.00 | - |
| 25G | Close-out. VALIDATION-REPORT core section, CHANGELOG v0.3.0 for the MVP, tag v0.3.0. T4 deep-dive material: the K3 recompute-versus-memory trade-off | judgement | 2.00 | - |
| | **Stage 25 total** | | **24.00** | - |

## 10 - Work breakdown, stage 26 - PROVISIONAL-TO-ADR-0012

**PROVISIONAL-TO-ADR-0012.** This allocation is PLANNING ONLY. Stage 26's contents are
decided at 23G by ADR-0012, on evidence that does not exist today, strictly in C2 cut
order. Phase IX's 48 h is a schedule buffer. **Nothing in this section authorizes
implementation of any extension** (builder's ruling, 2026-12-04). Run order from the plan
file: 26A T4, 26A P100, 26E, 26B Triton, 26B CUDA, 26C, 26D - the reverse of the cut
order, so the first thing cut is the last thing started.

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 26A | Kaggle portability (C2 #7-8, R11). One unattended script per device, T4 then P100: install the pinned stack; GPU SUITE FIRST, C7 guard per device; 07-method ceilings for that device; PROTOCOL subset sized to the session cap; output to `results/kaggle/`. P100 runs B1 versus B4 only if 4H showed Inductor and Triton refuse SM_60. Accept: variant ranking per device, and where it changes each device's own roofline explains why; T4 GEMMs may take tensor-core paths, so profiler kernel names are RECORDED, NEVER INFERRED | plan box | 4.00 | - |
| 26B-1 | K2 Triton arm. out = silu(a)*b; grad_a = g*b*sig(a)*(1 + a*(1 - sig(a))); grad_b = g*silu(a). Forward and backward kernels, dispatch, autograd wrapper. **Accept: T-FWD, T-GRAD fp64, T-GRADW, T-EDGE, T-DET green at a clean SHA; both gradients agree with the fp64 autograd reference on these formulas** | judgement | 6.50 | - |
| 26B-2 | K2 CUDA arm. Same math and the same rounding points as 26B-1; templated on `scalar_t`; current stream; launch-checked. **Accept: full section 8 suite green; T-AGREE against K2-Triton inside the 14B tolerance; `compute-sanitizer` clean where it runs** | judgement | 6.50 | - |
| 26B-3 | K2 measurement and write-up. Four-way run, roofline, Inductor dump, e2e configuration F re-measured with K2 in the activation row, DESIGN-K2 baselined, VALIDATION-REPORT K2 section. **Accept: guard-admitted rows only; achieved BW against the 7B ceiling with the denominator named; named as a FUSED SiLU-MULTIPLY, never "fused SwiGLU" - the FFN GEMMs stay cuBLAS (28C)** | judgement | 3.00 | - |
| | **26B subtotal - K2 both languages** | plan box | **16.00** | - |
| 26C | Nsight deep-dive (C2 #2, ONLY if F6 holds). `nsys` timeline of one e2e step; `ncu` per kernel for DRAM bytes, achieved occupancy, memory throughput. **Accept: counters check the 19C and 23E byte models, and EVERY disagreement is reported, not reconciled away** | plan box | 4.00 | - |
| 26D-1 | INT8 per-channel dequant-fused GEMV: kernel and correctness. Scope stated precisely: a decode-shaped small-M GEMV, memory-bound by design. INT8 per-channel weights dequantized to fp16 IN REGISTERS; DP4A is NOT used because activations stay fp16 - it matters only for W8A8, which is out of scope. **Independent reference: the original unquantized fp16 weights, plus a host-side fp32 quantize-dequantize for THIS precision's own scheme and scales. Accept: (a) the in-register dequantization matches its own precision's host fp32 reference within a stated ARITHMETIC tolerance, which is not a quantization-error budget; (b) the GEMV output matches dequantize-then-cuBLAS computed from the SAME precision's dequantized weights; (c) ragged-M and non-tile-multiple V pass** | judgement | 6.00 | - |
| 26D-2 | INT4 packed storage: unpack and dequantize in-kernel. Packed layout documented in DESIGN-QUANT. **F225 - each precision gets its OWN independent reference and its OWN tolerance. Accept: (a) the in-kernel unpack and dequantize matches the INT4 host fp32 reference within a stated arithmetic tolerance; (b) the GEMV output matches dequantize-then-cuBLAS from the same INT4-dequantized weights; (c) the QUANTIZATION ERROR against the original fp16 weights is MEASURED AND REPORTED per format and is NEVER a pass threshold - INT4's error is expected to exceed INT8's, and that is the result; (d) bytes saved reported separately with no bearing on a, b or c. Nothing here requires different precisions to agree with each other** | judgement | 4.00 | - |
| 26D-3 | Speed measurement, three-way at decode shape. INT8, INT4, fp16 cuBLAS and dequantize-then-cuBLAS at matched small-M shapes. **Accept: every row guard-admitted; memory saved, bytes saved and achieved percentage of the 7B ceiling reported together with the denominator; NO large-GEMM claim appears anywhere (section 14 exclusion)** | judgement | 3.00 | - |
| 26D-4 | Quality arm - INDEPENDENTLY ABORTABLE. Quality needs trained weights. **Licence and size verified BEFORE any download.** Either a perplexity delta on held-out text from a permissively licensed small pretrained Llama-style checkpoint that fits 4 GB, OR output divergence versus fp16 only, labelled as divergence. **Accept: if no qualifying checkpoint exists, the package closes divergence-only and the report says so - a RECORDED OUTCOME, not a failure, and no perplexity claim is made (C9).** This package exists so that the one precondition the project cannot guarantee has somewhere to fail cleanly, at a cost of 3 h | judgement | 3.00 | - |
| | **26D subtotal - weight-only quantization** | plan box | **16.00** | - |
| 26E | K3 strategy (b) alongside (a) (C2 #5, ADR-0010). Grads produced in forward; same section 8 suite; time and peak memory against (a) over the 23 grid; trade-off reported. **Accept: the primary strategy is UNCHANGED by this measurement** | plan box | 6.00 | - |
| 26F | Extension close-out. Each extension complete, OR moved to an `ext/<name>` branch and removed from the release, with dropped items listed in the report. VALIDATION-REPORT extension sections; CHANGELOG entries. **Accept: the core suite still green; NO partial numbers reported** | derived | 2.00 | - |
| | **Stage 26 total** | | **48.00** | - |

**26F's basis is `derived`, and the arithmetic is shown rather than asserted (F208).** The
plan file gives five sub-stage figures: 26A 4 + 26E 6 + 26B 16 + 26C 4 + 26D 16 = **46 h**
against a stage box of **48 h**. Sub-stage 26F carries no figure in the plan file.
**48 - 46 = 2.00 h**, assigned to 26F. `derived` is the one new Basis value revision 2
introduces and it is used by this row alone.

## 11 - Work breakdown, stages 27-32

Every `Planned` figure is `judgement`; these six stages carry no sub-stage hours (F207).

### 11.1 - Stage 27 - Freeze and reproducibility - box 8 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 27A | Code freeze. Tag `v1.0.0-rc1`; after it ONLY fix commits, each with an amendment (C1) | judgement | 0.50 | - |
| 27B | REPRODUCE.md. Per figure and table: command, raw inputs, expected runtime, expected hardware. Accept: `make figures` regenerates everything | judgement | 2.00 | - |
| 27C | Fresh-machine rehearsal (R9). New WSL distro by the 5D procedure; install the rc from TestPyPI per ADR-0004; GPU suite; one benchmark cell per kernel re-measured; every figure regenerated. **Accept: regenerated figures and tables diff-clean against the committed ones; re-measured cells inside the recorded IQR OR EXPLAINED. This is the rung-1 external-validation target (D-11) and the stranger-rebuild claim gate 05 did not reach (D-57)** | judgement | 3.50 | - |
| 27D | Evidence freeze. VERIFICATION-LOG final - EVERY F and V item verified with source and date, or its claim removed from all text, F5 and F9 included. EVIDENCE-MANIFEST complete; VALIDATION-REPORT final; SUPPORT-MATRIX as install-tested platforms plus Kaggle results | judgement | 1.00 | - |
| 27E | Section 16 contract audit. Raw data INCLUDING discarded and throttled runs committed; metadata validator clean; Inductor code and at least one trace per kernel committed; pins in every result file. **Accept: `prereg-v1` predates the first comparative row, checked with `git merge-base --is-ancestor`, NEVER a date filter (RV-25)** | judgement | 1.00 | - |
| | **Stage 27 total** | | **8.00** | - |

### 11.2 - Stage 28 - Synthesis and claims audit - box 8 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 28A | Final prediction scores. Scoring script re-run on frozen data: P1-P4 final, each with cells used, aggregate and verdict; differences from stage 25 explained | judgement | 1.00 | - |
| 28B | Claim tracing (C4, C9). Every sentence carrying a number or a comparison - report, README draft, blog draft - to claim id, to EVIDENCE-MANIFEST row, to raw file. **Accept: no row means the sentence is DELETED** | judgement | 2.50 | - |
| 28C | Wording audit. No novelty claim (section 4); no tensor-core statement beyond F2's status, **which F218 makes conditional on the die being established at 07A**; "fused SiLU-multiply", never "fused SwiGLU"; compiler analysis, not construction; gaps named. **Accept: every "faster" names variant, shape, dtype, pass and denominator** | judgement | 1.50 | - |
| 28D | Threats to validity. One laptop GPU plus any Kaggle devices; thermal regime (RV-39); WSL2 and WDDM launch overhead; pinned Inductor version; ridge point; byte models versus counters; random-init e2e model; exploratory variants labelled post-registration. **Any O1 result carrying a CLASSIFIED-UNSATURATED qualification is disclosed here with that qualification intact** | judgement | 1.00 | - |
| 28E | Cold re-derivation. Three claims picked at random, recomputed from raw files WITH THE REPORT CLOSED. **Accept: all three must match.** Optional zero-cost peer read of the abstract and headline figure | judgement | 1.50 | - |
| 28F | Abstract check. Ridge-point limitation present (REQ-S10); headline order - the torch.compile comparison first, then the OOM result | judgement | 0.50 | - |
| | **Stage 28 total** | | **8.00** | - |

### 11.3 - Stage 29 - Release hardening and documentation - box 16 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 29A | README final (framing rule, brief section 2). Order: the question; what torch.compile gets for free and what it misses; positioning and citations; OOM headline; measured ceilings; install; reproduce; limitations. **Accept: EVERY number from EVIDENCE-MANIFEST**; links to the in-repo report, blog and demo script | judgement | 2.50 | - |
| 29B | USER-GUIDE. Install, API examples, backend choice, dtypes, chunk size, known limits, support matrix | judgement | 2.50 | - |
| 29C | TECHNICAL-REPORT final, 8-15 pages, matching CLAIMS-AUDIT; **PDF exported from the same source**, never re-typeset | judgement | 4.00 | - |
| 29D | Repository files frozen. THIRD-PARTY-NOTICES, CONTRIBUTING, SECURITY, issue templates, SUPPORT-MATRIX; CITATION.cff created | judgement | 1.50 | - |
| 29E | Communication (polish beyond outline is C2 #9). DEMO-SCRIPT rehearsed ONCE on the 4 GB laptop in fresh processes; TALK-OUTLINE 15-minute plus 30-minute deep-dive; BLOG-POST in-repo. **Accept: its title matches what was built - "three kernels twice" only if K2 shipped in both languages** | judgement | 4.00 | - |
| 29F | RELEASE-CHECKLIST. Versions consistent; sdist and wheel built FROM THE CLEAN TAG; licence files inside both; `long_description` renders on TestPyPI; every link resolves; final TestPyPI install | judgement | 1.50 | - |
| | **Stage 29 total** | | **16.00** | - |

### 11.4 - Stage 30 - Definition-of-done acceptance - box 4 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 30A | Core lines (section 20). Each core line to an evidence link to a verdict PASS or FAIL | judgement | 1.00 | - |
| 30B | Strongly expected (section 20). K2, quant speed and quality, Kaggle, Nsight traces, autotune search documented, compile time reported: each DONE with evidence, or CUT with its dated amendment - NEVER relabelled | judgement | 1.00 | - |
| 30C | Never-cut audit (C3). EVERY C3 item PASS; the ADR-0002 Triton exception applies only if its amendment exists | judgement | 0.75 | - |
| 30D | Required artifacts (section 20). Code, report, systems evidence - deviceQuery, ceilings, traces, throttle curve, Inductor code, raw INCLUDING discarded - demo, talk, deep-dive, blog | judgement | 0.75 | - |
| 30E | Traceability and checklist final. Every REQ to evidence, or an OPTIONAL REQ cut by amendment | judgement | 0.50 | - |
| | **Stage 30 total** | | **4.00** | - |

### 11.5 - Stage 31 - Release and publication - box 6 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 31A | Package release. Tag `v1.0.0` on the accepted SHA; build per ADR-0004; upload to PyPI at zero cost. **Accept: `pip install fusiongap` on a fresh distro, then the GPU suite (REQ-F5) - a C3 never-cut item** | judgement | 2.00 | - |
| 31B | GitHub release. RELEASE-NOTES; report PDF attached; Software Heritage archive of the tag | judgement | 1.00 | - |
| 31C | Publish. BLOG-POST final, cross-posted on a free platform; demo video optional, recorded from DEMO-SCRIPT | judgement | 1.50 | - |
| 31D | Post-release records. CHANGELOG v1.0.0 baselined; ERRATA opened EMPTY, with the correction procedure in it | judgement | 0.75 | - |
| 31E | Parallel track (T5). Applications updated with release, report and demo links | judgement | 0.75 | - |
| | **Stage 31 total** | | **6.00** | - |

### 11.6 - Stage 32 - Closure, maintenance and future work - box 4 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 32A | Retrospective. **Plan versus actual per stage from TIMELINE's actuals, estimate error, gates that fired, risks that materialized, what was cut.** Skill baseline re-rated WITH EVIDENCE: C/C++, CUDA, Linux, Git, pytest, PyTorch. **This package is where the `Measured` columns of all 158 packages are finally read against their `Planned` figures - it is the only place this plan's accuracy is ever tested (F200)** | judgement | 1.50 | - |
| 32B | Maintenance plan. Pinned-stack policy: a new torch or Triton means NEW RESULTS BESIDE THE OLD ONES, never overwriting them (C10). Issue triage cadence, ERRATA process, supported versions, best-effort solo support stated plainly | judgement | 1.00 | - |
| 32C | Future work, NAMED, NOT PROMISED. From NON-GOALS: FA1-style attention, W8A8 with DP4A, tensor-core paths on newer hardware, sparsity, distributed, Rust bindings | judgement | 0.50 | - |
| 32D | Close the logs. STATUS-LOG final entry; every open issue triaged - fix, ERRATA or won't-fix | judgement | 0.50 | - |
| 32E | Parallel-track handover. T4 narrative final, T5 application log, T2 and T3 continue | judgement | 0.50 | - |
| | **Stage 32 total** | | **4.00** | - |

## 12 - Reconciliation

### 12.1 - The stage counts, enumerated (findings F221 and F233)

Two different counts were previously conflated and both were wrong. They are separate
quantities and both are enumerated here so neither can be restated from memory.

**(a) Stages decomposed at the second pass: 22** (finding F221, which recorded 20).
07, 08, 09, 10, 11, 12, 13, 14, 15, 16 (ten) + 19, 20 (two) + 23, 24, 25, 26, 27, 28, 29,
30, 31, 32 (ten) = **22**.

**(b) Stages 07-32 lacking sub-stage hour figures in the plan file: 21 of 26**
(finding F233, which recorded 20 in one place and 22 in another).

| | Stage IDs | Count |
|---|---|---|
| Total stages 07-32 | 07-32 inclusive | **26** |
| **WITH** sub-stage hours in the plan file | **17, 18, 21, 22, 26** | **5** |
| **WITHOUT** sub-stage hours | 07, 08, 09, 10, 11, 12, 13, 14, 15, 16, 19, 20, 23, 24, 25, 27, 28, 29, 30, 31, 32 | **21** |

26 = 5 + 21. **Of the 22 stages decomposed at the second pass, 21 lack sub-stage hours and
exactly one - stage 26 - has them**, which is why section 10's five read figures carry Basis
`plan box` while every package in sections 8, 9 and 11 carries `judgement`.

**Reproducible method.** For each stage 07-32, open its block in the plan file and look for
an hour figure on any sub-stage line, of the form `<= N h` following a sub-stage label such
as `17A` or `26B`. Stages 17, 18, 21 and 22 each carry four such figures (learning box,
correctness box, optimization box, first-run box); stage 26 carries five (26A, 26B, 26C,
26D, 26E). No other stage in 07-32 carries any. **No hour figure in this document depends on
either count**: the stage LIST was correct throughout, every stage total equals its read
box (section 12.2), and the 382 h baseline is unmoved.

### 12.2 - Every stage box against its packages

| Stage | Box | Pkgs | Sum of Planned | Match | Section |
|---|---|---|---|---|---|
| 07 | 4 | 6 | 0.75+1.00+0.75+0.25+0.75+0.50 = 4.00 | yes | 8.1 |
| 08 | 6 | 5 | 1.00+2.00+0.50+2.00+0.50 = 6.00 | yes | 8.2 |
| 09 | 3 | 5 | 0.50+1.50+0.25+0.50+0.25 = 3.00 | yes | 8.3 |
| 10 | 3 | 4 | 0.75+1.00+0.75+0.50 = 3.00 | yes | 8.4 |
| 11 | 2.5 | 4 | 0.50+0.50+0.50+1.00 = 2.50 | yes | 8.5 |
| 12 | 2.5 | 5 | 0.50+0.25+0.75+0.75+0.25 = 2.50 | yes | 8.6 |
| 13 | 1 | 5 | 0.40+0.10+0.10+0.20+0.20 = 1.00 | yes | 8.7 |
| 14 | 2 | 5 | 0.50+0.25+0.50+0.25+0.50 = 2.00 | yes | 8.8 |
| 15 | 4 | 6 | 0.50+0.75+1.00+0.50+0.75+0.50 = 4.00 | yes | 8.9 |
| 16 | 6 | 6 | 1.25+1.00+1.00+1.75+0.50+0.50 = 6.00 | yes | 8.10 |
| **17** | **38** | **7** | 6+6+7+7+4+4+4 = 38.00 | yes | **3.1, FIRST PASS, UNCHANGED** |
| **18** | **32** | **7** | 8+5+4+4+3+4+4 = 32.00 | yes | **3.2, FIRST PASS, Basis only** |
| 19 | 16 | 7 | 3.00+3.00+3.00+1.50+1.00+2.50+2.00 = 16.00 | yes | 9.1 |
| 20 | 8 | 5 | 2.00+1.00+2.00+2.50+0.50 = 8.00 | yes | 9.2 |
| **21** | **40** | **7** | 4+8+7+8+5+4+4 = 40.00 | yes | **3.3, FIRST PASS, UNCHANGED** |
| **22** | **32** | **7** | 6+7+4+3+4+4+4 = 32.00 | yes | **3.4, FIRST PASS, UNCHANGED** |
| 23 | 16 | 7 | 3.00+4.00+2.00+2.00+2.50+1.50+1.00 = 16.00 | yes | 9.3 |
| 24 | 24 | 6 | 5.00+4.00+4.00+5.00+4.00+2.00 = 24.00 | yes | 9.4 |
| 25 | 24 | 7 | 3.00+3.50+3.00+3.00+2.50+7.00+2.00 = 24.00 | yes | 9.5 |
| 26 | 48 | 11 | 4.00+6.50+6.50+3.00+4.00+6.00+4.00+3.00+3.00+6.00+2.00 = 48.00 | yes | 10 |
| 27 | 8 | 5 | 0.50+2.00+3.50+1.00+1.00 = 8.00 | yes | 11.1 |
| 28 | 8 | 6 | 1.00+2.50+1.50+1.00+1.50+0.50 = 8.00 | yes | 11.2 |
| 29 | 16 | 6 | 2.50+2.50+4.00+1.50+4.00+1.50 = 16.00 | yes | 11.3 |
| 30 | 4 | 5 | 1.00+1.00+0.75+0.75+0.50 = 4.00 | yes | 11.4 |
| 31 | 6 | 5 | 2.00+1.00+1.50+0.75+0.75 = 6.00 | yes | 11.5 |
| 32 | 4 | 5 | 1.50+1.00+0.50+0.50+0.50 = 4.00 | yes | 11.6 |

**Twenty-six stages, 07-32. Every stage total equals its read box exactly. No mismatch was
found and none was forced** - where a box could not be made to fit, the residue is
recorded, as 26F's 2.00 h is recorded as `derived`.

### 12.3 - The 158-package reconciliation

| Source | Live pkgs | Hours |
|---|---|---|
| Section 3 - stages 17, 18, 21, 22, first pass, CARRIED FORWARD UNCHANGED | 28 | 142.00 |
| Section 8 - stages 07-16 | 51 | 34.00 |
| Section 9 - stages 19, 20, 23, 24, 25 | 32 | 88.00 |
| Section 10 - stage 26, provisional | 11 | 48.00 |
| Section 11 - stages 27-32 | 32 | 46.00 |
| **Live total, stages 07-32** | **154** | **358.00** |
| Section 4 - contingent packages 18A-1, 18A-2, 22A-1, 22A-2 | 4 | NOT in the 358 |
| **All packages** | **158** | |

28 + 51 + 32 + 11 + 32 = 154. 154 + 4 = 158. 142 + 34 + 88 + 48 + 46 = 358.00.

**Why section 4's four packages carry no hours into the total, and this is not a
mismatch.** They REPLACE rather than add: 18A-1 8.5 + 18A-2 3.5 = 12.0 in place of 18A's
8.0, and 22A-1 8.5 + 22A-2 0.5 = 9.0 in place of 22A's 6.0. If the 4E band is ever re-read
as amber the net cost is +4.0 on stage 18 and +3.0 on stage 22, **7.0 h drawn from Phase
IX**, and Phase IX is then no longer intact for gate 06's criterion. The band is green, so
none of the four is scheduled and the 358 stands.

### 12.4 - The 382 h project total

```
Phase I     stages 01-02   1.5 + 2                        =   3.5   CLOSED
Phase II    stages 03-06   1.5 + 15 + 2 + 2               =  20.5   03/04/05 closed = 18.5; 06 open = 2.0
Phase III   stages 07-10   4 + 6 + 3 + 3                  =  16
Phase IV    stages 11-14   2.5 + 2.5 + 1 + 2              =   8
Phase V     stages 15-16   4 + 6                          =  10
Phase VI    stages 17-19   38 + 32 + 16                   =  86
Phase VII   stages 20-23   8 + 40 + 32 + 16               =  96
Phase VIII  stages 24-25   24 + 24                        =  48
Phase IX    stage  26      48                             =  48
Phase X     stages 27-31   8 + 8 + 16 + 4 + 6             =  42
Phase XI    stage  32      4                              =   4
                                                            -----
                                                            382.0
```

3.5 + 20.5 + 16 + 8 + 10 + 86 + 96 + 48 + 48 + 42 + 4 = **382.00**.

**Cross-check by a second route:** closed stages 01-05 = 22.0; stage 06 = 2.0; stages 07-32
= 358.0. **22 + 2 + 358 = 382.00.** Two independent routes agree.

**Remaining to v1.0.0:** 382 - 22 closed - 48 (stage 26, which targets v1.1.0) - 4 (stage
32, after v1.1.0) = **308.00**, matching section 5.

**Phase ordering follows AM-02** (2026-11-12, *core release before extensions*), as
ruled 2026-12-08 on AM-02's evidence (F318, D-72): stages 27-31 run directly after gate
25 and give v1.0.0; stage 26 follows into v1.1.0. The retired sentence that stood here
asserted the plan file's own pre-AM-02 order and cited the D1-D56 calendar that AM-05
retired. **The subtraction immediately above is correct under AM-02 - it was the
ordering claim that was wrong, not the arithmetic.** Live order and the Gantt are in
`TIMELINE.md` sections 2 and 3.

### 12.5 - The one-day rule across all 158 packages

| | Value |
|---|---|
| Largest LIVE package | **8.00 h** - 21B orchestration and 21D backward, both first pass |
| Largest SECOND-PASS package | **7.00 h** - 25F, the technical report |
| Largest CONTINGENT package (section 4) | **8.50 h** - 18A-1 and 22A-1 |
| Largest ACROSS ALL 158 | **8.50 h** |
| Packages ABOVE 8.5 h | **ZERO** |
| Exceptions documented | **NONE - none is needed** |

Before decomposition, six sub-stages breached the rule: the four correctness boxes at 24,
16, 28 and 18 h, found at the first pass, and **26B and 26D at 16 h each, found at the
second**. All six are divided. Every other sub-stage in the plan already complied. **The
8.5 h maximum is met with equality by two contingent packages and is exceeded by none.**

## 13 - APPENDIX: Stage 08 O1 timing-oracle and L_submit measurement methodology

> **PLACEMENT: APPROVED as an appendix, 2026-12-05 (builder's ruling, option B).**
> Decision 5 approved appending sections 8 to 12. This section was added by the mentor
> afterwards and its PLACEMENT is now ruled: it is retained as an appendix, carrying the
> stage 08 methodology that cannot be expressed inside a table cell. Section 8.2's 08D row
> references it.
>
> **TECHNICAL METHOD: NOT APPROVED AND NOT VERIFIED.** The placement ruling says only where
> this material lives. It approves none of the method below, validates none of it, and
> closes none of its findings. **Nothing in this appendix is a validated measurement
> method.** It is the product of findings F219, F223, F224, F226, F230 and F231, **every one
> of which remains OPEN**, and a remedy written here is a DOCUMENTED remedy, never a
> verified closure - closure requires execution at stage 08 and the evidence it produces.
> It is subject to revision or rejection on its technical merits when stage 08 reaches it.

### 13.1 - Four quantities, kept apart

| Symbol | Quantity | Side | Measured by |
|---|---|---|---|
| `F_event` | minimum measurable interval between two CUDA events with nothing between them | GPU | O4 |
| `F_host` | host timer resolution | Host | **procedure in 13.1.1. The plan file has NO oracle for this (F224)** |
| `L_submit` | CPU time to submit one launch | Host | host clock over N launches with no synchronize, divided by N. **NOT an event measurement** |
| `D` | GPU execution time per launch | GPU | O2's calibrated spin kernel |

#### 13.1.1 - F_host, a reproducible measurement

**Procedure, DECISION.** Take `M = 10000` consecutive reads of the host clock into a
preallocated array, touching nothing else between reads. Form the `M - 1` successive
differences. **`F_host` for that run is the SMALLEST NON-ZERO difference** - the smallest
interval the clock can distinguish. Zero differences are counted and reported, because a
high proportion of zeros is itself evidence that `M` reads completed inside one tick.
Repeat the whole run **7 times** and take **`F_host` = the MAXIMUM of the seven per-run
minima**, which is the conservative choice: it over-states the resolution rather than
under-stating it, and every `>> F_host` precondition is therefore harder to satisfy, not
easier.

**Reported:** `M`, the seven per-run minima, the chosen maximum, the zero-difference
proportion per run, and the clock source used. **If every difference in a run is zero,
`F_host` is reported as a BOUND - finer than the smallest observable interval - and every
precondition that divides by it becomes UNEVALUATED.**

### 13.2 - O1's protocol

**Arm 1, unsynchronized.** Warm up W launches then synchronize and discard. `t0 =
host_clock()`. Loop N launches with NO synchronize inside the loop. `t1 = host_clock()`
**immediately after the Nth submission call returns, before any synchronize.** Then
synchronize to drain, OUTSIDE the timed region. `T_nosync = t1 - t0`.

**Arm 2, synchronized.** Same warm-up. `t0 = host_clock()`. Loop N launches.
`cudaDeviceSynchronize()` **INSIDE the timed region.** `t1 = host_clock()`. `T_sync = t1 -
t0`. **Completion is established by the synchronize call returning, which the CUDA API
guarantees only after all submitted work has completed. That return is the ONLY completion
evidence used; no event, flag or sleep substitutes for it.**

### 13.3 - The discriminator is a CLASSIFICATION, never a proof

**An unsaturated plateau and a saturation-limited plateau are both FLAT in `L_hat(N) =
T_nosync(N)/N`, so flatness cannot distinguish them (F226).** The earlier claim that a
saturated plateau sits near `D` rested on an untested queueing model and is **WITHDRAWN
(F230)**; a saturation limit that does not scale with `D` would defeat it.

**Three consistency checks, ALL required to agree. They are COMPLEMENTARY, NOT
INDEPENDENT: X1 and X2 are both computed from the SAME `T_nosync` observations and
therefore share every systematic error in that measurement.** Agreement between them
reduces the space of explanations; it does not multiply independent evidence, and must not
be described as if it did.

- **X1** - paired ratio `rho` in [0.80, 1.20]. Sensitive to a saturation limit proportional
  to `D`. **Blind to a duration-independent limit.**
- **X2** - intercept test. An unsaturated region is linear THROUGH THE ORIGIN; a saturated
  one carries a queue-fill offset. **Weak where the fill cost is small, which is where X1 is
  strong - the two are complementary, which is why both are required. Shares `T_nosync`
  with X1.**
  **Fit method, DECISION: ordinary least squares of `T_nosync` on `N` over the candidate
  plateau points only**, both variables as measured, no weighting - weighting would need an
  error model that does not exist here.
  **Decision criterion, DECISION: `abs(alpha) <= 0.10 * min(T_nosync)` over the fitted
  points.** A plain magnitude test: the intercept must be under a tenth of the smallest
  total it could distort, matching the ten percent fraction used at 08A so one number
  governs both. **It is NOT a statistical test of `alpha = 0`**, because a confidence
  interval would require a distributional assumption this design has refused throughout.
  The fitted `alpha`, `beta`, the point set and `min(T_nosync)` are all reported.
- **X3** - order-of-magnitude comparison of `L_hat_plateau` against the host cost of a CUDA
  API call that enqueues no GPU work. **Consistency only.**
  **The API is NOT named here and is NOT taken from memory.** 08D identifies it by reading
  the pinned CUDA runtime's own documentation for a call documented not to enqueue device
  work, records the citation, and measures it.
  **If no such API can be identified from the documentation, X3 is UNAVAILABLE.** The
  classification then rests on X1 and X2 alone and is recorded as
  **`CLASSIFIED-UNSATURATED (X3 UNAVAILABLE)`** - a weaker label that travels into
  `L_submit`, F2, O1's result and gate 08 exactly as the full label does. **X3 is never
  recorded as satisfied on an unidentified instrument.**

**Two assumptions, stated with their real status:**

- **A1 - `L_submit` independent of `D`: UNTESTABLE WITH AVAILABLE INSTRUMENTS.** A bare
  no-op launch measures submission with no backpressure and says nothing about submission
  cost UNDER backpressure, which is the regime in question. **This alone is sufficient
  reason the outcome is a classification.**
- **A2 - the two durations differ by a factor of two: TESTED.** O2 calibrates `D` and `D'`
  independently and the experiment requires `D/D'` within O2's own measured tolerance of 2.
  **If the calibration does not deliver a clean factor of two, the sweep is NOT
  interpreted.**

**Outcome labels, and the label travels.** `CLASSIFIED-UNSATURATED` when X1, X2 and X3 all
agree and A2 passed. **This phrase is used everywhere downstream - in `L_submit`, in F2, in
O1's recorded result and at gate 08 - and is NEVER written as "proven unsaturated".**
**Gate 08 must state explicitly whether classification-level evidence satisfies its
acceptance requirement; it is not silently treated as a validated physical measurement.**
Otherwise `INCONCLUSIVE`. **What would validate the interpretation is a direct instrument
for outstanding submitted work; CUPTI is the only candidate and whether it functions under
WSL2 is [UNKNOWN]. If none is obtainable the result stays a classification and is not
upgraded by repetition.**

### 13.4 - The interleaved two-duration sweep

**Measurement order, forced by the discriminator:** `F_host`, `F_event` (O4), read `T_TDR`,
`D_prov = T_TDR/10`, O2 calibrates, the sweep, the transition bracket, feasibility, O1.

**Interleaving is REQUIRED, not optional.** RV-39 established that arms run as consecutive
blocks start progressively hotter and clock lower, and RV-33 that the boost hold is not
constant. **Two sequential sweeps would let a thermal drift masquerade as duration
sensitivity.**

1. Sweep N in {2, 4, 8, 16, 32, 64, 128, ...} upward.
2. At each N, **interleave the two durations** D, D', D, D', ... for **R >= 7 repeats each,
   R odd**, with 7E cooldown between groups.
3. Record per N per duration the median `L_hat_d(N) = T_nosync_d(N)/N` and its IQR.
4. **Resolution guard, applied first.** A point is admissible only if `T_nosync >=
   100*F_host` for BOTH durations. Points below are at timer resolution and are excluded,
   not interpreted.
5. **Per-duration data-quality filter.** Admissible only if `IQR(L_hat_d) <= 0.10 *
   median(L_hat_d)` for both durations. **This is a filter against a noisy point and is NOT
   the derivation of the acceptance band - the earlier quadrature argument is WITHDRAWN,
   because two IQRs are neither independent nor standard deviations.**
6. **Ratios are PAIRED, never computed from aggregate medians.** The interleaved order
   produces adjacent (D, D') observations sharing clock and thermal state, so `rho_j =
   L_hat_D,j / L_hat_D',j` for j = 1..R, then `rho = median(rho_j)`. **Pairing is how the
   correlation is USED rather than fought.**

**IQR, defined exactly.** For R sorted samples x_1 <= ... <= x_R with (R+1)/4 an integer:
`Q1 = x_[(R+1)/4]`, `Q3 = x_[3(R+1)/4]`, `IQR = Q3 - Q1`. **Pure order statistics, no
interpolation, no distributional assumption. R = 7 is the smallest repeat count for which
Q1 = x_2 and Q3 = x_6 are exact order statistics**, which is why 7. The admissible ladder
is **R in {7, 11, 15}**, the values keeping that property.

**Ratio stability, two conditions, BOTH required.** `IQR(rho_j) <= 0.20` by the same rule,
**and the interquartile interval [Q1(rho_j), Q3(rho_j)] must lie ENTIRELY INSIDE the
selected classification band. If it crosses a band boundary the result is INCONCLUSIVE.**
`IQR <= 0.20` alone does not establish classification stability.

**If R = 7 fails the criterion at some N:** escalate R to 11, then 15. **If R = 15 still
fails, that N is INADMISSIBLE.** If exclusions leave fewer than three consecutive
admissible points, no plateau is established. `R_max = 15` caps the escalation so the
procedure terminates.

**Bands, delta = 0.20.** `rho` in [0.80, 1.20] classifies unsaturated; [1.60, 2.40]
classifies saturation-limited; **(1.20, 1.60), below 0.80 and above 2.40 are
INCONCLUSIVE** - the open interval is a genuine mixed regime and is not forced into either
reading.

**A plateau is established only when** at least three consecutive admissible N have
`L_hat_D` medians agreeing within delta, **and** X1, X2 and X3 agree at EVERY point of that
run - not on average, every point - **and** A2 passed. Then `L_submit` = the median of
`L_hat_D` over the plateau points, with its IQR reported.

### 13.5 - The transition is bracketed, and F2 uses the lower end

| Quantity | Definition |
|---|---|
| `N_unsat_lower` | the **largest tested N CLASSIFIED unsaturated** - admissible, on the plateau, X1, X2 and X3 satisfied - before the first inconclusive or saturation-classified point. **It is a CONSERVATIVE LOWER BOUND on the usable range UNDER THE CLASSIFICATION PROCEDURE OF 13.3, not a directly measured physical saturation boundary.** Its validity inherits every limit of that procedure, including A1's untestability and the shared-`T_nosync` dependence of X1 and X2 |
| `N_transition_upper` | the **first tested N showing the transition** - `rho` leaving the band, `L_hat_D` exceeding (1+delta)*plateau, or an inconclusive classification |

**The true transition is bracketed: `N_unsat_lower < transition <= N_transition_upper`.**
Both are recorded; neither is interpolated into a point estimate. **F2 uses
`N_unsat_lower`, never `N_transition_upper`** - the first departing point is an UPPER bound
on the transition, so using it would overstate the usable unsaturated range. **O1 runs at
`N_unsat_lower` itself**, the largest N with direct evidence of unsaturation, which
maximises both `N*D` and `N*L_submit` against `F_host`.

**No transition observed to `N_max`:** then `N_unsat_lower = N_max`, and N_max is a
legitimate conservative lower bound because every tested point up to it was classified
unsaturated.

**Insufficient qualifying points:** `L_submit` is reported as **the lowest admissible
`L_hat_D` observed, with NO claim about its relation to the true `L_submit`** - calling it
an upper bound would require knowing whether saturation inflates or deflates `L_hat`, which
is the model question this design refuses to assume. **O1 INCONCLUSIVE.** If the plateau
cannot be found because the platform batches submissions too aggressively, that is a
finding about WSL2 and WDDM, recorded and reported, not worked around.

### 13.6 - Feasibility, and the TDR value

**`T_TDR`** is the Windows TDR limit, read read-only by `reg query` at 4D (V4). R8 records
the watchdog as ACTIVE on this machine, which is not the same as knowing its timeout.

| Outcome | Behaviour |
|---|---|
| value present | `T_TDR` = the read value; **the `reg query` output is captured and committed as the evidence (C9) and the number is never transcribed from memory** |
| value absent | **`T_TDR` = [UNKNOWN]**; the not-found output is ITSELF captured and committed as the evidence; **no documented Windows default is substituted from memory**; F1 UNEVALUATED; **O1 INCONCLUSIVE** |

**One alternative route exists and is NOT proposed.** `T_TDR` could be established
empirically by lengthening a kernel until the watchdog fires, giving a lower bound. **That
deliberately triggers a GPU reset on the working machine during a stage whose evidence
depends on that machine being stable.** It is recorded here with its cost for 4D or 08D to
rule on. **The default is INCONCLUSIVE, not the destructive test.**

**A safe `D` satisfies `D <= T_TDR/10`** - a tenfold margin, because a kernel killed by the
watchdog is not a tolerable failure mode.

| | Condition | Requires |
|---|---|---|
| **F1** | `100*L_submit <= T_TDR/10`, i.e. `L_submit <= T_TDR/1000` | a MEASURED `L_submit` and a KNOWN `T_TDR` |
| **F2** | `100*F_host/L_submit < N_unsat_lower` | a MEASURED `L_submit` and `N_unsat_lower` |

**F1 and F2 carry THREE states: PASS, FAIL and UNEVALUATED.** They do not default to true.
**`L_submit` as a bound rather than a value means F1 and F2 are UNEVALUATED, which means O1
is INCONCLUSIVE. No precondition is declared met on a bound.**

> **O1 is feasible only when F1 and F2 BOTH PASS. Either FAIL or UNEVALUATED gives
> INCONCLUSIVE**, recorded with every input and its state.

**Choosing `D` when F1 holds:** `D` lies in [100*L_submit, T_TDR/10]; take the geometric
mean of that interval so `D` sits maximally far from both bounds in log terms. If `D_prov =
T_TDR/10` already satisfies `D_prov >= 100*L_submit` it may be kept; otherwise the spin
cycles are recalibrated through O2 and the plateau's conditions are **re-checked against
the new `D`**.

**O1's acceptance criteria, each with its support and its preconditions.**

| | Criterion | Supported by | Valid only while |
|---|---|---|---|
| A | `T_sync` approximately `N*D` within O2's tolerance | `D` from O2 | `N*D >> F_host` |
| B | `T_nosync` approximately `N*L_submit` | `L_submit`, measured in this session | `N < N_unsat_lower` or at it |
| C | `T_sync / T_nosync` approximately `D / L_submit` | **DERIVED from A and B, not asserted** | both of the above, and `D >> L_submit` |

**`>>` means a factor of 100 or more**, so the neglected quantity contributes at most one
percent - an order of magnitude below the ten percent overhead fraction used at 08A, so one
number serves all three conditions. **A's approximate equality is O2's MEASURED tolerance
on `D`, not a chosen number. B's is plus or minus twenty percent. C's tolerance is DERIVED
by propagation from A and B; it does not get one of its own.**

**Failure interpretation, so the oracle cannot fail on correct code.** If `T_nosync` is
approximately `T_sync` **while** `D >> L_submit` **and** `N` is within the unsaturated
region, the timing path is synchronizing where it should not or the launches are not
asynchronous - the week-1 hard gate's actual subject. **If either precondition is unmet,
convergence is a statement about the chosen `N` or `D`, NOT a defect in the timing path.**

### 13.7 - Cost, recorded against the box (finding F231)

An interleaved two-duration sweep at R up to 15 across roughly eight values of N, with 7E
cooldowns between groups, plus five further oracles, against the **2.00 h allocated to 08D
in section 8.2**. **The stage 08 box of 6 h is read and fixed and is NOT moved. The 08D
allocation is PROVISIONAL.** If the work cannot fit, **execution STOPS for an explicit
allocation or scope decision - there is no silent transfer of hours from 08A or 08B and no
increase to the 382 h baseline.** The design became more rigorous and more expensive across
nine review rounds and the box did not move; that is recorded, not absorbed.
## 14 - Dependencies and critical path (item 6B)

Produced by stage 06 item 6B, 2026-12-08. Governs ORDER only; it moves no hour figure.

### 14.1 - The approved chain

07 -> 08 -> 10 -> 15 -> 16 -> 17 -> 18 -> 19 -> 20 -> 21 -> 22 -> 23 -> 24 -> 25 ->
27 -> 28 -> 29 -> 30 -> 31 -> 32, with **09 before 17** and **11-14 before 15**.
Off-path: Kaggle unattended (4H, 26A) and the parallel tracks T1-T5, daily.

Chain hours: 4+6+3+4+6+38+32+16+8+40+32+16+24+24+8+8+16+4+6+4 = **299 h**.
Off-chain: 09 (3) + 11-14 (8) + 26 (48) = **59 h**. 299 + 59 = **358 h**, equal to
section 12.3's live total for stages 07-32. The chain reconciles.

### 14.2 - For ONE builder the critical path is NOT the schedule

Nothing runs in parallel, so the schedule length is the full **358 h**, not the 299 h
chain. **The 299 h figure has exactly one use: it identifies the 59 h that is not
blocking, which is the only material 6C can cut from.** Treating the chain as a
schedule would imply a compression that a single builder cannot realise.

### 14.3 - What each off-chain stage blocks

| Stage | Box | Blocks | Cuttable? |
|---|---|---|---|
| 09 Prior art | 3 | 17 - positioning pushed before any file exists under `src/fusiongap/` (09D) | **NO - C3 never-cut** |
| 11 Architecture | 2.5 | 15A repository layout; 24A via ADR-0011 and the e2e model (11D) | NO - blocks two stages |
| 12 Design | 2.5 | 16 test stubs; 17D and 18D via the 12C formulas; 17E via ADR-0007 (12B) | NO - blocks correctness |
| 13 Data schema | 1 | 19 onward - every result row's schema | NO |
| 14 Test strategy | 2 | 16C via `k` fixed at 14B; 16D via the 14C mutant list | NO |
| 26 Extensions | 48 | **Nothing — it follows v1.0.0 under AM-02 and targets v1.1.0 (F318 RULED 2026-12-08)** | C2's entire list sits here |

**Only stage 26 is cuttable. The other 11 h of off-chain work blocks correctness or a
C3 item.** This is the input to 6C.

### 14.4 - Precedences stated in the package text, not inferred

Each is a cross-reference written in this document's own package descriptions.

11B -> 15A · 10A -> 16A -> 17B · 12C -> 17D, 18D · 12B -> 17E · 14B -> 16C ·
14C -> 16D · 07B -> 19C, 23E, 26B-3 · 07C -> 19C, 25C · 07D -> 19C ·
07E -> 08B, 13.4 (cooldown) · 08A -> 19D · 10B -> 19A, 21G, 23A, 23B ·
10C -> 25B -> 28A · 11D -> 24A · 12A -> 24B · 18A -> 22A · 21B -> 22D ·
17E green -> 17F, and the same at 18, 21, 22 (control C11) · 23G -> 26 via ADR-0012.

**16E gates everything.** The harness guard refuses to time any kernel without a green
test log for the current clean SHA (C7). At **0.50 h** it is the smallest package in the
plan and it blocks every timing run in it - 17G, 18G, 19A, 21G, 22G, 23A, 24D, 26.
**It is the highest-leverage half hour in the project and it must not slip inside 16.**

### 14.5 - Unattended compute is the only parallel resource

Three places use it and no others: **07E's soak runs during 07A** (stated in 07E),
**23B's OOM sweeps run unattended under C14**, and **26A's Kaggle scripts run
unattended**. For a single builder this is the project's only genuine concurrency, and
it is already allocated. No further compression exists in the ordering.

### 14.6 - Checkpoints bound to cumulative boxed hours, not to dates (D-61 part 3)

The plan file's day numbers (D5, D13, D20 ...) are retired units. Every checkpoint is
rebound to cumulative boxed hours from the position of **2026-12-08: stage 06 open with
2.0 h remaining**, derived from the stage boxes in section 12.2.

**The bound figures live in `TIMELINE.md` section 2 and are not duplicated here (R-A, one
fact one home).** That table carries all sixteen milestones M0-M15 in AM-02's live order,
with ◆08 at 12.0 h, ◆17 at 74.0, ◆19 at 122.0, ◆23 at 218.0, ◆25 at 266.0 and **◆31,
v1.0.0, at 308.0**. A second copy here would drift, which is precisely the defect F329
records in STATE.md section 6.5.

**F318 is RULED, 2026-12-08.** AM-02 (2026-11-12, *core release before extensions*)
governs: stages 27-31 run directly after gate 25 and give v1.0.0; stage 26 follows into
v1.1.0. ◆26 therefore sits at **356.0 h**, after v1.0.0, and the 48 h subtraction in
section 12.4 is correct.

**Finding F317:** STATE.md's "264 h to MVP" excludes stage 06's open 2.0 h while its
"308 h to v1.0.0" includes it. **Recomputed from section 12.2's boxes, MVP is 266.0 h.**

### 14.7 - What 6B establishes for the gate

1. The chain reconciles against section 12.3 (299 + 59 = 358).
2. Of the 59 h off the chain, **only stage 26's 48 h is cuttable**; the other 11 h
   blocks correctness or a C3 item.
3. Every checkpoint through ◆25 has a live unit.
4. The harness guard 16E, at 0.50 h, blocks every timing run in the project.
5. **F318 RULED 2026-12-08 on AM-02's evidence: Phase IX follows v1.0.0, so its 48 h is
   intact for the criterion and remaining to v1.0.0 is 308 h.**
### 14.8 - The gate-17 re-baseline obligation (AM-21 clause d, owed into this section)

**AM-21 named this appended section as the home for an obligation and it was written without it
(F332).** Recorded here now.

**At gate 17, stage 17's measured effort RE-BASELINES the Triton work estimates, stage 21's 40 h
included. This is a gate-17 OBLIGATION, not a recommendation**, and where measured effort exceeds
the box **the difference is recorded as the re-baseline's result and is not squeezed back in**.

**Stages 17 and 21 carry 78 h of the 306 h remaining to v1.0.0 — 25 % — on estimates explicitly
recorded as UN-SCALED until stage 17 measures (F199, F200).** Gate 06 was told this at
2026-12-08 under F333.

**F249: the `Measured`-column recording discipline is a condition on OPENING stage 17** — effort
recorded contemporaneously to 0.25 h in packages 17A-17G, never reconstructed, each figure also
carried into that day's `STATUS-LOG.md` row, and where one session advances two packages inseparably
the pool and its bound are recorded and no split is invented (D-62's rule at package scale).
## 15 - Item 6F: the 4E band applied

Band **GREEN** — 4E closed green 2026-11-22 (`STATUS-LOG.md`). Item 6F's rule is
*Green -> as planned*.

**Consequence:** stages 18 and 22 stand at **32 h each, unchanged**. The four contingent
amber packages are written in section 4 and are **NOT scheduled**. Finding F201 CLOSED.

**If the band is ever re-read as amber** the uplift is +4.0 h on stage 18 and +3.0 h on
stage 22, **7.0 h drawn from Phase IX**, and Phase IX is then no longer intact for gate
06's criterion. The live route to that re-read is F181, the half-applied compiler pin at
nvcc's zero-headroom ceiling (RV-28, raised to HIGH 2026-12-07).

**6F is complete. Its output is sections 1.1 and 4, written at the first pass.**
## 16 - The cut plan (item 6C)

Produced by stage 06 item 6C, 2026-12-08. Binds control C2's cut order to the checkpoints
of section 14.6, in cumulative boxed hours rather than the retired D1-D56 calendar
(D-61 part 3). It moves no hour figure and cuts nothing.

### 16.1 - The live cut order, with hours read from this document

| C2 | Item | Package(s) | Hours | Phase |
|---|---|---|---|---|
| 1 | Quantization arm | 26D-1 … 26D-4 | **16.00** | IX |
| 2 | Nsight Compute deep-dive | 26C | **4.00** | IX |
| 3 | K2 CUDA arm | 26B-2 | **6.50** | IX |
| 4 | K2 Triton arm | 26B-1 (+ 26B-3's 3.00 falls with both arms) | **6.50** | IX |
| 5 | K3 strategy (b) measured alongside (a) | 26E | **6.00** | IX |
| 6 | B5 Liger reference | inside 10A and 23A | **not separably costed** | III · VII |
| 7 | **Kaggle P100 run** | 26A, P100 half | **ALREADY SPENT — CUT by AM-10 / CR-04, 2026-11-23** | IX |
| 8 | Kaggle T4 run | 26A, T4 half | **≈ 2.00** | IX |
| 9 | Talk and blog polish beyond outline | inside 29E | **not separably costed** | X |

**Eight items remain, not nine.** #7 keeps its number and is marked spent rather than
renumbered. **Separably costed total: 44.00 h, and every hour of it is inside stage 26.**

### 16.2 - Bound to checkpoints in live units

Cut branches are taken from the plan file's hard-checkpoint table and rebound to section
14.6's cumulative boxed-hour positions.

| Checkpoint | Position | Branch | Cuts |
|---|---|---|---|
| ◆17 | **74.0 h** | K1-Triton red | C2 #1 — 16.00 h |
| ◆19 | **122.0 h** | K1-CUDA red | C2 #1-3 — 26.50 h |
| ◆21 | **170.0 h** | K3-Triton red | C2 #1-4 — 36.00 h, 26B-3 falls with both arms |
| ◆23 | **218.0 h** | K3 red | all C2 cuts; Phase IX becomes K3 completion |
| ◆25 | **266.0 h** | a core section 20 result missing | Phase IX becomes completion only |
| ◆26 | **356.0 h** — after v1.0.0, under AM-02 | a half-done extension | removed from the release, moved to `ext/<name>` |
### 16.3 - C3 never appears in this list, verified item by item

C3 holds: positioning from five or more sources before the first kernel · `prereg-v1`
before any comparative row · measured ceilings with method · the harness oracles · **K1 and
K3 in Triton AND CUDA, forward and backward** · the full section 8 suite.

**No C2 item is on it.** The nearest case is C2 #5: it touches K3, but it is a second
measurement of an ALTERNATIVE backward strategy, and 26E's own acceptance line requires
that *"the primary strategy is UNCHANGED by this measurement"*. Additive, not core.

### 16.4 - What binding the cut order reveals

**Every C2 cut lands in stage 26 or stage 29. Under AM-02, stage 26 follows v1.0.0 and
targets v1.1.0. Therefore the cut order saves ZERO hours on the path to v1.0.0** and up to
**46 h** on the path to v1.1.0.

The consequence is structural, not a defect to repair: **a K1-Triton red at ◆17 fires a cut
that changes nothing about when v1.0.0 ships.** The cut order as written cannot respond to
a schedule problem on the v1.0.0 path.

**And it cannot be given one.** The 308 h to v1.0.0 is C3-protected or blocks a C3 item -
section 14.3 showed that of the 59 h off the critical path, only stage 26 is cuttable, and
the other 11 h blocks correctness or a never-cut line. **A v1.0.0-path cut list could only
be built by cutting C3, which control C3 forbids.**

**So the only lever on the v1.0.0 path is DURATION**, which is exactly what the re-charter
of 2026-12-07 took: scope untouched, date unset, re-baselined on the first measured
code-velocity figure. **6C does not propose a change; it records that the conclusion the
re-charter reached independently is forced by the cut order's own structure.**

### 16.5 - What 6C establishes for the gate

1. Eight live C2 items, 44.00 h separably costed, all in stage 26.
2. Every branch bound to a cumulative boxed-hour position (16.2).
3. No C3 item appears in the cut order, checked item by item (16.3).
4. **The cut order protects v1.1.0 and cannot protect v1.0.0, by construction** (16.4).
5. Three items are not separably costed - #6 and #9 are fractions of 10A, 23A and 29E -
   and that is recorded rather than estimated.
