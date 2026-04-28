from typing import Any

import numpy as np


def resolve_device(device: str) -> str:
    if device != "auto":
        return device

    try:
        import torch
    except ImportError:
        return "cpu"

    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def load_sentence_transformer(embedding_cfg: dict[str, Any]):
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise RuntimeError(
            "sentence-transformers is not installed. Install optional dependencies with "
            "`python3 -m pip install -r requirements-embedding.txt`."
        ) from exc

    device = resolve_device(embedding_cfg.get("device", "auto"))
    model = SentenceTransformer(embedding_cfg["model_name"], device=device)
    max_seq_length = embedding_cfg.get("max_seq_length")
    if max_seq_length:
        model.max_seq_length = int(max_seq_length)
    return model, device


def encode_texts(texts: list[str], model, embedding_cfg: dict[str, Any]) -> np.ndarray:
    return model.encode(
        texts,
        batch_size=int(embedding_cfg.get("batch_size", 32)),
        normalize_embeddings=bool(embedding_cfg.get("normalize_embeddings", True)),
        convert_to_numpy=True,
        show_progress_bar=bool(embedding_cfg.get("show_progress_bar", True)),
    )

