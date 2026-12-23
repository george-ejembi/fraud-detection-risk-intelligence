"""Chronological train, validation and test assignment."""

import pandas as pd


def assign_split(time: pd.Series, train: float, validation: float) -> pd.Series:
    """Label rows by time order; equal timestamps always share a split."""
    train_end = time.quantile(train, interpolation="lower")
    valid_end = time.quantile(train + validation, interpolation="lower")
    split = pd.Series("test", index=time.index, name="split")
    split[time <= valid_end] = "validation"
    split[time <= train_end] = "train"
    return split