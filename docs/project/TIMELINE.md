# FusionGap · Timeline

Produced by stage 06 item 6E, 2026-12-08. Units are those of the hours plan (AM-05): one
working day is **8.5 h**. The D1-D56 calendar is retired and is not used here.

**STATUS.** The plan columns are complete. **The calendar-date columns are deliberately
empty and marked `AWAITING-MEASUREMENT`**: under the re-charter of 2026-12-07 the v1.0.0
date is unset, and the only conversion rate this project has measured - 13.8 % - was
measured entirely on document and governance stages. A date computed from it would be a
number this file could not defend. **Section 4 gives the formula; section 5 records the
band; neither is a target.**

**Milestone order follows AM-02** (2026-11-12, *core release before extensions*), not the
plan file's own list - see section 3.

## 1 - Gantt, in cumulative boxed hours

Columns are 20-hour bands of remaining boxed work, measured from the position of
**2026-12-08: stage 06 open with 2.0 h remaining, 308 h to v1.0.0, 360 h to close.**

```
PHASE             │ 20  40  60  80 100 120 140 160 180 200 220 240 260 280 300 320 340 360
II    stage 06    │ █·················
III   07-10       │ █·················
IV    11-14       │ ██················
V     15-16       │ ·█················
VI    17-19  K1   │ ·██████···········
VII   20-23  K3   │ ······█████·······
VIII  24-25  e2e  │ ··········████····
X     27-31 v1.0.0│ ·············███··
IX    26     ext  │ ···············███
XI    32     close│ ·················█
◆     milestones  │ ◆◆·◆··◆···◆··◆·◆·◆
```

Phase spans: II 0-2 · III 2-18 · IV 18-26 · V 26-36 · **VI 36-122** · **VII 122-218** ·
VIII 218-266 · **X 266-308 (v1.0.0)** · IX 308-356 (v1.1.0) · XI 356-360.
Sum: 2+16+8+10+86+96+48+42+48+4 = **360**, reconciling against section 12.4 of the
implementation plan.

## 2 - Milestones M0-M15

Identifiers are unchanged (D-61 part 3). **Order is AM-02's.** `Boxed WD` is cumulative
boxed hours ÷ 8.5 - ideal working days at perfect conversion, which is a live unit and
assumes no rate.

| M | Gate | Meaning | Cum. boxed h | Boxed WD | Stage box | Actual | Date |
|---|---|---|---|---|---|---|---|
| M0 | ◆01 | Charter baselined; F10 checked; T1 started | — | — | 1.5 | **≈ 7.0 h, 4.7× (RV-22)** | CLOSED 2026-11-18 |
| M1 | ◆05 | Stack frozen; Triton and Inductor viability on CC 7.5 known | — | — | 18.5 | **NOT DERIVABLE** — §1.5 logs days, not stages. Upper bound 86.0 h (the WD12-WD20 pool) | CLOSED 2026-12-02 |
| M2 | ◆06 | Plan and timeline baselined on spike evidence | 2.0 | 0.2 | 2.0 | **UNREPORTED** — 4-7 Dec hours never stated (D-63); never read as zero | in progress |
| M3 | ◆08 | Harness self-validated **[HARD]** — nothing downstream starts | 12.0 | 1.4 | 6.0 | — | `AWAITING` |
| M4 | ◆10 | `prereg-v1` on the public remote **[HARD]** · C3 | 18.0 | 2.1 | 3.0 | — | `AWAITING` |
| M5 | ◆14 | Design baseline | 26.0 | 3.1 | 2.0 | — | `AWAITING` |
| M6 | ◆16 | Test suite catches every seeded mutant | 36.0 | 4.2 | 6.0 | — | `AWAITING` |
| M7 | ◆17 | K1-Triton fp64 gradcheck green; first B1-B3 run **[HARD]** · **the project's first measured code-velocity figure (F200)** | 74.0 | 8.7 | 38.0 | — | `AWAITING` |
| M8 | ◆19 | K1 both languages + roofline + Inductor code **[HARD]** · **career-outcome milestone (D-24)** | 122.0 | 14.4 | 16.0 | — | `AWAITING` |
| M9 | ◆23 | K3 headline + OOM boundary: project de-risked **[HARD]** | 218.0 | 25.6 | 16.0 | — | `AWAITING` |
| M10 | ◆25 | MVP: every section 20 core result on one SHA **[HARD]** | 266.0 | 31.3 | 24.0 | — | `AWAITING` |
| M12 | ◆27 | Code freeze `v1.0.0-rc1`; reproduced from scratch | 274.0 | 32.2 | 8.0 | — | `AWAITING` |
| M13 | ◆30 | Definition of Done accepted | 302.0 | 35.5 | 4.0 | — | `AWAITING` |
| M14 | ◆31 | **`v1.0.0` on PyPI** | 308.0 | 36.2 | 6.0 | — | `AWAITING` |
| M11 | ◆26 | Extensions closed, complete or removed **[HARD]** → `v1.1.0` | 356.0 | 41.9 | 48.0 | — | `AWAITING` |
| M15 | ◆32 | Closed | 360.0 | 42.4 | 4.0 | — | `AWAITING` |

**One comparison, derived from the two figures above and from STATE.md §1.5's day rows.**
v1.0.0 is **36.2 ideal working days** away. **Twenty worked days have so far produced 22
boxed hours, which is 2.6 ideal working days — a ratio of 7.7×.** This is a third
independent route to the same magnitude as the 5.0× phase figure and the 6.34× logged-hours
figure, and it uses no conversion rate.

## 3 - The order correction, and one conflict it exposes

**The plan file's milestone list places M11 (◆26, extensions) before M12-M14.** AM-02
retired that on 2026-11-12: stages 27-31 run directly after gate 25 and give v1.0.0; stage
26 follows into v1.1.0. **The live order is therefore M10 → M12 → M13 → M14 → M11 → M15**,
and the identifiers keep their numbers.

**This is also where section 12.4 of the implementation plan is wrong (F318):** it asserts
*"Phase IX precedes Phase X in the plan file … and revision 2 preserves that order"* four
lines above a subtraction that correctly assumes AM-02's order. **The 308 h is right; the
sentence is not.** One-line fix owed in that file.

**F330 · MED · NEW · AM-02 and the stage content disagree about the blog post and the
talk.** AM-02 lists them with the extensions, following into v1.1.0. But **29E produces
them in-repo inside stage 29, and 31C publishes the blog — both inside the pre-v1.0.0
block 27-31.** Either v1.0.0 ships with the blog and talk and AM-02's sentence is loose, or
29E's 4.00 h and part of 31C defer past v1.0.0 and the 308 h is overstated by about 4-5 h.
**Ruled at gate 06; no figure is moved here.**

## 4 - Why the date columns are empty, and what would fill them

`Date(M) = 2026-12-08 + (cumulative boxed hours at M) ÷ r`, where `r` is **measured boxed
hours per week**.

**`r` has never been measured on code work, and code is 63 % of what remains.** The only
measured value is 13.8 % of 50.25 h/week = **6.93 boxed h/week**, from document and
governance stages alone (D-59, D-60). **Nothing in this file converts that figure onto
kernel work**, for the reason F200 states: stage 06 cannot reduce the unknown, and the
first measured figure arrives at M7.

**This column is filled from execution, never from a revised estimate** — the same rule the
implementation plan applies to its own `Measured` columns.

## 5 - The recorded band, which is not a target

Both readings are derived today from the figures above and are published together at every
review (D-60), as a **band**, explicitly **not adopted** under the re-charter of
2026-12-07.

| Reading | `r` | v1.0.0 |
|---|---|---|
| **Ceiling** — assumes **100 % conversion**, never once achieved in 20 worked days | 50.25 h/wk | **≈ 20 Jan 2027** |
| **Allowance-applied** — the figure the tripwire reads (D-60), on a rate measured entirely on document work | 6.93 h/wk | **≈ 15 Oct 2027** |

**The tripwire has no live subject.** It tested the v1.0.0 forecast against 2027-02-28;
the allowance-applied reading passed that months ago and the remedy — a scope-or-date
decision — was taken on 2026-12-07. **Residual recorded at RV-21 as HIGH, equal to
inherent, with the replacement threshold owed (F320).**

## 6 - What 6E owes

1. **The `Actual` column**, filled from execution as each gate closes. Beside the plan box,
   never replacing it.
2. **The `Date` column**, filled once `r` is measured on code — SPIKE-02, then M7.
3. **M2's actual**, which stays `UNREPORTED` until the 4-7 December hours are stated.
4. **F330's ruling** at gate 06, and section 12.4's one-line correction in the
   implementation plan.
