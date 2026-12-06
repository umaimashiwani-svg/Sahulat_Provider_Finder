"""
data_loader.py — Step 2: Safe CSV data loading
==============================================

Beginner-friendly loader for the REAL Sahulat dataset.

WHAT THIS FILE DOES
-------------------
`load_providers(...)` reads a CSV file with pandas and ALWAYS returns a
`LoadResult` object instead of raising/crashing. `LoadResult` tells you:

    ok           -> True only if the CSV was read AND has >= 1 data row
    status       -> one of the STATUS_* strings below (clear state)
    message      -> human-readable explanation (safe to show in the app)
    dataframe    -> the pandas DataFrame on success, else None
    path         -> the file path that was tried
    rows         -> number of data rows (0 if not loaded)
    columns      -> list of normalized column names ([] if not loaded)
    missing_cells-> {column: count_of_blank_cells} for honesty; NOT filled

COLUMN NORMALIZATION
--------------------
Column names are normalized: lowercase, trimmed, and unnecessary inner
whitespace collapsed to a single space. e.g. "  Service   Name " ->
"service name". No column is invented or renamed beyond this.

WHAT THIS FILE WILL NEVER DO
----------------------------
- It will NOT invent provider records.
- It will NOT fill missing provider information with fabricated values.
  Blank cells stay blank (pandas NaN); we only COUNT them in
  `missing_cells`. (We never call `fillna` with made-up data.)
- It will NOT crash on a missing, empty, corrupted, or unreadable file.
- It does NOT match providers, filter, book, or change the app's UI
  (that is later steps). The existing homepage/design is unchanged.

DEFAULT PATHS
-------------
`data/providers.csv` next to this file. Override `csv_path=`.
`load_services(...)` reads `data/services.csv`. The real CSVs are
provided; none are created here.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Union

import pandas as pd

# pandas error types we translate into friendly statuses.
try:  # pandas >= 1.0 location
    from pandas.errors import EmptyDataError, ParserError
except Exception:  # very old pandas fallback
    from pandas.io.common import EmptyDataError  # type: ignore
    from pandas.errors import ParserError  # type: ignore

__all__ = [
    "LoadResult",
    "load_providers",
    "load_services",
    "merge_service_details",
    "normalize_columns",
    "DEFAULT_CSV_PATH",
    "SERVICES_CSV_PATH",
    "PROJECT_ROOT",
    "STATUS_OK",
    "STATUS_MISSING_FILE",
    "STATUS_EMPTY",
    "STATUS_CORRUPT",
    "STATUS_UNREADABLE",
    "STATUS_ERROR",
]

# ----------------------------------------------------------------------
# PATHS
# ----------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_CSV_PATH = PROJECT_ROOT / "data" / "providers.csv"
SERVICES_CSV_PATH = PROJECT_ROOT / "data" / "services.csv"

# ----------------------------------------------------------------------
# CLEAR LOADING STATUSES (plain strings, easy to read/compare)
# ----------------------------------------------------------------------
STATUS_OK = "ok"                    # read successfully, has data rows
STATUS_MISSING_FILE = "missing_file"  # file (or folder) does not exist
STATUS_EMPTY = "empty"              # 0-byte file, or no data rows
STATUS_CORRUPT = "corrupt"          # cannot be parsed / bad encoding
STATUS_UNREADABLE = "unreadable"    # exists but cannot be opened/read
STATUS_ERROR = "error"              # any other unexpected problem

# ----------------------------------------------------------------------
# RESULT OBJECT
# ----------------------------------------------------------------------
@dataclass
class LoadResult:
    """Outcome of a load attempt. Never raised; always returned."""

    ok: bool                                   # usable data?
    status: str                                # one of STATUS_* above
    message: str                               # clear human explanation
    dataframe: Optional[pd.DataFrame] = None   # data on success, else None
    path: str = ""                             # path attempted
    rows: int = 0                              # data rows loaded
    columns: list = field(default_factory=list)      # normalized names
    missing_cells: dict = field(default_factory=dict)  # blanks per column

    def __bool__(self) -> bool:  # lets you do `if load_providers(...):`
        return self.ok


# ----------------------------------------------------------------------
# COLUMN NORMALIZATION
# ----------------------------------------------------------------------
def normalize_columns(columns) -> list:
    """Return normalized column names: lowercase, trimmed, spaces collapsed.

    Robust to non-string column labels and stray newlines. Nothing is
    invented; unnamed columns simply become "" (we don't fabricate names).
    """
    normalized = []
    for col in columns:
        name = "" if col is None else str(col)
        name = name.replace("\r", " ").replace("\n", " ").replace("\t", " ")
        name = re.sub(r"\s+", " ", name)   # collapse repeated spaces
        name = name.strip().lower()        # trim + lowercase
        normalized.append(name)
    return normalized


# ----------------------------------------------------------------------
# SAFE CSV LOADER
# ----------------------------------------------------------------------
def load_providers(
    csv_path: Union[str, Path, None] = None,
) -> LoadResult:
    """Safely load a Sahulat providers CSV. Never raises; always returns
    a `LoadResult`. Defaults to `data/providers.csv`."""

    path = Path(csv_path).expanduser() if csv_path is not None else DEFAULT_CSV_PATH
    path_str = str(path)

    # --- 1. Does the file exist and is it a readable file (not a folder)?
    try:
        if not path.exists():
            return LoadResult(
                ok=False,
                status=STATUS_MISSING_FILE,
                message=(
                    f"Data file not found: '{path_str}'. "
                    "Place your real Sahulat CSV at data/providers.csv. "
                    "No provider data was loaded and nothing was invented."
                ),
                path=path_str,
            )
        if not path.is_file():
            return LoadResult(
                ok=False,
                status=STATUS_UNREADABLE,
                message=f"'{path_str}' is not a readable CSV file (it may be a folder). Nothing was loaded.",
                path=path_str,
            )
    except OSError as exc:
        return LoadResult(
            ok=False,
            status=STATUS_UNREADABLE,
            message=f"Could not access '{path_str}': {exc}. Nothing was loaded.",
            path=path_str,
        )

    # --- 2. Empty file (0 bytes)? --------------------------------------
    try:
        size_bytes = path.stat().st_size
    except OSError as exc:
        return LoadResult(
            ok=False,
            status=STATUS_UNREADABLE,
            message=f"Could not read file info for '{path_str}': {exc}. Nothing was loaded.",
            path=path_str,
        )

    if size_bytes == 0:
        return LoadResult(
            ok=False,
            status=STATUS_EMPTY,
            message=f"CSV file is empty (0 bytes): '{path_str}'. No provider rows to load; nothing was invented.",
            path=path_str,
        )

    # --- 3. Read + parse with pandas, translating every error ----------
    try:
        # utf-8-sig strips a BOM if present; on_bad_lines='error' surfaces
        # malformed rows as ParserError instead of silently skipping data.
        df = pd.read_csv(path, encoding="utf-8-sig", on_bad_lines="error")
    except EmptyDataError:
        return LoadResult(
            ok=False,
            status=STATUS_EMPTY,
            message=f"CSV has no header/data: '{path_str}'. Nothing was loaded; nothing was invented.",
            path=path_str,
        )
    except ParserError as exc:
        return LoadResult(
            ok=False,
            status=STATUS_CORRUPT,
            message=f"CSV appears corrupted / badly formatted: '{path_str}'. Details: {exc}. Nothing was loaded; nothing was invented.",
            path=path_str,
        )
    except UnicodeDecodeError as exc:
        return LoadResult(
            ok=False,
            status=STATUS_CORRUPT,
            message=f"CSV has invalid/undecodable text encoding: '{path_str}'. Details: {exc}. Nothing was loaded; nothing was invented.",
            path=path_str,
        )
    except PermissionError as exc:
        return LoadResult(
            ok=False,
            status=STATUS_UNREADABLE,
            message=f"Permission denied reading '{path_str}': {exc}. Nothing was loaded.",
            path=path_str,
        )
    except FileNotFoundError:
        return LoadResult(
            ok=False,
            status=STATUS_MISSING_FILE,
            message=f"Data file not found: '{path_str}'. Nothing was loaded; nothing was invented.",
            path=path_str,
        )
    except OSError as exc:
        return LoadResult(
            ok=False,
            status=STATUS_UNREADABLE,
            message=f"Could not read '{path_str}': {exc}. Nothing was loaded.",
            path=path_str,
        )
    except Exception as exc:  # last-resort safety net: NEVER crash
        return LoadResult(
            ok=False,
            status=STATUS_ERROR,
            message=f"Unexpected error reading '{path_str}': {type(exc).__name__}: {exc}. Nothing was loaded; nothing was invented.",
            path=path_str,
        )

    # --- 4. Normalize column names (lowercase + remove extra spaces) ---
    try:
        df.columns = normalize_columns(df.columns)
    except Exception as exc:  # extremely defensive; shouldn't happen
        return LoadResult(
            ok=False,
            status=STATUS_ERROR,
            message=f"Could not normalize column names for '{path_str}': {exc}. Nothing was loaded.",
            path=path_str,
        )

    columns = list(df.columns)

    # --- 5. Empty (header-only / no data rows)? ------------------------
    if df.empty or len(df) == 0:
        return LoadResult(
            ok=False,
            status=STATUS_EMPTY,
            message=(
                f"CSV has a header but no provider rows: '{path_str}'. "
                "Nothing to load; nothing was invented."
            ),
            path=path_str,
            rows=0,
            columns=columns,
        )

    # --- 6. Success. Missing cells are COUNTED, never filled. ----------
    try:
        missing_cells = {str(c): int(df[c].isna().sum()) for c in df.columns}
    except Exception:
        missing_cells = {}

    return LoadResult(
        ok=True,
        status=STATUS_OK,
        message=f"Loaded {len(df)} provider row(s) and {len(columns)} column(s) from '{path_str}'. Missing cells were left as-is, not fabricated.",
        dataframe=df,
        path=path_str,
        rows=int(len(df)),
        columns=columns,
        missing_cells=missing_cells,
    )


# ----------------------------------------------------------------------
# SERVICES CSV + JOIN (providers.service_id -> services.service_id)
# ----------------------------------------------------------------------
def load_services(
    csv_path: Union[str, Path, None] = None,
) -> LoadResult:
    """Safely load the Sahulat services CSV. Never raises; always returns
    a `LoadResult`. Defaults to `data/services.csv`.

    Same safe behaviour as `load_providers`: missing/empty/corrupt/
    unreadable files return ok=False with a clear status; column names
    are normalized; nothing is invented; blank cells stay blank."""
    path = Path(csv_path).expanduser() if csv_path is not None else SERVICES_CSV_PATH
    path_str = str(path)

    # --- 1. Does the file exist and is it a readable file (not a folder)?
    try:
        if not path.exists():
            return LoadResult(
                ok=False,
                status=STATUS_MISSING_FILE,
                message=(
                    f"Data file not found: '{path_str}'. "
                    "Place your real Sahulat services CSV at data/services.csv. "
                    "No service data was loaded and nothing was invented."
                ),
                path=path_str,
            )
        if not path.is_file():
            return LoadResult(
                ok=False,
                status=STATUS_UNREADABLE,
                message=f"'{path_str}' is not a readable CSV file (it may be a folder). Nothing was loaded.",
                path=path_str,
            )
    except OSError as exc:
        return LoadResult(
            ok=False,
            status=STATUS_UNREADABLE,
            message=f"Could not access '{path_str}': {exc}. Nothing was loaded.",
            path=path_str,
        )

    # --- 2. Empty file (0 bytes)? --------------------------------------
    try:
        size_bytes = path.stat().st_size
    except OSError as exc:
        return LoadResult(
            ok=False,
            status=STATUS_UNREADABLE,
            message=f"Could not read file info for '{path_str}': {exc}. Nothing was loaded.",
            path=path_str,
        )

    if size_bytes == 0:
        return LoadResult(
            ok=False,
            status=STATUS_EMPTY,
            message=f"CSV file is empty (0 bytes): '{path_str}'. No service rows to load; nothing was invented.",
            path=path_str,
        )

    # --- 3. Read + parse with pandas, translating every error ----------
    try:
        df = pd.read_csv(path, encoding="utf-8-sig", on_bad_lines="error")
    except EmptyDataError:
        return LoadResult(
            ok=False,
            status=STATUS_EMPTY,
            message=f"CSV has no header/data: '{path_str}'. Nothing was loaded; nothing was invented.",
            path=path_str,
        )
    except ParserError as exc:
        return LoadResult(
            ok=False,
            status=STATUS_CORRUPT,
            message=f"CSV appears corrupted / badly formatted: '{path_str}'. Details: {exc}. Nothing was loaded; nothing was invented.",
            path=path_str,
        )
    except UnicodeDecodeError as exc:
        return LoadResult(
            ok=False,
            status=STATUS_CORRUPT,
            message=f"CSV has invalid/undecodable text encoding: '{path_str}'. Details: {exc}. Nothing was loaded; nothing was invented.",
            path=path_str,
        )
    except PermissionError as exc:
        return LoadResult(
            ok=False,
            status=STATUS_UNREADABLE,
            message=f"Permission denied reading '{path_str}': {exc}. Nothing was loaded.",
            path=path_str,
        )
    except FileNotFoundError:
        return LoadResult(
            ok=False,
            status=STATUS_MISSING_FILE,
            message=f"Data file not found: '{path_str}'. Nothing was loaded; nothing was invented.",
            path=path_str,
        )
    except OSError as exc:
        return LoadResult(
            ok=False,
            status=STATUS_UNREADABLE,
            message=f"Could not read '{path_str}': {exc}. Nothing was loaded.",
            path=path_str,
        )
    except Exception as exc:  # last-resort safety net: NEVER crash
        return LoadResult(
            ok=False,
            status=STATUS_ERROR,
            message=f"Unexpected error reading '{path_str}': {type(exc).__name__}: {exc}. Nothing was loaded; nothing was invented.",
            path=path_str,
        )

    # --- 4. Normalize column names (lowercase + remove extra spaces) ---
    try:
        df.columns = normalize_columns(df.columns)
    except Exception as exc:  # extremely defensive; shouldn't happen
        return LoadResult(
            ok=False,
            status=STATUS_ERROR,
            message=f"Could not normalize column names for '{path_str}': {exc}. Nothing was loaded.",
            path=path_str,
        )

    columns = list(df.columns)

    # --- 5. Empty (header-only / no data rows)? ------------------------
    if df.empty or len(df) == 0:
        return LoadResult(
            ok=False,
            status=STATUS_EMPTY,
            message=(
                f"CSV has a header but no service rows: '{path_str}'. "
                "Nothing to load; nothing was invented."
            ),
            path=path_str,
            rows=0,
            columns=columns,
        )

    # --- 6. Success. Missing cells are COUNTED, never filled. ----------
    try:
        missing_cells = {str(c): int(df[c].isna().sum()) for c in df.columns}
    except Exception:
        missing_cells = {}

    return LoadResult(
        ok=True,
        status=STATUS_OK,
        message=f"Loaded {len(df)} service row(s) and {len(columns)} column(s) from '{path_str}'. Missing cells were left as-is, not fabricated.",
        dataframe=df,
        path=path_str,
        rows=int(len(df)),
        columns=columns,
        missing_cells=missing_cells,
    )


def merge_service_details(
    providers_df,
    services_df,
    provider_service_key: str = "service_id",
    service_key: str = "service_id",
    add_columns=("service_name", "min_price_pkr", "max_price_pkr"),
):
    """Join providers to services on service_id (in memory; nothing is
    written). providers.service_id is matched with services.service_id.

    - Returns a NEW DataFrame; `providers_df` is not modified.
    - Keeps ALL original provider columns untouched.
    - ADDS `service_name`, `min_price_pkr`, `max_price_pkr` from
      services.csv when present. A provider whose `service_id` has no
      matching service row gets BLANKS in the added columns -- nothing
      is invented and no provider is dropped.
    - Provider `category` is left as-is (it already agrees with
      services.category); services.category is not merged in.
    - If `services_df` is None/empty/not a DataFrame, or the join key
      is missing on either side, returns the providers unchanged.
    - Never raises."""
    if not isinstance(providers_df, pd.DataFrame):
        return providers_df
    merged = providers_df.copy()
    try:
        if services_df is None or not isinstance(services_df, pd.DataFrame):
            return merged
        if services_df.empty or len(services_df) == 0:
            return merged
        if provider_service_key not in merged.columns or service_key not in services_df.columns:
            return merged

        svc = services_df.copy()
        keep = [c for c in add_columns if c in svc.columns]
        if not keep:
            return merged

        svc_small = svc[[service_key] + keep].copy()
        # one service row per service_id; first real row wins, no fabrication
        svc_small = svc_small.drop_duplicates(subset=[service_key], keep="first")

        # match keys WITHOUT altering the provider's own service_id value:
        # temporary key columns, trimmed only for matching, then dropped.
        left = merged.copy()
        left["__join_key_left"] = merged[provider_service_key].astype(str).str.strip()
        svc_small["__join_key_right"] = svc_small[service_key].astype(str).str.strip()
        svc_small = svc_small.drop(columns=[service_key])

        # avoid column-name collisions with pre-existing provider columns
        for c in keep:
            if c in left.columns:
                left = left.drop(columns=[c])

        result = left.merge(svc_small, how="left",
                            left_on="__join_key_left", right_on="__join_key_right")
        result = result.drop(columns=["__join_key_left", "__join_key_right"])
        return result
    except Exception:
        return providers_df.copy()
