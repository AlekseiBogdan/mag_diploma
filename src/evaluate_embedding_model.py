import argparse
import json
import shutil
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from src.embedding_utils import encode_texts, load_sentence_transformer
from src.text_normalization import normalize_text
from src.train_embedding_logreg import evaluate_embeddings_frame
from src.train_tfidf_logreg import label_counts


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate saved embedding classifier on a CSV dataset.")
    parser.add_argument("--config", required=True, type=Path)
    args = parser.parse_args()

    cfg = load_json(args.config)
    trained_run_dir = Path(cfg["trained_run_dir"])
    train_cfg = load_json(trained_run_dir / "config.json")
    train_metrics = load_json(trained_run_dir / "metrics.json")

    text_col = cfg.get("text_column", "text")
    label_col = cfg.get("label_column", "label")
    group_col = cfg.get("group_column", "attack")
    threshold = float(cfg.get("threshold", train_metrics["chosen_threshold"]))

    df = pd.read_csv(cfg["input_path"]).dropna(subset=[text_col, label_col]).copy()
    df[label_col] = df[label_col].astype(int)
    if bool(cfg.get("normalize_text", False)):
        df[text_col] = df[text_col].map(normalize_text)

    encoder, device = load_sentence_transformer(train_cfg["embedding"])
    embeddings = encode_texts(df[text_col].astype(str).tolist(), encoder, train_cfg["embedding"])
    classifier = joblib.load(trained_run_dir / "model.joblib")

    overall_metrics, predictions = evaluate_embeddings_frame(
        df, embeddings, label_col, classifier, threshold
    )

    by_group: dict[str, dict[str, Any]] = {}
    if group_col in predictions.columns:
        for group, part in predictions.groupby(group_col):
            if len(part[label_col].unique()) < 2:
                continue
            part_embeddings = embeddings[part.index.to_numpy()]
            metrics, _ = evaluate_embeddings_frame(
                part, part_embeddings, label_col, classifier, threshold
            )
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
        "trained_run_dir": str(trained_run_dir),
        "input_path": cfg["input_path"],
        "threshold": threshold,
        "normalize_text": bool(cfg.get("normalize_text", False)),
        "embedding": {
            **train_cfg["embedding"],
            "resolved_device": device,
        },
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

