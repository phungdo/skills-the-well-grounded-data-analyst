# Data Modeling & Entity Resolution (Ch 3)

## Problem Pattern
You have transactional or operational data and need to define what a "unique
entity" (customer, product, location) actually is, then create a clean data
model with one row per entity.

**Example**: E-commerce data with purchases, a CRM, and a customer database —
each recording customers differently. The same person may appear as customer
8834 in one system and customer 931 in another.

## Questions to Answer Before Starting
- What are the possible ways this entity can be represented across datasets?
  List ALL scenarios (registered customers, guests, CRM records, etc.)
- When you consider duplicates, how will linked accounts be represented?
- What fields will you use for deduplication? What combination is "enough"?
- Are two people with the same name at the same postcode necessarily the same
  person? How much must records differ before they're distinct entities?
- What does the FINAL data model look like? (schema-first thinking from Step 2)

## Minimum Viable Answer
A data model with one row per entity and a clear primary key. The first
iteration may skip advanced deduplication — just combine datasets, remove
exact duplicates, and count. Iterate from there.

## The Data Modeling Workflow

### Phase 1: Explore and Understand Each Source
```python
def explore_source(df, name):
    """Standard exploration for each data source."""
    print(f"=== {name} ===")
    print(f"Shape: {df.shape}")
    print(f"\nNull counts:\n{df.isnull().sum()}")
    print(f"\nDtypes:\n{df.dtypes}")
    print(f"\nSample:\n{df.head(3)}")
```

For each dataset, verify:
- Do columns contain what the data dictionary says?
- Are values realistic? (dates in range, prices not negative, postcodes valid)
- Where is data missing and why?

### Phase 2: Define Common Schema
Before merging, decide what the final data model's columns will be.
- Which columns are common across datasets?
- What to do with columns that only exist in some sources?
- What level of granularity? (one row per customer? per transaction?)

### Phase 3: Extract, Normalize, and Combine
Trim each dataset to the common schema, then combine:
```python
# Normalize each source to common schema
source_a = source_a[common_cols].copy()
source_b = source_b[common_cols].copy()

# Add source tracking for data lineage
source_a['data_source'] = 'purchases'
source_b['data_source'] = 'crm'

# Combine
all_records = pd.concat([source_a, source_b], ignore_index=True)
```

### Phase 4: Simple Deduplication (exact matches)
Remove exact duplicates first — this is fast and safe:
```python
before = len(all_records)
all_records = all_records.drop_duplicates()
after = len(all_records)
print(f"Removed {before - after} exact duplicates")
```

Then find records where key fields match (same name + same postcode):
```python
dedup_cols = ['name', 'postcode']
all_records['duplicate_group'] = (
    all_records.groupby(dedup_cols).ngroup()
)
```

### Phase 5: Entity Resolution (fuzzy matching) — SEPARATE FROM DEDUP

**Entity resolution ≠ simple deduplication.** Dedup removes identical records.
Entity resolution determines whether two DIFFERENT records refer to the same
real-world entity (e.g., "Scarlett Jackson" and "Sgarlett Jagkson" at the
same postcode).

Use the `recordlinkage` library for this:
```python
import recordlinkage

# Block on postcode to reduce comparison space
indexer = recordlinkage.Index()
indexer.block('postcode')
candidate_links = indexer.index(df.set_index('customer_id'))

# Compare using fuzzy string matching (Damerau-Levenshtein distance)
compare = recordlinkage.Compare()
compare.string('first_name', 'first_name', method='damerau_levenshtein')
compare.string('last_name', 'last_name', method='damerau_levenshtein')
compare.exact('postcode', 'postcode')

compare_vectors = compare.compute(candidate_links, df.set_index('customer_id'))
matches = compare_vectors[compare_vectors.sum(axis=1) == 3]
```

**Decision**: When two methods disagree (exact match found duplicates that
entity resolution missed, or vice versa), investigate manually. In the book's
example, only 13 cases disagreed.

### Phase 6: Preserve Data Lineage ⭐

**Critical**: When merging duplicate records, preserve ALL original identifiers.
If Jane Smith is customer 8834 in one system and 931 in another, keep BOTH IDs.

Two approaches for representing deduplicated data:
1. **Delete duplicates**: One row per entity. Simpler but loses lineage.
2. **Flag with is_main** (recommended): Keep all rows, add an `is_main` flag.
   The "main" record is chosen by a principled criterion (most transactions,
   highest spend, first encountered).

```python
# Rank duplicates within each group
all_records['rank'] = (
    all_records.groupby('duplicate_group')
    .cumcount() + 1
)
all_records['is_main'] = all_records['rank'] == 1
all_records = all_records.drop(columns='rank')

# To count unique entities:
n_entities = all_records['is_main'].sum()
```

**Rationale**: Keeping all records with `is_main` preserves traceability.
Anyone using the data model knows which source systems contributed to each
customer entity.

## Presenting Data Model Results
Focus on implications, not technical details:
- "We have X unique customers across all systems"
- "Y records could not be matched and may need manual review"
- "Our data model varies in completeness — suitable for counting but may
  need enrichment for segmentation"

Present analytical decisions that need stakeholder input — e.g., "Is Jane Smith
the same customer as her company JS Motors?"

## Common Pitfalls
- **No ground truth**: You often can't verify dedup is correct without manual review
- **Over-merging**: Matching too loosely combines distinct entities
- **Under-merging**: Matching too strictly leaves duplicates
- **Ignoring data lineage**: Deleting duplicate records loses traceability
- **Analyst making domain decisions alone**: Whether two records are the same
  entity is often a business decision, not just a technical one

## Transferable Skills
1. Exploring multiple datasets to identify common structure
2. Reshaping datasets to adhere to a common schema
3. Identifying the right granularity for a data model (wide vs. long)
4. Joining and cross-referencing datasets
5. Combining smaller data models into a master data model
6. Simple deduplication (exact matches)
7. Advanced entity resolution using fuzzy matching tools (recordlinkage)
8. Preserving data lineage when merging records
