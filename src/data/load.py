"""Memory-conscious loading and joining of the raw CSV files."""

from pathlib import Path

import pandas as pd

CATEGORICAL = [
    "ProductCD",
    "card4",
    "card6",
    "P_emaildomain",
    "R_emaildomain",
    "DeviceType",
    "DeviceInfo",
    *[f"M{i}" for i in range(1, 10)],
    *[f"id_{i}" for i in (12, 15, 16, 23, 27, 28, 29, 30, 31, 33, 34)],
    *[f"id_{i}" for i in range(35, 39)],
]
KEEP_FLOAT64 = {"TransactionAmt"}  # preserve cents


def read_csv(path: Path, chunksize: int = 100_000) -> pd.DataFrame:
    """Read a CSV in chunks, storing floats as float32 to save memory."""
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. See the README data section.")
    header = pd.read_csv(path, nrows=0).columns
    dtypes = {col: "str" for col in CATEGORICAL if col in header}
    chunks = []
    for chunk in pd.read_csv(path, dtype=dtypes, chunksize=chunksize):
        floats = [
            c for c in chunk.select_dtypes("float64").columns if c not in KEEP_FLOAT64
        ]
        chunks.append(chunk.astype({c: "float32" for c in floats}))
    return pd.concat(chunks, ignore_index=True)


def merge_tables(
    transactions: pd.DataFrame, identity: pd.DataFrame, id_column: str
) -> pd.DataFrame:
    """Left join identity onto transactions and flag rows that have identity."""
    merged = transactions.merge(
        identity, on=id_column, how="left", validate="one_to_one"
    )
    merged["has_identity"] = merged[id_column].isin(identity[id_column]).astype("int8")
    return merged