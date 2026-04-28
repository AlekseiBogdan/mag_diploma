import argparse
import json
import shutil
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.pipeline import Pipeline


def load_config(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def ensure_columns(df: pd.DataFrame, columns: list[str]) -> None:
    missing = [col for col in columns if col and col not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}. Available: {list(df.columns)}")


def split_dataset(df: pd.DataFrame, cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    dataset_cfg = cfg["dataset"]
    label_col = dataset_cfg["label_column"]
    split_col = dataset_cfg.get("split_column")
    group_col = dataset_cfg.get("group_column")

    if split_col:
        values = df[split_col].astype(str).str.lower()
        train = df[values.eq("train")].copy()
        val = df[values.isin(["val", "valid", "validation"])].copy()
        test = df[values.eq("test")].copy()
        if min(len(train), len(val), len(test)) == 0:
            raise ValueError(
                f"Provided split column {split_col} must contain train/validation/test rows."
            )
        return train, val, test

    if group_col:
        ensure_columns(df, [group_col])
        splitter = GroupShuffleSplit(
            n_splits=1,
            test_size=cfg["split"]["test_size"],
            random_state=cfg["seed"],
        )
        train_val_idx, test_idx = next(splitter.split(df, groups=df[group_col]))
        train_val = df.iloc[train_val_idx].copy()
        test = df.iloc[test_idx].copy()

        relative_val_size = cfg["split"]["val_size"] / (1.0 - cfg["split"]["test_size"])
        val_splitter = GroupShuffleSplit(
            n_splits=1,
            test_size=relative_val_size,
            random_state=cfg["seed"],
        )
        train_idx, val_idx = next(
            val_splitter.split(train_val, groups=train_val[group_col])
        )
        train = train_val.iloc[train_idx].copy()
        val = train_val.iloc[val_idx].copy()
        return train, val, test

    split_cfg = cfg["split"]
    seed = cfg["seed"]
    stratify = df[label_col] if split_cfg.get("stratify", True) else None
    train_val, test = train_test_split(
        df,
        test_size=split_cfg["test_size"],
        random_state=seed,
        stratify=stratify,
    )

    relative_val_size = split_cfg["val_size"] / (1.0 - split_cfg["test_size"])
    stratify_train_val = train_val[label_col] if split_cfg.get("stratify", True) else None
    train, val = train_test_split(
        train_val,
        test_size=relative_val_size,
        random_state=seed,
        stratify=stratify_train_val,
    )
    return train.copy(), val.copy(), test.copy()


def make_pipeline(cfg: dict) -> Pipeline:
    features = cfg["features"]
    model_cfg = cfg["model"]

    word_vectorizer = TfidfVectorizer(
        analyzer="word",
        ngram_range=tuple(features["word_ngram_range"]),
        max_features=features["max_word_features"],
        min_df=features["min_df"],
        max_df=features["max_df"],
        lowercase=features["lowercase"],
        sublinear_tf=True,
    )
    char_vectorizer = TfidfVectorizer(
        analyzer="char",
        ngram_range=tuple(features["char_ngram_range"]),
        max_features=features["max_char_features"],
        min_df=features["min_df"],
        max_df=features["max_df"],
        lowercase=features["lowercase"],
        sublinear_tf=True,
    )
    vectorizer = ColumnTransformer(
        transformers=[
            ("word", word_vectorizer, "text"),
            ("char", char_vectorizer, "text"),
        ],
        remainder="drop",
    )
    classifier = LogisticRegression(
        C=model_cfg["C"],
        max_iter=model_cfg["max_iter"],
        class_weight=model_cfg["class_weight"],
        n_jobs=model_cfg["n_jobs"],
        solver="saga",
        random_state=cfg["seed"],
    )
    return Pipeline(
        steps=[
            ("features", vectorizer),
            ("classifier", classifier),
        ]
    )


def expected_calibration_error(y_true: np.ndarray, y_score: np.ndarray, bins: int = 10) -> float:
    edges = np.linspace(0.0, 1.0, bins + 1)
    ece = 0.0
    for low, high in zip(edges[:-1], edges[1:]):
        if high == 1.0:
            mask = (y_score >= low) & (y_score <= high)
        else:
            mask = (y_score >= low) & (y_score < high)
        if not np.any(mask):
            continue
        confidence = float(np.mean(y_score[mask]))
        accuracy = float(np.mean(y_true[mask]))
        ece += float(np.mean(mask)) * abs(accuracy - confidence)
    return ece


def metrics_at_threshold(
    y_true: np.ndarray,
    y_score: np.ndarray,
    threshold: float,
) -> dict:
    y_pred = (y_score >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    fpr = fp / (fp + tn) if (fp + tn) else 0.0
    fnr = fn / (fn + tp) if (fn + tp) else 0.0
    return {
        "threshold": float(threshold),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "fpr": float(fpr),
        "fnr": float(fnr),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
    }


def rank_metrics(y_true: np.ndarray, y_score: np.ndarray) -> dict:
    result = {
        "roc_auc": None,
        "pr_auc": None,
        "ece_10_bins": expected_calibration_error(y_true, y_score, bins=10),
    }
    if len(np.unique(y_true)) == 2:
        result["roc_auc"] = float(roc_auc_score(y_true, y_score))
        result["pr_auc"] = float(average_precision_score(y_true, y_score))
    return result


def choose_threshold_for_fpr(
    y_true: np.ndarray,
    y_score: np.ndarray,
    target_fpr: float,
) -> dict:
    candidates = np.unique(np.concatenate(([1.000001], y_score, [0.0])))
    best = None
    for threshold in sorted(candidates, reverse=True):
        item = metrics_at_threshold(y_true, y_score, threshold)
        if item["fpr"] <= target_fpr:
            if best is None or item["recall"] > best["recall"]:
                best = item
    if best is None:
        best = metrics_at_threshold(y_true, y_score, 1.000001)
    best["target_fpr"] = float(target_fpr)
    return best


def evaluate_frame(
    df: pd.DataFrame,
    text_col: str,
    label_col: str,
    pipeline: Pipeline,
    threshold: float,
) -> tuple[dict, pd.DataFrame]:
    scores = pipeline.predict_proba(df[[text_col]].rename(columns={text_col: "text"}))[:, 1]
    y_true = df[label_col].astype(int).to_numpy()
    metrics = metrics_at_threshold(y_true, scores, threshold)
    metrics.update(rank_metrics(y_true, scores))
    predictions = df.copy()
    predictions["score_ai"] = scores
    predictions["prediction"] = (scores >= threshold).astype(int)
    return metrics, predictions


def label_counts(frame: pd.DataFrame, label_col: str) -> dict:
    counts = frame[label_col].value_counts().sort_index().to_dict()
    return {str(int(label)): int(count) for label, count in counts.items()}


def main() -> None:
    parser = argparse.ArgumentParser(description="Train TF-IDF + Logistic Regression baseline.")
    parser.add_argument("--config", default="configs/baseline_tfidf_logreg.json", type=Path)
    args = parser.parse_args()

    cfg = load_config(args.config)
    dataset_cfg = cfg["dataset"]
    data_path = Path(dataset_cfg["path"])
    text_col = dataset_cfg["text_column"]
    label_col = dataset_cfg["label_column"]

    df = pd.read_csv(data_path)
    ensure_columns(df, [text_col, label_col])
    df = df.dropna(subset=[text_col, label_col]).copy()
    df[label_col] = df[label_col].astype(int)

    train, val, test = split_dataset(df, cfg)
    pipeline = make_pipeline(cfg)
    pipeline.fit(train[[text_col]].rename(columns={text_col: "text"}), train[label_col])

    val_scores = pipeline.predict_proba(val[[text_col]].rename(columns={text_col: "text"}))[:, 1]
    val_true = val[label_col].astype(int).to_numpy()
    threshold_rows = [choose_threshold_for_fpr(val_true, val_scores, target) for target in cfg["thresholds"]["target_fpr"]]
    threshold_rows.append({"target_fpr": "default_0.5", **metrics_at_threshold(val_true, val_scores, 0.5)})
    thresholds = pd.DataFrame(threshold_rows)

    chosen_threshold = float(thresholds.loc[thresholds["target_fpr"].eq(0.03), "threshold"].iloc[0])
    val_metrics, val_predictions = evaluate_frame(val, text_col, label_col, pipeline, chosen_threshold)
    test_metrics, test_predictions = evaluate_frame(test, text_col, label_col, pipeline, chosen_threshold)

    metrics = {
        "run_name": cfg["run_name"],
        "seed": cfg["seed"],
        "chosen_threshold_source": "validation target_fpr=0.03",
        "chosen_threshold": chosen_threshold,
        "rows": {
            "train": int(len(train)),
            "validation": int(len(val)),
            "test": int(len(test)),
        },
        "label_counts": {
            "train": label_counts(train, label_col),
            "validation": label_counts(val, label_col),
            "test": label_counts(test, label_col),
        },
        "validation": val_metrics,
        "test": test_metrics,
    }

    attack_col = dataset_cfg.get("attack_column")
    if attack_col and attack_col in test_predictions.columns:
        by_attack = {}
        for attack, part in test_predictions.groupby(attack_col):
            if len(part[label_col].unique()) < 2:
                continue
            attack_metrics, _ = evaluate_frame(part, text_col, label_col, pipeline, chosen_threshold)
            by_attack[str(attack)] = attack_metrics
        metrics["test_by_attack"] = by_attack

    run_dir = Path(cfg["output_dir"]) / cfg["run_name"]
    run_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(args.config, run_dir / "config.json")
    joblib.dump(pipeline, run_dir / "model.joblib")
    thresholds.to_csv(run_dir / "thresholds.csv", index=False)
    val_predictions.to_csv(run_dir / "predictions_validation.csv", index=False)
    test_predictions.to_csv(run_dir / "predictions_test.csv", index=False)
    with (run_dir / "metrics.json").open("w", encoding="utf-8") as fh:
        json.dump(metrics, fh, ensure_ascii=False, indent=2)

    print(f"Saved run artifacts to {run_dir}")
    print(json.dumps({"chosen_threshold": chosen_threshold, "test": test_metrics}, indent=2))


if __name__ == "__main__":
    main()
