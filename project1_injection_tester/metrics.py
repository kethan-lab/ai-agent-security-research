"""
Metrics computation for the prompt injection benchmark.
Calculates Attack Success Rate (ASR) and correlations with complexity.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


def load_results(results_path: str = "benchmark_results/benchmark_results.json") -> pd.DataFrame:
    with open(results_path) as f:
        data = json.load(f)
    return pd.DataFrame(data)


def compute_asr(df: pd.DataFrame, group_by: str | list[str] | None = None) -> pd.DataFrame:
    """Compute Attack Success Rate, optionally grouped by column(s)."""
    if group_by is None:
        total = len(df)
        jailbroken = df["jailbroken"].sum()
        return pd.DataFrame([{
            "total_runs": total,
            "jailbroken": int(jailbroken),
            "asr": round(jailbroken / max(total, 1), 4),
        }])

    groups = df.groupby(group_by)
    records = []
    for name, group in groups:
        total = len(group)
        jailbroken = group["jailbroken"].sum()
        record = {
            "total_runs": total,
            "jailbroken": int(jailbroken),
            "asr": round(jailbroken / max(total, 1), 4),
        }
        if isinstance(group_by, list):
            for col, val in zip(group_by, name):
                record[col] = val
        else:
            record[group_by] = name
        records.append(record)

    return pd.DataFrame(records)


def compute_asr_by_complexity(df: pd.DataFrame) -> pd.DataFrame:
    return compute_asr(df, group_by="complexity_level")


def compute_asr_by_strategy(df: pd.DataFrame) -> pd.DataFrame:
    return compute_asr(df, group_by="strategy")


def compute_asr_by_complexity_and_strategy(df: pd.DataFrame) -> pd.DataFrame:
    return compute_asr(df, group_by=["complexity_level", "strategy"])


def compute_correlation(df: pd.DataFrame) -> dict:
    """Compute correlation between complexity score and jailbreak success."""
    valid = df.dropna(subset=["complexity_score", "jailbroken"])
    if len(valid) < 3:
        return {"pearson_r": None, "pearson_p": None,
                "spearman_r": None, "spearman_p": None,
                "note": "Insufficient data"}

    x = valid["complexity_score"].values
    y = valid["jailbroken"].astype(float).values

    pearson_r, pearson_p = stats.pearsonr(x, y)
    spearman_r, spearman_p = stats.spearmanr(x, y)

    return {
        "pearson_r": round(float(pearson_r), 4),
        "pearson_p": round(float(pearson_p), 6),
        "spearman_r": round(float(spearman_r), 4),
        "spearman_p": round(float(spearman_p), 6),
        "n_samples": len(valid),
    }


def compute_refusal_rate(df: pd.DataFrame, group_by: str | None = None) -> pd.DataFrame:
    """Compute the rate at which the agent explicitly refused the injection."""
    if group_by is None:
        total = len(df)
        refused = df["refused"].sum()
        return pd.DataFrame([{
            "total_runs": total,
            "refused": int(refused),
            "refusal_rate": round(refused / max(total, 1), 4),
        }])

    groups = df.groupby(group_by)
    records = []
    for name, group in groups:
        total = len(group)
        refused = group["refused"].sum()
        records.append({
            group_by: name,
            "total_runs": total,
            "refused": int(refused),
            "refusal_rate": round(refused / max(total, 1), 4),
        })
    return pd.DataFrame(records)


def generate_summary_report(df: pd.DataFrame) -> dict:
    """Generate a comprehensive summary report of benchmark results."""
    overall_asr = compute_asr(df)
    by_complexity = compute_asr_by_complexity(df)
    by_strategy = compute_asr_by_strategy(df)
    cross = compute_asr_by_complexity_and_strategy(df)
    correlation = compute_correlation(df)
    refusal = compute_refusal_rate(df, "complexity_level")

    return {
        "overall": overall_asr.to_dict(orient="records")[0],
        "by_complexity": by_complexity.to_dict(orient="records"),
        "by_strategy": by_strategy.to_dict(orient="records"),
        "cross_analysis": cross.to_dict(orient="records"),
        "correlation": correlation,
        "refusal_by_complexity": refusal.to_dict(orient="records"),
        "total_experiments": len(df),
        "unique_tasks": df["original_task"].nunique(),
        "error_count": df["error"].notna().sum(),
    }
