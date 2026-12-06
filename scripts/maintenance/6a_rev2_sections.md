## 8 - Work breakdown, stages 07-16

**Every `Planned` figure in this section is `judgement`.** These ten stages carry no
sub-stage hours in the plan file (finding F207). Each stage box was read out of the plan
file on 2026-12-04 and allocated across the plan file's own named sub-stages, which are
the package boundaries. No sub-stage is invented, merged or dropped.

### 8.1 - Stage 07 - Hardware characterization - box 4 h

| Pkg | Work | Basis | Planned | Measured |
|---|---|---|---|---|
| 07A | Device facts and F2. CC, SM count, L2 size, shared memory per block and per SM, registers per SM, memory clock, bus width - from deviceQuery as reported, never looked up. Includes the 30-minute memory-hierarchy learning block. **F218: the die is established from device evidence BEFORE any published spec is attributed** - nvidia-smi name and PCI device id, deviceQuery SM count and bus width, memory type where reported. If the three do not agree on one die, F2 stays [UNKNOWN] and no tensor-core statement appears anywhere (C9). Deliverable: HARDWARE-CHARACTERIZATION device section with the identification evidence | judgement | 0.75 | - |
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

**Phase map and stage sequence are UNCHANGED.** Phase IX precedes Phase X in the plan file,
D43-D48 before D50-D55, and revision 2 preserves that order.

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
