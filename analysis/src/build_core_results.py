"""Build the core statistical intermediates used by the manuscript."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
import math

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.stats import binomtest
from statsmodels.stats.contingency_tables import mcnemar

import config
from classify import _delta_matrix, _embedding_matrix, cluster_ari, loo_1nn_accuracy
from corpus import load_documents


PKG = config.ANALYSIS_DIR / "results" / "core"
TABLES = PKG / "tables"
FIGS = PKG / "figures"


@dataclass(frozen=True)
class MethodData:
    dist: np.ndarray
    groups: list[str]
    labels: list[str]


def _ensure_dirs() -> None:
    for p in (TABLES, FIGS):
        p.mkdir(parents=True, exist_ok=True)


def _scenario_docs(scn: str):
    docs = load_documents(scn)
    texts = [d.text() for d in docs]
    vocab = set()
    for t in texts:
        vocab.update(t.lower().split())
    unique_texts = len({t.strip() for t in texts})
    return {
        "scenario": scn,
        "n_docs": len(docs),
        "n_unique_texts": unique_texts,
        "total_words": sum(len(t.split()) for t in texts),
        "vocab_size": len(vocab),
        "is_identical_control": unique_texts <= 3,
    }


def _label_index(groups: list[str]) -> list[str]:
    counts = {"A": 0, "B": 0, "C": 0}
    labels: list[str] = []
    for g in groups:
        counts[g] += 1
        labels.append(f"{g}_{counts[g]}")
    return labels


def _load_method_data(scn: str) -> dict[str, MethodData]:
    data: dict[str, MethodData] = {}

    d_dist, d_groups = _delta_matrix(scn)
    if d_dist is not None:
        data["delta"] = MethodData(d_dist, d_groups, _label_index(d_groups))

    o_dist, o_groups = _embedding_matrix(scn, "openai")
    if o_dist is not None:
        data["openai"] = MethodData(o_dist, o_groups, _label_index(o_groups))

    s_dist, s_groups = _embedding_matrix(scn, "spacy")
    if s_dist is not None:
        data["spacy"] = MethodData(s_dist, s_groups, _label_index(s_groups))

    sd_dist, sd_groups = _embedding_matrix(scn, "styledistance")
    if sd_dist is not None:
        data["styledistance"] = MethodData(sd_dist, sd_groups, _label_index(sd_groups))

    return data


def _loo_correctness(dist: np.ndarray, groups: list[str]) -> np.ndarray:
    d = dist.copy()
    np.fill_diagonal(d, np.inf)
    nn = np.argmin(d, axis=1)
    return np.array([groups[i] == groups[nn[i]] for i in range(len(groups))], dtype=int)


def _bootstrap_ci_diff(a: np.ndarray, b: np.ndarray, n_boot: int = 20000, seed: int = 7) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    n = len(a)
    idx = rng.integers(0, n, size=(n_boot, n))
    diffs = (a[idx].mean(axis=1) - b[idx].mean(axis=1))
    return float(np.quantile(diffs, 0.025)), float(np.quantile(diffs, 0.975))


def _paired_permutation_pvalue(a: np.ndarray, b: np.ndarray, n_perm: int = 50000, seed: int = 11) -> float:
    """Two-sided paired randomization test for mean accuracy difference."""
    rng = np.random.default_rng(seed)
    obs = float(a.mean() - b.mean())
    n = len(a)
    flips = rng.integers(0, 2, size=(n_perm, n), endpoint=False)
    a_perm = np.where(flips == 1, b, a)
    b_perm = np.where(flips == 1, a, b)
    diffs = a_perm.mean(axis=1) - b_perm.mean(axis=1)
    p = (np.sum(np.abs(diffs) >= abs(obs)) + 1) / (n_perm + 1)
    return float(p)


def _mcnemar_exact(a: np.ndarray, b: np.ndarray) -> float:
    both_right = int(np.sum((a == 1) & (b == 1)))
    a_only = int(np.sum((a == 1) & (b == 0)))
    b_only = int(np.sum((a == 0) & (b == 1)))
    both_wrong = int(np.sum((a == 0) & (b == 0)))
    table = [[both_right, a_only], [b_only, both_wrong]]
    return float(mcnemar(table, exact=True).pvalue)


def _pairwise_distance_profile(dist: np.ndarray, groups: list[str], method: str, scenario: str) -> pd.DataFrame:
    rows = []
    n = len(groups)
    for i, j in combinations(range(n), 2):
        rows.append({
            "scenario": scenario,
            "method": method,
            "pair_type": "within" if groups[i] == groups[j] else "across",
            "distance": float(dist[i, j]),
        })
    return pd.DataFrame(rows)


def build_tables_and_figures() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    _ensure_dirs()
    sns.set_theme(style="whitegrid", font_scale=1.0)

    overview_rows = []
    perf_rows = []
    sig_rows = []
    dist_profiles = []

    all_methods_by_scn: dict[str, dict[str, MethodData]] = {}
    for scn in config.ALL_SCENARIOS:
        overview_rows.append(_scenario_docs(scn))
        mdata = _load_method_data(scn)
        all_methods_by_scn[scn] = mdata
        for method, md in mdata.items():
            perf_rows.append({
                "scenario": scn,
                "method": method,
                "n_docs": len(md.groups),
                "acc_1nn_loo": loo_1nn_accuracy(md.dist, md.groups),
                "ari_3cluster": cluster_ari(md.dist, md.groups),
            })
            dist_profiles.append(_pairwise_distance_profile(md.dist, md.groups, method, scn))

    overview = pd.DataFrame(overview_rows).sort_values("scenario")
    perf = pd.DataFrame(perf_rows).sort_values(["scenario", "method"])
    profile_df = pd.concat(dist_profiles, ignore_index=True)

    # Significance: meaningful scenario after repair = Scenario 3 (distinct texts).
    scn = "3"
    m = all_methods_by_scn[scn]
    corr = {k: _loo_correctness(v.dist, v.groups) for k, v in m.items()}
    methods = ["openai", "spacy", "styledistance", "delta"]
    for a, b in combinations(methods, 2):
        da = float(corr[a].mean())
        db = float(corr[b].mean())
        ci_low, ci_high = _bootstrap_ci_diff(corr[a], corr[b])
        sig_rows.append({
            "scenario": scn,
            "contrast": f"{a} - {b}",
            "acc_a": da,
            "acc_b": db,
            "acc_diff": da - db,
            "ci95_low": ci_low,
            "ci95_high": ci_high,
            "p_permutation": _paired_permutation_pvalue(corr[a], corr[b]),
            "p_mcnemar_exact": _mcnemar_exact(corr[a], corr[b]),
        })

    # Scenario 5: quantify collapse below naive 1/3 chance.
    for method in ("openai", "spacy", "styledistance", "delta"):
        k = int(corr := _loo_correctness(all_methods_by_scn["5"][method].dist, all_methods_by_scn["5"][method].groups).sum())
        n = len(all_methods_by_scn["5"][method].groups)
        p = float(binomtest(k=k, n=n, p=1/3, alternative="less").pvalue)
        sig_rows.append({
            "scenario": "5",
            "contrast": f"{method} vs chance(1/3)",
            "acc_a": k / n,
            "acc_b": 1/3,
            "acc_diff": k / n - 1/3,
            "ci95_low": math.nan,
            "ci95_high": math.nan,
            "p_permutation": p,
            "p_mcnemar_exact": math.nan,
        })

    sig = pd.DataFrame(sig_rows)

    overview.to_csv(TABLES / "table_scenario_overview.csv", index=False)
    perf.to_csv(TABLES / "table_method_performance.csv", index=False)
    sig.to_csv(TABLES / "table_significance_tests.csv", index=False)

    # Figure 1: 1NN accuracy heatmap.
    plt.figure(figsize=(7, 3.8))
    p1 = perf.pivot(index="scenario", columns="method", values="acc_1nn_loo").loc[list(config.ALL_SCENARIOS)]
    sns.heatmap(p1, annot=True, vmin=0, vmax=1, cmap="viridis", fmt=".2f", cbar_kws={"label": "1NN-LOO accuracy"})
    plt.title("Attribution Accuracy by Scenario and Representation")
    plt.tight_layout()
    plt.savefig(FIGS / "fig1_accuracy_heatmap.png", dpi=300)
    plt.close()

    # Figure 2: ARI heatmap.
    plt.figure(figsize=(7, 3.8))
    p2 = perf.pivot(index="scenario", columns="method", values="ari_3cluster").loc[list(config.ALL_SCENARIOS)]
    sns.heatmap(p2, annot=True, vmin=-0.1, vmax=1, cmap="mako", fmt=".2f", cbar_kws={"label": "Adjusted Rand Index"})
    plt.title("Cluster Recovery (ARI) by Scenario and Representation")
    plt.tight_layout()
    plt.savefig(FIGS / "fig2_ari_heatmap.png", dpi=300)
    plt.close()

    # Figure 3: scenario 3 within/across distance distributions.
    s3 = profile_df[profile_df["scenario"] == "3"].copy()
    plt.figure(figsize=(8, 4.2))
    sns.boxplot(data=s3, x="method", y="distance", hue="pair_type", showfliers=False)
    plt.title("Scenario 3: Within- vs Across-Group Distances")
    plt.tight_layout()
    plt.savefig(FIGS / "fig3_scenario3_within_across.png", dpi=300)
    plt.close()

    # Figure 4: scenario 5 within/across distance distributions (topic confound).
    s5 = profile_df[profile_df["scenario"] == "5"].copy()
    plt.figure(figsize=(8, 4.2))
    sns.boxplot(data=s5, x="method", y="distance", hue="pair_type", showfliers=False)
    plt.title("Scenario 5: Within- vs Across-Group Distances (Topic Confound)")
    plt.tight_layout()
    plt.savefig(FIGS / "fig4_scenario5_within_across.png", dpi=300)
    plt.close()

    return overview, perf, sig



def main() -> None:
    build_tables_and_figures()
    print(f"Wrote tables to: {TABLES}")
    print(f"Wrote figures to: {FIGS}")


if __name__ == "__main__":
    main()
