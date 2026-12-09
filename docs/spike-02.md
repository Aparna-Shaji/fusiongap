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

**Decision rule, fixed 2026-12-08 BEFORE the run so it cannot move afterwards.**
- <= 8 h  -> code multiple near 1-2x; re-baseline in months.
- 8-16 h  -> 2-4x; scope survives whole, the date moves hard.
- > 16 h, or not green -> a scope change request against the brief is the
  correct answer, evidence-led rather than a capitulation.

## Hours ledger - this file is the only home for the spike's own hour count (D-81)

| Date | Hours this sitting | Cumulative | What was done |
|---|---|---|---|
| 2026-12-09 | 0.0 | 0.0 | step 2 scaffolding supplied by the mentor — not spike time (D-83 b) |

**Not spike time:** reading the derivation, the fp64 capability probe, and any
review of this document.

## Result

[PENDING]

## Environment, measured 2026-12-09 (WD26) - before the clock started

`env/requirements.lock` holds **82** hash-pinned names. This working
distribution has **71** installed by name, with **14** locked names absent,
of which `pip` is a false positive of the comparison itself (F171: `pip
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
