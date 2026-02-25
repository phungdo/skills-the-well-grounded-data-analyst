# V1 → V2 Changelog

## What was audited
V1 skill output compared against the full 474-page PDF of
"The Well-Grounded Data Analyst" by David Asboth (Manning, 2025).

## Fixes Applied

### SKILL.md (Core Framework)
- [x] **Step 2 "Start at the End" elevated to core principle** — Added ⭐ marker,
  concrete schema-first example (final DataFrame with specific columns),
  emphasized this is THE philosophy not just a step
- [x] **Step 6 "Present" expanded** — Added the Bayesian forecasting cautionary
  tale from p.33, presentation skills guidance, audience-awareness rules,
  "the data suggests" language guidance
- [x] **Step 7 "Iterate" expanded** — Added "What else could we learn?" prompt
  to cultivate exploration habit
- [x] **"What Claude Can vs. Cannot Do" section added** — Acknowledges the
  book's discussion of AI tools (Ch1, Ch4, Ch5, Ch7) and where human
  judgment is required
- [x] **Key Principles updated** — Added "breadth-first then depth" and
  "tools come and go, concepts remain" from the book

### references/data-modeling.md (Ch 3)
- [x] **Entity resolution separated from deduplication** — Book (p.91-102)
  carefully distinguishes exact dedup from fuzzy entity resolution using
  `recordlinkage`. V1 conflated them into one section.
- [x] **Data lineage preservation added** — Book (p.44) emphasizes keeping
  ALL original IDs when merging. Added `is_main` flag approach with code.
- [x] **"Questions to Answer Before Starting" added** — From book's §3.3.2
- [x] **Transferable skills list added** — From book's §3.5.1 (8 skills)

### references/metrics-definition.md (Ch 4)
- [x] **"Questions to Answer Before Starting" added** — From book's §4.3.1
- [x] **Guard rails section added** — Simpson's Paradox, minimum sample
  size, single-metric danger
- [x] **Transferable skills list added** — From book's §4.5.1 (6 skills)

### references/categorical-data.md (Ch 6-7)
- [x] **One-hot encoding reasoning added** — Book's slope variable example
  (p.167) explaining WHY treating categorical as continuous is wrong.
  V1 mentioned encoding but not the statistical reasoning.
- [x] **Statistical tests section added** — Chi-squared test from Ch7
- [x] **Likert scale handling expanded** — Explicit rules: use median/mode
  NOT mean, from book's ordinal data discussion
- [x] **"Questions to Answer Before Starting" added** — From book
- [x] **Transferable skills list added** — From book's §7.3.1 (9 skills)

### references/time-series.md (Ch 8-9)
- [x] **Coverage assessment added** — Book (p.236) spends significant time
  on multi-series coverage comparison. V1 missed this entirely.
  Added code for coverage profiling and filtering by minimum years.
- [x] **"Never fill with mean" rule added** — Book's time series principle
- [x] **Multi-series filtering and ranking added** — Book's approach to
  narrowing 1000+ locations to actionable subset
- [x] **Forecasting prerequisites documented** — From book's §9.2
- [x] **"Questions to Answer Before Starting" added** — From book
- [x] **Transferable skills list added** — From book's §9.3.1 (12 skills)

### references/rapid-prototyping.md (Ch 10-11)
- [x] **Wireframe-first pattern added** — Book (p.355-356) shows text/paper
  wireframe BEFORE any code. V1 didn't mention this.
  Added text-based wireframe example.
- [x] **Helper function separation pattern added** — Book (p.357-360)
  explicitly separates data access from UI. Added full code pattern.
- [x] **Streamlit patterns added** — Caching, layout, selectbox cascading
  from book's actual code
- [x] **"Questions to Answer Before Starting" added**
- [x] **Transferable skills list added** — From book's §11.3.1 (10 skills)

### references/inherited-projects.md (Ch 12-13)
- [x] **Presentation skills section added** — Book (p.435) has a dedicated
  sidebar on this. V1 skipped it entirely.
- [x] **Reproduce-before-modifying rule elevated** — Added ⭐ marker and
  assert-based verification code
- [x] **Cluster profiling and naming expanded** — Added relative-to-mean
  comparison and persona naming examples
- [x] **"Questions to Answer Before Starting" added** — From book
- [x] **Transferable skills lists added** — Separate lists for inherited
  projects (3 skills) and segmentation (7 skills), from §13.2.1

### scripts/data_profiler.py
- [x] **Data dictionary cross-reference added** — New `--expected-cols`
  flag to compare actual columns against expected schema. Gap #17 fix.
- [x] **Outlier detection added** — Flags values >10 std devs from mean
- [x] **Date string detection** — Warns when text columns contain parseable dates

### CONVERSION-GUIDE.md (Meta-methodology)
- [x] **"Common Mistakes" section added** — 5 lessons learned from v1→v2 audit
- [x] **Phase 5 "Verify Against Source Material" added** — The step v1 skipped
- [x] **Reference file template updated** — Now includes Questions and
  Transferable Skills sections

## Summary of Changes by Gap
| Gap # | Issue | Fixed In |
|-------|-------|----------|
| 7 | "Start at the End" undersold | SKILL.md Step 2 |
| 8 | "Present earlier" not emphasized | SKILL.md Step 6 |
| 9 | Data lineage missing | data-modeling.md Phase 6 |
| 10 | One-hot encoding reasoning missing | categorical-data.md |
| 11 | Time series coverage missing | time-series.md Phase 1.3 |
| 12 | Wireframe-first missing | rapid-prototyping.md Step 2 |
| 13 | "Questions to Consider" missing | ALL reference files |
| 14 | AI tools role not acknowledged | SKILL.md new section |
| 15 | "Further project ideas" missing | SKILL.md Step 7 |
| 17 | Data dictionary cross-ref missing | data_profiler.py |
| 18 | Transferable skills lists missing | ALL reference files |
| 19 | Entity resolution conflated | data-modeling.md Phase 5 |
| 20 | Presentation skills missing | inherited-projects.md |
