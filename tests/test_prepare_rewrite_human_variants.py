import pandas as pd

from src.prepare_rewrite_human_variants import build_rewrite_human_variants


def test_build_rewrite_human_variants(tmp_path) -> None:
    input_path = tmp_path / "gede_binary.csv"
    rewrite_positive_path = tmp_path / "gede_binary_rewrite_positive.csv"
    no_rewrite_path = tmp_path / "gede_binary_no_rewrite_human.csv"

    source = pd.DataFrame(
        {
            "text": ["human", "improved", "rewritten", "generated"],
            "label": [0, 0, 0, 1],
            "contribution_level": ["Human", "Improved-Human", "Rewrite-Human", "Task"],
            "meta_id": ["1", "2", "3", "4"],
        }
    )
    source.to_csv(input_path, index=False)

    rewrite_positive, no_rewrite = build_rewrite_human_variants(
        input_path=input_path,
        rewrite_positive_output=rewrite_positive_path,
        no_rewrite_output=no_rewrite_path,
    )

    assert rewrite_positive["label"].tolist() == [0, 0, 1, 1]
    assert rewrite_positive["contribution_level"].tolist() == source["contribution_level"].tolist()
    assert no_rewrite["contribution_level"].tolist() == ["Human", "Improved-Human", "Task"]
    assert no_rewrite["label"].tolist() == [0, 0, 1]

    saved_rewrite_positive = pd.read_csv(rewrite_positive_path)
    saved_no_rewrite = pd.read_csv(no_rewrite_path)
    assert saved_rewrite_positive.equals(rewrite_positive)
    assert saved_no_rewrite.equals(no_rewrite)
