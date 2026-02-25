# Book-to-Skill Conversion Guide (v2)

How to convert any technical book into a Claude agent skill.
Updated with lessons learned from converting "The Well-Grounded Data Analyst"
by David Asboth (Manning, 2025).

---

## Overview

A "skill" is a set of instructions and reference material that Claude reads
when a user's request matches the skill's description. The goal is to encode
the **author's judgment** — not just their code or facts — into a reusable
framework Claude can apply to new problems.

## Architecture Decision: One Skill vs. Many

**Default to ONE skill** when the book teaches a unifying methodology that
applies across chapters. Fragment into multiple skills only when chapters are
truly independent (e.g., a cookbook where each recipe stands alone).

**Test**: If chapter N's approach changes based on insights from chapter M,
they belong in the same skill.

## File Structure

```
skill-name/
├── SKILL.md                    # Core: framework + problem routing (<500 lines)
├── CONVERSION-GUIDE.md         # This file (meta-methodology)
├── references/
│   ├── domain-a.md             # Deep dive: one per problem type
│   ├── domain-b.md             # Each loaded only when needed
│   └── ...
├── scripts/
│   └── reusable_tool.py        # Deterministic operations → scripts
└── assets/
    └── templates/              # Report templates, etc.
```

### Progressive Disclosure (3 levels)
1. **Metadata** (name + description) — always in Claude's context
2. **SKILL.md body** — loaded when skill triggers (<500 lines)
3. **Reference files** — loaded only when the problem type is identified

## The Conversion Process

### Phase 1: Read the Full Book First

**Lesson learned**: Don't convert chapter-by-chapter. Read the whole book
to understand the author's philosophy, then structure the skill around that
philosophy.

Key things to extract on first read:
- The central methodology (this becomes SKILL.md)
- Recurring patterns across chapters (these become principles)
- Chapter-ending wisdom sections (these become transferable skills lists)
- Decision-forcing questions the author poses (these become checklists)

### Phase 2: Map Chapters → Workflows (Not 1:1)

Books are organized for reading; skills are organized for doing.
Group chapters by the workflow they serve:

| Book Structure | Skill Structure |
|---|---|
| Ch6 (Basic categorical) + Ch7 (Advanced categorical) | ONE reference file |
| Ch8 (Time series prep) + Ch9 (Time series analysis) | ONE reference file |
| Ch10 (Data analysis) + Ch11 (Building PoC) | ONE reference file |
| Ch12 (Inherited work) + Ch13 (Segmentation) | ONE reference file |

### Phase 3: Extract 5 Types of Content

For each chapter (or chapter group), extract:

#### 1. Decision Logic (Most Valuable)
The author's JUDGMENT about when to use what technique.
- When does this technique apply? → Triggers in skill description
- How to choose between options? → Decision tree in reference file
- What are the trade-offs? → Documented with each decision point

#### 2. Questions to Answer Before Starting ⭐
**V1 missed this entirely.** Most books include decision-forcing questions
before each project. These are the author's distilled wisdom about what
to think about before coding.

Pattern to look for:
- "Questions to consider" sections
- "Before you start..." sections
- "Things to keep in mind..." sections

#### 3. Transferable Skills Lists ⭐
**V1 missed this entirely.** Most books end each chapter with a summary
of skills that apply to ANY project, not just the specific example.

Pattern to look for:
- "Skills for [X] for any project" sections
- Chapter-ending bullet lists
- "What you learned" summaries

#### 4. Code Patterns → Scripts
Any operation requiring CONSISTENT results → encode as a script.
- Data profiling → always the same checks
- Normalization → same transformations
- Report generation → consistent formatting

#### 5. Cautionary Tales
Real-world stories about what goes wrong. These are memorable and
help Claude give appropriate warnings.

### Phase 4: Write the Skill Description

The description determines when Claude loads the skill. This is the
single most important piece of text in the entire skill.

**Be "pushy"**: Include ALL synonyms users might use.
Claude undertriggers by default — err on the side of triggering too often.

**Checklist for a good description**:
- [ ] Includes 5+ trigger verbs ("analyze", "clean", "explore", "profile", "make sense of")
- [ ] Includes domain-specific terms ("deduplication", "entity resolution", "survey data")
- [ ] Includes casual phrasings ("my boss asked me to figure out...", "help me with this CSV")
- [ ] Under ~100 words
- [ ] Explains WHEN to use, not HOW it works

### Phase 5: Verify Against Source Material ⭐

**This was the critical gap in v1.** After building the skill, verify
every claim against the actual book.

Audit checklist:
- [ ] Core methodology steps match book's steps (order, names, descriptions)
- [ ] Decision trees reflect book's actual recommendations (not interpolated)
- [ ] Code patterns match book's code (not just similar-looking code)
- [ ] Transferable skills lists match chapter-ending lists (not paraphrased)
- [ ] Cautionary tales match book's actual examples (not invented)
- [ ] Each reference file's workflow matches the chapter's actual workflow
- [ ] Nothing important from the book is missing

### Phase 6: Test with Real Prompts

Create test prompts that mimic real user requests:
```
"I have a CSV of customer purchases. How many unique customers do we have?"
"My team lead says our top products are faucets. Is that true?"
"Here's a survey about developer AI usage. What should we focus on?"
"Continue this Jupyter notebook — the previous analyst left mid-way."
```

Run Claude with the skill loaded. Evaluate:
- Did the right reference file get loaded?
- Did Claude follow the framework steps?
- Did Claude ask the right clarifying questions?
- Was the output a minimum viable answer?

---

## Common Mistakes (Lessons from v1 → v2)

### 1. Confusing Related Concepts
**v1 mistake**: Conflated "deduplication" (removing exact duplicates) with
"entity resolution" (determining if different records refer to the same
real-world entity). The book carefully distinguishes these.

**Fix**: Read the book's definitions carefully. If the author distinguishes
two concepts, the skill should too.

### 2. Underselling the Core Insight
**v1 mistake**: Treated "Start at the End" as just another step. The book
treats it as THE central philosophy — visualize the exact final output
(schema, chart, slide) before writing any code.

**Fix**: Identify which concept the book emphasizes most heavily (via
repetition, emphasis, dedicated examples). Give it proportional weight
in the skill.

### 3. Missing the "Meta-Patterns"
**v1 mistake**: Captured the domain-specific techniques but missed the
recurring pedagogical patterns:
- "Questions to consider" before each project
- "Skills for any project" after each project
- "Activity: Further project ideas" for extension thinking

**Fix**: Look for patterns that repeat across ALL chapters, not just
chapter-specific content.

### 4. Not Acknowledging Human-AI Boundaries
**v1 mistake**: Didn't address what Claude can do vs. what requires human
judgment (stakeholder conversations, domain decisions, presentation skills).

**Fix**: Include a clear "What Claude Can vs. Cannot Do" section.
Frame Claude as a powerful tool within a human-driven workflow.

### 5. Inventing Instead of Extracting
**v1 mistake**: Some guidance was plausible but not actually in the book
(e.g., specific Vietnamese adaptations were interpolated, not sourced).

**Fix**: If it's not in the book, either mark it as an extension OR
remove it. The skill should be a faithful representation of the source.

---

## Reusable Templates

### Reference File Template
```markdown
# [Domain Name] (Ch X–Y)

## Problem Pattern
[When does this apply? 1-2 sentences + example]

## Questions to Answer Before Starting
[Decision-forcing questions from the book's "Questions to consider" section]

## Minimum Viable Answer
[What's the smallest useful output?]

## Decision Tree / Workflow
[Visual decision tree or numbered workflow]

## Key Techniques
[Code patterns with explanations]

## Common Pitfalls
[What goes wrong and how to avoid it]

## Transferable Skills
[Numbered list from the book's "Skills for any project" section]
```

### Skill Description Template
```
Solve [problem domain] problems using [methodology name]. Use whenever
the user [verb 1], [verb 2], [verb 3], or mentions [term 1], [term 2],
[term 3]. Also trigger when users describe [casual phrasing 1] or
[casual phrasing 2]. Especially relevant when [condition 1] or
[condition 2].
```
