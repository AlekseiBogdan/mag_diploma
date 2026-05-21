import argparse
import json
import os
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import auc, confusion_matrix, precision_recall_curve, roc_curve


def configure_matplotlib(output_dir: Path):
    os.environ.setdefault("MPLCONFIGDIR", str(output_dir / ".mplconfig"))
    os.environ.setdefault("XDG_CACHE_HOME", str(output_dir / ".cache"))
    (output_dir / ".mplconfig").mkdir(parents=True, exist_ok=True)
    (output_dir / ".cache").mkdir(parents=True, exist_ok=True)
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "figure.dpi": 140,
            "savefig.dpi": 180,
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.labelsize": 10,
            "legend.fontsize": 9,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
        }
    )
    return plt


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def load_model_frames(models: list[dict[str, str]]) -> list[dict[str, Any]]:
    frames = []
    for model in models:
        predictions = pd.read_csv(model["predictions_test"])
        metrics = load_json(Path(model["metrics"]))
        frames.append({**model, "predictions": predictions, "metrics": metrics})
    return frames


def save_roc_curve(model_frames: list[dict[str, Any]], output_dir: Path, plt) -> None:
    fig, ax = plt.subplots(figsize=(6.4, 4.8))
    for item in model_frames:
        df = item["predictions"]
        fpr, tpr, _ = roc_curve(df["label"].astype(int), df["score_ai"])
        roc_auc = auc(fpr, tpr)
        ax.plot(fpr, tpr, linewidth=2, label=f"{item['label']} (AUC={roc_auc:.3f})")

    ax.plot([0, 1], [0, 1], linestyle="--", color="#8c8c8c", linewidth=1)
    ax.set_title("ROC Curve on GEDE Test")
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.grid(alpha=0.25)
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(output_dir / "gede_roc_curve.png")
    plt.close(fig)


def save_pr_curve(model_frames: list[dict[str, Any]], output_dir: Path, plt) -> None:
    fig, ax = plt.subplots(figsize=(6.4, 4.8))
    for item in model_frames:
        df = item["predictions"]
        precision, recall, _ = precision_recall_curve(df["label"].astype(int), df["score_ai"])
        pr_auc = auc(recall, precision)
        ax.plot(recall, precision, linewidth=2, label=f"{item['label']} (AUC={pr_auc:.3f})")

    ax.set_title("Precision-Recall Curve on GEDE Test")
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.02)
    ax.grid(alpha=0.25)
    ax.legend(loc="lower left")
    fig.tight_layout()
    fig.savefig(output_dir / "gede_pr_curve.png")
    plt.close(fig)


def save_score_distributions(model_frames: list[dict[str, Any]], output_dir: Path, plt) -> None:
    for item in model_frames:
        df = item["predictions"]
        threshold = item["metrics"]["chosen_threshold"]
        fig, ax = plt.subplots(figsize=(6.4, 4.8))
        human_scores = df.loc[df["label"].astype(int).eq(0), "score_ai"]
        ai_scores = df.loc[df["label"].astype(int).eq(1), "score_ai"]
        bins = np.linspace(0, 1, 31)

        ax.hist(human_scores, bins=bins, alpha=0.68, label="Human / acceptable", color="#4c78a8")
        ax.hist(ai_scores, bins=bins, alpha=0.58, label="AI / unacceptable", color="#f58518")
        ax.axvline(threshold, color="#222222", linestyle="--", linewidth=1.6, label=f"Threshold={threshold:.3f}")
        ax.set_title(f"Score Distribution: {item['label']}")
        ax.set_xlabel("AI score")
        ax.set_ylabel("Documents")
        ax.set_xlim(0, 1)
        ax.grid(axis="y", alpha=0.25)
        ax.legend()
        fig.tight_layout()
        fig.savefig(output_dir / f"{item['run_id']}_score_distribution.png")
        plt.close(fig)


def save_confusion_matrices(model_frames: list[dict[str, Any]], output_dir: Path, plt) -> None:
    for item in model_frames:
        df = item["predictions"]
        matrix = confusion_matrix(df["label"].astype(int), df["prediction"].astype(int), labels=[0, 1])
        fig, ax = plt.subplots(figsize=(4.8, 4.4))
        image = ax.imshow(matrix, cmap="Blues")
        ax.set_title(f"Confusion Matrix: {item['label']}")
        ax.set_xlabel("Predicted label")
        ax.set_ylabel("True label")
        ax.set_xticks([0, 1], ["Human", "AI"])
        ax.set_yticks([0, 1], ["Human", "AI"])

        max_value = matrix.max()
        for row in range(matrix.shape[0]):
            for col in range(matrix.shape[1]):
                color = "white" if matrix[row, col] > max_value / 2 else "#222222"
                ax.text(col, row, str(matrix[row, col]), ha="center", va="center", color=color, fontsize=12)

        fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04)
        fig.tight_layout()
        fig.savefig(output_dir / f"{item['run_id']}_confusion_matrix.png")
        plt.close(fig)


def save_reliability_diagram(model_frames: list[dict[str, Any]], output_dir: Path, plt, bins: int = 10) -> None:
    fig, ax = plt.subplots(figsize=(6.4, 4.8))
    edges = np.linspace(0.0, 1.0, bins + 1)

    for item in model_frames:
        df = item["predictions"]
        y_true = df["label"].astype(int).to_numpy()
        y_score = df["score_ai"].to_numpy()
        mean_scores = []
        empirical_rates = []
        for low, high in zip(edges[:-1], edges[1:]):
            if high == 1.0:
                mask = (y_score >= low) & (y_score <= high)
            else:
                mask = (y_score >= low) & (y_score < high)
            if not np.any(mask):
                continue
            mean_scores.append(float(y_score[mask].mean()))
            empirical_rates.append(float(y_true[mask].mean()))

        ece = item["metrics"]["test"].get("ece_10_bins")
        suffix = f", ECE={ece:.3f}" if ece is not None else ""
        ax.plot(
            mean_scores,
            empirical_rates,
            marker="o",
            linewidth=2,
            label=f"{item['label']}{suffix}",
        )

    ax.plot([0, 1], [0, 1], linestyle="--", color="#8c8c8c", linewidth=1, label="Perfect calibration")
    ax.set_title("Reliability Diagram on GEDE Test")
    ax.set_xlabel("Mean predicted AI score")
    ax.set_ylabel("Empirical AI rate")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.grid(alpha=0.25)
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(output_dir / "gede_reliability_diagram.png")
    plt.close(fig)


def save_robustness_bars(robustness_path: Path, output_dir: Path, plt) -> None:
    if not robustness_path.exists():
        return

    df = pd.read_csv(robustness_path)
    df = df[df["run_id"].isin(["tfidf_attacked_raw", "embedding_attacked_raw"])].copy()
    if df.empty:
        return

    attacks = ["clean", "paragraph_shuffle", "punctuation_noise", "spelling_noise", "unicode_whitespace_noise"]
    df["attack"] = pd.Categorical(df["attack"], categories=attacks, ordered=True)
    df = df.sort_values(["attack", "run_id"])

    x = np.arange(len(attacks))
    width = 0.36
    fig, ax = plt.subplots(figsize=(8.2, 4.8))
    labels = {
        "tfidf_attacked_raw": "TF-IDF + LogReg",
        "embedding_attacked_raw": "Embeddings + LogReg",
    }
    colors = {
        "tfidf_attacked_raw": "#4c78a8",
        "embedding_attacked_raw": "#54a24b",
    }

    for offset, run_id in [(-width / 2, "tfidf_attacked_raw"), (width / 2, "embedding_attacked_raw")]:
        part = df[df["run_id"].eq(run_id)].set_index("attack").reindex(attacks)
        ax.bar(x + offset, part["f1"].to_numpy(), width=width, label=labels[run_id], color=colors[run_id])

    ax.set_title("F1 by Attack on GEDE Test")
    ax.set_xlabel("Attack")
    ax.set_ylabel("F1")
    ax.set_ylim(0, 1.02)
    ax.set_xticks(x, attacks, rotation=20, ha="right")
    ax.grid(axis="y", alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "gede_robustness_f1_by_attack.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.2, 4.8))
    for offset, run_id in [(-width / 2, "tfidf_attacked_raw"), (width / 2, "embedding_attacked_raw")]:
        part = df[df["run_id"].eq(run_id)].set_index("attack").reindex(attacks)
        ax.bar(x + offset, part["recall"].to_numpy(), width=width, label=labels[run_id], color=colors[run_id])

    ax.set_title("Recall by Attack on GEDE Test")
    ax.set_xlabel("Attack")
    ax.set_ylabel("Recall")
    ax.set_ylim(0, 1.02)
    ax.set_xticks(x, attacks, rotation=20, ha="right")
    ax.grid(axis="y", alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "gede_robustness_recall_by_attack.png")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build report figures from experiment artifacts.")
    parser.add_argument("--config", default="configs/make_figures_gede.json", type=Path)
    args = parser.parse_args()

    cfg = load_json(args.config)
    output_dir = Path(cfg.get("output_dir", "reports/figures"))
    output_dir.mkdir(parents=True, exist_ok=True)
    plt = configure_matplotlib(output_dir)
    model_frames = load_model_frames(cfg["models"])

    save_roc_curve(model_frames, output_dir, plt)
    save_pr_curve(model_frames, output_dir, plt)
    save_score_distributions(model_frames, output_dir, plt)
    save_confusion_matrices(model_frames, output_dir, plt)
    save_reliability_diagram(model_frames, output_dir, plt)
    save_robustness_bars(Path(cfg["robustness_table"]), output_dir, plt)

    outputs = sorted(path.name for path in output_dir.glob("*.png"))
    print("Saved figures:")
    for item in outputs:
        print(f"- {output_dir / item}")


if __name__ == "__main__":
    main()
