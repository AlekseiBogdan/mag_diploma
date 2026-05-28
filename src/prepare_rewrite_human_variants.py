import argparse
from pathlib import Path

import pandas as pd


REWRITE_LEVEL = "Rewrite-Human"


def build_rewrite_human_variants(
    input_path: Path,
    rewrite_positive_output: Path,
    no_rewrite_output: Path,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(input_path)
    missing = [col for col in ["contribution_level", "label"] if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}. Available: {list(df.columns)}")

    rewrite_positive = df.copy()
    rewrite_positive.loc[
        rewrite_positive["contribution_level"].eq(REWRITE_LEVEL),
        "label",
    ] = 1

    no_rewrite = df[~df["contribution_level"].eq(REWRITE_LEVEL)].copy().reset_index(drop=True)

    rewrite_positive_output.parent.mkdir(parents=True, exist_ok=True)
    no_rewrite_output.parent.mkdir(parents=True, exist_ok=True)
    rewrite_positive.to_csv(rewrite_positive_output, index=False)
    no_rewrite.to_csv(no_rewrite_output, index=False)

    return rewrite_positive, no_rewrite


def label_counts(df: pd.DataFrame) -> dict[int, int]:
    return {int(label): int(count) for label, count in df["label"].value_counts().sort_index().items()}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create Rewrite-Human sensitivity datasets from prepared GEDE binary CSV."
    )
    parser.add_argument(
        "--input",
        default="data/processed/gede_binary.csv",
        type=Path,
        help="Prepared GEDE binary CSV from src.prepare_gede.",
    )
    parser.add_argument(
        "--rewrite-positive-output",
        default="data/processed/gede_binary_rewrite_positive.csv",
        type=Path,
        help="Output CSV where Rewrite-Human is relabeled as positive.",
    )
    parser.add_argument(
        "--no-rewrite-output",
        default="data/processed/gede_binary_no_rewrite_human.csv",
        type=Path,
        help="Output CSV where Rewrite-Human rows are excluded.",
    )
    args = parser.parse_args()

    rewrite_positive, no_rewrite = build_rewrite_human_variants(
        input_path=args.input,
        rewrite_positive_output=args.rewrite_positive_output,
        no_rewrite_output=args.no_rewrite_output,
    )

    print(f"Saved {len(rewrite_positive)} rows to {args.rewrite_positive_output}")
    print(f"Label counts: {label_counts(rewrite_positive)}")
    print(f"Saved {len(no_rewrite)} rows to {args.no_rewrite_output}")
    print(f"Label counts: {label_counts(no_rewrite)}")


if __name__ == "__main__":
    main()
