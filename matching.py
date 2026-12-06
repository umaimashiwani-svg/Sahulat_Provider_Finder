"""
matching.py — Step 3: Provider matching
=======================================

Beginner-friendly filtering of an ALREADY-LOADED pandas DataFrame.

WHAT THIS FILE DOES
-------------------
`find_providers(...)` takes a DataFrame (e.g. the `dataframe` returned by
`data_loader.load_providers`) and returns a NEW DataFrame containing only
the provider rows that match:

    service -> case-insensitive, trimmed EQUALITY on `service_name`
               (the real service name joined in from services.csv on
               `service_id`); an exact `service_id` is also accepted
    area    -> case-insensitive, trimmed EXACT WHOLE-TOKEN match on
               `areas_served`, which is SPLIT on ';' ; e.g. area
               'Nazimabad' does NOT match token 'North Nazimabad'

It is deliberately small: it only FILTERS rows that already exist in your
real data. Nothing is added, invented, or filled in.

WHAT THIS FILE WILL NEVER DO
----------------------------
- It will NOT create or invent provider records.
- It will NOT fill missing provider information with fabricated values.
  (Rows with a blank/missing service or area simply don't match a filter.)
- It will NOT modify the input DataFrame. Filtering happens on a copy and
  a new result is returned; original rows/values are untouched.
- It will NOT crash on an empty DataFrame or a missing required column;
  it returns an EMPTY DataFrame instead.
- It does NOT match area with regex; area matching is a literal
  whole-token comparison against semicolon-split `areas_served`
  tokens, so inputs like "(" or "." are safe and 'Nazimabad' does
  not match 'North Nazimabad'.
- It does NOT connect the search UI, do booking, or touch app.py / the
  homepage. That is later steps.

CONVENTIONS
-----------
- Columns are expected to already have normalized names from
  `data_loader`. Defaults match the real Sahulat schema:
  `service_column="service_name"`, `area_column="areas_served"`;
  `service_id` (providers.service_id == services.service_id) is also
  checked. Column names can be overridden with
  `service_column=` / `area_column=`.
- `service=None`  -> no service filtering. A non-None blank string
  matches nothing (returns empty). A non-None value must match.
- `area=None`     -> no area filtering. A non-None blank string returns
  empty (a blank area must NOT accidentally match every row).
- `dataframe=None` or not a DataFrame -> empty DataFrame.
- The returned empty DataFrame keeps the input's columns.
"""

from __future__ import annotations

from typing import Optional

import pandas as pd

__all__ = [
    "find_providers",
    "SERVICE_COLUMN",
    "AREA_COLUMN",
    "SERVICE_ID_COLUMN",
    "AREAS_SEPARATOR",
]

# Real Sahulat schema. `service_name` is added by data_loader after joining
# providers.service_id -> services.service_id; `areas_served` is the raw
# semicolon-separated provider column.
SERVICE_COLUMN = "service_name"     # human-readable service (from services.csv)
AREA_COLUMN = "areas_served"        # semicolon-separated areas (providers.csv)
SERVICE_ID_COLUMN = "service_id"    # providers.service_id == services.service_id
AREAS_SEPARATOR = ";"               # areas_served separator


def _empty_like(df) -> pd.DataFrame:
    """Return an empty DataFrame keeping `df`'s columns if possible."""
    if isinstance(df, pd.DataFrame):
        return df.iloc[0:0].copy()
    return pd.DataFrame()


def _norm_series(s: pd.Series) -> pd.Series:
    """For MATCHING only: fill blanks with '', stringify, trim, lowercase.
    The returned/output data is never changed; this is a matching copy."""
    return s.fillna("").astype(str).str.strip().str.lower()


def _area_tokens(value) -> list:
    """Split an areas_served cell on ';' into clean, lowercased tokens.

    e.g. 'PECHS;Clifton; North Nazimabad ' -> ['pechs','clifton','north nazimabad']
    Blank cells -> []. Original cell text is not modified in output."""
    text = "" if value is None else str(value)
    return [t.strip().lower() for t in text.split(AREAS_SEPARATOR) if t.strip()]


def find_providers(
    dataframe: Optional[pd.DataFrame],
    service: Optional[str] = None,
    area: Optional[str] = None,
    service_column: str = SERVICE_COLUMN,
    area_column: str = AREA_COLUMN,
) -> pd.DataFrame:
    """Return provider rows matching `service` + `area`. Never raises;
    never invents data; returns an empty DataFrame when nothing matches."""

    # --- Nothing to filter? --------------------------------------------
    if dataframe is None or not isinstance(dataframe, pd.DataFrame):
        return pd.DataFrame()
    if dataframe.empty or len(dataframe) == 0:
        return _empty_like(dataframe)

    # Work on a copy; never mutate the caller's DataFrame.
    df = dataframe.copy()
    mask = pd.Series(True, index=df.index)

    # --- Service filter: trimmed, case-insensitive equality ------------
    # matches `service_name` (from services.csv, joined on service_id);
    # an exact `service_id` (e.g. "S003") is also accepted. Not substring.
    if service is not None:
        service_norm = str(service).strip().lower()
        if service_column not in df.columns:
            return _empty_like(df)              # required column missing
        if service_norm == "":
            return _empty_like(df)              # blank service matches nothing
        service_mask = _norm_series(df[service_column]) == service_norm
        if SERVICE_ID_COLUMN in df.columns and SERVICE_ID_COLUMN != service_column:
            service_mask = service_mask | (_norm_series(df[SERVICE_ID_COLUMN]) == service_norm)
        mask &= service_mask

    # --- Area filter: trimmed, case-insensitive EXACT WHOLE TOKEN ------
    # areas_served is split on ';' ; 'Nazimabad' != 'North Nazimabad'.
    if area is not None:
        area_norm = str(area).strip().lower()
        if area_column not in df.columns:
            return _empty_like(df)              # required column missing
        if area_norm == "":
            return _empty_like(df)              # blank area must not match all
        area_values = df[area_column].fillna("").astype(str)
        mask &= area_values.apply(lambda v: area_norm in _area_tokens(v))

    # --- Result: a NEW DataFrame; original is unchanged ----------------
    try:
        result = df.loc[mask].copy()
    except Exception:
        return _empty_like(df)
    return result
