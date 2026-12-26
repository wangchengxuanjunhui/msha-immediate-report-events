# -*- coding: utf-8 -*-
"""Joint adjustment for Manuscript v5 (round-016 candidate 2), P1-2 of gate B v4:
- quasi-Poisson (dispersion-scaled) and negative binomial rate trends for MINE FIRE
  for the main window and the three year-exclusion subsets (excl 2019, 2024, both),
  each multiplied by 8 for the 8-category Bonferroni correction.
Reads only stage 2 derived tables; writes rate_model_extra_v5.json.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线")
D2 = ROOT / "阶段2-MSHA法定立即报告"
OUT = ROOT / "_src" / "round016_msha_notify" / "stage3"

years_all = list(range(2013, 2025))
cat_rows = pd.read_csv(D2 / "notify_year_panel_2000_2024.csv")
hrs = pd.read_csv(D2 / "hours_year_2000_2024.csv")
mf = cat_rows[cat_rows["category"] == "MINE FIRE"].sort_values("year")
counts = {int(r["year"]): int(r["n"]) for _, r in mf.iterrows()}
hours = {int(r["year"]): int(r["all_hours"]) for _, r in hrs.iterrows()}

excl_sets = {
    "main": years_all,
    "excl_2019": [y for y in years_all if y != 2019],
    "excl_2024": [y for y in years_all if y != 2024],
    "excl_2019_2024": [y for y in years_all if y not in (2019, 2024)],
}


def fit_poisson(years, counts_list, offset):
    x = np.array(years, dtype=float) - 2000.0
    y = np.array(counts_list, dtype=float)
    exog = sm.add_constant(x)
    m = sm.GLM(y, exog, family=sm.families.Poisson(),
               offset=np.log(np.array(offset, dtype=float))).fit()
    return m


def quasi_and_nb(years, counts_list, offset):
    m = fit_poisson(years, counts_list, offset)
    b = float(m.params[1])
    p_pois = float(m.pvalues[1])
    dev = float(m.deviance)
    dfr = int(m.df_resid)
    phi = dev / dfr
    se_scaled = float(m.bse[1] * math.sqrt(phi))
    t_stat = b / se_scaled
    p_quasi_t = float(2 * stats.t.sf(abs(t_stat), df=dfr))
    p_dev = float(stats.chi2.sf(dev, dfr))
    # negative binomial
    x = np.array(years, dtype=float) - 2000.0
    y = np.array(counts_list, dtype=float)
    exog = sm.add_constant(x)
    try:
        nb = sm.NegativeBinomial(y, exog, offset=np.log(np.array(offset, dtype=float))).fit(disp=0, maxiter=500)
        nb_b = float(nb.params[1])
        nb_p = float(nb.pvalues[1])
        nb_ci = nb.conf_int()[1]
        nb_out = {
            "ok": True,
            "annual_change_pct": round(float((math.exp(nb_b) - 1) * 100), 3),
            "ci95_pct": [round(float((math.exp(nb_ci[0]) - 1) * 100), 3),
                         round(float((math.exp(nb_ci[1]) - 1) * 100), 3)],
            "p": nb_p,
            "p_bonferroni8": min(1.0, nb_p * 8),
            "alpha": round(float(nb.params[2]), 4),
        }
    except Exception as e:  # pragma: no cover
        nb_out = {"ok": False, "error": str(e)}
    return {
        "n_years": len(years),
        "poisson_annual_change_pct": round(float((math.exp(b) - 1) * 100), 3),
        "poisson_p": p_pois,
        "poisson_p_bonferroni8": min(1.0, p_pois * 8),
        "deviance": round(dev, 3),
        "df_resid": dfr,
        "p_deviance": p_dev,
        "phi": round(phi, 4),
        "quasi_annual_change_pct": round(float((math.exp(b) - 1) * 100), 3),
        "quasi_p_t": p_quasi_t,
        "quasi_p_t_bonferroni8": min(1.0, p_quasi_t * 8),
        "negative_binomial": nb_out,
    }


out = {"years": years_all, "mine_fire_series": [counts[y] for y in years_all]}
for name, ys in excl_sets.items():
    cs = [counts[y] for y in ys]
    hs = [hours[y] for y in ys]
    out[name] = quasi_and_nb(ys, cs, hs)

out["joint_adjustment_summary"] = {
    "main_quasi_bonferroni8": round(out["main"]["quasi_p_t_bonferroni8"], 4),
    "main_nb_bonferroni8": round(out["main"]["negative_binomial"]["p_bonferroni8"], 4),
    "excl_2019_quasi_bonferroni8": round(out["excl_2019"]["quasi_p_t_bonferroni8"], 4),
    "excl_2019_nb_bonferroni8": round(out["excl_2019"]["negative_binomial"]["p_bonferroni8"], 4),
    "excl_2024_quasi_bonferroni8": round(out["excl_2024"]["quasi_p_t_bonferroni8"], 4),
    "excl_2024_nb_bonferroni8": round(out["excl_2024"]["negative_binomial"]["p_bonferroni8"], 4),
    "excl_both_quasi_bonferroni8": round(out["excl_2019_2024"]["quasi_p_t_bonferroni8"], 4),
    "excl_both_nb_bonferroni8": round(out["excl_2019_2024"]["negative_binomial"]["p_bonferroni8"], 4),
}

src = {
    "notify_year_panel_2000_2024.csv": hashlib.sha256((D2 / "notify_year_panel_2000_2024.csv").read_bytes()).hexdigest(),
    "hours_year_2000_2024.csv": hashlib.sha256((D2 / "hours_year_2000_2024.csv").read_bytes()).hexdigest(),
}
out["source_files"] = src

OUTP = OUT / "rate_model_extra_v5.json"
OUTP.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=2))
print("WROTE", OUTP, hashlib.sha256(OUTP.read_bytes()).hexdigest())
