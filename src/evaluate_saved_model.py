import argparse
import json
import shutil
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from src.text_normalization import normalize_text
from src.train_tfidf_logreg import evaluate_frame


def load_config(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def label_counts(frame: pd.DataFrame, label_col: str) -> dict[str, int]:
    counts = frame[label_col].value_counts().sort_index().to_dict()
    return {str(int(label)): int(count) for label, count in counts.items()}


def metrics_rows(metrics_by_group: dict[str, dict[str, Any]], group_col: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for group, metrics in metrics_by_group.items():
        row = {group_col: group}
        row.update(metrics)
        rows.append(row)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate a saved sklearn pipeline on a CSV dataset.")
    parser.add_argument("--config", required=True, type=Path)
    args = parser.parse_args()

    cfg = load_config(args.config)
    text_col = cfg.get("text_column", "text")
    label_col = cfg.get("label_column", "label")
    group_col = cfg.get("group_column", "attack")
    threshold = float(cfg["threshold"])
    should_normalize_text = bool(cfg.get("normalize_text", False))

    df = pd.read_csv(cfg["input_path"]).dropna(subset=[text_col, label_col]).copy()
    df[label_col] = df[label_col].astype(int)
    if should_normalize_text:
        df[text_col] = df[text_col].map(normalize_text)
    pipeline = joblib.load(cfg["model_path"])

    overall_metrics, predictions = evaluate_frame(df, text_col, label_col, pipeline, threshold)

    by_group: dict[str, dict[str, Any]] = {}
    if group_col in predictions.columns:
        for group, part in predictions.groupby(group_col):
            if len(part[label_col].unique()) < 2:
                continue
            metrics, _ = evaluate_frame(part, text_col, label_col, pipeline, threshold)
            by_group[str(group)] = metrics

    clean_metrics = by_group.get("clean")
    table_rows = []
    for group, metrics in by_group.items():
        row = {group_col: group, **metrics}
        if clean_metrics:
            row["f1_drop_vs_clean"] = clean_metrics["f1"] - metrics["f1"]
            row["recall_drop_vs_clean"] = clean_metrics["recall"] - metrics["recall"]
            row["fpr_delta_vs_clean"] = metrics["fpr"] - clean_metrics["fpr"]
        table_rows.append(row)
    by_group_table = pd.DataFrame(table_rows).sort_values(group_col) if table_rows else pd.DataFrame()

    run_dir = Path(cfg["output_dir"])
    run_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(args.config, run_dir / "config.json")
    predictions.to_csv(run_dir / "predictions.csv", index=False)
    if not by_group_table.empty:
        by_group_table.to_csv(run_dir / "metrics_by_group.csv", index=False)

    metrics = {
        "run_name": cfg["run_name"],
        "model_path": cfg["model_path"],
        "input_path": cfg["input_path"],
        "threshold": threshold,
        "normalize_text": should_normalize_text,
        "rows": int(len(df)),
        "label_counts": label_counts(df, label_col),
        "overall": overall_metrics,
        f"by_{group_col}": by_group,
    }
    with (run_dir / "metrics.json").open("w", encoding="utf-8") as fh:
        json.dump(metrics, fh, ensure_ascii=False, indent=2)

    report_table_path = cfg.get("report_table_path")
    if report_table_path and not by_group_table.empty:
        report_path = Path(report_table_path)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        by_group_table.to_csv(report_path, index=False)

    print(f"Saved evaluation artifacts to {run_dir}")
    print(json.dumps({"overall": overall_metrics, f"by_{group_col}": by_group}, indent=2))


if __name__ == "__main__":
    main()
