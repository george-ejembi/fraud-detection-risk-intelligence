"""Data quality report and exploratory figures.

Target relationships use the training period only, so that validation and test
data do not influence modelling decisions.
"""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from src.data.validate import quality_report
from src.utils.config import load_config
from src.utils.logger import get_logger

log = get_logger("eda")


def save(figures: Path, name: str) -> None:
    plt.tight_layout()
    plt.savefig(figures / f"{name}.png", dpi=120)
    plt.close()


def plot_overview(df: pd.DataFrame, figures: Path) -> None:
    """Class balance, split sizes and missingness."""
    df["isFraud"].value_counts().sort_index().plot.bar(logy=True)
    plt.title("Class balance, all data (log scale)")
    save(figures, "class_balance")

    df["split"].value_counts().reindex(["train", "validation", "test"]).plot.bar()
    plt.title("Rows per chronological split")
    save(figures, "split_sizes")

    df.isna().mean().plot.hist(bins=20)
    plt.title("Columns by fraction missing")
    save(figures, "missingness")


def plot_target(train: pd.DataFrame, figures: Path) -> None:
    """Amount, time and category patterns against the target."""
    log_amount = np.log1p(train["TransactionAmt"])
    bins = np.linspace(log_amount.min(), log_amount.max(), 50)
    for label, name in ((0, "legitimate"), (1, "fraud")):
        values = log_amount[train["isFraud"] == label]
        plt.hist(values, bins=bins, density=True, alpha=0.5, label=name)
    plt.xlabel("log(1 + TransactionAmt)")
    plt.legend()
    plt.title("Amount distribution, training period")
    save(figures, "amount_distribution")

    day = (train["TransactionDT"] // 86_400).rename("day")
    train.groupby(day)["isFraud"].mean().plot(figsize=(10, 4))
    plt.title("Daily fraud rate, training period")
    save(figures, "fraud_rate_over_time")

    for col in ("ProductCD", "card4", "card6", "P_emaildomain", "DeviceType"):
        if col not in train:
            continue
        stats = train.groupby(train[col].fillna("missing"))["isFraud"].agg(
            ["mean", "size"]
        )
        stats = stats.nlargest(12, "size")
        stats.index = [
            f"{i} (n={n:,})" for i, n in zip(stats.index, stats["size"], strict=True)
        ]
        stats["mean"].sort_values().plot.barh(figsize=(8, 5))
        plt.title(f"Fraud rate by {col}, training period")
        save(figures, f"fraud_rate_{col}")


def plot_correlations(train: pd.DataFrame, figures: Path) -> pd.Series:
    """Rank numeric features by absolute correlation with fraud."""
    numeric = train.select_dtypes("number").drop(columns=["TransactionID", "isFraud"])
    numeric = numeric.loc[:, numeric.nunique() > 1]
    corr = numeric.corrwith(train["isFraud"]).dropna()
    top = corr.reindex(corr.abs().sort_values(ascending=False).index).head(20)

    top.sort_values().plot.barh(figsize=(8, 6))
    plt.title("Top correlations with isFraud, training period")
    save(figures, "target_correlations")

    plt.figure(figsize=(12, 10))
    sns.heatmap(train[top.index].corr(), cmap="coolwarm", center=0)
    plt.title("Correlation among top features")
    save(figures, "feature_correlations")
    return top


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/config.yaml")
    paths = load_config(parser.parse_args().config)["paths"]
    reports, figures = Path(paths["reports"]), Path(paths["figures"])
    figures.mkdir(parents=True, exist_ok=True)

    df = pd.read_parquet(Path(paths["interim"]) / "transactions.parquet")
    report = quality_report(df.drop(columns="split"))
    report["splits"] = {
        name: {"rows": len(part), "fraud_rate": float(part["isFraud"].mean())}
        for name, part in df.groupby("split", sort=False)
    }

    train = df[df["split"] == "train"]
    plot_overview(df, figures)
    plot_target(train, figures)
    top = plot_correlations(train, figures)
    report["top_target_correlations"] = {k: round(float(v), 4) for k, v in top.items()}

    text = json.dumps(report, indent=2) + "\n"
    (reports / "data_quality.json").write_text(text, encoding="utf-8")

    keys = [k for k, v in report.items() if not isinstance(v, (dict, list))]
    lines = ["# Data quality report", "", "| Measure | Value |", "|---|---|"]
    lines += [f"| {k} | {report[k]} |" for k in keys]
    lines += ["", "| Split | Rows | Fraud rate |", "|---|---|---|"]
    lines += [
        f"| {k} | {v['rows']} | {v['fraud_rate']:.4f} |"
        for k, v in report["splits"].items()
    ]
    (reports / "data_quality.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    log.info("Report and figures written to %s", reports)


if __name__ == "__main__":
    main()