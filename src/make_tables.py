import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.train_tfidf_logreg import metrics_at_threshold


SUMMARY_COLUMNS = [
    "run_id",
    "label",
    "train_rows",
    "validation_rows",
    "test_rows",
    "test_label_0",
    "test_label_1",
    "threshold",
    "validation_fpr",
    "test_fpr",
    "test_recall",
    "test_precision",
    "test_f1",
    "test_accuracy",
    "test_fp",
    "test_fn",
    "roc_auc",
    "pr_auc",
]

THRESHOLD_COLUMNS = [
    "run_id",
    "label",
    "threshold_source",
    "threshold",
    "validation_fpr",
    "test_fpr",
    "test_recall",
    "test_precision",
    "test_f1",
    "test_accuracy",
    "test_fp",
    "test_fn",
]

FP_BREAKDOWN_COLUMNS = [
    "run_id",
    "label",
    "group_column",
    "group_value",
    "negative_total",
    "false_positives",
    "group_fpr",
]


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def format_cell(value: Any) -> str:
    if pd.isna(value):
        return ""
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def write_table(df: pd.DataFrame, path_base: Path) -> None:
    path_base.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path_base.with_suffix(".csv"), index=False)
    with path_base.with_suffix(".md").open("w", encoding="utf-8") as fh:
        fh.write(to_markdown(df))


def to_markdown(df: pd.DataFrame) -> str:
    columns = list(df.columns)
    lines = [
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join("---" for _ in columns) + " |",
    ]
    for _, row in df.iterrows():
        lines.append("| " + " | ".join(format_cell(row[col]) for col in columns) + " |")
    return "\n".join(lines) + "\n"


def build_summary_rows(runs: list[dict[str, str]]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for run in runs:
        metrics = load_json(Path(run["path"]) / "metrics.json")
        test = metrics["test"]
        validation = metrics["validation"]
        label_counts = metrics["label_counts"]["test"]
        rows.append(
            {
                "run_id": run["run_id"],
                "label": run["label"],
                "train_rows": metrics["rows"]["train"],
                "validation_rows": metrics["rows"]["validation"],
                "test_rows": metrics["rows"]["test"],
                "test_label_0": label_counts.get("0", 0),
                "test_label_1": label_counts.get("1", 0),
                "threshold": metrics["chosen_threshold"],
                "validation_fpr": validation["fpr"],
                "test_fpr": test["fpr"],
                "test_recall": test["recall"],
                "test_precision": test["precision"],
                "test_f1": test["f1"],
                "test_accuracy": test["accuracy"],
                "test_fp": test["fp"],
                "test_fn": test["fn"],
                "roc_auc": test["roc_auc"],
                "pr_auc": test["pr_auc"],
            }
        )
    return pd.DataFrame(rows, columns=SUMMARY_COLUMNS)


def build_threshold_rows(runs: list[dict[str, str]]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for run in runs:
        run_dir = Path(run["path"])
        thresholds = pd.read_csv(run_dir / "thresholds.csv")
        predictions = pd.read_csv(run_dir / "predictions_test.csv")
        y_true = predictions["label"].astype(int).to_numpy()
        y_score = predictions["score_ai"].to_numpy()

        for _, item in thresholds.iterrows():
            threshold = float(item["threshold"])
            test_metrics = metrics_at_threshold(y_true, y_score, threshold)
            rows.append(
                {
                    "run_id": run["run_id"],
                    "label": run["label"],
                    "threshold_source": item["target_fpr"],
                    "threshold": threshold,
                    "validation_fpr": float(item["fpr"]),
                    "test_fpr": test_metrics["fpr"],
                    "test_recall": test_metrics["recall"],
                    "test_precision": test_metrics["precision"],
                    "test_f1": test_metrics["f1"],
                    "test_accuracy": test_metrics["accuracy"],
                    "test_fp": test_metrics["fp"],
                    "test_fn": test_metrics["fn"],
                }
            )
    return pd.DataFrame(rows, columns=THRESHOLD_COLUMNS)


def build_fp_breakdown_rows(runs: list[dict[str, str]]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    group_columns = ["contribution_level", "attack", "dataset", "generator"]
    for run in runs:
        predictions = pd.read_csv(Path(run["path"]) / "predictions_test.csv")
        negatives = predictions[predictions["label"].astype(int).eq(0)].copy()
        if negatives.empty:
            continue

        for group_col in group_columns:
            if group_col not in negatives.columns:
                continue
            for group_value, part in negatives.groupby(group_col, dropna=False):
                false_positives = int(part["prediction"].astype(int).eq(1).sum())
                total = int(len(part))
                rows.append(
                    {
                        "run_id": run["run_id"],
                        "label": run["label"],
                        "group_column": group_col,
                        "group_value": str(group_value),
                        "negative_total": total,
                        "false_positives": false_positives,
                        "group_fpr": false_positives / total if total else 0.0,
                    }
                )
    result = pd.DataFrame(rows, columns=FP_BREAKDOWN_COLUMNS)
    if result.empty:
        return result
    return result.sort_values(
        ["run_id", "group_column", "false_positives", "group_value"],
        ascending=[True, True, False, True],
    )


def build_robustness_table(attacked_eval: dict[str, str] | list[dict[str, str]] | None) -> pd.DataFrame:
    if not attacked_eval:
        return pd.DataFrame()

    evals = attacked_eval if isinstance(attacked_eval, list) else [attacked_eval]
    frames = []
    for item in evals:
        path = Path(item["path"]) / "metrics_by_group.csv"
        if not path.exists():
            continue

        df = pd.read_csv(path)
        df.insert(0, "run_id", item["run_id"])
        df.insert(1, "label", item["label"])
        frames.append(df)

    if not frames:
        return pd.DataFrame()

    df = pd.concat(frames, ignore_index=True)
    selected = [
        "run_id",
        "label",
        "attack",
        "threshold",
        "fpr",
        "recall",
        "precision",
        "f1",
        "accuracy",
        "fp",
        "fn",
        "roc_auc",
        "pr_auc",
        "f1_drop_vs_clean",
        "recall_drop_vs_clean",
        "fpr_delta_vs_clean",
    ]
    return df[[col for col in selected if col in df.columns]].sort_values(["run_id", "attack"])


def build_normalization_ablation_table(cfg: dict[str, str] | None) -> pd.DataFrame:
    if not cfg:
        return pd.DataFrame()

    raw_path = Path(cfg["raw_path"])
    normalized_path = Path(cfg["normalized_path"])
    if not raw_path.exists() or not normalized_path.exists():
        return pd.DataFrame()

    columns = ["attack", "fpr", "recall", "precision", "f1", "accuracy", "fp", "fn"]
    raw = pd.read_csv(raw_path)[columns]
    normalized = pd.read_csv(normalized_path)[columns]
    table = raw.merge(normalized, on="attack", suffixes=("_raw", "_normalized"))
    for metric in ["fpr", "recall", "precision", "f1", "accuracy"]:
        table[f"{metric}_delta_normalized_minus_raw"] = (
            table[f"{metric}_normalized"] - table[f"{metric}_raw"]
        )
    return table


def main() -> None:
    parser = argparse.ArgumentParser(description="Build report tables from experiment artifacts.")
    parser.add_argument("--config", default="configs/make_tables_gede.json", type=Path)
    args = parser.parse_args()

    cfg = load_json(args.config)
    output_dir = Path(cfg.get("output_dir", "reports/tables"))
    runs = cfg["runs"]

    tables = {
        "gede_baseline_summary": build_summary_rows(runs),
        "gede_threshold_tradeoff": build_threshold_rows(runs),
        "gede_false_positive_breakdown": build_fp_breakdown_rows(runs),
        "gede_robustness_by_attack": build_robustness_table(
            cfg.get("attacked_evals", cfg.get("attacked_eval"))
        ),
        "gede_normalization_ablation": build_normalization_ablation_table(
            cfg.get("normalization_ablation")
        ),
    }

    for name, table in tables.items():
        if table.empty:
            continue
        path_base = output_dir / name
        write_table(table, path_base)
        print(f"Saved {len(table)} rows to {path_base.with_suffix('.csv')} and .md")


if __name__ == "__main__":
    main()
