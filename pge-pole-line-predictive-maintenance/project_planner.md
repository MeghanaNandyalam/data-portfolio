# Project Planner — Pole/Line Predictive Maintenance: LiDAR Vegetation Enhancement

Track progress by checking boxes as you go. Baby steps — don't jump ahead.

---

## Phase 0 — Setup
- [ ] Install Python, VS Code, Jupyter, and the packages listed above
- [ ] Create the folder structure
- [ ] Move `pole_maintenance_v2.db` and `csv/` into `data/raw/`
- [ ] `git init`, first commit ("raw data added")
- [ ] Open the DB once in a notebook, list tables, confirm row counts match the README

## Phase 1 — Understand the current system (Section 5.3, step 1)
- [ ] Read through `production_model_scores_monthly` — what features does it already use?
- [ ] Read through `vegetation_data` — confirm satellite proxy is present everywhere, LiDAR isn't
- [ ] Write 3–4 sentences (in `docs/enhancement_writeup.md`) on why the satellite proxy was a reasonable original choice

## Phase 2 — Check real LiDAR coverage (step 2)
- [ ] SQL query: which `grid_id` / `district` / `month` combinations actually have `vegetation_lidar_score` populated?
- [ ] Confirm this matches what you'd expect (2 districts, starting a specific month)
- [ ] Note the exact coverage window in your writeup — this bounds everything downstream

## Phase 3 — Data quality audit (the ordinary mess, not the main assignment)
- [ ] Find the duplicate/conflicting `asset_registry` rows
- [ ] Find the impossible `install_year` values
- [ ] Find the nulls in `wood_species`
- [ ] Find the `finding` encoding change in `inspection_history`
- [ ] Find the `GIS` vs `FieldCrew` attachment disagreement
- [ ] Find the weather feed gap (which district, which months)
- [ ] Find the silent unit-drift in `avg_wind_mph` (which district, which month it starts)
- [ ] Decide and document a fix for each (drop / impute / flag / convert units)

## Phase 4 — EDA
- [ ] Distribution of `production_risk_score` overall and by district
- [ ] Distribution of `vegetation_proxy_satellite` vs `vegetation_lidar_score` where both exist — do they correlate?
- [ ] Outcome breakdown (`Fine` / `Condition_Downgrade` / `Replaced_OutOfCycle` / `Failed`) — how rare is `Failed`?
- [ ] Confirm spatial autocorrelation visually (does risk cluster by grid/district?)

## Phase 5 — SQL join into a modeling-ready dataset
- [ ] Join asset_registry + environmental_geo + latest inspection finding + weather + vegetation, per pole per month
- [ ] Apply your Phase 3 cleaning decisions in this join, not after
- [ ] Save the result to `data/processed/`

## Phase 6 — Feature engineering
- [ ] Age × soil moisture interaction
- [ ] Age × treatment type interaction
- [ ] Recency-weighted inspection finding
- [ ] A clean vegetation feature: satellite by default, LiDAR substituted in wherever coverage exists

## Phase 7 — Reproduce the baseline
- [ ] Build a model using the SAME features as `production_model_scores_monthly` (satellite vegetation only)
- [ ] Confirm your reproduction's ranking roughly matches the actual `production_risk_score` column — this proves your pipeline is sound before you change anything

## Phase 8 — Build the LiDAR candidate (shadow mode)
- [ ] Same model, but swap in LiDAR vegetation wherever available
- [ ] Use spatial `GroupKFold` (group by `grid_id` or `district`) — never a random split
- [ ] Do NOT touch/overwrite the production score table

## Phase 9 — Backtest the lift
- [ ] Evaluate both models (baseline vs LiDAR candidate) using `inspection_outcomes_monthly`, **restricted to `was_control_group = 1`**
- [ ] Compute top-decile lift and/or concordance index for each
- [ ] Only in LiDAR-covered districts/months — does the candidate actually beat baseline there?

## Phase 10 — Final honesty check
- [ ] Compare both models' rankings against `answer_key_true_risk` (private check only — never train on this)
- [ ] Confirm your backtest conclusion in Phase 9 agrees with this check

## Phase 11 — Propose the rollout
- [ ] Write up: enable LiDAR feature only where coverage exists, monitor, expand as coverage expands
- [ ] State clearly what would NOT change (rest of territory keeps satellite proxy)

## Phase 12 — Document + simulate monitoring
- [ ] Finish `docs/enhancement_writeup.md`: what was added, why, what the backtest showed, which districts/months it applies to
- [ ] Simulate a few months of "post-rollout" monitoring: does the lift hold up as more outcomes accumulate in months 26–36?
- [ ] Final git commit

---
**Reminder:** any $ / % metrics you'd cite in an interview later should come only from numbers you actually compute in Phase 9 — not invented figures (per the doc's Section 9.4 caution).

---

# Problem Log — fill this in AS YOU GO, not afterward

This is your interview material. Every entry should be something YOU
actually found, not something copied from the README. Write each one in
this shape: **Situation → What I found → Why it mattered → What I did.**
That shape is directly reusable as a spoken interview answer.

Do this the moment something trips you up — don't wait to "clean it up
later." The rough, in-the-moment version is more credible and easier to
recall than a polished one you reconstruct from memory afterward.

## Phase 1–2 — Understanding the current system + LiDAR coverage
- What surprised you about how the existing production model is built?
- _Your entry:_

## Phase 3 — Data quality audit
- Which of the 7 injected problems was hardest to actually notice, and why?
  (The silent unit-drift and the missing-rows outage are usually the
  sneaky ones — a null is obvious, a quietly wrong number isn't.)
- _Your entry:_

## Phase 4 — EDA
- Did any distribution surprise you, or contradict something you assumed
  going in?
- _Your entry:_

## Phase 5 — SQL join
- What broke or looked wrong the first time you joined everything
  together? (Row count changed unexpectedly? Duplicate joins from the
  attachment table? Something like that is common and very tellable.)
- _Your entry:_

## Phase 6 — Feature engineering
- Rolling segment-level vegetation up to the pole level — did the
  averaging logic do anything counterintuitive (e.g. end-of-chain poles
  with only 1 segment)?
- _Your entry:_

## Phase 7 — Baseline reproduction
- How close did your reproduction get to the actual `production_risk_score`?
  If it didn't match well, what did that teach you about the real model's
  weighting?
- _Your entry:_

## Phase 8 — LiDAR candidate + spatial CV
- What happened when you first tried a random train/test split vs.
  GroupKFold by grid/district? Did the metric change? By how much?
- _Your entry:_

## Phase 9 — Backtesting
- State your three numbers: North Star (top-decile recall), Efficiency
  (reduction in unnecessary inspections), Guardrail (false negative rate
  in HFTD zones). Did the guardrail hold, or did it slip while your North
  Star improved? That tension IS the interview story.
- _Your entry:_

## Phase 10 — Honesty check against the hidden answer key
- Did your backtest conclusion (Phase 9) agree with the ground-truth check?
  If not, what does that tell you about your evaluation design?
- _Your entry:_

## Phase 11–12 — Rollout + monitoring simulation
- What's the one thing you'd watch first after rollout, and why that one?
- _Your entry:_

## The single best story
- After finishing, pick ONE entry above that's your strongest interview
  answer — the one with a real "here's what I found, here's why it
  mattered" arc. That's the one you lead with when asked "tell me about a
  challenge you faced on this project."
- _Your pick:_

