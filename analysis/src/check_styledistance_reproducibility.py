"""Check whether StyleDistance results are stable across encoding batch sizes."""
from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import pearsonr
from sklearn.metrics.pairwise import cosine_distances

import config
from classify import cluster_ari, loo_1nn_accuracy
from corpus import load_documents
from embedding_distances import load_embeddings


def _lower_triangle(matrix: np.ndarray) -> np.ndarray:
    i, j = np.tril_indices_from(matrix, k=-1)
    return matrix[i, j]


def main() -> None:
    import torch
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(
        config.STYLEDISTANCE_MODEL,
        revision=config.STYLEDISTANCE_REVISION,
        device="cuda" if torch.cuda.is_available() else "cpu",
    )

    rows: list[dict] = []
    distance_sets: dict[tuple[str, int], np.ndarray] = {}
    for scenario in config.ALL_SCENARIOS:
        docs = load_documents(scenario)
        texts = [doc.text() for doc in docs]
        groups = [doc.group for doc in docs]

        saved = load_embeddings(scenario, "styledistance", source="output")
        distance_sets[(scenario, 16)] = cosine_distances(saved.to_numpy(float))

        for batch_size in (1, 32):
            vectors = model.encode(
                texts,
                batch_size=batch_size,
                show_progress_bar=False,
                convert_to_numpy=True,
                normalize_embeddings=False,
            )
            dist = cosine_distances(np.asarray(vectors, dtype=np.float64))
            distance_sets[(scenario, batch_size)] = dist
            rows.append(
                {
                    "scenario": scenario,
                    "batch_size": batch_size,
                    "acc_1nn_loo": loo_1nn_accuracy(dist, groups),
                    "ari_k3": cluster_ari(dist, groups),
                }
            )

        saved_dist = distance_sets[(scenario, 16)]
        rows.append(
            {
                "scenario": scenario,
                "batch_size": 16,
                "acc_1nn_loo": loo_1nn_accuracy(saved_dist, groups),
                "ari_k3": cluster_ari(saved_dist, groups),
            }
        )

    metrics = pd.DataFrame(rows).sort_values(["scenario", "batch_size"])
    comparisons: list[dict] = []
    for scenario in config.ALL_SCENARIOS:
        for a, b in combinations((1, 16, 32), 2):
            da = _lower_triangle(distance_sets[(scenario, a)])
            db = _lower_triangle(distance_sets[(scenario, b)])
            comparisons.append(
                {
                    "scenario": scenario,
                    "batch_size_a": a,
                    "batch_size_b": b,
                    "distance_pearson_r": float(pearsonr(da, db).statistic),
                    "max_abs_distance_difference": float(np.max(np.abs(da - db))),
                }
            )

    comparisons_df = pd.DataFrame(comparisons)
    metrics_path = config.OUTPUT_DIR / "styledistance_batch_size_metrics.csv"
    comparisons_path = config.OUTPUT_DIR / "styledistance_batch_size_distance_checks.csv"
    metrics.to_csv(metrics_path, index=False)
    comparisons_df.to_csv(comparisons_path, index=False)
    print(metrics.to_string(index=False))
    print()
    print(comparisons_df.to_string(index=False))
    print(f"Wrote {metrics_path}")
    print(f"Wrote {comparisons_path}")


if __name__ == "__main__":
    main()
