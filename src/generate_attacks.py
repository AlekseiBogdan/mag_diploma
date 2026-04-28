import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.attacks import ATTACKS, make_rng


def load_config(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def build_attacked_frame(cfg: dict[str, Any]) -> pd.DataFrame:
    input_path = Path(cfg["input_path"])
    text_col = cfg.get("text_column", "text")
    attack_col = cfg.get("attack_column", "attack")
    id_col = cfg.get("id_column", "meta_id")
    seed = int(cfg.get("seed", 42))
    include_clean = bool(cfg.get("include_clean", True))

    df = pd.read_csv(input_path)
    if text_col not in df.columns:
        raise ValueError(f"Missing text column {text_col!r}. Available: {list(df.columns)}")

    drop_columns = [col for col in cfg.get("drop_columns", []) if col in df.columns]
    if drop_columns:
        df = df.drop(columns=drop_columns)

    rows: list[pd.Series] = []
    for row_idx, row in df.iterrows():
        text = "" if pd.isna(row[text_col]) else str(row[text_col])
        base_id = str(row[id_col]) if id_col in df.columns else str(row_idx)
        base_attack = str(row[attack_col]) if attack_col in df.columns else "clean"

        if include_clean:
            clean = row.copy()
            clean["base_attack"] = base_attack
            clean["attack"] = "clean"
            clean["attack_params"] = "{}"
            clean["base_meta_id"] = base_id
            clean[id_col] = f"{base_id}::clean" if id_col in df.columns else f"{row_idx}::clean"
            rows.append(clean)

        for attack_idx, attack_cfg in enumerate(cfg["attacks"]):
            name = attack_cfg["name"]
            if name not in ATTACKS:
                raise ValueError(f"Unknown attack {name!r}. Available: {sorted(ATTACKS)}")

            params = {key: value for key, value in attack_cfg.items() if key != "name"}
            attack_seed = seed + row_idx * 997 + attack_idx * 101
            attacked = row.copy()
            attacked[text_col] = ATTACKS[name](text, make_rng(attack_seed), **params)
            attacked["base_attack"] = base_attack
            attacked["attack"] = name
            attacked["attack_params"] = json.dumps(params, ensure_ascii=False, sort_keys=True)
            attacked["base_meta_id"] = base_id
            attacked[id_col] = f"{base_id}::{name}" if id_col in df.columns else f"{row_idx}::{name}"
            rows.append(attacked)

    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate simple adversarial text perturbations.")
    parser.add_argument("--config", required=True, type=Path)
    args = parser.parse_args()

    cfg = load_config(args.config)
    output_path = Path(cfg["output_path"])
    output = build_attacked_frame(cfg)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(output_path, index=False)

    print(f"Saved {len(output)} rows to {output_path}")
    print("Rows by attack:")
    print(output["attack"].value_counts().sort_index().to_string())
    if "label" in output.columns:
        print("Rows by attack and label:")
        print(output.groupby(["attack", "label"]).size().sort_index().to_string())


if __name__ == "__main__":
    main()
