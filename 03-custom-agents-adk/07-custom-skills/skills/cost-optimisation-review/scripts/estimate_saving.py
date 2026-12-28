#!/usr/bin/env python3
"""Estimate monthly saving from reducing a job's runtime or frequency.

Usage: estimate_saving.py <cost_per_run_usd> <runs_per_month> <reduction_pct>
Example: estimate_saving.py 4.20 720 40  -> hourly job, 40% cheaper
"""
import sys

def estimate(cost_per_run: float, runs_per_month: int, reduction_pct: float) -> dict:
    if cost_per_run < 0 or runs_per_month < 0 or not 0 <= reduction_pct <= 100:
        raise ValueError("cost/runs must be >= 0 and reduction_pct within 0-100")
    monthly = cost_per_run * runs_per_month
    saving = monthly * reduction_pct / 100
    return {"monthly_cost_usd": round(monthly, 2),
            "monthly_saving_usd": round(saving, 2),
            "annual_saving_usd": round(saving * 12, 2)}

if __name__ == "__main__":
    c, r, p = float(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
    print(estimate(c, r, p))
