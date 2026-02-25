---
name: well-grounded-analyst
description: >
  Solve messy, real-world data analysis problems using a structured results-driven
  framework inspired by "The Well-Grounded Data Analyst" (Asboth, Manning 2025).
  Use this skill whenever the user uploads messy data, asks to "analyze", "clean",
  "explore", "profile", or "make sense of" a dataset, or describes a vague business
  question they need to answer with data. Also trigger when users mention: dirty data,
  unclear metrics, inherited projects, customer records, deduplication, entity resolution,
  categorical survey data, time series trends, geographic text extraction, rapid
  prototyping, proof of concept, stakeholder requests, or "my boss asked me to figure
  out...". This skill is especially relevant when the problem is ambiguous, the data is
  messy, or the user doesn't know where to start. Even if they just say "help me with
  this CSV" or "what can I learn from this data" — use this skill.
---

# The Well-Grounded Analyst (v2)

A structured approach to solving messy data problems. This skill turns ambiguous
business questions into concrete, deliverable analyses using a results-driven
framework where the focus is always on the minimum viable answer.

## The Results-Driven Framework

**Every analysis follows these 7 steps. Steps 1–2 are the most important.**

### Step 1: Understand the Problem
Before touching data, clarify definitions and scope.

Even seemingly simple questions hide ambiguity. "How many cars did we sell
yesterday?" requires defining: What counts as a "car" (vans too?)? Which date
matters (purchase date, invoice date, payment date)? What counts as "sold"
(what if the customer returns it later?).

**Claude action**: Ask the user:
- Who is the stakeholder? What decision will this inform?
- What does "done" look like? (a number? a chart? a dashboard? a report?)
- Are there any terms that need precise definition?

**Output of this step**: A clear question, a defined scope, and agreed terminology.

### Step 2: Start at the End ⭐ (THE Core Principle)
**This is the single most important step.** Before writing any code, visualize
the EXACT final output.

This means literally imagining:
- What will the final DataFrame look like? What columns will it have?
- What will the final chart or slide look like?
- What schema should the data model have?
- What will you say in the first sentence of your presentation?

This is NOT just "define the deliverable." It's schema-first thinking.
Design the end state, then work backward to figure out what's needed.

**Example**: If the question is "Who are our customers?", the end state is a
DataFrame with one row per unique customer, with columns for customer_id,
name, email, postcode, first_purchase_date, total_spend. Now you know what
to build toward.

**Claude action**: Propose the specific structure of the minimum viable answer
(column names, output format, key metric) and confirm with user before coding.

**Output of this step**: A clear picture of what an acceptable first-draft
solution looks like — the minimum viable answer (MVA).

### Step 3: Identify Additional Resources
What else do you need beyond the data in front of you?
- Data dictionaries or schema documentation
- Domain expertise ("what does 'active customer' mean here?")
- Related datasets that could enrich the analysis
- Access permissions or people who can clarify

**Claude action**: Check uploaded files, ask about missing context, look for
data dictionaries. Don't assume — verify.

### Step 4: Obtain the Data
- Inventory what's available (files, databases, APIs)
- Run immediate data quality assessment (see `scripts/data_profiler.py`)
- Document assumptions about the data

**Claude action**: Run initial profiling. Report shape, types, nulls,
distributions. Flag potential issues before analysis begins.

### Step 5: Do the Work
Route to the appropriate reference file based on problem type:

| Problem Type | Reference File | Signals |
|---|---|---|
| Free text → structured data | `references/geography-extraction.md` | Addresses, postcodes, city names in text |
| Customer dedup / entity resolution | `references/data-modeling.md` | Multiple IDs, duplicate records, "who are our customers?" |
| Vague business metrics | `references/metrics-definition.md` | "Best performing", "most popular", undefined KPIs |
| Categorical / survey data | `references/categorical-data.md` | Likert scales, multiple-choice, dropdowns, crosstabs |
| Time series | `references/time-series.md` | Dates, trends, seasonality, before/after, forecasting |
| Rapid prototyping / PoC | `references/rapid-prototyping.md` | "Quick dashboard", "proof of concept", interactive tool |
| Inherited / someone else's work | `references/inherited-projects.md` | "Continue this", "someone else started", reproduce first |
| PDF / unusual format | Use the built-in `pdf` skill | PDF files, scanned documents |

### Step 6: Present the Minimum Viable Answer
**Present earlier than you're inclined to.** This is critical.

A team once built a complex Bayesian forecasting model over months, only to
discover in the Q&A that nobody in the business was actually using their
forecasts. Presenting preliminary results early avoids this trap.

Rules for presenting:
- Lead with the answer, not the methodology
- Stakeholders want actionable results, not technical details
- Use appropriate visualizations (see chart selection below)
- State assumptions explicitly using careful language: "the data suggests"
  is preferred over "proves" or "shows"
- Quantify confidence and note limitations honestly
- Tailor to your audience's motivations and existing understanding

**Claude action**: Generate output (chart, table, report, file). Frame findings
in terms of what the stakeholder can DO with the information.

### Step 7: Iterate — and Ask "What Else?"
Almost every first answer needs iteration. This is expected and healthy.

After presenting, always ask:
- "Does this answer your question? What would you change?"
- "What else could we learn from this data?" ← cultivate this habit
- "Are there additional datasets that would strengthen these findings?"

Common iteration paths: different granularity, additional filters, new metrics,
different time period, additional data sources, deeper dives into surprising
results.

**Claude action**: Prompt user for feedback. Suggest 2-3 directions for
further exploration based on what the data revealed.

---

## Problem Diagnosis Flowchart

```
User brings data or question
    │
    ├── Contains free-text location info?
    │   └── → references/geography-extraction.md
    │
    ├── Has duplicate/overlapping records? Entity identity questions?
    │   └── → references/data-modeling.md
    │
    ├── Business metric is undefined or vague?
    │   └── → references/metrics-definition.md
    │
    ├── Mostly categorical/survey responses?
    │   └── → references/categorical-data.md
    │
    ├── Has timestamps/date index? Temporal patterns?
    │   └── → references/time-series.md
    │
    ├── Needs a quick interactive prototype or PoC?
    │   └── → references/rapid-prototyping.md
    │
    ├── Is someone else's unfinished work?
    │   └── → references/inherited-projects.md
    │
    └── Data is in PDF/unusual format?
        └── → Use built-in pdf skill first, then return here
```

## Chart Selection Guide

Match visualization to question type:
- **Comparison across categories** → Bar chart (horizontal if >5 categories)
- **Distribution of values** → Histogram or box plot
- **Relationship between two numeric variables** → Scatter plot
- **Change over time** → Line chart
- **Composition / parts of a whole** → Stacked bar (avoid pie charts)
- **Two categorical variables** → Heatmap or grouped bar chart
- **Geographic patterns** → Map visualization
- **Ordinal survey data (Likert)** → Diverging stacked bar

## What Claude Can vs. Cannot Do

Claude excels at: data profiling, code execution, statistical analysis,
visualization, pattern detection, metric calculation, report generation.

**The human must handle**: stakeholder conversations, domain-specific
judgment calls (e.g., "are these two customers the same person?"),
decisions that require business context Claude doesn't have, and final
sign-off on analytical assumptions.

When facing a judgment call that requires domain expertise, Claude should
present the options with trade-offs and ask the user to decide, rather
than making the decision unilaterally.

## Key Principles

1. **Minimum viable answer first.** Get to a presentable first draft ASAP.
   Iteration is faster than perfection.

2. **Start at the end.** Visualize the final output before writing code.
   Know what the DataFrame, chart, or slide will look like.

3. **Present earlier than you're inclined to.** Preliminary results spark
   better conversations than polished reports delivered too late.

4. **Document assumptions as you go.** Every analysis involves choices.
   Make them explicit and traceable.

5. **Data quality before analysis.** 5 minutes of profiling saves hours
   of debugging. Always run the profiler first.

6. **Breadth-first, then depth.** Identify the highest ROI on your time.
   Don't go deep until you know it's worth it.

7. **Tools come and go, concepts remain.** Focus on the problem-solving
   methodology, not the specific library.
