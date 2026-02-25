# Rapid Prototyping: From Data to Proof of Concept (Ch 10–11)

## Problem Pattern
You've completed an analysis and want to bring it to life with an interactive
proof of concept that stakeholders can explore. Or you need to build a quick
tool to investigate data interactively.

**Example**: Welsh property market data. Build an interactive app where users
can filter by county/town/street and see price distributions, trends, and
summaries.

## Questions to Answer Before Starting
- Who will use this PoC? (internal analysts? stakeholders? customers?)
- What decisions should the PoC support?
- What 3–5 features are absolutely essential for the first version?
- What is the time budget? (1 hour? 1 day? 1 week?)
- Does the data quality support exposing it to external users?

## Minimum Viable Answer
A working interactive application with 2–3 key features that lets the
stakeholder answer their question. Not polished, not production-ready,
but functional and demonstrative.

## The Rapid Prototyping Workflow

### Step 1: Choose a Prototyping Tool
Match tool to context:

| Tool | Best For | Speed | Interactivity |
|------|----------|-------|--------------|
| **Streamlit** (Python) | Data apps, internal tools | Fast | High |
| **Shiny** (R) | Statistical dashboards | Fast | High |
| **Tableau/Power BI** | Business dashboards | Very fast | High |
| **React artifact** (Claude) | Self-contained components | Fastest | Medium |
| **Folium** (Python) | Map-based exploration | Medium | Medium |
| **Jupyter + widgets** | Quick exploration | Fastest | Low |

**Decision factors**: What are you already familiar with? What is available
in your toolkit? How will the audience interact with the end product?

### Step 2: Design the App Layout (Wireframe First) ⭐

**Before writing ANY code, sketch the layout on paper or in text.**

This is schema-first thinking (Step 2 of the framework) applied to UI:
- What elements go on the page?
- In what order from top to bottom?
- What depends on user input?

Example wireframe (text-based):
```
┌─────────────────────────────────────────┐
│  Title + Explanatory Text               │
├─────────────────────────────────────────┤
│  Overview chart (no user input needed)  │
├─────────────────────────────────────────┤
│  [County ▼]  [Town ▼]  [Street ▼]      │  ← User filters
├────────────┬────────────────────────────┤
│  # Records │  Median Price              │  ← Summary metrics
├────────────┴────────────────────────────┤
│  Transactions over time (line chart)    │
├────────────────┬────────────────────────┤
│  Property type │  Median price by type  │
│  (bar chart)   │  (bar chart)           │
├────────────────┴────────────────────────┤
│  Raw data table                         │
└─────────────────────────────────────────┘
```

**Logical order**: Static elements first → user inputs → dependent outputs.
Internal tools should show raw data for trust and export to Excel.

### Step 3: Write Helper Functions (Separate Data from Presentation) ⭐

**Critical architectural pattern**: Keep data access separate from UI code.
This makes it easier to change the frontend later without rewriting data logic.

```python
# helpers.py — data access layer

import pandas as pd
import matplotlib.pyplot as plt

def load_data():
    """Load and return the dataset."""
    return pd.read_csv("data/clean_data.csv", parse_dates=['sale_date'])

def get_counties(df):
    """Return sorted list of unique counties."""
    return sorted(df['county'].unique())

def get_towns(df, county, null_value="-- No town selected --"):
    """Return towns for a given county, with null option."""
    if not county or county == null_value:
        return []
    return [null_value] + sorted(
        df.loc[df['county'] == county, 'town_city'].unique()
    )

def filter_data(df, county=None, town=None, street=None):
    """Apply cascading filters to the dataset."""
    filtered = df.copy()
    if county:
        filtered = filtered[filtered['county'] == county]
    if town and town != "-- No town selected --":
        filtered = filtered[filtered['town_city'] == town]
    if street and street != "-- No street selected --":
        filtered = filtered[filtered['street'] == street]
    return filtered

def transactions_per_year(df):
    """Line chart of transactions over time."""
    fig, ax = plt.subplots()
    df.set_index('sale_date').resample('YS').size().plot(ax=ax, marker='x')
    ax.set_ylabel("# of transactions")
    return fig
```

### Step 4: Build the PoC

#### Streamlit Pattern:
```python
# app.py
import streamlit as st
import helpers

st.set_page_config(layout="wide")

# Cache data loading
@st.cache_data
def get_data():
    return helpers.load_data()

df = get_data()
counties = helpers.get_counties(df)

# Title and static elements
st.title("Property Price Explorer")
st.markdown("Filter by location to explore property prices.")

# User input filters in columns
col1, col2, col3 = st.columns(3)
with col1:
    county = st.selectbox("County", counties, index=None)
with col2:
    town = st.selectbox("Town", helpers.get_towns(df, county))
with col3:
    street = st.selectbox("Street", helpers.get_streets(df, county, town))

# Filter and display
filtered = helpers.filter_data(df, county, town, street)

# Summary metrics
m1, m2 = st.columns(2)
m1.metric("Records", len(filtered))
m2.metric("Median Price", f"${filtered['price'].median():,.0f}")

# Charts
st.pyplot(helpers.transactions_per_year(filtered))

# Raw data (for trust and export)
st.dataframe(filtered)
```

#### Claude Artifact Pattern (React):
For quick self-contained prototypes in Claude conversations, build a React
artifact with the data embedded or loaded from CSV. Use Recharts for charts,
Tailwind for styling.

## Prototyping Principles
1. **Hard-code first**: Use literal values before making things configurable
2. **Use sample data**: Don't load the full dataset for the first prototype
3. **Skip error handling**: Add it later if the PoC becomes a product
4. **Time-box ruthlessly**: Set a timer. Stop when it rings, even if incomplete.
5. **Results-driven**: Only build features that serve the end goal
6. **Separate data from presentation**: Helper functions in a separate file

## When to Stop Prototyping
Stop when ANY of these are true:
- The stakeholder can answer their original question using the PoC
- The data can't actually answer the question (discovered through building)
- The approach works and needs engineering to scale (hand off to dev team)
- The time budget is exhausted

## Presenting a PoC to Stakeholders
- Demo the working tool, don't just describe it
- Acknowledge known limitations ("small sample sizes for some areas")
- Suggest improvements for a production version
- Ask: "Is this worth investing more time in?"

## Common Pitfalls
- **Building without a wireframe**: Leads to endless UI tweaking
- **Tight coupling**: Data logic embedded in UI code is hard to change
- **Over-engineering**: Adding error handling, logging, tests to a PoC
- **No caching**: Reloading data on every interaction is painfully slow
- **Showing PoC to wrong audience**: Internal evaluators need raw data;
  customers need polished UI

## Transferable Skills
1. Choosing an appropriate rapid prototyping tool
2. Designing app layout as wireframe BEFORE coding
3. Verifying data quality before exposing to users
4. Enhancing data from reputable sources (official names, codes)
5. Exploring data to identify what to focus on in the prototype
6. Identifying visualizations appropriate for the audience
7. Writing helper functions decoupled from app code
8. Setting up Streamlit (or equivalent) with caching
9. Implementing interactive filters with cascading dependencies
10. Displaying data and charts in a prototyping tool
