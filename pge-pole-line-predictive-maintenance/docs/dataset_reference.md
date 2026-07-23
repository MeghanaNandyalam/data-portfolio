# Predictive Maintenance (Poles & Lines) — Synthetic Dataset v3
## Scenario: Scoped Enhancement (add LiDAR vegetation feature), not a rebuild
## v3 adds line_segments as a first-class entity — poles AND lines, not poles only

This version replaces the earlier "inherit a broken model" framing with the
doc's revised, more realistic scenario (Section 5): you're joining a team
that already maintains a good, trusted, in-production risk model. Your
assignment is **one scoped backlog item** — add LiDAR-based vegetation
proximity as a new feature, because higher-resolution vegetation data has
newly become available for **part** of the service territory.

Files: `pole_maintenance_v3.db` (SQLite) and `csv/*.csv`.
36 months, 2023-07 → 2026-06. 1,500 poles, **1,460 line segments**, 5 districts, 40 grid cells.

### Why v3 adds line segments
Vegetation encroachment risk (a tree falling into the conductor) is
physically a property of the **span between two adjacent poles**, not of a
single pole. v2 attached vegetation data directly to poles via their grid
cell — a simplification. v3 fixes this: `line_segments` connects adjacent
poles (chained within each grid cell), and both `vegetation_proxy_satellite`
and `vegetation_lidar_score` now live in `vegetation_data`, keyed by
`line_segment_id` + `month`, not by pole. A pole's vegetation exposure
feature is then the average across its **incident segments** — exactly the
roll-up step a real feature pipeline would do to get a field-crew-facing,
pole-level risk score.

---

## What's different from a "replace the model" dataset

- **`production_model_scores_monthly`** (not "legacy_model_flags") represents
  the **current, already-decent** model. It already uses sensible features —
  age, treatment, soil moisture, HFTD tier, last inspection finding, and the
  **satellite** vegetation proxy. It is not a strawman to tear down.
- A **standing random control group** (`in_random_control_group`) already
  exists in the outcome data — a mature team already does this (Section 9.2's
  fix is standard practice here, not a gap for you to discover).
- The one real gap: the production model's vegetation signal is capped by
  how noisy the **satellite** proxy is. **LiDAR** is a more precise read on
  the same underlying vegetation risk — but it only exists for 2 of 5
  districts, starting month 25 (2025-08) onward.

This is deliberately narrow. Your job is not to re-architect the whole
model — it's to test whether swapping in LiDAR (where it's available)
measurably improves ranking quality, then propose a narrow, district-limited
rollout.

---

## Tables

| Table | Grain | Notes |
|---|---|---|
| `grid_reference` | 1 row per grid cell | district/region lookup |
| `asset_registry` | 1 row per pole (has dupes) | 3.1 — messy on purpose, see below |
| `environmental_geo` | 1 row per pole | 3.3 |
| `inspectors` | 1 row per inspector | supports 3.2 |
| `inspection_history` | 1 row per inspection (sparse) | 3.2 |
| `attachments` | 1 row per reported attachment, 2 conflicting sources | 3.4 |
| `weather_monthly` | 1 row per grid cell per month | 3.5 |
| `line_segments` | 1 row per span between two adjacent poles | **new in v3** |
| `vegetation_data` | 1 row per **line segment** per month | **the core of this scenario** |
| `production_model_scores_monthly` | 1 row per pole per month | the existing, already-good model |
| `inspection_outcomes_monthly` | 1 row per pole per month, **only when inspected** | censored elsewhere |
| `answer_key_true_risk` | 1 row per pole — **hidden ground truth** | grade your work with this only, never train on it |

### `line_segments` columns
- `line_segment_id`, `from_pole_id`, `to_pole_id` — the two poles this span connects
- `grid_id` — inherited spatial cell (both poles are in the same grid cell)
- `length_ft` — span length, 150–800 ft

A pole can be incident to 1 or 2 segments (an "end of chain" pole has 1;
most poles have 2 — one on each side).

### `vegetation_data` columns (now keyed by `line_segment_id` + `month`)
- `vegetation_proxy_satellite` — available every segment, every month. Coarse/noisy.
- `vegetation_lidar_score` — `NULL` everywhere until month 25 (2025-08); from
  then on, populated only for segments in **Coastal-N** and **Foothill-W**.
- `lidar_coverage_available` — convenience flag (1/0), same coverage rule.

To get a **pole-level** vegetation feature (for joining into
`production_model_scores_monthly`-style modeling), average
`vegetation_proxy_satellite` (or LiDAR, where available) across all of a
pole's incident `line_segment_id`s via `line_segments.from_pole_id` /
`to_pole_id`. `production_model_scores_monthly` was generated using exactly
this roll-up for its existing satellite-based vegetation feature.

The satellite proxy and LiDAR score are both noisy reads of the *same*
underlying vegetation risk, but LiDAR is meaningfully less noisy — that's
the entire premise of the enhancement being worth doing.

---

## Realistic mess that's still here (unrelated to the scenario, but real)

Section 5.1 of the doc notes documentation is thin and institutional
knowledge lives with people, not clean docs — that doesn't mean the data
itself is clean. These are still present and still worth practicing on:

- **Duplicate/conflicting asset records** — 15 poles have two rows with
  different `height_ft` (source-system merge issue).
- **Impossible values** — 6 poles with `install_year` of 2099 or 1800.
- **Nulls** — 25 poles with missing `wood_species`.
- **Inconsistent categorical encoding** — `inspection_history.finding` uses
  `P`/`B`/`F` for the first 15 months, then switches to full words.
- **Incomplete, conflicting attachment data** — two source systems (`GIS`,
  `FieldCrew`) that disagree on both count and coverage.
- **Weather feed outage** — Foothill-W is missing entirely for 2024-08 and
  2024-09 (rows just absent, not null).
- **Silent unit drift** — Coastal-S `avg_wind_mph` silently switches from
  mph to m/s starting 2025-03 onward, no flag anywhere.

None of these are "the assignment" — they're just what real data looks
like. You'll still want to catch them before they contaminate your feature
work, but the point of this exercise is the vegetation feature, not a full
data-quality audit.

---

## Suggested project flow (mirrors the doc's Section 5.3)

1. **Understand the current feature on its own terms.** Look at
   `production_model_scores_monthly` and `vegetation_data.vegetation_proxy_satellite`.
   Why would a team reasonably have chosen the satellite proxy originally?
   What does it capture, and where would you expect it to be weakest?

2. **Check real coverage first.** Query `vegetation_data` joined through
   `line_segments` → `grid_reference` to confirm exactly which districts
   and months actually have `vegetation_lidar_score` populated — this
   bounds everything else you can do.

2b. **Roll segment-level vegetation up to the pole level.** For each pole
   and month, average `vegetation_proxy_satellite` (and separately,
   `vegetation_lidar_score` where available) across that pole's incident
   segments (`from_pole_id` / `to_pole_id` in `line_segments`). This is the
   join you'll reuse in every step from here on.

3. **Sanity-check the new feature before modeling.** Does
   `vegetation_lidar_score` correlate with `vegetation_proxy_satellite`
   where both exist? (It should — moderately, not perfectly, since one is
   just noisier than the other, not measuring something unrelated.)

4. **Build a candidate model, offline, in shadow mode.** Same features as
   `production_model_scores_monthly`, but substitute LiDAR for satellite
   vegetation *only in pole-months where LiDAR coverage exists*. Don't touch
   the production table.

5. **Backtest the lift.** Compare your candidate's ranking quality against
   the existing `production_risk_score`, using `inspection_outcomes_monthly`
   — restricted to the **control group** (`was_control_group = 1`) for an
   unbiased read, per Section 9.2. Metrics to reach for: top-decile lift,
   concordance index — not raw accuracy (Section 9.4: only report numbers
   you actually computed here).

6. **Use `answer_key_true_risk` only as a final private check** — does your
   candidate's ranking correlate better with true risk than the production
   score does, specifically in the LiDAR-covered districts? You would never
   have this table in real life; it's just so you can confirm your backtest
   logic is honest before you trust it.

7. **Propose a narrow rollout.** Per Section 5.3: enable the new feature
   only where LiDAR coverage exists (Coastal-N, Foothill-W from month 25
   on), not a territory-wide switch.

8. **Document the change** — what was added, why, what the backtest showed,
   and which districts/months it applies to.

9. **Ongoing monitoring** (Section 5.5): if you simulate rollout at, say,
   month 25, keep checking whether the lift holds up as more outcomes
   accumulate in months 26–36, and whether LiDAR coverage itself expands or
   its refresh cadence changes.

One honest note: because this is synthetic data, LiDAR really is more
precise than the satellite proxy by construction — in the real world you'd
have to prove that first, not assume it. Practicing the *proof* (step 5) is
the actual point of this exercise, not the fact that it happens to work out.
