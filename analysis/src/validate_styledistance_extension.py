"""Validate StyleDistance embeddings, distance matrices, and result alignment."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import config
from corpus import load_documents
from embedding_distances import cosine_distance_matrix, load_embeddings


def validate_scenario(scenario: str) -> dict:
    docs = load_documents(scenario)
    expected_ids = [doc.doc_id for doc in docs]
    texts = [doc.text() for doc in docs]
    emb = load_embeddings(scenario, "styledistance", source="output")

    issues: list[str] = []
    if emb.shape != (60, config.STYLEDISTANCE_DIM):
        issues.append(f"embedding shape is {emb.shape}, expected (60, 768)")
    if emb.index.tolist() != expected_ids:
        issues.append("document ids or row order do not match the corpus loader")
    values = emb.to_numpy(float)
    if not np.isfinite(values).all():
        issues.append("embedding matrix contains non-finite values")
    if np.any(np.linalg.norm(values, axis=1) == 0):
        issues.append("embedding matrix contains a zero vector")

    distances = cosine_distance_matrix(emb).to_numpy(float)
    if not np.allclose(distances, distances.T, atol=1e-10):
        issues.append("distance matrix is not symmetric")
    if not np.allclose(np.diag(distances), 0.0, atol=1e-10):
        issues.append("distance matrix diagonal is not zero")
    if not np.isfinite(distances).all():
        issues.append("distance matrix contains non-finite values")
    if distances.min() < -1e-8 or distances.max() > 2.0 + 1e-8:
        issues.append("cosine distances fall outside the expected [0, 2] range")

    duplicate_text_distances = [
        distances[i, j]
        for i in range(len(texts))
        for j in range(i + 1, len(texts))
        if texts[i] == texts[j]
    ]
    max_duplicate_text_distance = (
        float(max(duplicate_text_distances)) if duplicate_text_distances else 0.0
    )
    if max_duplicate_text_distance > 1e-10:
        issues.append(
            "identical source texts produce materially different embeddings "
            f"(maximum cosine distance {max_duplicate_text_distance:.3e})"
        )

    return {
        "scenario": scenario,
        "n_documents": len(emb),
        "dimensions": emb.shape[1],
        "unique_source_texts": len(set(texts)),
        "max_duplicate_text_distance": max_duplicate_text_distance,
        "distance_min": float(distances.min()),
        "distance_max": float(distances.max()),
        "symmetric": bool(np.allclose(distances, distances.T, atol=1e-10)),
        "diagonal_zero": bool(np.allclose(np.diag(distances), 0.0, atol=1e-10)),
        "status": "PASS" if not issues else "FAIL",
        "issues": issues,
    }


def main() -> None:
    reports = [validate_scenario(scenario) for scenario in config.ALL_SCENARIOS]
    out_json = config.OUTPUT_DIR / "styledistance_validation.json"
    out_csv = config.OUTPUT_DIR / "styledistance_validation.csv"
    out_json.write_text(json.dumps(reports, indent=2), encoding="utf-8")
    pd.DataFrame(
        [{key: value for key, value in report.items() if key != "issues"} for report in reports]
    ).to_csv(out_csv, index=False)

    for report in reports:
        print(
            f"Scenario {report['scenario']}: {report['status']} - "
            f"{report['n_documents']} documents, {report['dimensions']} dimensions, "
            f"{report['unique_source_texts']} unique source texts"
        )
        for issue in report["issues"]:
            print(f"  {issue}")
    if any(report["status"] != "PASS" for report in reports):
        raise SystemExit("StyleDistance validation failed")
    print(f"Wrote {out_json}")
    print(f"Wrote {out_csv}")


if __name__ == "__main__":
    main()
