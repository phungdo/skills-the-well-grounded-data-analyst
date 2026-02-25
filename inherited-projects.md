# Inherited Projects & Customer Segmentation (Ch 12–13)

## Problem Pattern
You're taking over someone else's unfinished analysis, or you need to
segment entities (customers, users, products) into meaningful groups using
clustering algorithms.

**Example**: A previous analyst started a customer segmentation based on
mobile app activity data. They've left notebooks and some initial findings.
Your job: reproduce their work, validate it, then improve it.

## Questions to Answer Before Starting
- What was the original goal of the analysis?
- What data sources did the previous analyst use?
- What transformations did they apply?
- What assumptions did they make? Were they documented?
- Where did they stop? Why?
- Can you reproduce their results before changing anything?

## Minimum Viable Answer
**For inherited projects**: Reproduce the previous analyst's results
to verify they're correct, then identify ONE concrete improvement.

**For segmentation**: Create clusters, profile each one with descriptive
statistics, give each cluster a human-readable name/persona.

## Phase 1: Forensic Assessment of Inherited Work

### Step 1: Audit What Exists
Create an inventory:
```
□ Original problem statement or brief
□ Data sources used (files, databases, APIs)
□ Code or notebooks (complete? runnable?)
□ Documented transformations and assumptions
□ Intermediate outputs or saved data
□ Final deliverables (reports, dashboards, presentations)
□ Notes on where they stopped and why
```

### Step 2: Reproduce Before Modifying ⭐
**This is the single most important rule for inherited work.**

Run the existing code end-to-end. Verify that:
```python
# Check reported summary metrics
print(f"Previous analyst reported {reported_count} records")
print(f"I get {len(df)} records")
assert len(df) == reported_count, "Reproduction FAILED — investigate"

# Check reported averages or other stats
print(f"Previous: avg = {reported_avg}")
print(f"Mine: avg = {df['value'].mean():.2f}")
```

If results don't reproduce:
- Check data file versions (did the source data change?)
- Check library versions
- Check random seeds
- Look for undocumented manual steps

### Step 3: Document Previous Analyst's Decisions
Record every choice you find, even if you disagree:
```
Decision Log:
1. Used only sessions > 5 minutes (excluded short sessions)
2. Aggregated at user level using mean (not median)
3. Included only users with 10+ sessions
4. Used 5 clusters (no documented reason for this choice)
5. Used raw values (no standardization)
```

### Step 4: Identify What to Change
Only after reproducing successfully, identify improvements:
- Different features? (add session duration, time-of-day patterns)
- Different preprocessing? (standardize, handle outliers)
- Different algorithm or parameters? (different k, different method)
- Different evaluation? (silhouette scores, domain validation)

**Make changes incrementally** — one at a time, comparing results.

## Phase 2: Customer Segmentation with Clustering

### Step 1: Feature Engineering
Transform raw event data into a user-level dataset.
Each row = one user. Columns = behavioral features.

RFM-style features (Recency, Frequency, Monetary / engagement):
```python
user_features = (
    events.groupby('user_id')
    .agg(
        n_sessions=('session_id', 'nunique'),
        n_events=('event_id', 'count'),
        n_unique_apps=('app_name', 'nunique'),
        avg_session_duration=('duration', 'mean'),
        days_active=('date', 'nunique'),
        most_used_category=('app_category', lambda x: x.mode().iloc[0]),
    )
    .reset_index()
)
```

### Step 2: Standardize Features ⭐
Clustering algorithms are sensitive to scale. A feature measured in
thousands (session count) will dominate one measured in minutes (duration).

```python
from sklearn.preprocessing import StandardScaler

numeric_cols = ['n_sessions', 'n_events', 'n_unique_apps', 'avg_session_duration', 'days_active']
scaler = StandardScaler()
user_features_scaled = scaler.fit_transform(user_features[numeric_cols])
```

### Step 3: Choose Number of Clusters (k)
Use the elbow method + silhouette scores:
```python
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

inertias, silhouettes = [], []
K_range = range(2, 11)

for k in K_range:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = km.fit_predict(user_features_scaled)
    inertias.append(km.inertia_)
    silhouettes.append(silhouette_score(user_features_scaled, labels))
```

Plot both and look for:
- **Elbow**: Where inertia stops decreasing sharply
- **Silhouette**: Higher is better (values > 0.3 are reasonable)

**Choosing k is partly subjective.** The "right" number of clusters also
depends on whether the resulting segments make business sense.

### Step 4: Fit Final Model and Assign Labels
```python
best_k = 4  # chosen from elbow + silhouette analysis
km = KMeans(n_clusters=best_k, random_state=42, n_init=10)
user_features['cluster'] = km.fit_predict(user_features_scaled)
```

### Step 5: Profile and Name Clusters ⭐
The most important step for stakeholders. Describe each cluster in
human terms:
```python
# Profile: mean of each feature per cluster
profiles = user_features.groupby('cluster')[numeric_cols].mean()
print(profiles)

# Compare to overall mean
overall_means = user_features[numeric_cols].mean()
relative_profiles = profiles / overall_means  # >1 means above average
```

Then give each cluster a persona name based on its characteristics:
- Cluster 0: "Power Users" — high sessions, high app diversity
- Cluster 1: "Casual Browsers" — few sessions, low engagement
- Cluster 2: "Social Butterflies" — moderate sessions, heavy social app use
- Cluster 3: "Newcomers" — very few days active, exploring

### Step 6: Validate Clusters
- **Statistical validation**: Silhouette score, inertia
- **Domain validation**: Do the clusters make business sense?
  Show profiles to stakeholders and ask: "Do these groups match
  your intuition about your users?"
- **Stability**: Run with different random seeds — do similar clusters emerge?

## Presenting Segmentation Results

### Presentation Skills ⭐
(Often overlooked but critical for analyst effectiveness)

- **Understand your audience**: What do they already know? What motivates them?
- **Empathize**: Tailor your message to their context and concerns
- **Summarize**: Lead with the 3 key findings, not the full methodology
- **Tell the story**: Frame clusters as characters ("Meet your Power Users —
  they represent 15% of users but 60% of engagement")

"Data storytelling" is a distinct skill. For deeper learning, see
*The Data Storyteller's Handbook* by Kat Greenbrook (2023).

### What to present:
1. How many segments and what defines each one (profiles table)
2. What percentage of users fall into each segment
3. What actions each segment suggests (marketing strategies, features to build)
4. Limitations and next steps

## Common Pitfalls
- **Changing everything at once**: Make incremental improvements
- **Not reproducing first**: You can't improve what you can't replicate
- **Forgetting to standardize**: Clusters will be dominated by large-scale features
- **Over-indexing on k**: Stakeholders care about personas, not inertia scores
- **Unnamed clusters**: "Cluster 3" means nothing; "Casual Browsers" is actionable
- **Treating segmentation as objective**: Choosing k, choosing features, naming
  clusters — all involve subjective human judgment

## Transferable Skills

### For inherited projects:
1. Verifying existing calculations (reported metrics, averages)
2. Rerunning existing analysis code to verify findings
3. Documenting assumptions and decisions made by previous analysts

### For segmentation / clustering:
1. Creating a dataset at the right granularity (user-level from event-level)
2. Engineering meaningful features (RFM-style)
3. Standardizing inputs so features are on the same scale
4. Choosing an appropriate clustering algorithm
5. Evaluating results numerically (inertia, silhouette) AND subjectively
6. Profiling clusters with descriptive statistics
7. Giving clusters human-readable persona names
