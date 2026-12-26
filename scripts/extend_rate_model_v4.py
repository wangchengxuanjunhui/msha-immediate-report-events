# -*- coding: utf-8 -*-
"""P1-1 supplementary analysis for Manuscript v4 (round-016 candidate 2):
- rate-model (Poisson with log work-hour offset) overdispersion test for MINE FIRE
- quasi-Poisson and negative binomial cross-check
- rate trend sensitivity excluding 2019, 2024 and both
Reads only stage 2 derived tables; writes rate_model_extra_v4.json.
"""
import hashlib
import io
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
series = [counts[y] for y in years_all]
off = [hours[y] for y in years_all]


def poisson_trend(years, counts_list, offset=None):
    x = np.array(years, dtype=float) - 2000.0
    y = np.array(counts_list, dtype=float)
    kw = {}
    if offset is not None:
        kw["offset"] = np.log(np.array(offset, dtype=float))
    m = sm.GLM(y, sm.add_constant(x), family=sm.families.Poisson(), **kw).fit()
    b = m.params[1]
    ci = m.conf_int()[1]
    return {
        "annual_change_pct": round(float((math.exp(b) - 1) * 100), 3),
        "ci95_pct": [round(float((math.exp(ci[0]) - 1) * 100), 3),
                     round(float((math.exp(ci[1]) - 1) * 100), 3)],
        "p": float(m.pvalues[1]),
        "n_years": len(years),
        "deviance": round(float(m.deviance), 3),
        "df_resid": int(m.df_resid),
        "p_deviance": float(stats.chi2.sf(m.deviance, m.df_resid)),
    }


def nb_trend(years, counts_list, offset):
    x = np.array(years, dtype=float) - 2000.0
    y = np.array(counts_list, dtype=float)
    exog = sm.add_constant(x)
    try:
        m = sm.NegativeBinomial(y, exog, offset=np.log(np.array(offset, dtype=float))).fit(disp=0, maxiter=500)
        b = m.params[1]
        ci = m.conf_int()[1]
        return {
            "ok": True,
            "annual_change_pct": round(float((math.exp(b) - 1) * 100), 3),
            "ci95_pct": [round(float((math.exp(ci[0]) - 1) * 100), 3),
                         round(float((math.exp(ci[1]) - 1) * 100), 3)],
            "p": float(m.pvalues[1]),
            "alpha": round(float(m.params[2]), 4),
        }
    except Exception as e:  # pragma: no cover
        return {"ok": False, "error": str(e)}


count_main = poisson_trend(years_all, series)
rate_main = poisson_trend(years_all, series, offset=off)

# quasi-Poisson: dispersion phi = deviance / df; scaled SE with t df
x = np.array(years_all, dtype=float) - 2000.0
y = np.array(series, dtype=float)
m_rate = sm.GLM(y, sm.add_constant(x), family=sm.families.Poisson(),
                offset=np.log(np.array(off, dtype=float))).fit()
phi = float(m_rate.deviance / m_rate.df_resid)
se_scaled = float(m_rate.bse[1] * math.sqrt(phi))
b = float(m_rate.params[1])
t_stat = b / se_scaled
p_quasi_t = float(2 * stats.t.sf(abs(t_stat), df=m_rate.df_resid))
p_quasi_z = float(2 * stats.norm.sf(abs(t_stat)))
quasi = {
    "dispersion_phi": round(phi, 4),
    "se_scaled": round(se_scaled, 6),
    "t_stat": round(t_stat, 4),
    "p_t_df10": p_quasi_t,
    "p_z": p_quasi_z,
}

nb_rate = nb_trend(years_all, series, off)

# year-exclusion sensitivity for rate and count
excl_sets = {
    "excl_2019": [y for y in years_all if y != 2019],
    "excl_2024": [y for y in years_all if y != 2024],
    "excl_2019_2024": [y for y in years_all if y not in (2019, 2024)],
}
sens = {}
for name, ys in excl_sets.items():
    cs = [counts[y] for y in ys]
    hs = [hours[y] for y in ys]
    c = poisson_trend(ys, cs)
    r = poisson_trend(ys, cs, offset=hs)
    c["p_bonferroni8"] = min(1.0, c["p"] * 8)
    r["p_bonferroni8"] = min(1.0, r["p"] * 8)
    sens[name] = {"years": ys, "n_years": len(ys), "poisson_count": c, "poisson_rate": r}

count_main["p_bonferroni8"] = min(1.0, count_main["p"] * 8)
rate_main["p_bonferroni8"] = min(1.0, rate_main["p"] * 8)

# verify against stage2 results json
res2 = json.loads((D2 / "results_stage2.json").read_text(encoding="utf-8"))
mf2 = res2["mine_fire"]
assert mf2["poisson_rate"]["annual_change_pct"] == rate_main["annual_change_pct"]
assert mf2["poisson_rate"]["deviance"] == rate_main["deviance"]
assert mf2["poisson_count"]["annual_change_pct"] == count_main["annual_change_pct"]
assert mf2["poisson_count"]["deviance"] == count_main["deviance"]

out = {
    "source_files": {
        "notify_year_panel_2000_2024.csv": hashlib.sha256(
            (D2 / "notify_year_panel_2000_2024.csv").read_bytes()).hexdigest(),
        "hours_year_2000_2024.csv": hashlib.sha256(
            (D2 / "hours_year_2000_2024.csv").read_bytes()).hexdigest(),
        "results_stage2.json": hashlib.sha256(
            (D2 / "results_stage2.json").read_bytes()).hexdigest(),
    },
    "mine_fire_series": series,
    "years": years_all,
    "poisson_rate_main": rate_main,
    "poisson_count_main": count_main,
    "rate_overdispersion": {
        "deviance": rate_main["deviance"],
        "df_resid": rate_main["df_resid"],
        "p_deviance": rate_main["p_deviance"],
        "phi": quasi["dispersion_phi"],
    },
    "quasi_poisson_rate": quasi,
    "negative_binomial_rate": nb_rate,
    "year_exclusion_sensitivity": sens,
    "checks": {
        "rate_main_matches_stage2": True,
        "count_main_matches_stage2": True,
    },
}
OUTP = OUT / "rate_model_extra_v4.json"
OUTP.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

print(json.dumps({
    "rate_main": rate_main,
    "count_main": count_main,
    "rate_overdispersion": out["rate_overdispersion"],
    "quasi": quasi,
    "nb": nb_rate,
    "sens": {k: {"rate": v["poisson_rate"], "count": v["poisson_count"]} for k, v in sens.items()},
}, ensure_ascii=False, indent=2))
print("WROTE", OUTP, hashlib.sha256(OUTP.read_bytes()).hexdigest())
