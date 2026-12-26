# -*- coding: utf-8 -*-
"""round-016 候选 2 阶段 1 可行性与字段口径核验（只读本地 MSHA OGD 缓存）。

候选：美国矿山法定立即报告事件 12 类（MSHA 2000–2024）
输入：_src/round014_radar/_cache_msha/Accidents.zip, MinesProdYearly.zip
输出：阶段1-MSHA法定立即报告/stage1_msha_notify_check.json
"""
import io
import csv
import json
import math
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import stats
import statsmodels.api as sm

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent.parent
MSHA = PIPE / "_src" / "round014_radar" / "_cache_msha"
OUT_DIR = PIPE / "阶段1-MSHA法定立即报告"
OUT_DIR.mkdir(parents=True, exist_ok=True)
Y0, Y1 = 2000, 2024
INJ_CODES = ("01", "02", "03", "04", "05", "06", "07", "10")
SEV_CODES = ("01", "02")
Z = 1.959963984540054

NOTIFY_ORDER = [
    "ROOF FALL", "SERIOUS INJURY", "HOISTING", "MINE FIRE", "DEATH",
    "GAS OF DUST IGNITION", "ENTRAPMENT", "INNUMDATION", "OFFSITE INJURY",
    "OUTBURST", "EXPLOSIVES", "IMPOUNDING DAM",
]
UNMARKED = ("NO VALUE FOUND", "NOT MARKED")


def load(zipname, inner):
    z = zipfile.ZipFile(MSHA / zipname)
    with z.open(inner) as f:
        return list(csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter="|"))


def pct(a, b):
    return round(100.0 * a / b, 2) if b else None


def wilson(k, n, z=Z):
    if n == 0:
        return None
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denom
    return [round(100 * (center - half), 2), round(100 * (center + half), 2)]


def ols_loglin(years, values):
    x = np.array(years, dtype=float)
    y = np.log(np.array(values, dtype=float))
    X = sm.add_constant(x)
    m = sm.OLS(y, X).fit()
    b = m.params[1]
    ci = m.conf_int()[1]
    return {
        "slope": round(float(b), 6),
        "annual_change_pct": round(float((math.exp(b) - 1) * 100), 3),
        "ci95_pct": [round(float((math.exp(ci[0]) - 1) * 100), 3),
                     round(float((math.exp(ci[1]) - 1) * 100), 3)],
        "p": float(m.pvalues[1]), "r2": round(float(m.rsquared), 4), "n_years": len(years),
    }


def poisson_trend(years, values, offset=None):
    """Poisson GLM counts ~ year (+ offset log(exposure)); returns annual % change CI."""
    x = np.array(years, dtype=float)
    X = sm.add_constant((x - 2000) / 24.0)
    y = np.array(values, dtype=float)
    kw = {}
    if offset is not None:
        kw["offset"] = np.log(np.array(offset, dtype=float))
    try:
        m = sm.GLM(y, X, family=sm.families.Poisson(), **kw).fit()
    except Exception as e:
        return {"error": str(e)}
    b = m.params[1] / 24.0  # per-year log rate
    ci = m.conf_int()[1] / 24.0
    return {
        "annual_change_pct": round(float((math.exp(b) - 1) * 100), 3),
        "ci95_pct": [round(float((math.exp(ci[0]) - 1) * 100), 3),
                     round(float((math.exp(ci[1]) - 1) * 100), 3)],
        "p": float(m.pvalues[1]), "n_years": len(years),
        "deviance": round(float(m.deviance), 3), "df_resid": int(m.df_resid),
    }


def chi2_cramers(table):
    arr = np.array(table, dtype=float)
    arr = arr[arr.sum(axis=1) > 0]
    arr = arr[:, arr.sum(axis=0) > 0]
    if arr.shape[0] < 2 or arr.shape[1] < 2:
        return None
    chi2, p, dof, ex = stats.chi2_contingency(arr, correction=False)
    n = arr.sum()
    v = math.sqrt(chi2 / (n * (min(arr.shape) - 1)))
    return {"chi2": round(float(chi2), 3), "df": int(dof), "p": float(p),
            "cramer_v": round(float(v), 4), "n": int(n), "min_expected": round(float(ex.min()), 3)}


def main():
    A = load("Accidents.zip", "Accidents.txt")
    M = load("MinesProdYearly.zip", "MinesProdYearly.txt")

    allw = [r for r in A if Y0 <= int(r["CAL_YR"]) <= Y1]
    marked = [r for r in allw if r["IMMED_NOTIFY"] in NOTIFY_ORDER]
    unmarked_nvf = [r for r in allw if r["IMMED_NOTIFY"] == "NO VALUE FOUND"]
    unmarked_nm = [r for r in allw if r["IMMED_NOTIFY"] == "NOT MARKED"]

    # annual hours by year and by coal/metal
    hrs_all = defaultdict(int)
    hrs_c = defaultdict(int)
    hrs_m = defaultdict(int)
    for r in M:
        yy = int(r["CALENDAR_YR"])
        if not (Y0 <= yy <= Y1):
            continue
        h = int(r["ANNUAL_HRS"]) if (r.get("ANNUAL_HRS") or "").isdigit() else 0
        hrs_all[yy] += h
        if r["C_M_IND"] == "C":
            hrs_c[yy] += h
        elif r["C_M_IND"] == "M":
            hrs_m[yy] += h

    out = {
        "source": "MSHA Open Government Data, Accidents.zip + MinesProdYearly.zip (cached at _src/round014_radar/_cache_msha/)",
        "window": "2000-2024; 2025-2026 records present but excluded",
        "definition": {
            "immediate_notify": "IMMED_NOTIFY in the 12 statutory categories (IMMED_NOTIFY_CD 01-12); NOT MARKED and NO VALUE FOUND are unmarked",
            "injury": "DEGREE_INJURY_CD in 01-07,10",
            "severe": "DEGREE_INJURY_CD in 01 (fatality), 02 (permanent disability)",
            "no_injury_event": "DEGREE_INJURY_CD == 00 (accident only)",
            "rate_denominator": "MinesProdYearly ANNUAL_HRS summed over all subunits and both coal and metal/non-metal mines",
        },
    }

    # ---------- 0. integrity ----------
    inm_vals = Counter(r["IMMED_NOTIFY"] for r in allw)
    code_desc = Counter((r["IMMED_NOTIFY_CD"], r["IMMED_NOTIFY"]) for r in allw)
    out["integrity"] = {
        "accident_rows_2000_2024": len(allw),
        "immed_notify_values": dict(inm_vals.most_common()),
        "immed_notify_code_desc_pairs": {f"{k[0]}|{k[1]}": v for k, v in code_desc.most_common()},
        "marked_n": len(marked),
        "marked_share_pct": pct(len(marked), len(allw)),
        "unmarked_no_value_found_n": len(unmarked_nvf),
        "unmarked_not_marked_n": len(unmarked_nm),
        "marked_sum_equals_12_categories": sum(1 for r in marked if r["IMMED_NOTIFY"] in NOTIFY_ORDER) == len(marked),
        "marked_coal_n": sum(1 for r in marked if r["COAL_METAL_IND"] == "C"),
        "marked_metal_n": sum(1 for r in marked if r["COAL_METAL_IND"] == "M"),
        "coal_metal_values_all": dict(Counter(r["COAL_METAL_IND"] for r in allw)),
        "hours_total_2000_2024": int(sum(hrs_all.values())),
        "hours_coal": int(sum(hrs_c.values())),
        "hours_metal": int(sum(hrs_m.values())),
        "hours_years_complete": sorted(int(y) for y in hrs_all),
    }

    # ---------- 1. yearly coding profile (reporting / marking stability) ----------
    year_profile = []
    for y in range(Y0, Y1 + 1):
        rows_y = [r for r in allw if int(r["CAL_YR"]) == y]
        mk = [r for r in rows_y if r["IMMED_NOTIFY"] in NOTIFY_ORDER]
        nm = sum(1 for r in rows_y if r["IMMED_NOTIFY"] == "NOT MARKED")
        nvf = sum(1 for r in rows_y if r["IMMED_NOTIFY"] == "NO VALUE FOUND")
        year_profile.append({
            "year": y, "all_accidents": len(rows_y), "marked": len(mk),
            "marked_pct": pct(len(mk), len(rows_y)),
            "not_marked": nm, "no_value_found": nvf,
            "hours": int(hrs_all[y]),
            "rate_per_200k": round(200000.0 * len(mk) / hrs_all[y], 2) if hrs_all[y] else None,
        })
    out["year_profile"] = year_profile

    # ---------- 1b. period comparison and coding-break checks ----------
    periods = [(2000, 2002), (2003, 2011), (2012, 2012), (2013, 2024)]
    per_out = {}
    for a, b in periods:
        rows_p = [r for r in allw if a <= int(r["CAL_YR"]) <= b]
        mk_p = [r for r in rows_p if r["IMMED_NOTIFY"] in NOTIFY_ORDER]
        c = Counter(r["IMMED_NOTIFY"] for r in mk_p)
        per_out[f"{a}-{b}"] = {
            "years": b - a + 1,
            "all_accidents": len(rows_p),
            "marked_n": len(mk_p),
            "marked_pct": pct(len(mk_p), len(rows_p)),
            "marked_per_year": round(len(mk_p) / (b - a + 1), 1),
            "marked_coal_pct": pct(sum(1 for r in mk_p if r["COAL_METAL_IND"] == "C"), len(mk_p)),
            "category_counts": dict(c.most_common()),
        }
    # 2011 -> 2012 and 2002 -> 2003 changes by category, coal vs metal
    def year_cat(y, cat, ind=None):
        return sum(1 for r in allw if int(r["CAL_YR"]) == y and r["IMMED_NOTIFY"] == cat
                   and (ind is None or r["COAL_METAL_IND"] == ind))
    breaks = {
        "roof_fall_2011_2012": {
            "all": [year_cat(2011, "ROOF FALL"), year_cat(2012, "ROOF FALL")],
            "coal": [year_cat(2011, "ROOF FALL", "C"), year_cat(2012, "ROOF FALL", "C")],
            "metal": [year_cat(2011, "ROOF FALL", "M"), year_cat(2012, "ROOF FALL", "M")],
        },
        "serious_injury_2002_2003": {
            "all": [year_cat(2002, "SERIOUS INJURY"), year_cat(2003, "SERIOUS INJURY")],
            "coal": [year_cat(2002, "SERIOUS INJURY", "C"), year_cat(2003, "SERIOUS INJURY", "C")],
            "metal": [year_cat(2002, "SERIOUS INJURY", "M"), year_cat(2003, "SERIOUS INJURY", "M")],
        },
        "all_accidents_marked_2011_2012": {
            "all_accidents": [sum(1 for r in allw if int(r["CAL_YR"]) == y) for y in (2011, 2012)],
            "marked": [year_cat(2011, "ROOF FALL") + year_cat(2011, "SERIOUS INJURY")
                       + sum(year_cat(2011, c) for c in NOTIFY_ORDER if c not in ("ROOF FALL", "SERIOUS INJURY")),
                       year_cat(2012, "ROOF FALL") + year_cat(2012, "SERIOUS INJURY")
                       + sum(year_cat(2012, c) for c in NOTIFY_ORDER if c not in ("ROOF FALL", "SERIOUS INJURY"))],
        },
    }
    out["periods"] = per_out
    out["break_checks"] = breaks

    # ---------- 2. category table 2000-2024 ----------
    years = list(range(Y0, Y1 + 1))
    cat_rows = []
    for cat in NOTIFY_ORDER:
        sub = [r for r in marked if r["IMMED_NOTIFY"] == cat]
        n = len(sub)
        byy = Counter(int(r["CAL_YR"]) for r in sub)
        counts = [byy.get(y, 0) for y in years]
        inj = sum(1 for r in sub if r["DEGREE_INJURY_CD"] in INJ_CODES)
        noinj = sum(1 for r in sub if r["DEGREE_INJURY_CD"] == "00")
        sev = sum(1 for r in sub if r["DEGREE_INJURY_CD"] in SEV_CODES)
        fat = sum(1 for r in sub if r["DEGREE_INJURY_CD"] == "01")
        coal = sum(1 for r in sub if r["COAL_METAL_IND"] == "C")
        rate_series = [200000.0 * c / hrs_all[y] if hrs_all[y] else None for y, c in zip(years, counts)]
        row = {
            "category": cat, "n": n, "share_pct": pct(n, len(marked)),
            "share_ci95_pct": wilson(n, len(marked)),
            "coal_n": coal, "coal_pct": pct(coal, n),
            "injury_records": inj, "injury_pct_of_cat": pct(inj, n),
            "no_injury_events": noinj, "no_injury_pct_of_cat": pct(noinj, n),
            "severe_01_02": sev, "deaths": fat,
            "y2000": byy.get(2000, 0), "y2005": byy.get(2005, 0),
            "y2010": byy.get(2010, 0), "y2015": byy.get(2015, 0),
            "y2020": byy.get(2020, 0), "y2024": byy.get(2024, 0),
            "change_2000_2024_pct": (round(100.0 * (byy.get(2024, 0) - byy.get(2000, 0)) / byy.get(2000, 0), 1)
                                     if byy.get(2000, 0) else None),
            "min_year_count": min(counts),
        }
        if n >= 100:
            if min(counts) > 0:
                row["ols_loglin_count"] = ols_loglin(years, counts)
            else:
                row["ols_loglin_count"] = None
                row["ols_note"] = "zero counts in some years, OLS log-linear skipped"
            row["poisson_count_trend"] = poisson_trend(years, counts)
            row["poisson_rate_trend"] = poisson_trend(years, counts, offset=[hrs_all[y] for y in years])
            # post-break window 2013-2024
            y2 = list(range(2013, 2025))
            c2 = [byy.get(y, 0) for y in y2]
            row["post2013_poisson_count_trend"] = poisson_trend(y2, c2) if sum(c2) >= 50 else None
            row["post2013_poisson_rate_trend"] = poisson_trend(y2, c2, offset=[hrs_all[y] for y in y2]) if sum(c2) >= 50 else None
        else:
            row["trend_note"] = "n<100, descriptive only, no trend test"
        cat_rows.append(row)
    cat_rows.sort(key=lambda x: -x["n"])
    out["categories"] = cat_rows

    # ---------- 3. annual totals and rates ----------
    tot_counts = [sum(1 for r in marked if int(r["CAL_YR"]) == y) for y in years]
    out["annual_total"] = {
        "counts": dict(zip([str(y) for y in years], tot_counts)),
        "rate_per_200k": {str(y): round(200000.0 * c / hrs_all[y], 3) for y, c in zip(years, tot_counts)},
        "ols_loglin_count": ols_loglin(years, tot_counts),
        "poisson_count_trend": poisson_trend(years, tot_counts),
        "poisson_rate_trend": poisson_trend(years, tot_counts, offset=[hrs_all[y] for y in years]),
    }
    # coal vs metal totals and trends
    cm_rows = {}
    for ind, label in (("C", "coal"), ("M", "metal_nonmetal")):
        h = hrs_c if ind == "C" else hrs_m
        cs = [sum(1 for r in marked if int(r["CAL_YR"]) == y and r["COAL_METAL_IND"] == ind) for y in years]
        rs = [200000.0 * c / h[y] if h[y] else None for y, c in zip(years, cs)]
        cm_rows[label] = {
            "counts": dict(zip([str(y) for y in years], cs)),
            "rows_total": sum(cs),
            "share_pct": pct(sum(cs), len(marked)),
            "hours": int(sum(h.values())),
            "rate_per_200k_total": round(200000.0 * sum(cs) / sum(h.values()), 3) if sum(h.values()) else None,
            "rate_per_200k_2000": rs[0], "rate_per_200k_2024": rs[-1],
            "poisson_count_trend": poisson_trend(years, cs),
            "poisson_rate_trend": poisson_trend(years, cs, offset=[h[y] for y in years]),
        }
    out["coal_vs_metal"] = cm_rows

    # ---------- 4. outcome distribution within marked events ----------
    deg = Counter(r["DEGREE_INJURY_CD"] for r in marked)
    deg_desc = Counter((r["DEGREE_INJURY_CD"], r["DEGREE_INJURY"]) for r in marked)
    out["outcomes_marked"] = {
        "degree_counts": dict(deg.most_common()),
        "degree_code_desc": {f"{k[0]}|{k[1]}": v for k, v in deg_desc.most_common()},
        "injury_records": sum(1 for r in marked if r["DEGREE_INJURY_CD"] in INJ_CODES),
        "injury_share_pct": pct(sum(1 for r in marked if r["DEGREE_INJURY_CD"] in INJ_CODES), len(marked)),
        "no_injury_events": deg.get("00", 0),
        "no_injury_share_pct": pct(deg.get("00", 0), len(marked)),
        "no_injury_share_ci95_pct": wilson(deg.get("00", 0), len(marked)),
        "severe_01_02": sum(1 for r in marked if r["DEGREE_INJURY_CD"] in SEV_CODES),
        "deaths": deg.get("01", 0),
        "by_category_no_injury_share_pct": {c["category"]: c["no_injury_pct_of_cat"] for c in cat_rows},
    }

    # compare marked events trend vs injury record trend
    inj_counts = [sum(1 for r in allw if int(r["CAL_YR"]) == y and r["DEGREE_INJURY_CD"] in INJ_CODES) for y in years]
    out["event_vs_injury_trend"] = {
        "injury_counts": dict(zip([str(y) for y in years], inj_counts)),
        "injury_ols_loglin": ols_loglin(years, inj_counts),
        "marked_ols_loglin": ols_loglin(years, tot_counts),
        "marked_to_injury_ratio_2000": round(tot_counts[0] / inj_counts[0], 3) if inj_counts[0] else None,
        "marked_to_injury_ratio_2024": round(tot_counts[-1] / inj_counts[-1], 3) if inj_counts[-1] else None,
    }

    # ---------- 5. category x coal/metal tests ----------
    cats_present = [c["category"] for c in cat_rows]
    tab = [[sum(1 for r in marked if r["IMMED_NOTIFY"] == c and r["COAL_METAL_IND"] == x) for x in ("C", "M")]
           for c in cats_present]
    out["tests"] = {
        "category_x_coal_metal": chi2_cramers(tab),
        "category_distribution_all": {
            "top5": [{"category": c["category"], "n": c["n"], "share_pct": c["share_pct"]} for c in cat_rows[:5]],
        },
    }
    # marked vs unmarked coal share
    out["tests"]["marked_coal_share_vs_unmarked"] = {
        "marked_coal_pct": pct(sum(1 for r in marked if r["COAL_METAL_IND"] == "C"), len(marked)),
        "unmarked_coal_pct": pct(sum(1 for r in allw if r["IMMED_NOTIFY"] in UNMARKED and r["COAL_METAL_IND"] == "C"),
                                  sum(1 for r in allw if r["IMMED_NOTIFY"] in UNMARKED)),
    }

    # ---------- 6. sensitivity ----------
    sens = {}
    years_no2020 = [y for y in years if y != 2020]
    tot_no2020 = [sum(1 for r in marked if int(r["CAL_YR"]) == y) for y in years_no2020]
    sens["exclude_2020_total_trend"] = ols_loglin(years_no2020, tot_no2020)
    sens["exclude_2020_total_rate_trend"] = poisson_trend(
        years_no2020, tot_no2020, offset=[hrs_all[y] for y in years_no2020])
    sens["marked_share_by_year_min_max"] = {
        "min_pct": min(y["marked_pct"] for y in year_profile),
        "max_pct": max(y["marked_pct"] for y in year_profile),
    }
    # if unmarked NVF records were treated as marked? not possible; instead report counts of NO VALUE FOUND by year
    sens["nvf_by_year"] = {str(y["year"]): y["no_value_found"] for y in year_profile}
    sens["not_marked_by_year"] = {str(y["year"]): y["not_marked"] for y in year_profile}
    # drop small categories (<100 records) from total trend
    small = [c["category"] for c in cat_rows if c["n"] < 100]
    sens["small_categories"] = small
    out["sensitivity"] = sens

    # ---------- 7. coding break / reporting-threshold check ----------
    out["reporting_notes"] = {
        "immed_notify_code_desc_pairs": "see integrity",
        "documented_categories": "MSHA data dictionary lists 12 immediately reportable event types plus NOT MARKED and NO VALUE FOUND",
        "field_availability": "IMMED_NOTIFY present throughout 2000-2024 (need to confirm no year gap; see year_profile)",
        "narrative_present_marked_pct": pct(sum(1 for r in marked if (r.get("NARRATIVE") or "").strip()), len(marked)),
    }

    out_path = OUT_DIR / "stage1_msha_notify_check.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("written", out_path, out_path.stat().st_size)

    print("\n== integrity ==")
    print(json.dumps(out["integrity"], ensure_ascii=False, indent=1))
    print("\n== categories ==")
    for c in cat_rows:
        print(f"{c['category']:<22} n={c['n']:>6} share={c['share_pct']:>5}% coal={c['coal_pct']}% "
              f"inj={c['injury_records']} noinj={c['no_injury_events']} sev={c['severe_01_02']} fat={c['deaths']} "
              f"2000={c['y2000']} 2010={c['y2010']} 2020={c['y2020']} 2024={c['y2024']} "
              f"chg={c['change_2000_2024_pct']} trend={c.get('poisson_count_trend', {}).get('annual_change_pct')} "
              f"rate_trend={c.get('poisson_rate_trend', {}).get('annual_change_pct')}")
    print("\n== annual total ==")
    print(json.dumps(out["annual_total"], ensure_ascii=False, indent=1))
    print("\n== coal vs metal ==")
    print(json.dumps(out["coal_vs_metal"], ensure_ascii=False, indent=1)[:2000])
    print("\n== outcomes ==")
    print(json.dumps(out["outcomes_marked"], ensure_ascii=False, indent=1)[:1500])
    print("\n== tests ==")
    print(json.dumps(out["tests"], ensure_ascii=False, indent=1))
    print("\n== year profile ==")
    for y in year_profile:
        print(f"{y['year']} all={y['all_accidents']:>6} marked={y['marked']:>5} ({y['marked_pct']}%) "
              f"NM={y['not_marked']:>5} NVF={y['no_value_found']:>6} hrs={y['hours']:>12} rate/200k={y['rate_per_200k']}")
    print("\n== sensitivity ==")
    print(json.dumps(sens, ensure_ascii=False, indent=1)[:1500])


if __name__ == "__main__":
    main()
