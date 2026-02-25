# Categorical & Survey Data Analysis (Ch 6–7)

## Problem Pattern
Your dataset is dominated by categorical variables — survey responses,
dropdown selections, product categories, demographic groups — and you need
to find patterns, relationships, and actionable insights from discrete data.

**Example**: A developer survey asking about AI tool usage, job roles,
experience levels, and Likert-scale trust/usefulness ratings. The startup
wants to find market gaps.

## Questions to Answer Before Starting
- What types of categorical data are present? (nominal, ordinal, binary, multi-select)
- For survey data: which questions map to which columns in the dataset?
- Are responses mandatory or optional? (expect missing data if optional)
- Are there free-text "Other" responses that are excluded from the data?
- What hypotheses do stakeholders want tested? (e.g., "experienced developers
  use AI differently than junior ones")

## Minimum Viable Answer
Cross-tabulations of the 2–3 most relevant categorical relationships,
with appropriate visualizations. Statistical tests if stakeholders need
"is this significant?" answered.

## Types of Categorical Data

| Type | Properties | Example | Handle As |
|------|-----------|---------|-----------|
| **Nominal** | No natural order | Colors, job roles, countries | Counts, mode, cross-tabs |
| **Ordinal** | Natural order, uneven spacing | Likert scales (strongly disagree → strongly agree), T-shirt sizes | Median, mode (NOT mean) |
| **Binary** | Two values | Yes/No, Male/Female, True/False | Proportions, chi-squared test |
| **Multi-select** | Multiple answers per respondent | "Which tools do you use?" (select all that apply) | Explode into separate rows or one-hot encode |

## Why Encoding Matters ⭐

**Critical mistake**: Treating categorical data as continuous in models.

Example from the UCI heart disease dataset: The `slope` column uses integers
(0, 1, 2) to represent upsloping, flat, and downsloping. If you put this in
a regression model as-is, you get results like "for every unit increase in
slope, heart disease risk goes up 7%." This is MEANINGLESS because the
numbering is arbitrary — changing the assignment would change the result.

**The fix**: One-hot encoding — convert each category into a binary (0/1)
indicator column:
```python
# WRONG: Treating categorical as continuous
model.fit(df[['slope']], df['target'])  # "slope" is 0, 1, or 2

# RIGHT: One-hot encode first
slope_dummies = pd.get_dummies(df['slope'], prefix='slope')
# Creates: slope_0, slope_1, slope_2 (each 0 or 1)
model.fit(slope_dummies, df['target'])
```

Taking the mean of categorical integers (e.g., "average slope is 0.6")
produces a number that doesn't correspond to any real category. Always use
mode or median for categorical data.

## The Categorical Analysis Workflow

### 1. Identify Which Columns Are Actually Categorical
Even numeric columns may be categorical if they have few discrete values:
```python
for col in df.select_dtypes(include='number').columns:
    n_unique = df[col].nunique()
    if n_unique < 10:
        print(f"  {col}: {n_unique} unique values → likely categorical")
```

### 2. Understand Missing Data in Survey Context
Survey missing data is NOT random. People skip questions they:
- Find too personal (age, salary)
- Don't have an answer for (AI usage if they don't use AI)
- Find irrelevant to their situation

**Document WHY data might be missing** before deciding how to handle it.

### 3. Cross-Tabulation (The Workhorse)
Cross-tabs are the primary tool for exploring relationships between
two categorical variables:
```python
# Basic cross-tab
ct = pd.crosstab(df['job_role'], df['ai_usage'], normalize='index')

# Visualize as heatmap
import seaborn as sns
sns.heatmap(ct, annot=True, fmt='.0%', cmap='YlOrRd')
```

### 4. Handling Multi-Select Responses
Survey questions that allow multiple selections (e.g., "Which AI tools do
you use? Select all that apply") produce semicolon-delimited values like
"ChatGPT;Copilot;Claude".

```python
# Explode into separate rows for counting
exploded = df.assign(
    tool=df['ai_tools'].str.split(';')
).explode('tool')

# Or one-hot encode for cross-tabulation
for tool in all_tools:
    df[f'uses_{tool}'] = df['ai_tools'].str.contains(tool, na=False)
```

### 5. Reshaping Wide to Long for Easier Analysis
```python
# Wide: one column per tool, values are "Currently using" / "Interested" / etc.
# Long: one row per person-tool combination
long_df = df.melt(
    id_vars=['respondent_id', 'experience_years'],
    value_vars=tool_columns,
    var_name='tool',
    value_name='usage_status'
)
```

### 6. Statistical Tests for Categorical Data
When stakeholders ask "is this difference significant?":

- **Chi-squared test**: Are two categorical variables independent?
  ```python
  from scipy.stats import chi2_contingency
  chi2, p_value, dof, expected = chi2_contingency(pd.crosstab(df['role'], df['ai_trust']))
  print(f"p-value: {p_value:.4f}")
  ```
- **Use when**: Comparing distributions across groups (e.g., do different
  job roles use AI tools differently?)

### 7. Binning Continuous into Categorical
Sometimes converting continuous → categorical clarifies the analysis:
```python
# Bin years of experience into meaningful groups
df['experience_group'] = pd.cut(
    df['years_experience'],
    bins=[0, 2, 5, 10, 20, 50],
    labels=['0-2yr', '3-5yr', '6-10yr', '11-20yr', '20+yr']
)
```

**When to bin**: When the continuous variable's exact values don't matter
as much as the categories they fall into (junior vs. senior developers).

### 8. Likert Scale Handling ⭐
Likert scales (Strongly Disagree → Strongly Agree) are ORDINAL, not continuous.

**Rules**:
- Use median or mode, NOT mean
- Visualize with diverging stacked bar charts (neutral in center)
- If you must treat as numeric for modeling, acknowledge the assumption
- Define the natural order explicitly:
  ```python
  likert_order = [
      'Strongly Disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly Agree'
  ]
  df['trust'] = pd.Categorical(df['trust'], categories=likert_order, ordered=True)
  ```

## Visualization Guide for Categorical Data
- **Single categorical variable** → Bar chart (horizontal if >5 categories)
- **Two categorical variables** → Heatmap or grouped/stacked bar chart
- **Ordinal data (Likert)** → Diverging stacked bar chart
- **Multi-select frequencies** → Horizontal bar chart sorted by count
- **Distribution by group** → Box plot or violin plot (if mixed with continuous)

## Common Pitfalls
- **Treating ordinal as continuous**: Taking the mean of Likert scores
- **Ignoring multi-select complexity**: Treating "ChatGPT;Copilot" as one
  category instead of two
- **Not reading the actual survey**: Understanding the questions helps
  interpret the columns — column names alone can be misleading
- **Selection bias**: Survey respondents are not random. Stack Overflow
  survey overrepresents highly engaged online developers.
- **Using language like "proves"**: Use "the data suggests" instead

## Transferable Skills
1. Understanding why survey data has missing values and documenting reasons
2. Deciding on natural order for ordinal variables (Likert scales)
3. Using pivot tables / cross-tabs to explore two categorical variables
4. Splitting multi-select answers into separate columns (one-hot encoding)
5. Reshaping data between wide and long representations
6. Manipulating categories (combining similar ones for clarity)
7. Choosing when to prefer categorical over continuous (binning)
8. Identifying the right statistical test based on data types
9. Using heatmaps and grouped bar charts for categorical relationships
