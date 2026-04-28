import argparse
import json
import shutil
from pathlib import Path

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression

from src.embedding_utils import encode_texts, load_sentence_transformer
from src.train_tfidf_logreg import (
    choose_threshold_for_fpr,
    ensure_columns,
    label_counts,
    metrics_at_threshold,
    rank_metrics,
    split_dataset,
)


def load_config(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def make_classifier(cfg: dict) -> LogisticRegression:
    model_cfg = cfg["model"]
    return LogisticRegression(
        C=model_cfg["C"],
        max_iter=model_cfg["max_iter"],
        class_weight=model_cfg["class_weight"],
        solver=model_cfg.get("solver", "lbfgs"),
        random_state=cfg["seed"],
    )


def evaluate_embeddings_frame(
    df: pd.DataFrame,
    embeddings,
    label_col: str,
    classifier: LogisticRegression,
    threshold: float,
) -> tuple[dict, pd.DataFrame]:
    scores = classifier.predict_proba(embeddings)[:, 1]
    y_true = df[label_col].astype(int).to_numpy()
    metrics = metrics_at_threshold(y_true, scores, threshold)
    metrics.update(rank_metrics(y_true, scores))
    predictions = df.copy()
    predictions["score_ai"] = scores
    predictions["prediction"] = (scores >= threshold).astype(int)
    return metrics, predictions


def main() -> None:
    parser = argparse.ArgumentParser(description="Train SentenceTransformer embeddings + Logistic Regression.")
    parser.add_argument("--config", default="configs/baseline_embedding_logreg_gede.json", type=Path)
    args = parser.parse_args()

    cfg = load_config(args.config)
    dataset_cfg = cfg["dataset"]
    text_col = dataset_cfg["text_column"]
    label_col = dataset_cfg["label_column"]

    df = pd.read_csv(dataset_cfg["path"])
    ensure_columns(df, [text_col, label_col])
    df = df.dropna(subset=[text_col, label_col]).copy()
    df[label_col] = df[label_col].astype(int)

    train, val, test = split_dataset(df, cfg)
    encoder, device = load_sentence_transformer(cfg["embedding"])

    train_embeddings = encode_texts(train[text_col].astype(str).tolist(), encoder, cfg["embedding"])
    val_embeddings = encode_texts(val[text_col].astype(str).tolist(), encoder, cfg["embedding"])
    test_embeddings = encode_texts(test[text_col].astype(str).tolist(), encoder, cfg["embedding"])

    classifier = make_classifier(cfg)
    classifier.fit(train_embeddings, train[label_col])

    val_scores = classifier.predict_proba(val_embeddings)[:, 1]
    val_true = val[label_col].astype(int).to_numpy()
    threshold_rows = [
        choose_threshold_for_fpr(val_true, val_scores, target)
        for target in cfg["thresholds"]["target_fpr"]
    ]
    threshold_rows.append({"target_fpr": "default_0.5", **metrics_at_threshold(val_true, val_scores, 0.5)})
    thresholds = pd.DataFrame(threshold_rows)

    chosen_threshold = float(thresholds.loc[thresholds["target_fpr"].eq(0.03), "threshold"].iloc[0])
    val_metrics, val_predictions = evaluate_embeddings_frame(
        val, val_embeddings, label_col, classifier, chosen_threshold
    )
    test_metrics, test_predictions = evaluate_embeddings_frame(
        test, test_embeddings, label_col, classifier, chosen_threshold
    )

    metrics = {
        "run_name": cfg["run_name"],
        "seed": cfg["seed"],
        "chosen_threshold_source": "validation target_fpr=0.03",
        "chosen_threshold": chosen_threshold,
        "embedding": {
            **cfg["embedding"],
            "resolved_device": device,
        },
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
            part_embeddings = test_embeddings[part.index.map(test.index.get_loc).to_numpy()]
            attack_metrics, _ = evaluate_embeddings_frame(
                part, part_embeddings, label_col, classifier, chosen_threshold
            )
            by_attack[str(attack)] = attack_metrics
        metrics["test_by_attack"] = by_attack

    run_dir = Path(cfg["output_dir"]) / cfg["run_name"]
    run_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(args.config, run_dir / "config.json")
    joblib.dump(classifier, run_dir / "model.joblib")
    thresholds.to_csv(run_dir / "thresholds.csv", index=False)
    val_predictions.to_csv(run_dir / "predictions_validation.csv", index=False)
    test_predictions.to_csv(run_dir / "predictions_test.csv", index=False)
    with (run_dir / "metrics.json").open("w", encoding="utf-8") as fh:
        json.dump(metrics, fh, ensure_ascii=False, indent=2)

    print(f"Saved run artifacts to {run_dir}")
    print(json.dumps({"chosen_threshold": chosen_threshold, "test": test_metrics}, indent=2))


if __name__ == "__main__":
    main()

