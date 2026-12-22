#!/usr/bin/env python3
"""SWYNEX Task 03: simulated usage and cost estimator.
Assumption: unit_cost is a fictional cost rate per 1,000 requests, in generic cost units (CU).
"""
import argparse
from pathlib import Path
import pandas as pd

REQUIRED = ["component", "environment", "requests", "storage_gb", "unit_cost"]
MAX_STORAGE_GB_PER_RECORD = 10
BUDGETS_CU = {"local": 1400.0, "preview": 1800.0}

def validate_input(frame):
    if frame is None or frame.empty:
        raise ValueError("Input is empty; provide at least one usage record.")
    missing = [c for c in REQUIRED if c not in frame.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    if frame[REQUIRED].isnull().any().any():
        raise ValueError("Missing values found in required fields; values are not imputed.")
    for col in ["requests", "storage_gb", "unit_cost"]:
        frame[col] = pd.to_numeric(frame[col], errors="raise")
        if (frame[col] < 0).any():
            raise ValueError(f"{col} must be non-negative.")
    if (frame["storage_gb"] > MAX_STORAGE_GB_PER_RECORD).any():
        raise ValueError(f"storage_gb exceeds documented per-record limit of {MAX_STORAGE_GB_PER_RECORD} GB.")
    if not set(frame["environment"]).issubset({"local", "preview"}):
        raise ValueError("Unsupported environment; expected local or preview.")
    if not set(frame["component"]).issubset({"compute", "network", "storage"}):
        raise ValueError("Unsupported component; expected compute, network or storage.")
    return frame

def calculate(frame):
    frame = validate_input(frame.copy())
    # Explicit modelling assumption: unit_cost is CU per 1,000 requests.
    frame["estimated_cost_cu"] = frame["requests"] / 1000.0 * frame["unit_cost"]
    return frame

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    data = calculate(pd.read_csv(args.input))
    data.to_csv(out / "cost-detail.csv", index=False)
    summary = data.groupby("environment", as_index=False).agg(
        records=("requests", "size"),
        total_requests=("requests", "sum"),
        total_storage_gb=("storage_gb", "sum"),
        estimated_cost_cu=("estimated_cost_cu", "sum"))
    summary["budget_limit_cu"] = summary["environment"].map(BUDGETS_CU)
    summary["remaining_budget_cu"] = summary["budget_limit_cu"] - summary["estimated_cost_cu"]
    summary["budget_utilization_pct"] = summary["estimated_cost_cu"] / summary["budget_limit_cu"] * 100
    summary["budget_status"] = summary.apply(
        lambda r: "WITHIN BUDGET" if r.estimated_cost_cu <= r.budget_limit_cu else "OVER BUDGET", axis=1)
    summary.to_csv(out / "environment-summary.csv", index=False)
    data.groupby("component", as_index=False).agg(
        records=("requests", "size"), total_requests=("requests", "sum"),
        total_storage_gb=("storage_gb", "sum"),
        estimated_cost_cu=("estimated_cost_cu", "sum")
    ).to_csv(out / "component-summary.csv", index=False)
    print(f"Processed {len(data)} records; total estimated cost: {data.estimated_cost_cu.sum():.2f} CU")
    print(summary.to_string(index=False))

if __name__ == "__main__":
    main()
