"""Schema and integrity checks for the raw tables."""

from typing import Any

import pandas as pd

REQUIRED = ["TransactionID", "isFraud", "TransactionDT", "TransactionAmt", "ProductCD"]


class DataValidationError(ValueError):
    """Raised when the data breaks an assumption the pipeline relies on."""


def validate_raw(transactions: pd.DataFrame, identity: pd.DataFrame) -> None:
    """Fail fast on schema or integrity problems, listing all of them."""
    missing = [c for c in REQUIRED if c not in transactions.columns]
    if "TransactionID" not in identity.columns:
        missing.append("identity.TransactionID")
    if missing:
        raise DataValidationError(f"Missing columns: {missing}")

    errors = []
    if transactions["TransactionID"].duplicated().any():
        errors.append("duplicate TransactionID in transactions")
    if identity["TransactionID"].duplicated().any():
        errors.append("duplicate TransactionID in identity")
    if not transactions["isFraud"].isin([0, 1]).all():
        errors.append("isFraud must be 0 or 1 with no nulls")
    for col in ("TransactionDT", "TransactionAmt"):
        if not pd.api.types.is_numeric_dtype(transactions[col]):
            errors.append(f"{col} must be numeric")
        elif transactions[col].isna().any() or (transactions[col] < 0).any():
            errors.append(f"{col} has nulls or negative values")
    if not identity["TransactionID"].isin(transactions["TransactionID"]).all():
        errors.append("identity rows without a matching transaction")
    if errors:
        raise DataValidationError("; ".join(errors))


def quality_report(df: pd.DataFrame) -> dict[str, Any]:
    """Summarise size, duplicates, types and missingness."""
    missing = df.isna().mean().sort_values(ascending=False)
    features = [c for c in df.columns if c != "TransactionID"]
    return {
        "rows": len(df),
        "columns": df.shape[1],
        "fraud_rate": float(df["isFraud"].mean()),
        "identity_coverage": float(df["has_identity"].mean()),
        "duplicate_rows_ignoring_id": int(df.duplicated(subset=features).sum()),
        "dtypes": {str(k): int(v) for k, v in df.dtypes.value_counts().items()},
        "columns_over_50pct_missing": int((missing > 0.5).sum()),
        "columns_over_90pct_missing": int((missing > 0.9).sum()),
        "constant_columns": [c for c in features if df[c].nunique(dropna=False) <= 1],
        "missing_fraction": {k: round(float(v), 4) for k, v in missing.items()},
    }