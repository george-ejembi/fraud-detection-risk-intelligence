"""Load, validate, join, split and save the raw data."""

import argparse
from pathlib import Path

from src.data.load import merge_tables, read_csv
from src.data.split import assign_split
from src.data.validate import validate_raw
from src.utils.config import load_config
from src.utils.logger import get_logger

log = get_logger("ingest")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/config.yaml")
    config = load_config(parser.parse_args().config)
    data, raw = config["data"], Path(config["paths"]["raw"])

    transactions = read_csv(raw / data["transaction_file"])
    identity = read_csv(raw / data["identity_file"])
    validate_raw(transactions, identity)

    df = merge_tables(transactions, identity, data["id_column"])
    df = df.sort_values([data["time_column"], data["id_column"]], ignore_index=True)
    split = config["split"]
    df["split"] = assign_split(
        df[data["time_column"]], split["train"], split["validation"]
    )

    out = Path(config["paths"]["interim"]) / "transactions.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, index=False)
    log.info("Saved %s rows, %s columns to %s", len(df), df.shape[1], out)


if __name__ == "__main__":
    main()