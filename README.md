# The Well-Grounded Analyst Skills

This repository contains a set of distilled skills and frameworks for solving messy, real-world data analysis problems. The methodologies are inspired by the book **"The Well-Grounded Data Analyst"** (Asboth, Manning 2025).

## Overview

The core of this repository is a results-driven framework that prioritizes the **Minimum Viable Answer (MVA)** and backward-thinking (starting from the desired final output).

## Contents

- [SKILL.md](SKILL.md): The main framework and procedural guide for conducting analyses.
- **Reference Guides**:
  - [categorical-data.md](categorical-data.md): Handling survey and Likert scale data.
  - [data-modeling.md](data-modeling.md): Entity resolution and customer data reconciliation.
  - [geography-extraction.md](geography-extraction.md): Extracting structured location data from free text.
  - [inherited-projects.md](inherited-projects.md): Strategies for taking over existing work.
  - [metrics-definition.md](metrics-definition.md): Clarifying vague business KPIs.
  - [rapid-prototyping.md](rapid-prototyping.md): Building quick proof-of-concept visualizations.
  - [time-series.md](time-series.md): Analyzing trends, seasonality, and patterns over time.
- **Tools**:
  - `data_profiler.py`: A Python script for rapid data quality assessment and profiling.

## The 7-Step Framework

1. **Understand the Problem**: Clarify terminology and scope first.
2. **Start at the End ⭐**: Visualize and define the exact final output before coding.
3. **Identify Resources**: Gather context, dictionaries, and domain knowledge.
4. **Obtain the Data**: Extract and profile using `data_profiler.py`.
5. **Do the Work**: Apply the relevant reference guide for the specific problem type.
6. **Present the MVA**: Lead with answers/actions, not methodology.
7. **Iterate**: Ask "What else?" and refine based on stakeholder feedback.

---
*Inspired by "The Well-Grounded Data Analyst" (Manning Publications).*
