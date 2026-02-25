# Metrics Definition (Ch 4)

## Problem Pattern
A stakeholder asks a question using vague terms like "best performing",
"most popular", "top products", or "how are we doing?" and you need to
translate that into concrete, measurable, computable metrics.

**Example**: "Find our best-performing products" — does "best" mean highest
revenue, highest volume, best conversion rate, fastest growth, or highest
margin? Each definition produces a DIFFERENT ranking.

## Questions to Answer Before Starting
- What is the precise definition of each chosen metric? Words like "volume"
  or "revenue" sound self-explanatory but need strict definition before
  they are calculated.
- What are the effects of choosing a particular metric as the definition for
  "best"? What should "best" measure, and how will the definition be useful
  to stakeholders?
- What time period applies? (last month, last quarter, all-time?)
- At what granularity? (per product, per category, per brand?)
- Are there minimum thresholds? (should a product with 2 sales count?)

## Minimum Viable Answer
Calculate 2–3 candidate metrics, show how rankings DIFFER between them,
and present to stakeholders so they can choose which metric matters most.
Don't pick for them.

## The Metrics Workflow

### 1. Ensure Data Consistency First
Before calculating anything, verify definitions are consistent:
```python
# Are products always assigned to the same category?
inconsistent = (
    df.groupby('product_id')['category']
    .nunique()
    .loc[lambda x: x > 1]
)
if len(inconsistent) > 0:
    print(f"WARNING: {len(inconsistent)} products have inconsistent categories")
```

### 2. Change Granularity to Match the Question
Stakeholder asks about products, but data is at transaction level.
Aggregate first:
```python
# Transaction-level → product-level
product_metrics = (
    df.groupby('product_id')
    .agg(
        total_revenue=('price', 'sum'),
        total_units=('quantity', 'sum'),
        n_transactions=('transaction_id', 'nunique'),
        avg_price=('price', 'mean'),
    )
    .reset_index()
)
```

### 3. Calculate Multiple Metric Candidates
Always compute at least 2–3 alternatives:

```python
# Revenue-based ranking
product_metrics['rank_revenue'] = product_metrics['total_revenue'].rank(ascending=False)

# Volume-based ranking
product_metrics['rank_volume'] = product_metrics['total_units'].rank(ascending=False)

# Growth-based ranking (requires time dimension)
product_metrics['rank_growth'] = product_metrics['growth_rate'].rank(ascending=False)
```

### 4. Show How Rankings Differ
This is the key deliverable. Demonstrate that metric choice matters:
```python
# How much do rankings agree?
rank_correlation = product_metrics[['rank_revenue', 'rank_volume', 'rank_growth']].corr()

# Which products are "best" under ALL definitions?
# Which are "best" under only ONE?
top_10_revenue = set(product_metrics.nsmallest(10, 'rank_revenue')['product_id'])
top_10_volume = set(product_metrics.nsmallest(10, 'rank_volume')['product_id'])
consensus = top_10_revenue & top_10_volume  # Products that are top-10 by BOTH
```

### 5. Sensitivity Analysis
Show how the answer changes with different assumptions:
- Different time periods (last month vs. last quarter vs. all-time)
- Different thresholds (minimum 10 sales vs. minimum 100 sales)
- Different aggregation levels (per-product vs. per-category)

### 6. Present for Decision, Not Just Information
Frame findings as actionable:
- "If 'best' means revenue, invest in faucets. If 'best' means growth
  rate, invest in smartphones — their December performance deviated most
  from baseline."
- "Here are products that rank highly under ALL definitions — these are
  safe bets."

## Metric Definition Checklist
For every metric, document:
1. **What**: Exact formula (revenue = price × quantity? or sum of price column?)
2. **When**: Time period and whether it's a point-in-time or cumulative measure
3. **Granularity**: Per-product? Per-category? Per-region?
4. **Aggregation**: Sum, average, median, count?
5. **Filters**: Exclude returns? Exclude outliers? Minimum sample size?
6. **Ranking direction**: Higher is better? Lower is better?

## Guard Rails
- **Minimum sample size**: Don't rank products with only 2 sales alongside
  products with 2,000 sales. Set and document a minimum threshold.
- **Simpson's Paradox**: A trend that appears in aggregated data may reverse
  when split by category. Always check subgroups.
- **Single-metric danger**: Be wary of summarizing complex problems into a
  single number. Push back on stakeholders who insist on ONE metric.

## Common Pitfalls
- **Assuming "best" is obvious**: It never is. Always calculate alternatives.
- **Inconsistent definitions in the data**: Same product in two categories
  will skew any category-level metric.
- **Not iterating on metrics**: Your first metric definition will often be
  wrong. Show stakeholders, get feedback, refine.
- **Presenting metrics as final truth**: Use language like "the data suggests"
  rather than "proves" or "shows."

## Transferable Skills
1. Ensuring data definitions are consistent before calculating
2. Exporting intermediate data versions to separate cleaning from analysis
3. Changing data granularity to suit the question
4. Calculating multiple metrics to investigate from different angles
5. Iterating on chosen metrics once initial findings emerge
6. Investigating alternative metrics for a more complete picture
7. Presenting metric trade-offs to stakeholders for their decision
