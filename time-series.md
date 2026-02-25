# Time Series Data: Preparation & Analysis (Ch 8–9)

## Problem Pattern
You have data with timestamps and need to identify trends, seasonal patterns,
or temporal anomalies. The data may contain multiple time series at different
locations/entities with varying coverage.

**Example**: Road traffic counting data with millions of observations across
thousands of locations. Stakeholders want to know where cycling is increasing
and where to invest in infrastructure.

## Questions to Answer Before Starting
- Is this a single time series or MANY (e.g., one per location)?
- What is the granularity? (hourly, daily, weekly, monthly?)
- What period does the data cover? Do all series cover the same period?
- Are there gaps? Are measurements at constant intervals?
- What does a typical measurement look like? (distribution of values)
- Are we looking for trends, seasonality, anomalies, or all three?

## Minimum Viable Answer
Line charts showing the trend for the most relevant time series, plus a
list of series that meet stakeholder criteria. Don't try to analyze every
series — filter to the most informative subset first.

## The Time Series Workflow

### Phase 1: Data Preparation

#### 1.1 Parse Dates and Set Index
```python
df['date'] = pd.to_datetime(df['date_column'])
df = df.set_index('date').sort_index()
```

#### 1.2 Identify Multiple Time Series
If the data contains measurements at different locations:
```python
n_locations = df['location_id'].nunique()
print(f"{n_locations} separate time series (locations)")
```

#### 1.3 Assess Coverage ⭐ (Critical — often missed)
**Not all time series have the same date range.** Some locations may have
10 years of data, others only 2 years. You MUST assess this before analysis.

```python
# Coverage per location
coverage = (
    df.groupby('location_id')['date']
    .agg(['min', 'max', 'count'])
    .rename(columns={'min': 'first_date', 'max': 'last_date', 'count': 'n_observations'})
)
coverage['years_covered'] = (coverage['last_date'] - coverage['first_date']).dt.days / 365.25

print(f"Coverage range: {coverage['years_covered'].min():.1f} to {coverage['years_covered'].max():.1f} years")
print(f"Locations with 5+ years: {(coverage['years_covered'] >= 5).sum()}")
```

**Decision point**: For trend analysis and forecasting, you likely need to
filter to locations with minimum coverage (e.g., 5+ years). Document this
threshold and the number of locations excluded.

#### 1.4 Assess Granularity
What does one row represent?
```python
# Check time intervals between consecutive observations
for loc_id in sample_locations:
    loc_data = df[df['location_id'] == loc_id].sort_index()
    intervals = loc_data.index.to_series().diff().dropna()
    print(f"Location {loc_id}: most common interval = {intervals.mode().iloc[0]}")
```

#### 1.5 Handle Gaps
```python
# Check for gaps in each time series
def check_gaps(ts, expected_freq='D'):
    expected_index = pd.date_range(ts.index.min(), ts.index.max(), freq=expected_freq)
    missing = expected_index.difference(ts.index)
    return len(missing), len(expected_index)

n_missing, n_expected = check_gaps(location_ts)
completeness = 1 - (n_missing / n_expected)
print(f"Completeness: {completeness:.1%}")
```

#### 1.6 Handle Missing Values
**Rules for time series missing values:**
- **Forward fill** (`ffill`): appropriate when value persists until changed
- **Interpolation**: appropriate for smooth series (temperature, prices)
- **Leave as NaN**: when missingness is informative
- **NEVER fill with mean**: This destroys temporal patterns ⭐

```python
# Forward fill for sensor-like data
ts = ts.ffill(limit=3)  # limit prevents filling long gaps

# Linear interpolation for smooth series
ts = ts.interpolate(method='linear', limit=3)
```

#### 1.7 Resample to Desired Granularity
```python
# Hourly → daily
daily = ts.resample('D').sum()  # or .mean() depending on metric

# Daily → monthly
monthly = ts.resample('MS').sum()
```

### Phase 2: Analysis

#### 2.1 Distribution of the Measurement
Before time-based analysis, understand what "typical" looks like:
```python
print(ts.describe())
ts.hist(bins=50)
```

#### 2.2 Trend Detection with Rolling Averages
```python
ts_monthly = ts.resample('MS').sum()
ts_monthly['rolling_12m'] = ts_monthly['value'].rolling(window=12).mean()
ts_monthly[['value', 'rolling_12m']].plot(title='Value with 12-month rolling average')
```

#### 2.3 Seasonality Decomposition
Separate trend, seasonal patterns, and residuals:
```python
from statsmodels.tsa.seasonal import seasonal_decompose

decomposition = seasonal_decompose(ts_monthly['value'], model='additive', period=12)
decomposition.plot()
```
This reveals:
- **Trend**: Is the series going up, down, or flat?
- **Seasonal**: Is there a repeating yearly/weekly pattern?
- **Residual**: What's left after trend and seasonality are removed?

#### 2.4 Temporal Pattern Detection
Look at patterns within time periods:
```python
# Hourly patterns (which hours are busiest?)
df['hour'] = df.index.hour
hourly_pattern = df.groupby('hour')['value'].mean()

# Day-of-week patterns
df['day_of_week'] = df.index.day_name()
dow_pattern = df.groupby('day_of_week')['value'].mean()

# Monthly patterns (seasonality)
df['month'] = df.index.month
monthly_pattern = df.groupby('month')['value'].mean()
```

#### 2.5 Before/After Event Analysis
```python
event_date = pd.Timestamp('2020-03-23')  # e.g., COVID lockdown

before = ts[ts.index < event_date]
after = ts[ts.index >= event_date]

print(f"Average before: {before.mean():.1f}")
print(f"Average after: {after.mean():.1f}")
print(f"Change: {((after.mean() / before.mean()) - 1) * 100:.1f}%")
```

#### 2.6 Year-over-Year Comparison
```python
yearly = ts.groupby(ts.index.year).agg(['sum', 'mean', 'count'])
yearly.plot(kind='bar')
```

#### 2.7 Multi-Series Filtering and Ranking
When analyzing many time series (e.g., 1000+ locations), don't analyze
all of them. Filter to the most relevant subset:

```python
# Find locations with highest average cycling traffic
top_locations = (
    df.groupby('location_id')['pedal_cycles']
    .mean()
    .nlargest(20)
)

# Find locations with strongest growth trend
# (compare last year average to first year average)
growth = (
    df.groupby('location_id')
    .apply(lambda g: g.iloc[-365:]['value'].mean() / g.iloc[:365]['value'].mean() - 1)
    .nlargest(20)
)
```

#### 2.8 Forecasting (if coverage allows)
Prerequisites for forecasting:
- Sufficient historical data (at least 2 full seasonal cycles)
- No large gaps in the time series
- Consistent measurement intervals

```python
from pmdarima import auto_arima

model = auto_arima(ts, seasonal=True, m=12)  # m=12 for monthly seasonality
forecast = model.predict(n_periods=12)
```

**Important**: Build and evaluate a forecasting model on historical data
before using it for actual predictions. Use a train/test split.

## Presenting Time Series Results
- **Line charts** are the default time series visualization
- Annotate key events (policy changes, lockdowns, infrastructure changes)
- Show trend lines alongside raw data
- Consider geographic visualization (map with highlighted locations)

## Common Pitfalls
- **Filling missing values with mean**: Destroys temporal patterns
- **Ignoring different coverage**: Comparing 10-year and 2-year series unfairly
- **Forecasting with insufficient data**: Need 2+ complete seasonal cycles
- **Confusing correlation with causation**: An event coincides with a change,
  but other factors may explain it
- **Not checking granularity**: Aggregating hourly data to daily when you
  needed hourly resolution

## Transferable Skills
1. Investigating time series completeness and coverage across entities
2. Establishing granularity (hourly, daily, weekly) and handling inconsistencies
3. Understanding data coverage (what period, are there gaps?)
4. Reshaping time series to different granularity levels (resample)
5. Visualizing time series with appropriate line charts
6. Calculating distributions of repeated measurements
7. Investigating anomalies at individual data point level
8. Decomposing a time series into trend + seasonality + residual
9. Identifying temporal patterns (peak hours, weekly/seasonal cycles)
10. Finding time series of interest based on multiple criteria
11. Forecasting time series (with appropriate prerequisites)
12. Reducing the search space by filtering on coverage and quality
