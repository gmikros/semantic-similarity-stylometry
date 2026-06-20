"""Document embeddings from the StyleDistance content-independent style model.

The implementation follows the model card's official SentenceTransformer usage.
Each benchmark document is encoded directly because all documents fit within the
model's 512-token maximum. The exact Hugging Face model revision is pinned in
``config.py`` for reproducibility.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import platform

import numpy as np
import pandas as pd

import config
from corpus import load_documents


def _corpus_digest(texts: list[str]) -> str:
    digest = hashlib.sha256()
    for text in texts:
        digest.update(text.encode("utf-8"))
        digest.update(b"\0")
    return digest.hexdigest()


def embed_scenario(scenario: str, model, batch_size: int = 16) -> tuple[pd.DataFrame, dict]:
    docs = load_documents(scenario)
    texts = [doc.text() for doc in docs]

    tokenized = model.tokenizer(
        texts,
        add_special_tokens=True,
        padding=False,
        truncation=False,
    )
    token_lengths = [len(ids) for ids in tokenized["input_ids"]]
    longest = max(token_lengths)
    if longest > config.STYLEDISTANCE_MAX_TOKENS:
        raise RuntimeError(
            f"Scenario {scenario} contains a {longest}-token document, exceeding "
            f"StyleDistance's {config.STYLEDISTANCE_MAX_TOKENS}-token maximum. "
            "Stop and pre-register a segmentation rule before continuing."
        )

    vectors = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=False,
    )
    vectors = np.asarray(vectors, dtype=np.float32)
    if vectors.shape != (len(docs), config.STYLEDISTANCE_DIM):
        raise RuntimeError(
            f"Expected {(len(docs), config.STYLEDISTANCE_DIM)}, got {vectors.shape}"
        )
    if not np.isfinite(vectors).all():
        raise RuntimeError(f"Non-finite StyleDistance values found in Scenario {scenario}")

    columns = [f"WE{i}" for i in range(1, config.STYLEDISTANCE_DIM + 1)]
    frame = pd.DataFrame(vectors, columns=columns)
    frame.insert(0, "Author", [doc.group_label for doc in docs])
    frame.insert(1, "doc_id", [doc.doc_id for doc in docs])

    metadata = {
        "scenario": scenario,
        "model": config.STYLEDISTANCE_MODEL,
        "revision": config.STYLEDISTANCE_REVISION,
        "embedding_dimension": config.STYLEDISTANCE_DIM,
        "max_sequence_length": int(model.max_seq_length),
        "batch_size": batch_size,
        "n_documents": len(docs),
        "token_length_min": min(token_lengths),
        "token_length_median": float(np.median(token_lengths)),
        "token_length_max": longest,
        "corpus_sha256": _corpus_digest(texts),
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(),
    }
    return frame, metadata


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenarios", nargs="*", default=list(config.ALL_SCENARIOS))
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--device", default=None, help="Defaults to CUDA when available")
    args = parser.parse_args()

    import sentence_transformers
    import torch
    import transformers
    from sentence_transformers import SentenceTransformer

    device = args.device or ("cuda" if torch.cuda.is_available() else "cpu")
    model = SentenceTransformer(
        config.STYLEDISTANCE_MODEL,
        revision=config.STYLEDISTANCE_REVISION,
        device=device,
    )
    if model.get_sentence_embedding_dimension() != config.STYLEDISTANCE_DIM:
        raise RuntimeError(
            "Unexpected StyleDistance embedding dimension: "
            f"{model.get_sentence_embedding_dimension()}"
        )
    if model.max_seq_length != config.STYLEDISTANCE_MAX_TOKENS:
        raise RuntimeError(
            f"Unexpected maximum sequence length: {model.max_seq_length}"
        )

    config.OUTPUT_DIR.mkdir(exist_ok=True)
    run_metadata = {
        "model": config.STYLEDISTANCE_MODEL,
        "revision": config.STYLEDISTANCE_REVISION,
        "device": device,
        "gpu": torch.cuda.get_device_name(0) if device.startswith("cuda") else None,
        "torch": torch.__version__,
        "transformers": transformers.__version__,
        "sentence_transformers": sentence_transformers.__version__,
        "scenarios": [],
    }

    for scenario in args.scenarios:
        frame, metadata = embed_scenario(scenario, model, batch_size=args.batch_size)
        out = config.OUTPUT_DIR / f"Sc{scenario}_StyleDistance_embeddings.csv"
        frame.to_csv(out, index=False)
        run_metadata["scenarios"].append(metadata)
        print(f"Wrote {out} ({len(frame)} documents x {config.STYLEDISTANCE_DIM} dimensions)")

    provenance = config.OUTPUT_DIR / "styledistance_provenance.json"
    provenance.write_text(json.dumps(run_metadata, indent=2), encoding="utf-8")
    print(f"Wrote {provenance}")


if __name__ == "__main__":
    main()
