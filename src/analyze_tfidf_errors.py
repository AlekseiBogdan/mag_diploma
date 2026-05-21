import argparse
import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd


METADATA_COLUMNS = [
    "meta_id",
    "dataset",
    "contribution_level",
    "attack",
    "generator",
    "question_id",
    "source",
]


def load_config(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def format_cell(value: Any) -> str:
    if pd.isna(value):
        return ""
    if isinstance(value, (int, np.integer)):
        return str(int(value))
    if isinstance(value, float):
        if value.is_integer():
            return str(int(value))
        return f"{value:.4f}"
    return str(value).replace("\n", " ")


def to_markdown(df: pd.DataFrame) -> str:
    columns = list(df.columns)
    lines = [
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join("---" for _ in columns) + " |",
    ]
    for _, row in df.iterrows():
        lines.append("| " + " | ".join(format_cell(row[col]) for col in columns) + " |")
    return "\n".join(lines) + "\n"


def write_table(df: pd.DataFrame, output_base: Path) -> None:
    output_base.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_base.with_suffix(".csv"), index=False)
    output_base.with_suffix(".md").write_text(to_markdown(df), encoding="utf-8")


def parse_feature_name(name: str) -> tuple[str, str]:
    if "__" in name:
        family, feature = name.split("__", 1)
        return family, feature
    return "feature", name


def get_feature_names(pipeline) -> np.ndarray:
    features = pipeline.named_steps["features"]
    return np.array([f"{family}:{feature}" for family, feature in map(parse_feature_name, features.get_feature_names_out())])


def build_global_feature_table(pipeline, top_n: int) -> pd.DataFrame:
    classifier = pipeline.named_steps["classifier"]
    coef = classifier.coef_[0]
    feature_names = get_feature_names(pipeline)

    top_positive_idx = np.argsort(coef)[-top_n:][::-1]
    top_negative_idx = np.argsort(coef)[:top_n]

    rows: list[dict[str, Any]] = []
    for rank, idx in enumerate(top_positive_idx, 1):
        family, feature = feature_names[idx].split(":", 1)
        rows.append(
            {
                "rank": rank,
                "direction": "towards_ai",
                "feature_family": family,
                "feature": feature,
                "coefficient": float(coef[idx]),
            }
        )
    for rank, idx in enumerate(top_negative_idx, 1):
        family, feature = feature_names[idx].split(":", 1)
        rows.append(
            {
                "rank": rank,
                "direction": "towards_human",
                "feature_family": family,
                "feature": feature,
                "coefficient": float(coef[idx]),
            }
        )
    return pd.DataFrame(rows)


def feature_contributions_for_row(row_vector, coef: np.ndarray, feature_names: np.ndarray, top_k: int) -> tuple[str, str]:
    row = row_vector.tocoo()
    if row.nnz == 0:
        return "", ""

    contributions = row.data * coef[row.col]
    positive_order = np.argsort(contributions)[-top_k:][::-1]
    negative_order = np.argsort(contributions)[:top_k]

    positive = [
        f"{feature_names[row.col[idx]]} ({contributions[idx]:.3f})"
        for idx in positive_order
        if contributions[idx] > 0
    ]
    negative = [
        f"{feature_names[row.col[idx]]} ({contributions[idx]:.3f})"
        for idx in negative_order
        if contributions[idx] < 0
    ]
    return "; ".join(positive), "; ".join(negative)


def excerpt(text: str, max_chars: int) -> str:
    normalized = " ".join(str(text).split())
    if len(normalized) <= max_chars:
        return normalized
    return normalized[: max_chars - 1].rstrip() + "..."


def build_error_tables(
    pipeline,
    predictions: pd.DataFrame,
    text_col: str,
    label_col: str,
    top_k: int,
    examples_per_type: int,
    excerpt_chars: int,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    classifier = pipeline.named_steps["classifier"]
    coef = classifier.coef_[0]
    feature_names = get_feature_names(pipeline)
    features = pipeline.named_steps["features"].transform(
        predictions[[text_col]].rename(columns={text_col: "text"})
    )

    errors = predictions[predictions[label_col].astype(int).ne(predictions["prediction"].astype(int))].copy()
    errors["error_type"] = np.where(errors[label_col].astype(int).eq(0), "false_positive", "false_negative")
    errors = errors.sort_values(["error_type", "score_ai"], ascending=[True, False])

    rows: list[dict[str, Any]] = []
    for idx, row in errors.iterrows():
        positive, negative = feature_contributions_for_row(
            features[predictions.index.get_loc(idx)], coef, feature_names, top_k
        )
        base = {
            "error_type": row["error_type"],
            "score_ai": float(row["score_ai"]),
            "prediction": int(row["prediction"]),
            "label": int(row[label_col]),
            "top_ai_contributions": positive,
            "top_human_contributions": negative,
            "text_excerpt": excerpt(row[text_col], excerpt_chars),
        }
        for col in METADATA_COLUMNS:
            if col in predictions.columns:
                base[col] = row[col]
        rows.append(base)

    contribution_table = pd.DataFrame(rows)
    false_positives = (
        contribution_table[contribution_table["error_type"].eq("false_positive")]
        .sort_values("score_ai", ascending=False)
        .head(examples_per_type)
        .copy()
    )
    false_negatives = (
        contribution_table[contribution_table["error_type"].eq("false_negative")]
        .sort_values("score_ai", ascending=True)
        .head(examples_per_type)
        .copy()
    )
    return contribution_table, false_positives, false_negatives


def build_calibration_table(predictions: pd.DataFrame, label_col: str, bins: int) -> pd.DataFrame:
    y_true = predictions[label_col].astype(int).to_numpy()
    y_score = predictions["score_ai"].to_numpy()
    edges = np.linspace(0.0, 1.0, bins + 1)
    rows: list[dict[str, Any]] = []
    for low, high in zip(edges[:-1], edges[1:]):
        if high == 1.0:
            mask = (y_score >= low) & (y_score <= high)
        else:
            mask = (y_score >= low) & (y_score < high)
        count = int(mask.sum())
        if count == 0:
            rows.append(
                {
                    "bin_low": float(low),
                    "bin_high": float(high),
                    "count": 0,
                    "mean_score": None,
                    "empirical_ai_rate": None,
                    "abs_gap": None,
                }
            )
            continue
        mean_score = float(y_score[mask].mean())
        empirical_ai_rate = float(y_true[mask].mean())
        rows.append(
            {
                "bin_low": float(low),
                "bin_high": float(high),
                "count": count,
                "mean_score": mean_score,
                "empirical_ai_rate": empirical_ai_rate,
                "abs_gap": abs(mean_score - empirical_ai_rate),
            }
        )
    return pd.DataFrame(rows)


def build_group_error_breakdown(predictions: pd.DataFrame, label_col: str) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    group_columns = ["contribution_level", "attack", "dataset", "generator", "question_id"]
    for group_col in group_columns:
        if group_col not in predictions.columns:
            continue
        for group_value, part in predictions.groupby(group_col, dropna=False):
            labels = part[label_col].astype(int)
            preds = part["prediction"].astype(int)
            positives = labels.eq(1)
            negatives = labels.eq(0)
            positive_total = int(positives.sum())
            negative_total = int(negatives.sum())
            false_negatives = int((positives & preds.eq(0)).sum())
            false_positives = int((negatives & preds.eq(1)).sum())
            true_positives = int((positives & preds.eq(1)).sum())
            true_negatives = int((negatives & preds.eq(0)).sum())
            rows.append(
                {
                    "group_column": group_col,
                    "group_value": str(group_value),
                    "rows": int(len(part)),
                    "positive_total": positive_total,
                    "negative_total": negative_total,
                    "false_negatives": false_negatives,
                    "false_positives": false_positives,
                    "recall": true_positives / positive_total if positive_total else None,
                    "fpr": false_positives / negative_total if negative_total else None,
                    "true_positives": true_positives,
                    "true_negatives": true_negatives,
                }
            )
    result = pd.DataFrame(rows)
    if result.empty:
        return result
    return result.sort_values(
        ["group_column", "false_positives", "false_negatives", "group_value"],
        ascending=[True, False, False, True],
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze TF-IDF Logistic Regression feature weights and errors.")
    parser.add_argument("--config", default="configs/analyze_tfidf_errors_gede.json", type=Path)
    args = parser.parse_args()

    cfg = load_config(args.config)
    output_dir = Path(cfg["output_dir"])
    output_dir.mkdir(parents=True, exist_ok=True)

    pipeline = joblib.load(cfg["model_path"])
    predictions = pd.read_csv(cfg["predictions_path"])
    text_col = cfg.get("text_column", "text")
    label_col = cfg.get("label_column", "label")

    global_features = build_global_feature_table(pipeline, int(cfg.get("top_n_features", 30)))
    contribution_table, false_positives, false_negatives = build_error_tables(
        pipeline=pipeline,
        predictions=predictions,
        text_col=text_col,
        label_col=label_col,
        top_k=int(cfg.get("top_k_local_features", 8)),
        examples_per_type=int(cfg.get("examples_per_type", 12)),
        excerpt_chars=int(cfg.get("excerpt_chars", 420)),
    )
    calibration_table = build_calibration_table(
        predictions, label_col, bins=int(cfg.get("calibration_bins", 10))
    )
    group_error_breakdown = build_group_error_breakdown(predictions, label_col)

    write_table(global_features, output_dir / "tfidf_top_features")
    write_table(contribution_table, output_dir / "tfidf_error_contributions")
    write_table(false_positives, output_dir / "tfidf_false_positive_examples")
    write_table(false_negatives, output_dir / "tfidf_false_negative_examples")
    write_table(calibration_table, output_dir / "tfidf_calibration_bins")
    write_table(group_error_breakdown, output_dir / "tfidf_error_breakdown_by_group")

    summary = {
        "rows": int(len(predictions)),
        "errors": int(len(contribution_table)),
        "false_positives": int((contribution_table["error_type"] == "false_positive").sum()),
        "false_negatives": int((contribution_table["error_type"] == "false_negative").sum()),
        "outputs": sorted(path.name for path in output_dir.glob("tfidf_*")),
    }
    (output_dir / "tfidf_error_analysis_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
