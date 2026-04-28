import argparse
import sqlite3
import unicodedata
import zipfile
from pathlib import Path

import pandas as pd


ZERO_WIDTH_CHARS = {"\u200b", "\u200c", "\u200d", "\ufeff"}

LEVEL_MAP = {
    "human": "Human",
    "improve-human": "Improved-Human",
    "rewrite-human": "Rewrite-Human",
    "summary": "Summary",
    "task+summary": "Task+Summary",
    "task+resource": "Task+Resource",
    "task": "Task",
}

NEGATIVE_LEVELS = {"Human", "Improved-Human", "Rewrite-Human"}
POSITIVE_LEVELS = {"Summary", "Task+Summary", "Task+Resource", "Task", "Rewrite-LLM", "Humanize"}

ATTACK_MAP = {
    "Human": "clean",
    "Improved-Human": "llm_improve_human",
    "Rewrite-Human": "llm_rewrite_human",
    "Summary": "summary_generation",
    "Task+Summary": "task_summary_generation",
    "Task+Resource": "task_resource_generation",
    "Task": "task_generation",
    "Rewrite-LLM": "rewrite_llm",
    "Humanize": "humanize_dipper",
}


def normalize_text(value: object) -> str:
    text = "" if pd.isna(value) else str(value)
    text = unicodedata.normalize("NFKC", text)
    for char in ZERO_WIDTH_CHARS:
        text = text.replace(char, "")
    return " ".join(text.split())


def extract_db(db_or_zip: Path, work_dir: Path) -> Path:
    if db_or_zip.suffix == ".zip":
        work_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(db_or_zip) as archive:
            archive.extractall(work_dir)
        return work_dir / "database.db"
    return db_or_zip


def canonical_level(raw_level: object) -> str:
    raw = "human" if pd.isna(raw_level) else str(raw_level)
    if raw.startswith("rewrite-") and raw != "rewrite-human":
        return "Rewrite-LLM"
    if raw.startswith("dipper-"):
        return "Humanize"
    return LEVEL_MAP.get(raw, raw)


def level_to_label(level: str) -> int:
    if level in NEGATIVE_LEVELS:
        return 0
    if level in POSITIVE_LEVELS:
        return 1
    raise ValueError(f"Unknown GEDE contribution level: {level}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare GEDE SQLite database for baseline experiments.")
    parser.add_argument(
        "--database",
        default="data/raw/gede_repo/database/database.db.zip",
        type=Path,
        help="Path to GEDE database.db or database.db.zip.",
    )
    parser.add_argument(
        "--output",
        default="data/processed/gede_binary.csv",
        type=Path,
        help="Output CSV path.",
    )
    parser.add_argument(
        "--work-dir",
        default="data/interim/gede",
        type=Path,
        help="Directory for extracting database.db when --database points to a zip.",
    )
    parser.add_argument(
        "--include-datasets",
        default="BAWE,persuade",
        help="Comma-separated GEDE dataset names. Use 'all' to include every non-empty dataset.",
    )
    parser.add_argument(
        "--drop-empty-text",
        action=argparse.BooleanOptionalAction,
        default=True,
    )
    args = parser.parse_args()

    db_path = extract_db(args.database, args.work_dir)
    if not db_path.exists():
        raise FileNotFoundError(db_path)

    query = """
    SELECT
        answers.id AS answer_id,
        answers.question_id,
        answers.answer,
        answers.rewrite_of,
        answers.is_human,
        datasets.name AS dataset,
        jobs.prompt_mode AS raw_contribution_level,
        jobs.model AS raw_generator
    FROM answers
    JOIN questions ON questions.id = answers.question_id
    JOIN datasets ON questions.dataset_id = datasets.id
    LEFT JOIN jobs ON answers.job_id = jobs.id
    """

    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql_query(query, conn)

    df["contribution_level"] = df["raw_contribution_level"].map(canonical_level)
    df["text"] = df["answer"].map(normalize_text)

    if args.include_datasets.strip().lower() != "all":
        include = {item.strip() for item in args.include_datasets.split(",") if item.strip()}
        df = df[df["dataset"].isin(include)].copy()

    if args.drop_empty_text:
        before = len(df)
        df = df[df["text"].str.len() > 0].copy()
        dropped = before - len(df)
    else:
        dropped = 0

    df["label"] = df["contribution_level"].map(level_to_label)
    df["source"] = "GEDE:" + df["dataset"].astype(str)
    df["generator"] = df["raw_generator"].fillna("human").astype(str)
    df["attack"] = df["contribution_level"].map(ATTACK_MAP)
    df["subset"] = ""
    df["meta_id"] = "gede_answer_" + df["answer_id"].astype(str)

    output = df[
        [
            "text",
            "label",
            "source",
            "generator",
            "attack",
            "subset",
            "meta_id",
            "question_id",
            "answer_id",
            "dataset",
            "contribution_level",
            "raw_contribution_level",
            "rewrite_of",
        ]
    ].copy()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(args.output, index=False)

    print(f"Saved {len(output)} rows to {args.output}")
    print(f"Dropped empty-text rows: {dropped}")
    print("Rows by label:")
    print(output["label"].value_counts().sort_index().to_string())
    print("Rows by dataset and contribution level:")
    print(
        output.groupby(["dataset", "contribution_level"])
        .size()
        .sort_index()
        .to_string()
    )


if __name__ == "__main__":
    main()
