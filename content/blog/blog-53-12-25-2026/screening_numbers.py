"""What published sensitivity/specificity mean per 1,000 people screened.

Uses only the figures reported in Di Achille et al., Nature (2026):
watch sensitivity 65.8%, specificity 90.0%; office sensitivity 55.3%,
specificity 90.0%. Illustrative arithmetic, not medical advice and not
a re-analysis of the study data.
"""
import json

WATCH = {"sensitivity": 0.658, "specificity": 0.900}
OFFICE = {"sensitivity": 0.553, "specificity": 0.900}

def per_1000(prevalence, test):
    sick = 1000 * prevalence
    well = 1000 - sick
    tp = sick * test["sensitivity"]
    fn = sick - tp
    fp = well * (1 - test["specificity"])
    tn = well - fp
    ppv = tp / (tp + fp) if tp + fp else 0.0
    return {"flagged_rightly": round(tp,1), "missed": round(fn,1),
            "flagged_wrongly": round(fp,1), "cleared_rightly": round(tn,1),
            "share_of_flags_right_pct": round(100*ppv,1)}

# Reconstruct the study counts: 196 people, 38.8% hypertensive by 24-h ABPM
n, prev = 196, 0.388
sick = round(n * prev)          # 76
well = n - sick                 # 120
study = {
    "participants": n, "hypertensive": sick, "not_hypertensive": well,
    "watch_flagged_of_hypertensive": round(sick * WATCH["sensitivity"]),   # 50
    "office_flagged_of_hypertensive": round(sick * OFFICE["sensitivity"]), # 42
    "false_flags_each": round(well * 0.10),                                # 12
}
study["watch_ppv_pct"] = round(100*study["watch_flagged_of_hypertensive"] /
    (study["watch_flagged_of_hypertensive"]+study["false_flags_each"]),1)
study["office_ppv_pct"] = round(100*study["office_flagged_of_hypertensive"] /
    (study["office_flagged_of_hypertensive"]+study["false_flags_each"]),1)

out = {"study_counts_reconstructed": study,
       "per_1000": {f"prevalence_{int(p*1000)/10}pct":
                    {"watch": per_1000(p, WATCH), "office": per_1000(p, OFFICE)}
                    for p in (0.10, 0.20, 0.388)}}
print(json.dumps(out, indent=2))
with open("screening-results.json","w") as f:
    json.dump(out, f, indent=2)
