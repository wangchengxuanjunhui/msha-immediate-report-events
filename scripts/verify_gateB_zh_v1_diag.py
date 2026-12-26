# -*- coding: utf-8 -*-
"""Gate B v1 diagnostic verification for round-016 candidate 2:
1) decompose the 12-category x non-injury chi-square into outcome-defined vs
   hazard-defined categories and compute the 9-category restricted test;
2) mine-fire trend: overdispersion, Bonferroni correction over 8 tested
   categories, sensitivity excluding 2019 / 2024 / both.
Reads only stage 2 results and the year panel. Writes json + prints summary.
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
import statsmodels.api as sm
from scipy import stats

sys.stdout.reconfigure(encoding="utf-8")

D2 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段2-MSHA法定立即报告")
OUT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round016_msha_notify\stage3")

d = json.loads((D2 / "results_stage2.json").read_text(encoding="utf-8"))
cats = [r for r in d["main_category_table"] if r["category"] not in ("TOTAL", "合计")]
OUTCOME_DEFINED = ["SERIOUS INJURY", "DEATH", "OFFSITE INJURY"]


def chi2_2xk(rows):
    total = sum(r["n"] for r in rows)
    a = sum(r["no_injury_n"] for r in rows)
    b = total - a
    chi = 0.0
    contrib = []
    for r in rows:
        n = r["n"]
        o0 = r["no_injury_n"]
        o1 = n - o0
        e0 = n * a / total
        e1 = n * b / total
        c = (o0 - e0) ** 2 / e0 + (o1 - e1) ** 2 / e1
        chi += c
        contrib.append({"category": r["category"], "n": n, "no_injury": o0, "chi2": round(c, 2)})
    df = len(rows) - 1
    V = math.sqrt(chi / (total * (min(2, len(rows)) - 1)))
    p = float(stats.chi2.sf(chi, df))
    return {"chi2": round(chi, 3), "df": df, "p": p, "cramer_v": round(V, 4), "n": total,
            "contributions": contrib}


all12 = chi2_2xk(cats)
haz = [r for r in cats if r["category"] not in OUTCOME_DEFINED]
haz9 = chi2_2xk(haz)
out_share = sum(c["chi2"] for c in all12["contributions"] if c["category"] in OUTCOME_DEFINED)

# mine-fire trend diagnostics
rows = list(csv.DictReader(open(D2 / "notify_year_panel_2000_2024.csv", encoding="utf-8-sig")))
mf = {int(r["year"]): int(r["n"]) for r in rows
      if r["category"] == "MINE FIRE" and 2013 <= int(r["year"]) <= 2024}
hours = {}
for r in csv.DictReader(open(D2 / "hours_year_2000_2024.csv", encoding="utf-8-sig")):
    y = int(r["year"])
    hours[y] = float(r["all_hours"])


def poisson_trend(years, counts, offset=None):
    X = np.column_stack([np.ones(len(years)), np.array(years, float) - 2013.0])
    y = np.array(counts, float)
    if offset is None:
        res = sm.GLM(y, X, family=sm.families.Poisson()).fit()
    else:
        res = sm.GLM(y, X, family=sm.families.Poisson(), offset=np.log(np.array(offset, float))).fit()
    b = res.params[1]
    ci = res.conf_int()[1]
    return {
        "annual_change_pct": round((math.exp(b) - 1) * 100, 3),
        "ci95_pct": [round((math.exp(ci[0]) - 1) * 100, 3), round((math.exp(ci[1]) - 1) * 100, 3)],
        "p": float(res.pvalues[1]),
        "deviance": round(float(res.deviance), 3),
        "df_resid": int(res.df_resid),
        "excess_dev_p": float(stats.chi2.sf(res.deviance, res.df_resid)),
    }


ys = sorted(mf)
mf_sens = {}
for label, keep in [("all", ys), ("excl_2019", [y for y in ys if y != 2019]),
                    ("excl_2024", [y for y in ys if y != 2024]),
                    ("excl_2019_2024", [y for y in ys if y not in (2019, 2024)])]:
    c = [mf[y] for y in keep]
    r = poisson_trend(keep, c)
    r["n_years"] = len(keep)
    r["counts"] = c
    if label == "all":
        r["with_hours_offset"] = poisson_trend(keep, c, [hours[y] for y in keep])
    mf_sens[label] = r

# Bonferroni over the 8 tested categories (main window n>=100) + note total
pairs = d["category_trends_main"]["poisson_count"]
mfire = pairs["MINE FIRE"]
mfire_rate = d["category_trends_main"]["poisson_rate"]["MINE FIRE"]
bonf = {
    "n_tested_categories": len(pairs),
    "count_p_raw": float(mfire["p"]),
    "count_p_bonferroni": min(1.0, float(mfire["p"]) * len(pairs)),
    "rate_p_raw": float(mfire_rate["p"]),
    "rate_p_bonferroni": min(1.0, float(mfire_rate["p"]) * len(pairs)),
}

res = {
    "chi2_12cat_all": all12,
    "chi2_9cat_hazard_only": haz9,
    "outcome_defined_categories": OUTCOME_DEFINED,
    "outcome_defined_chi2_sum": round(out_share, 2),
    "outcome_defined_chi2_share_pct": round(100 * out_share / all12["chi2"], 2),
    "mine_fire_series_2013_2024": mf,
    "mine_fire_total_trend": {
        "poisson_count": mfire,
        "poisson_rate": mfire_rate,
        "ols_count": d["category_trends_main"]["ols_rate"].get("MINE FIRE"),
    },
    "mine_fire_sensitivity": mf_sens,
    "mine_fire_bonferroni": bonf,
}
(OUT / "gateB_zh_v1_diag_verify.json").write_text(
    json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")

print("12-cat chi2 %.3f df %d V %.4f n %d" % (all12["chi2"], all12["df"], all12["cramer_v"], all12["n"]))
print("outcome-defined 3 cats chi2 sum %.2f = %.1f%% of 12-cat chi2" % (out_share, res["outcome_defined_chi2_share_pct"]))
print("9-cat hazard-only chi2 %.3f df %d p %.3g V %.4f n %d" % (
    haz9["chi2"], haz9["df"], haz9["p"], haz9["cramer_v"], haz9["n"]))
print("mine fire all: count %.3f%% p %.4f dev %.3f/df %d excess p %.4f" % (
    mf_sens["all"]["annual_change_pct"], mf_sens["all"]["p"], mf_sens["all"]["deviance"],
    mf_sens["all"]["df_resid"], mf_sens["all"]["excess_dev_p"]))
for k in ["excl_2019", "excl_2024", "excl_2019_2024"]:
    r = mf_sens[k]
    print("mine fire %s: %.3f%% CI %.3f to %.3f p %.4f dev %.2f/df %d" % (
        k, r["annual_change_pct"], r["ci95_pct"][0], r["ci95_pct"][1], r["p"], r["deviance"], r["df_resid"]))
print("mine fire with hours offset: %.3f%% CI %.3f to %.3f p %.4f" % (
    mf_sens["all"]["with_hours_offset"]["annual_change_pct"],
    mf_sens["all"]["with_hours_offset"]["ci95_pct"][0],
    mf_sens["all"]["with_hours_offset"]["ci95_pct"][1],
    mf_sens["all"]["with_hours_offset"]["p"]))
print("bonferroni over %d categories: count p %.4f -> %.4f ; rate p %.6f -> %.5f" % (
    bonf["n_tested_categories"], bonf["count_p_raw"], bonf["count_p_bonferroni"],
    bonf["rate_p_raw"], bonf["rate_p_bonferroni"]))
