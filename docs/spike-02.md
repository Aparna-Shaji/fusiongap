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
| | | | |

**Not spike time:** reading the derivation, the fp64 capability probe, and any
review of this document.

## Result

`[PENDING]`
