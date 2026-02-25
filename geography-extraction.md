# Geography Extraction from Free Text (Ch 2)

## Problem Pattern
You have a column of free text containing location information (addresses,
postcodes, city names, regions) and need to extract structured geographic data.

**Example**: Customer retail spend data where addresses contain inconsistent
formats like "London", "london, UK", "Greater London Area", "SW1A 1AA".

## Questions to Answer Before Starting
- What geographic level do we need? (Postcode? City? Region? Country?)
- Is there a canonical list of valid locations to match against?
- How important is completeness? (Is 80% match rate acceptable for MVA?)
- Are there known encoding issues? (diacritics, abbreviations, mixed languages)

## Minimum Viable Answer
Extract at least one reliable geographic level (city, region, or postcode)
from the text. Don't aim for 100% on the first pass.

## Decision Tree

```
Free text with location info
    │
    ├── Contains postcodes/zip codes?
    │   └── Extract with regex → map to region/city via lookup
    │
    ├── Contains city/town names?
    │   └── Fuzzy match against known city list
    │
    ├── Contains full addresses?
    │   └── Parse with structured rules or addressparser
    │
    └── Contains only region/area names?
        └── Normalize casing + map to canonical list
```

## Key Techniques

### 1. Postcode Extraction
```python
import re

# UK postcode pattern
uk_postcode = re.compile(
    r'([Gg][Ii][Rr] 0[Aa]{2})|'
    r'(([A-Za-z][0-9]{1,2})|(([A-Za-z][A-Ha-hJ-Yj-y][0-9]{1,2})|'
    r'(([A-Za-z][0-9][A-Za-z])|([A-Za-z][A-Ha-hJ-Yj-y][0-9][A-Za-z]?))))'
    r'\s?[0-9][A-Za-z]{2}'
)

def extract_postcode(text):
    match = uk_postcode.search(str(text))
    return match.group(0).strip().upper() if match else None
```

### 2. Fuzzy City Matching
```python
from fuzzywuzzy import fuzz

def match_city(text, city_list, threshold=80):
    text = str(text).strip().lower()
    best_match, best_score = None, 0
    for city in city_list:
        score = fuzz.token_sort_ratio(text, city.lower())
        if score > best_score and score >= threshold:
            best_score = score
            best_match = city
    return best_match
```

### 3. Layered Extraction Strategy
Don't try to parse everything at once:
1. **First pass**: Exact matches (postcodes, known city names) — fast, high precision
2. **Second pass**: Fuzzy matches on remaining unmatched — slower, lower precision
3. **Third pass**: Manual review of the long tail — human judgment for edge cases

### 4. Validation
- Plot extracted locations on a map to visually verify
- Calculate match rate at each pass (target: >80% on first pass)
- Cross-reference against business expectations and data dictionary

## Common Pitfalls
- **Encoding issues**: Non-ASCII characters in place names
- **Ambiguous names**: "Springfield" exists in 30+ US states — need disambiguation
- **Abbreviations**: "NYC", "LA", "Ldn" — build an alias lookup table
- **Mixed granularity**: Some records have precise postcodes, others just "Europe"

## Transferable Skills (from any geography project)
1. Extracting structured data from free text fields
2. Using regex patterns for data extraction
3. Applying fuzzy string matching against known reference lists
4. Building layered extraction pipelines (exact → fuzzy → manual)
5. Validating extracted data with visual and statistical checks
6. Handling mixed-granularity location data

## Vietnamese Context Adaptation
For Vietnamese addresses:
- Ward (Phường/Xã) → District (Quận/Huyện) → Province (Tỉnh/Thành phố) hierarchy
- Diacritics normalization (Hà Nội vs Ha Noi vs HANOI)
- Administrative boundary codes (MATP, MAQH, MAPX) as structured identifiers
- Street address formats differ from Western conventions
