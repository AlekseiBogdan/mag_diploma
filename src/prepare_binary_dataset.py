import argparse
import json
import sqlite3
import unicodedata
from pathlib import Path

import pandas as pd


ZERO_WIDTH_CHARS = {
    "\u200b",
    "\u200c",
    "\u200d",
    "\ufeff",
}


def read_table(path: Path, sqlite_table: str | None) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path)
    if suffix in {".jsonl", ".ndjson"}:
        return pd.read_json(path, lines=True)
    if suffix == ".json":
        return pd.read_json(path)
    if suffix == ".parquet":
        return pd.read_parquet(path)
    if suffix in {".sqlite", ".db"}:
        with sqlite3.connect(path) as conn:
            tables = pd.read_sql_query(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name",
                conn,
            )["name"].tolist()
            if not tables:
                raise ValueError(f"No tables found in SQLite file: {path}")
            table = sqlite_table or (tables[0] if len(tables) == 1 else None)
            if table is None:
                raise ValueError(
                    "SQLite file has multiple tables. Pass --sqlite-table. "
                    f"Available tables: {tables}"
                )
            return pd.read_sql_query(f'SELECT * FROM "{table}"', conn)
    raise ValueError(f"Unsupported input format: {path.suffix}")


def split_values(raw: str | None) -> set[str]:
    if not raw:
        return set()
    return {item.strip() for item in raw.split(",") if item.strip()}


def normalize_text(value: object) -> str:
    text = "" if pd.isna(value) else str(value)
    text = unicodedata.normalize("NFKC", text)
    for char in ZERO_WIDTH_CHARS:
        text = text.replace(char, "")
    text = " ".join(text.split())
    return text


def build_labels(
    df: pd.DataFrame,
    label_column: str,
    positive_values: set[str],
    negative_values: set[str],
) -> pd.Series:
    if positive_values or negative_values:
        labels = []
        for value in df[label_column].astype(str):
            if value in positive_values:
                labels.append(1)
            elif value in negative_values:
                labels.append(0)
            else:
                labels.append(None)
        result = pd.Series(labels, index=df.index, dtype="Int64")
        unknown = sorted(df.loc[result.isna(), label_column].astype(str).unique().tolist())
        if unknown:
            raise ValueError(
                "Found label values not covered by --positive-values/--negative-values: "
                + json.dumps(unknown, ensure_ascii=False)
            )
        return result.astype(int)

    numeric = pd.to_numeric(df[label_column], errors="raise")
    unique = sorted(numeric.dropna().unique().tolist())
    if not set(unique).issubset({0, 1}):
        raise ValueError(
            f"Label column must contain only 0/1 without explicit mapping. Found: {unique}"
        )
    return numeric.astype(int)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert a local dataset file to the binary CSV format used by experiments."
    )
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--text-col", required=True)
    parser.add_argument("--label-col", required=True)
    parser.add_argument("--positive-values", default=None)
    parser.add_argument("--negative-values", default=None)
    parser.add_argument("--sqlite-table", default=None)
    parser.add_argument("--source", default=None)
    parser.add_argument("--generator-col", default=None)
    parser.add_argument("--attack-col", default=None)
    parser.add_argument("--subset-col", default=None)
    parser.add_argument("--id-col", default=None)
    parser.add_argument("--sample-per-class", type=int, default=None)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    df = read_table(args.input, args.sqlite_table)
    missing = [col for col in [args.text_col, args.label_col] if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}. Available: {list(df.columns)}")

    positive_values = split_values(args.positive_values)
    negative_values = split_values(args.negative_values)

    out = pd.DataFrame()
    out["text"] = df[args.text_col].map(normalize_text)
    out["label"] = build_labels(df, args.label_col, positive_values, negative_values)
    out["source"] = args.source or args.input.stem
    out["generator"] = df[args.generator_col].astype(str) if args.generator_col else ""
    out["attack"] = df[args.attack_col].astype(str) if args.attack_col else "clean"
    out["subset"] = df[args.subset_col].astype(str) if args.subset_col else ""
    out["meta_id"] = df[args.id_col].astype(str) if args.id_col else df.index.astype(str)

    out = out[out["text"].str.len() > 0].dropna(subset=["label"]).copy()

    if args.sample_per_class:
        out = (
            out.groupby("label", group_keys=False)
            .apply(
                lambda part: part.sample(
                    n=min(len(part), args.sample_per_class),
                    random_state=args.seed,
                )
            )
            .sample(frac=1.0, random_state=args.seed)
            .reset_index(drop=True)
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(args.output, index=False)
    counts = out["label"].value_counts().sort_index().to_dict()
    print(f"Saved {len(out)} rows to {args.output}")
    print(f"Label counts: {counts}")


if __name__ == "__main__":
    main()
