#!/usr/bin/env python3
"""
Data Profiler — Initial Assessment Tool (v2)

Implements the standard data exploration workflow:
1. Shape (rows × columns)
2. Nulls per column
3. Dtypes
4. Value distributions for categorical columns
5. Unrealistic values in numeric columns
6. Problem type diagnosis with reference file suggestions

Usage:
    python data_profiler.py <path_to_file>
    python data_profiler.py <path_to_file> --expected-cols "col1,col2,col3"
"""

import sys
import json
import argparse
from pathlib import Path

import pandas as pd
import numpy as np


def load_data(path: str) -> pd.DataFrame:
    """Load data from CSV, Excel, Parquet, or JSON/JSONL."""
    path = Path(path)
    suffix = path.suffix.lower()

    if suffix == '.csv' or suffix == '.gz' and path.stem.endswith('.csv'):
        return pd.read_csv(path)
    elif suffix in ('.xlsx', '.xls'):
        return pd.read_excel(path)
    elif suffix == '.parquet':
        return pd.read_parquet(path)
    elif suffix in ('.json', '.jsonl'):
        try:
            return pd.read_json(path, lines=True)
        except ValueError:
            return pd.read_json(path)
    else:
        # Try CSV as fallback
        return pd.read_csv(path)


def profile_column(series: pd.Series) -> dict:
    """Profile a single column."""
    n = len(series)
    n_null = series.isnull().sum()
    n_unique = series.nunique()

    profile = {
        'dtype': str(series.dtype),
        'n_null': int(n_null),
        'pct_null': round(n_null / n * 100, 1) if n > 0 else 0,
        'n_unique': int(n_unique),
        'pct_unique': round(n_unique / n * 100, 1) if n > 0 else 0,
    }

    non_null = series.dropna()

    # Numeric columns
    if pd.api.types.is_numeric_dtype(series):
        profile['type_class'] = 'numeric'
        if len(non_null) > 0:
            profile['min'] = float(non_null.min())
            profile['max'] = float(non_null.max())
            profile['mean'] = round(float(non_null.mean()), 2)
            profile['median'] = float(non_null.median())
            profile['std'] = round(float(non_null.std()), 2)

            # Flag likely categorical (few unique values for numeric column)
            if n_unique <= 10 and n_unique < n * 0.01:
                profile['flag'] = 'LIKELY_CATEGORICAL'
                profile['flag_detail'] = (
                    f"Only {n_unique} unique values — may be categorical, "
                    f"not continuous. Values: {sorted(non_null.unique()[:10].tolist())}"
                )

            # Flag potential identifiers
            if n_unique == n and non_null.min() > 0:
                profile['flag'] = 'LIKELY_IDENTIFIER'

            # Flag unrealistic values (very large outliers)
            if profile['std'] > 0:
                z_max = abs(profile['max'] - profile['mean']) / profile['std']
                if z_max > 10:
                    profile.setdefault('warnings', []).append(
                        f"Max value ({profile['max']}) is {z_max:.0f} std devs from mean — possible outlier"
                    )

    # Datetime columns
    elif pd.api.types.is_datetime64_any_dtype(series):
        profile['type_class'] = 'datetime'
        if len(non_null) > 0:
            profile['min_date'] = str(non_null.min())
            profile['max_date'] = str(non_null.max())
            profile['date_range_days'] = (non_null.max() - non_null.min()).days

    # Text columns
    else:
        profile['type_class'] = 'text'
        if len(non_null) > 0:
            lengths = non_null.astype(str).str.len()
            profile['avg_length'] = round(float(lengths.mean()), 1)
            profile['max_length'] = int(lengths.max())

            # Classify text column
            if n_unique == 2:
                profile['text_subtype'] = 'binary'
                profile['values'] = sorted(non_null.unique().tolist())
            elif n_unique <= 20:
                profile['text_subtype'] = 'categorical'
                profile['top_values'] = (
                    non_null.value_counts().head(10).to_dict()
                )
            elif n_unique > n * 0.9:
                profile['text_subtype'] = 'identifier_or_freetext'
            else:
                profile['text_subtype'] = 'mixed'

            # Check for date-like strings
            sample = non_null.head(100)
            try:
                pd.to_datetime(sample, infer_datetime_format=True)
                profile.setdefault('warnings', []).append(
                    "Column contains date-like strings — consider parsing as datetime"
                )
            except (ValueError, TypeError):
                pass

    return profile


def diagnose_problems(df: pd.DataFrame, profiles: dict) -> list:
    """Diagnose what type of analysis problem this dataset represents."""
    diagnoses = []

    # High nulls
    high_null_cols = [
        col for col, p in profiles.items()
        if p['pct_null'] > 50
    ]
    if high_null_cols:
        diagnoses.append({
            'issue': 'HIGH_MISSING_DATA',
            'detail': f"{len(high_null_cols)} columns with >50% missing: {high_null_cols}",
            'action': 'Investigate why data is missing before analysis'
        })

    # Likely duplicates
    n_exact_dupes = df.duplicated().sum()
    if n_exact_dupes > 0:
        diagnoses.append({
            'issue': 'EXACT_DUPLICATES',
            'detail': f"{n_exact_dupes} exact duplicate rows ({n_exact_dupes/len(df)*100:.1f}%)",
            'reference': 'references/data-modeling.md'
        })

    # Categorical-heavy dataset
    categorical_cols = [
        col for col, p in profiles.items()
        if p['type_class'] == 'text' and p.get('text_subtype') in ('categorical', 'binary')
        or p.get('flag') == 'LIKELY_CATEGORICAL'
    ]
    if len(categorical_cols) > len(profiles) * 0.5:
        diagnoses.append({
            'issue': 'CATEGORICAL_HEAVY',
            'detail': f"{len(categorical_cols)}/{len(profiles)} columns are categorical",
            'reference': 'references/categorical-data.md'
        })

    # Time series detection
    datetime_cols = [
        col for col, p in profiles.items()
        if p['type_class'] == 'datetime'
    ]
    date_string_cols = [
        col for col, p in profiles.items()
        if 'date-like strings' in str(p.get('warnings', []))
    ]
    if datetime_cols or date_string_cols:
        diagnoses.append({
            'issue': 'TIME_SERIES_DETECTED',
            'detail': f"Date columns: {datetime_cols + date_string_cols}",
            'reference': 'references/time-series.md'
        })

    # Geography detection
    geo_keywords = ['address', 'city', 'state', 'country', 'postcode', 'zip',
                    'lat', 'lng', 'longitude', 'latitude', 'region', 'district',
                    'ward', 'province', 'county']
    geo_cols = [
        col for col in df.columns
        if any(kw in col.lower() for kw in geo_keywords)
    ]
    if geo_cols:
        diagnoses.append({
            'issue': 'GEOGRAPHIC_DATA',
            'detail': f"Location-related columns: {geo_cols}",
            'reference': 'references/geography-extraction.md'
        })

    # Vague metric potential (many numeric columns)
    numeric_cols = [
        col for col, p in profiles.items()
        if p['type_class'] == 'numeric' and p.get('flag') != 'LIKELY_IDENTIFIER'
    ]
    if len(numeric_cols) > 3:
        diagnoses.append({
            'issue': 'MULTIPLE_NUMERIC_MEASURES',
            'detail': f"{len(numeric_cols)} numeric columns — consider which metrics matter most",
            'reference': 'references/metrics-definition.md'
        })

    return diagnoses


def check_expected_columns(df: pd.DataFrame, expected_cols: list) -> list:
    """Cross-reference actual columns against expected data dictionary."""
    issues = []
    actual_cols = set(df.columns)
    expected_set = set(expected_cols)

    missing = expected_set - actual_cols
    extra = actual_cols - expected_set

    if missing:
        issues.append(f"MISSING expected columns: {sorted(missing)}")
    if extra:
        issues.append(f"EXTRA unexpected columns: {sorted(extra)}")

    return issues


def run_profile(path: str, expected_cols: list = None):
    """Run full data profile and print results."""
    print(f"\n{'='*60}")
    print(f"  DATA PROFILE: {Path(path).name}")
    print(f"{'='*60}\n")

    df = load_data(path)

    # 1. Shape
    print(f"Shape: {df.shape[0]:,} rows × {df.shape[1]} columns\n")

    # 2. Expected columns check
    if expected_cols:
        issues = check_expected_columns(df, expected_cols)
        if issues:
            print("⚠️  DATA DICTIONARY MISMATCH:")
            for issue in issues:
                print(f"   {issue}")
            print()
        else:
            print("✅ All expected columns present, no unexpected columns.\n")

    # 3. Try to parse date columns
    for col in df.columns:
        if df[col].dtype == 'object':
            sample = df[col].dropna().head(100)
            try:
                parsed = pd.to_datetime(sample, infer_datetime_format=True)
                df[col] = pd.to_datetime(df[col], errors='coerce')
            except (ValueError, TypeError):
                pass

    # 4. Profile each column
    profiles = {}
    for col in df.columns:
        profiles[col] = profile_column(df[col])

    # 5. Print column profiles
    print(f"{'Column':<30} {'Type':<12} {'Nulls':<12} {'Unique':<12} {'Notes'}")
    print("-" * 90)

    for col, p in profiles.items():
        null_str = f"{p['pct_null']}%" if p['pct_null'] > 0 else "0%"
        notes = []

        if p.get('flag'):
            notes.append(p['flag'])
        if p.get('text_subtype'):
            notes.append(p['text_subtype'])
        if p['type_class'] == 'numeric' and 'min' in p:
            notes.append(f"[{p['min']:.0f} .. {p['max']:.0f}]")
        if p['type_class'] == 'datetime' and 'min_date' in p:
            notes.append(f"[{p['min_date'][:10]} .. {p['max_date'][:10]}]")

        for w in p.get('warnings', []):
            notes.append(f"⚠️ {w}")

        print(f"{col:<30} {p['type_class']:<12} {null_str:<12} {p['n_unique']:<12} {'; '.join(notes)}")

    # 6. Diagnose problems
    diagnoses = diagnose_problems(df, profiles)
    if diagnoses:
        print(f"\n{'='*60}")
        print("  DIAGNOSIS")
        print(f"{'='*60}\n")
        for d in diagnoses:
            print(f"  [{d['issue']}]")
            print(f"    {d['detail']}")
            if 'reference' in d:
                print(f"    → Load: {d['reference']}")
            if 'action' in d:
                print(f"    → Action: {d['action']}")
            print()

    # 7. Summary
    print(f"\n{'='*60}")
    print("  RECOMMENDED NEXT STEPS")
    print(f"{'='*60}\n")

    if not diagnoses:
        print("  No specific issues detected. Proceed with analysis based on")
        print("  the business question. Start at the end (Step 2): define what")
        print("  the final output should look like before writing analysis code.")
    else:
        refs = set(d.get('reference', '') for d in diagnoses if 'reference' in d)
        if refs:
            print(f"  Load these reference files for guidance:")
            for ref in sorted(refs):
                print(f"    → {ref}")
        print()
        print("  Remember: profile FIRST, then define your minimum viable answer,")
        print("  then do the work. Don't jump into analysis without understanding")
        print("  the data.")

    return df, profiles, diagnoses


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Profile a dataset')
    parser.add_argument('path', help='Path to data file (CSV, Excel, Parquet, JSON)')
    parser.add_argument(
        '--expected-cols',
        help='Comma-separated list of expected column names (from data dictionary)',
        default=None
    )
    args = parser.parse_args()

    expected = args.expected_cols.split(',') if args.expected_cols else None
    run_profile(args.path, expected)
