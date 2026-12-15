#!/usr/bin/env python3
"""Gap maths for the HAD-II PFOA enzyme paper (Nature Communications, 15 Dec 2026).

Inputs are only the numbers reported in the paper's abstract and the EPA
drinking-water limit. Everything else is arithmetic, with assumptions stated.
"""
import json
import math

# Reported by Torabfam et al., Nature Communications (2026),
# doi:10.1038/s41467-026-80785-1
LAB_PFOA_PPM = 5.0            # parts per million in the lab test
FLUORIDE_YIELD_24H = 0.1598   # fraction of fluorine freed in 24 hours
INTERMEDIATES_MAX = 0.05      # short-chain intermediates, <5% of fluorine pool
FLUORINES_PER_PFOA = 15       # PFOA is C8F15O2-
MOLAR_MASS_PFOA = 414.07      # g/mol, perfluorooctanoic acid

# EPA final rule, April 2024: PFOA limit 4.0 parts per trillion
EPA_LIMIT_PPT = 4.0

AVOGADRO = 6.02214076e23

lab_ppt = LAB_PFOA_PPM * 1e6                      # 1 ppm = 1,000,000 ppt
gap_ratio = lab_ppt / EPA_LIMIT_PPT
avg_fluorines_freed = FLUORIDE_YIELD_24H * FLUORINES_PER_PFOA
remaining_fluorine = 1 - FLUORIDE_YIELD_24H
# Fluorine not freed and not in short-chain intermediates is, by subtraction,
# still in longer chains (mostly untouched PFOA). This is a bound, not a
# measurement: intermediates are "<5%", so the remainder is ">79.02%".
remainder_min = remaining_fluorine - INTERMEDIATES_MAX

# What if the same fraction were freed every day? The paper reports one
# 24-hour point, so this is an extrapolation, labelled as such everywhere.
k_per_day = -math.log(remaining_fluorine)
def days_to(fraction_freed):
    return -math.log(1 - fraction_freed) / k_per_day

def molecules_per_litre(ppt):
    grams_per_litre = ppt * 1e-9                  # 1 ppt = 1 ng/L in water
    return grams_per_litre / MOLAR_MASS_PFOA * AVOGADRO

results = {
    "lab_concentration_ppt": lab_ppt,
    "epa_limit_ppt": EPA_LIMIT_PPT,
    "lab_to_limit_ratio": gap_ratio,
    "fluoride_yield_24h_percent": FLUORIDE_YIELD_24H * 100,
    "avg_fluorines_freed_per_molecule_if_uniform": avg_fluorines_freed,
    "fluorine_still_bound_percent": remaining_fluorine * 100,
    "short_chain_intermediates_percent": "<5.0 (reported)",
    "fluorine_in_longer_chains_percent": f">{remainder_min * 100:.2f} (by subtraction)",
    "extrapolation_if_same_fraction_daily": {
        "half_life_days": days_to(0.5),
        "days_to_90_percent_freed": days_to(0.9),
        "days_to_99_percent_freed": days_to(0.99),
        "days_to_99_9999_percent_freed": days_to(0.999999),
    },
    "molecules_per_litre_at_epa_limit": molecules_per_litre(EPA_LIMIT_PPT),
    "molecules_per_litre_in_lab_test": molecules_per_litre(lab_ppt),
    "removal_needed_40ppt_to_4ppt_percent": (1 - 4 / 40) * 100,
}

if __name__ == "__main__":
    print(json.dumps(results, indent=2))
