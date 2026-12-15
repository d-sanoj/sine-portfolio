"""Maths for the South Korea AI for All post. Inputs are reported figures:
budget 250B won / $188.98M next year (Yonhap); split 170/30/50 (National
Assembly Budget Office analysis as reported); population 51.06M (government
figure reported by Reuters); 10M daily users is the budget planning
assumption, not observed demand; ~2,000 B200s is next year's planned rental.
"""
import json
budget_won = 250_000_000_000
budget_usd = 188_980_000
pop = 51_060_000
gpu_won = 170_000_000_000
gpus_planned = 2000
ops_won = 30_000_000_000
eco_won = 50_000_000_000
daily_users_assumed = 10_000_000
r = {
    "budget_won": budget_won, "budget_usd": budget_usd,
    "won_per_citizen_year": round(budget_won / pop),
    "usd_per_citizen_year": round(budget_usd / pop, 2),
    "won_per_daily_user_year": round(budget_won / daily_users_assumed),
    "usd_per_daily_user_month": round(budget_usd / daily_users_assumed / 12, 2),
    "chatgpt_plus_usd_month": 20,
    "ratio_plus_vs_per_user_month": round(20 / (budget_usd / daily_users_assumed / 12), 1),
    "gpu_share_pct": round(gpu_won / budget_won * 100),
    "ops_share_pct": round(ops_won / budget_won * 100),
    "eco_share_pct": round(eco_won / budget_won * 100),
    "computing_won_per_planned_gpu_year": round(gpu_won / gpus_planned),
    "assumed_daily_users_per_planned_gpu": round(daily_users_assumed / gpus_planned),
    "each_consortium_target_mau_end_2026": 5_000_000,
    "kakao_target_mau_end_2027": 10_000_000,
}
print(json.dumps(r, indent=2))
open("/home/hatch/workspace/blog/2026-12-15-korea-ai/post/content/blog/blog-44-12-15-2026/results.json", "w").write(json.dumps(r, indent=2) + "\n")
