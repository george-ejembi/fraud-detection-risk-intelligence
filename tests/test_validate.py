import pandas as pd
import pytest

from src.data.load import merge_tables
from src.data.split import assign_split
from src.data.validate import DataValidationError, validate_raw


@pytest.fixture
def tables():
    transactions = pd.DataFrame(
        {
            "TransactionID": [1, 2, 3],
            "isFraud": [0, 1, 0],
            "TransactionDT": [10, 20, 30],
            "TransactionAmt": [5.0, 7.5, 9.0],
            "ProductCD": ["W", "C", "W"],
        }
    )
    identity = pd.DataFrame({"TransactionID": [2], "DeviceType": ["mobile"]})
    return transactions, identity


def test_valid_tables_pass(tables):
    validate_raw(*tables)


@pytest.mark.parametrize(
    ("column", "value"),
    [("TransactionID", 1), ("isFraud", 2), ("TransactionAmt", -1.0)],
)
def test_bad_values_fail(tables, column, value):
    transactions, identity = tables
    transactions.loc[2, column] = value
    with pytest.raises(DataValidationError):
        validate_raw(transactions, identity)


def test_missing_column_fails(tables):
    transactions, identity = tables
    with pytest.raises(DataValidationError, match="Missing columns"):
        validate_raw(transactions.drop(columns="isFraud"), identity)


def test_merge_keeps_every_transaction(tables):
    merged = merge_tables(*tables, "TransactionID")
    assert len(merged) == 3
    assert merged["has_identity"].tolist() == [0, 1, 0]


def test_split_is_chronological_and_keeps_ties_together():
    time = pd.Series([*range(1, 15), 14, *range(16, 21)])
    split = assign_split(time, train=0.7, validation=0.15)
    assert split[time == 14].nunique() == 1
    assert time[split == "train"].max() < time[split == "validation"].min()
    assert time[split == "validation"].max() < time[split == "test"].min()