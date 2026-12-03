# FusionGap · Implementation plan

Produced by stage 06 item 6A. **Revision 1 · 2026-12-04 · FIRST PASS, PARTIAL.**
Governs the work breakdown and the estimates for stages 07-32. The timeline lives in
`TIMELINE.md` (6E) and the risk baseline in `RISK-REGISTER.md` (6D).

## 0 - Status and scope of this revision

**Complete in this revision:** the work breakdown and estimates for the four kernel
stages - **17 (K1 Triton), 18 (K1 CUDA C++), 21 (K3 Triton), 22 (K3 CUDA C++)** -
which hold **142 h** of the plan's 382 h and **142 of the 230 h core**.

**Pending, and listed here rather than omitted:** stages **07-16, 19, 20, 23-32**.
Their sub-stage boxes have not been read out of the plan file, so no work-package
decomposition is offered for them and none should be inferred from this file. They
are decomposed at 6A's second pass, alongside 6B.

**This file states no measured result about this project.** Every hour figure below
is a plan box or an engineering-judgement estimate, labelled as such. The `Measured`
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
cumulative conversion rate of 14.6 % (22 boxed h / 150.5 logged h) was measured
entirely on document and governance stages and is not carried onto code work here.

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
| 18F | Optimization box, only after 18E is green (C11) | **UNVERIFIED** | 4.0 | - |
| 18G | First run | **UNVERIFIED** | 4.0 | - |
| | **Stage 18 total** | | **32.0** | - |

**[VERIFY: 18F and 18G.** Their boxes were not read out of the plan file. 18A's 8 h
plus the 16 h correctness box leaves 8 h across the two, and 17F/17G, 21F/21G and
22F/22G are all 4 + 4, which makes 4 + 4 near-certain - **but it is an inference and
is not to be treated as confirmed.** Read both items out of the plan file at 6B and
reconcile stage 18's total.**]**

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
| Stages 19, 20, 23 - plan boxes, not yet decomposed | 40.0 |
| Phase VIII, stages 24-25 - plan boxes, not yet decomposed | 48.0 |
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

## 7 - What 6A still owes

1. Work-package decomposition for stages **07-16, 19, 20, 23-32**, after their
   sub-stage boxes are read out of the plan file. 6A second pass, with 6B.
2. **18F and 18G's boxes**, read rather than inferred, and stage 18's total reconciled
   against them (section 3.2's VERIFY tag).
3. The `Measured` columns, filled from execution as each package completes. A measured
   figure is recorded **beside** its planned figure and never replaces it.
