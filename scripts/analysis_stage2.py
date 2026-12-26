# -*- coding: utf-8 -*-
"""round-016 候选 2 阶段 2 主分析与敏感性（只读派生 CSV，输出 results_stage2.json 与 结果.md）。

主窗口 2013-2024，背景 2000-2024。
"""
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import statsmodels.api as sm
from scipy import stats

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent.parent.parent
D2 = PIPE / "阶段2-MSHA法定立即报告"
Y0, Y1 = 2000, 2024
W0, W1 = 2013, 2024
Z = 1.959963984540054
INJ_CODES = {"01", "02", "03", "04", "05", "06", "07", "10"}
SEV_CODES = {"01", "02"}
BROAD_SEV_CODES = {"01", "02", "03", "04"}
CATEGORIES = [
    "ROOF FALL", "SERIOUS INJURY", "HOISTING", "MINE FIRE", "DEATH",
    "GAS OF DUST IGNITION", "ENTRAPMENT", "INNUMDATION", "OFFSITE INJURY",
    "OUTBURST", "EXPLOSIVES", "IMPOUNDING DAM",
]
SMALL_CATS = ["OFFSITE INJURY", "OUTBURST", "EXPLOSIVES", "IMPOUNDING DAM"]
SLUG = {
    "ROOF FALL": "roof_fall", "SERIOUS INJURY": "serious_injury", "HOISTING": "hoisting",
    "MINE FIRE": "mine_fire", "DEATH": "death", "GAS OF DUST IGNITION": "gas_of_dust_ignition",
    "ENTRAPMENT": "entrapment", "INNUMDATION": "innundation", "OFFSITE INJURY": "offsite_injury",
    "OUTBURST": "outburst", "EXPLOSIVES": "explosives", "IMPOUNDING DAM": "impounding_dam",
}


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def pct(a, b):
    return round(100.0 * a / b, 2) if b else None


def wilson(k, n, z=Z):
    if n == 0:
        return [None, None]
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denom
    return [round(100 * (center - half), 2), round(100 * (center + half), 2)]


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


def ols_loglin(years, values):
    x = np.array(years, dtype=float) - 2000.0
    y = np.log(np.array(values, dtype=float))
    X = sm.add_constant(x)
    m = sm.OLS(y, X).fit()
    b = m.params[1]
    ci = m.conf_int()[1]
    return {"slope": round(float(b), 6),
            "annual_change_pct": round(float((math.exp(b) - 1) * 100), 3),
            "ci95_pct": [round(float((math.exp(ci[0]) - 1) * 100), 3),
                         round(float((math.exp(ci[1]) - 1) * 100), 3)],
            "p": float(m.pvalues[1]), "r2": round(float(m.rsquared), 4), "n_years": len(years)}


def poisson_trend(years, counts, offset=None):
    x = np.array(years, dtype=float) - 2000.0
    y = np.array(counts, dtype=float)
    kw = {}
    if offset is not None:
        kw["offset"] = np.log(np.array(offset, dtype=float))
    m = sm.GLM(y, sm.add_constant(x), family=sm.families.Poisson(), **kw).fit()
    b = m.params[1]
    ci = m.conf_int()[1]
    return {"annual_change_pct": round(float((math.exp(b) - 1) * 100), 3),
            "ci95_pct": [round(float((math.exp(ci[0]) - 1) * 100), 3),
                         round(float((math.exp(ci[1]) - 1) * 100), 3)],
            "p": float(m.pvalues[1]), "n_years": len(years),
            "deviance": round(float(m.deviance), 3), "df_resid": int(m.df_resid)}


def change_pct(a, b):
    return round(100.0 * (b - a) / a, 1) if a else None


def fmt_ci(ci):
    return f"{ci[0]:.2f} 至 {ci[1]:.2f}"


def fmt_p(p):
    if p is None:
        return "NA"
    if p < 1e-300:
        return "<1e-300"
    return f"{p:.3g}"


def main():
    events = read_csv(D2 / "msha_immed_notify_events_2000_2024.csv")
    yp = read_csv(D2 / "notify_year_panel_2000_2024.csv")
    hrs_rows = read_csv(D2 / "hours_year_2000_2024.csv")
    main_tbl = read_csv(D2 / "notify_category_table_2013_2024.csv")
    full_tbl = read_csv(D2 / "notify_category_table_2000_2024.csv")
    at = read_csv(D2 / "notify_annual_totals_2000_2024.csv")
    cm_tbl = read_csv(D2 / "notify_coal_metal_table.csv")
    bp = read_csv(D2 / "notify_breakpoint_series.csv")

    years = list(range(Y0, Y1 + 1))
    wyears = list(range(W0, W1 + 1))
    assert len(events) == 35403 and len(main_tbl) == 13 and len(full_tbl) == 13
    assert sum(int(r["n"]) for r in yp) == 35403
    assert sum(int(r["marked_n"]) for r in at) == 35403

    # cast helpers
    def to_num(v):
        if v in ("", None):
            return None
        if isinstance(v, (int, float)):
            return v
        try:
            return int(v)
        except ValueError:
            return float(v)

    for r in main_tbl + full_tbl:
        for k in list(r.keys()):
            if k != "category":
                r[k] = to_num(r[k])
    hrs = {int(r["year"]): r for r in hrs_rows}
    for y in years:
        hrs[y] = {k: (int(v) if k != "year" else int(v)) for k, v in hrs[y].items()}
    at_by_year = {int(r["year"]): {} for r in at}
    for r in at:
        for k, v in r.items():
            at_by_year[int(r["year"])][k] = to_num(v)
    bp_by_year = {int(r["year"]): r for r in bp}
    for y in years:
        for k, v in bp_by_year[y].items():
            bp_by_year[y][k] = to_num(v)

    # year x category counts
    cat_year = defaultdict(dict)
    for r in yp:
        cat_year[r["category"]][int(r["year"])] = int(r["n"])

    # ---------------- 1. sample flow ----------------
    total_all = sum(at_by_year[y]["all_accidents"] for y in years)
    total_marked = sum(at_by_year[y]["marked_n"] for y in years)
    main_rows = [at_by_year[y] for y in range(W0, W1 + 1)]
    main_marked = sum(r["marked_n"] for r in main_rows)
    main_total_tbl = next(r for r in main_tbl if r["category"] == "TOTAL")
    full_total_tbl = next(r for r in full_tbl if r["category"] == "TOTAL")
    deg_counts_main = Counter()
    deg_counts_full = Counter()
    for r in events:
        y = int(r["CAL_YR"])
        d = r["DEGREE_INJURY_CD"]
        deg_counts_full[d] += 1
        if W0 <= y <= W1:
            deg_counts_main[d] += 1
    sample_flow = {
        "accidents_2000_2024": total_all,
        "marked_2000_2024": total_marked,
        "marked_share_2000_2024_pct": pct(total_marked, total_all),
        "unmarked_2000_2024": total_all - total_marked,
        "main_marked_2013_2024": main_marked,
        "main_marked_annual_avg": round(main_marked / 12.0, 1),
        "main_coal_n": sum(r["coal_n"] for r in main_rows),
        "main_coal_pct": pct(sum(r["coal_n"] for r in main_rows), main_marked),
        "main_metal_n": sum(r["metal_n"] for r in main_rows),
        "main_metal_pct": pct(sum(r["metal_n"] for r in main_rows), main_marked),
        "main_no_injury_n": main_total_tbl["no_injury_n"],
        "main_no_injury_pct": main_total_tbl["no_injury_pct"],
        "main_no_injury_ci": [main_total_tbl["no_injury_ci95_low"], main_total_tbl["no_injury_ci95_high"]],
        "main_injury_n": main_total_tbl["injury_n"],
        "main_injury_pct": main_total_tbl["injury_pct"],
        "main_severe_n": main_total_tbl["severe_01_02"],
        "main_severe_pct": main_total_tbl["severe_pct"],
        "main_fatal_n": main_total_tbl["fatal_01"],
        "main_fatal_pct": main_total_tbl["fatal_pct"],
        "main_deg_08": deg_counts_main.get("08", 0),
        "main_deg_09": deg_counts_main.get("09", 0),
        "main_deg_question": sum(v for k, v in deg_counts_main.items() if k in ("?", "")),
        "full_deg_08": deg_counts_full.get("08", 0),
        "full_deg_09": deg_counts_full.get("09", 0),
        "full_deg_question": sum(v for k, v in deg_counts_full.items() if k in ("?", "")),
        "main_hours": sum(hrs[y]["all_hours"] for y in wyears),
        "main_coal_hours": sum(hrs[y]["coal_hours"] for y in wyears),
        "main_metal_hours": sum(hrs[y]["metal_hours"] for y in wyears),
        "full_hours": sum(hrs[y]["all_hours"] for y in years),
        "main_rate_2013": round(200000.0 * at_by_year[2013]["marked_n"] / hrs[2013]["all_hours"], 3),
        "main_rate_2024": round(200000.0 * at_by_year[2024]["marked_n"] / hrs[2024]["all_hours"], 3),
        "main_count_2013": at_by_year[2013]["marked_n"],
        "main_count_2024": at_by_year[2024]["marked_n"],
        "main_change_2013_2024_pct": change_pct(at_by_year[2013]["marked_n"], at_by_year[2024]["marked_n"]),
    }

    # ---------------- 2. category tables (from CSV) ----------------
    main_cat_rows = [r for r in main_tbl if r["category"] != "TOTAL"]
    full_cat_rows = [r for r in full_tbl if r["category"] != "TOTAL"]

    # ---------------- 3. category trends main window ----------------
    poisson_count_main, poisson_rate_main, ols_rate_main = {}, {}, {}
    for cat in CATEGORIES:
        n_main = sum(cat_year[cat][y] for y in wyears)
        if n_main < 100:
            continue
        ys = wyears
        cs = [cat_year[cat][y] for y in ys]
        off = [hrs[y]["all_hours"] for y in ys]
        poisson_count_main[cat] = poisson_trend(ys, cs)
        poisson_rate_main[cat] = poisson_trend(ys, cs, offset=off)
        ols_rate_main[cat] = ols_loglin(ys, [200000.0 * c / h for c, h in zip(cs, off)])

    # full-period category trends for direction comparison
    poisson_count_full = {}
    for cat in CATEGORIES:
        cs = [cat_year[cat][y] for y in years]
        if min(cs) > 0:
            poisson_count_full[cat] = poisson_trend(years, cs)
        elif sum(cs) >= 100:
            poisson_count_full[cat] = poisson_trend(years, cs)
    direction_mismatch = []
    for cat in CATEGORIES:
        if cat not in poisson_count_main or cat not in poisson_count_full:
            continue
        a = poisson_count_full[cat]["annual_change_pct"]
        b = poisson_count_main[cat]["annual_change_pct"]
        if (a > 0) != (b > 0):
            direction_mismatch.append({
                "category": cat,
                "full_2000_2024_annual_change_pct": a,
                "full_p": poisson_count_full[cat]["p"],
                "main_2013_2024_annual_change_pct": b,
                "main_p": poisson_count_main[cat]["p"],
            })

    # totals main window
    tot_cs_w = [at_by_year[y]["marked_n"] for y in wyears]
    tot_off_w = [hrs[y]["all_hours"] for y in wyears]
    tot_rates_w = [200000.0 * c / h for c, h in zip(tot_cs_w, tot_off_w)]
    inj_cs_w = [at_by_year[y]["injury_record"] for y in wyears]
    sev_cs_w = [at_by_year[y]["severe_01_02"] for y in wyears]
    fatal_cs_w = [at_by_year[y]["fatal_01"] for y in wyears]
    totals_main = {
        "poisson_count": poisson_trend(wyears, tot_cs_w),
        "poisson_rate": poisson_trend(wyears, tot_cs_w, offset=tot_off_w),
        "ols_count": ols_loglin(wyears, tot_cs_w),
        "ols_rate": ols_loglin(wyears, tot_rates_w),
        "injury_record_poisson_count": poisson_trend(wyears, inj_cs_w),
        "injury_record_poisson_rate": poisson_trend(wyears, inj_cs_w, offset=tot_off_w),
        "severe_poisson_count": poisson_trend(wyears, sev_cs_w),
        "fatal_poisson_count": poisson_trend(wyears, fatal_cs_w),
        "rate_2013": round(tot_rates_w[0], 3),
        "rate_2024": round(tot_rates_w[-1], 3),
        "rate_change_pct": change_pct(tot_rates_w[0], tot_rates_w[-1]),
        "count_2013": tot_cs_w[0], "count_2024": tot_cs_w[-1],
        "count_change_pct": change_pct(tot_cs_w[0], tot_cs_w[-1]),
        "injury_2013": inj_cs_w[0], "injury_2024": inj_cs_w[-1],
        "injury_change_pct": change_pct(inj_cs_w[0], inj_cs_w[-1]),
        "severe_2013": sev_cs_w[0], "severe_2024": sev_cs_w[-1],
        "fatal_2013": fatal_cs_w[0], "fatal_2024": fatal_cs_w[-1],
    }

    # ---------------- 4. no-injury structure ----------------
    # category x no-injury chi2 (12 x 2) main window
    tab_ni = [[r["no_injury_n"], r["n"] - r["no_injury_n"]] for r in main_cat_rows]
    ni_chi2 = chi2_cramers(tab_ni)
    # per year no-injury share with Wilson CI
    annual_ni = []
    for y in wyears:
        n = at_by_year[y]["marked_n"]
        k = at_by_year[y]["no_injury_00"]
        annual_ni.append({"year": y, "no_injury_n": k, "n": n, "pct": pct(k, n),
                          "ci95": wilson(k, n)})
    # marked-to-injury ratio series (marked events / all injury records)
    ratio_series = []
    for y in years:
        rr = bp_by_year[y]["marked_to_injury_ratio"]
        ratio_series.append({"year": y, "marked_n": bp_by_year[y]["marked_n"],
                             "all_injury_records": bp_by_year[y]["all_injury_records"],
                             "ratio": rr})
    ratio_main_vals = [bp_by_year[y]["marked_to_injury_ratio"] for y in wyears]
    ratio_full_vals = [bp_by_year[y]["marked_to_injury_ratio"] for y in years]
    no_injury = {
        "overall_main": {"no_injury_n": main_total_tbl["no_injury_n"], "n": main_total_tbl["n"],
                         "pct": main_total_tbl["no_injury_pct"],
                         "ci95": [main_total_tbl["no_injury_ci95_low"], main_total_tbl["no_injury_ci95_high"]]},
        "overall_full": {"no_injury_n": full_total_tbl["no_injury_n"], "n": full_total_tbl["n"],
                         "pct": full_total_tbl["no_injury_pct"],
                         "ci95": [full_total_tbl["no_injury_ci95_low"], full_total_tbl["no_injury_ci95_high"]]},
        "category_no_injury_chi2": ni_chi2,
        "category_no_injury_table": [
            {"category": r["category"], "n": r["n"], "no_injury_n": r["no_injury_n"],
             "no_injury_pct": r["no_injury_pct"], "ci95": [r["no_injury_ci95_low"], r["no_injury_ci95_high"]],
             "injury_n": r["injury_n"], "injury_pct": r["injury_pct"]}
            for r in main_cat_rows
        ],
        "annual_no_injury": annual_ni,
        "ratio_2013": round(ratio_main_vals[0], 3), "ratio_2024": round(ratio_main_vals[-1], 3),
        "ratio_2000": round(ratio_full_vals[0], 3),
        "ratio_trend_main_ols": ols_loglin(wyears, ratio_main_vals),
        "ratio_trend_full_ols": ols_loglin(years, ratio_full_vals),
        "ratio_series": ratio_series,
    }

    # ---------------- 5. coal vs metal ----------------
    def cm_block(y_list):
        out = {}
        for ind, label in (("C", "coal"), ("M", "metal_nonmetal")):
            hkey = "coal_hours" if ind == "C" else "metal_hours"
            cs = []
            for y in y_list:
                row = cm_tbl
                # derive from annual totals rows: coal_n / metal_n
                cs.append(at_by_year[y]["coal_n"] if ind == "C" else at_by_year[y]["metal_n"])
            hs = [hrs[y][hkey] for y in y_list]
            rs = [200000.0 * c / h for c, h in zip(cs, hs)]
            out[label] = {
                "n": sum(cs), "hours": sum(hs),
                "rate_2000": round(200000.0 * cs[0] / hs[0], 3) if y_list[0] == 2000 else None,
                "rate_first": round(rs[0], 3), "rate_last": round(rs[-1], 3),
                "rate_change_pct": change_pct(rs[0], rs[-1]),
                "poisson_count": poisson_trend(y_list, cs),
                "poisson_rate": poisson_trend(y_list, cs, offset=hs),
            }
        return out

    cm_full = cm_block(years)
    cm_main = cm_block(wyears)
    # test row from CSV
    cm_test = next(r for r in cm_tbl if r["mine_type"] == "TEST")
    cm_test_parsed = {
        "chi2": float(cm_test["test_chi2"]), "df": int(cm_test["test_df"]),
        "p": float(cm_test["test_p"]), "cramer_v": float(cm_test["test_cramer_v"]),
        "n": int(cm_test["n"]), "min_expected": float(cm_test["test_min_expected"]),
    }
    top5 = {}
    for label in ("COAL", "METAL_NONMETAL"):
        rows = [r for r in cm_tbl if r["mine_type"] == label and r["category"] not in ("TOTAL",) and "CHI2" not in r["category"]]
        rows_sorted = sorted(rows, key=lambda r: -int(r["n"]))[:5]
        top5[label] = [{"category": r["category"], "n": int(r["n"]),
                        "share_pct": float(r["share_within_type_pct"])} for r in rows_sorted]
    # coal share marked vs unmarked
    mk_coal_full = sum(bp_by_year[y]["coal_marked_n"] for y in years)
    um_coal_full = sum(bp_by_year[y]["unmarked_coal_n"] for y in years)
    um_total_full = sum(bp_by_year[y]["unmarked_coal_n"] + bp_by_year[y]["unmarked_metal_n"] for y in years)
    mk_coal_main = sum(bp_by_year[y]["coal_marked_n"] for y in wyears)
    um_coal_main = sum(bp_by_year[y]["unmarked_coal_n"] for y in wyears)
    um_total_main = sum(bp_by_year[y]["unmarked_coal_n"] + bp_by_year[y]["unmarked_metal_n"] for y in wyears)
    # per-category coal share main
    cat_coal_share = {r["category"]: {"coal_n": r["coal_n"], "coal_pct": r["coal_pct"]} for r in main_cat_rows}
    coal_metal = {
        "full_2000_2024": cm_full,
        "main_2013_2024": cm_main,
        "category_x_minetype_main": cm_test_parsed,
        "top5_by_minetype": top5,
        "coal_share_marked_vs_unmarked_full": {"marked_coal_pct": pct(mk_coal_full, total_marked),
                                                "unmarked_coal_pct": pct(um_coal_full, um_total_full),
                                                "marked_coal_n": mk_coal_full, "unmarked_coal_n": um_coal_full},
        "coal_share_marked_vs_unmarked_main": {"marked_coal_pct": pct(mk_coal_main, main_marked),
                                                "unmarked_coal_pct": pct(um_coal_main, um_total_main),
                                                "marked_coal_n": mk_coal_main, "unmarked_coal_n": um_coal_main},
        "category_coal_share_main": cat_coal_share,
    }

    # ---------------- 6. breakpoint diagnostics ----------------
    full_tot_cs = [at_by_year[y]["marked_n"] for y in years]
    full_off = [hrs[y]["all_hours"] for y in years]
    full_rates = [200000.0 * c / h for c, h in zip(full_tot_cs, full_off)]
    full_all_inj = [bp_by_year[y]["all_injury_records"] for y in years]
    yrs_no2020 = [y for y in years if y != 2020]
    full_block = {
        "count_2000": full_tot_cs[0], "count_2024": full_tot_cs[-1],
        "change_pct": change_pct(full_tot_cs[0], full_tot_cs[-1]),
        "rate_2000": round(full_rates[0], 3), "rate_2024": round(full_rates[-1], 3),
        "ols_count": ols_loglin(years, full_tot_cs),
        "poisson_count": poisson_trend(years, full_tot_cs),
        "poisson_rate": poisson_trend(years, full_tot_cs, offset=full_off),
        "excl_2020_ols_count": ols_loglin(yrs_no2020, [at_by_year[y]["marked_n"] for y in yrs_no2020]),
        "excl_2020_poisson_rate": poisson_trend(yrs_no2020, [at_by_year[y]["marked_n"] for y in yrs_no2020],
                                                offset=[hrs[y]["all_hours"] for y in yrs_no2020]),
        "all_injury_records_2000": full_all_inj[0], "all_injury_records_2024": full_all_inj[-1],
        "all_injury_records_ols": ols_loglin(years, full_all_inj),
    }

    def cat_minetype(year, cat, ind):
        return sum(1 for r in events if int(r["CAL_YR"]) == year
                   and r["IMMED_NOTIFY"] == cat and r["COAL_METAL_IND"] == ind)

    def decomp(y_a, y_b):
        cat_out = {}
        for cat in CATEGORIES:
            ca = cat_year[cat][y_a]
            cb = cat_year[cat][y_b]
            cat_out[cat] = {"before": ca, "after": cb, "delta": cb - ca,
                            "coal": {"before": cat_minetype(y_a, cat, "C"), "after": cat_minetype(y_b, cat, "C")},
                            "metal": {"before": cat_minetype(y_a, cat, "M"), "after": cat_minetype(y_b, cat, "M")}}
        tot_a = at_by_year[y_a]
        tot_b = at_by_year[y_b]
        return {
            "years": [y_a, y_b],
            "total_marked": {"before": tot_a["marked_n"], "after": tot_b["marked_n"],
                             "delta": tot_b["marked_n"] - tot_a["marked_n"]},
            "all_accidents": {"before": tot_a["all_accidents"], "after": tot_b["all_accidents"],
                              "delta": tot_b["all_accidents"] - tot_a["all_accidents"]},
            "marked_share_pct": {"before": tot_a["marked_share_pct"], "after": tot_b["marked_share_pct"]},
            "by_category": cat_out,
            "by_minetype": {
                "coal_marked": {"before": bp_by_year[y_a]["coal_marked_n"], "after": bp_by_year[y_b]["coal_marked_n"]},
                "metal_marked": {"before": bp_by_year[y_a]["metal_marked_n"], "after": bp_by_year[y_b]["metal_marked_n"]},
                "all_coal_accidents": {"before": bp_by_year[y_a]["all_coal_n"], "after": bp_by_year[y_b]["all_coal_n"]},
            },
            "not_marked_vs_nvf": {
                "not_marked": {"before": tot_a["not_marked_n"], "after": tot_b["not_marked_n"]},
                "no_value_found": {"before": tot_a["no_value_found_n"], "after": tot_b["no_value_found_n"]},
            },
        }

    breakpoint_diag = {
        "full_totals": full_block,
        "break_2002_2003": decomp(2002, 2003),
        "break_2011_2012": decomp(2011, 2012),
        "direction_mismatch_main_vs_full": direction_mismatch,
        "year_profile_full": [
            {"year": y, "all_accidents": at_by_year[y]["all_accidents"], "marked_n": at_by_year[y]["marked_n"],
             "marked_share_pct": at_by_year[y]["marked_share_pct"],
             "not_marked_n": at_by_year[y]["not_marked_n"],
             "no_value_found_n": at_by_year[y]["no_value_found_n"],
             "all_injury_records": bp_by_year[y]["all_injury_records"],
             "marked_to_injury_ratio": bp_by_year[y]["marked_to_injury_ratio"]}
            for y in years
        ],
    }

    # ---------------- 7. mine fire descriptive ----------------
    mf_series = [cat_year["MINE FIRE"][y] for y in wyears]
    mf_coal = sum(int(r["coal_n"]) for r in main_cat_rows if r["category"] == "MINE FIRE")
    mf_row = next(r for r in main_cat_rows if r["category"] == "MINE FIRE")
    mine_fire = {
        "series_2013_2024": mf_series,
        "n_main": mf_row["n"], "coal_n": mf_coal, "metal_n": mf_row["metal_n"],
        "no_injury_n": mf_row["no_injury_n"], "no_injury_pct": mf_row["no_injury_pct"],
        "fatal_01": mf_row["fatal_01"],
        "poisson_count": poisson_trend(wyears, mf_series),
        "poisson_rate": poisson_trend(wyears, mf_series, offset=tot_off_w),
        "change_2013_2024_pct": change_pct(mf_series[0], mf_series[-1]),
        "y2013": mf_series[0], "y2024": mf_series[-1],
    }

    # ---------------- 8. sensitivity ----------------
    s1_years = [y for y in wyears if y != 2020]
    s1_cs = [at_by_year[y]["marked_n"] for y in s1_years]
    s1_off = [hrs[y]["all_hours"] for y in s1_years]
    s1 = {"n_marked": sum(s1_cs), "poisson_count": poisson_trend(s1_years, s1_cs),
          "poisson_rate": poisson_trend(s1_years, s1_cs, offset=s1_off),
          "ols_count": ols_loglin(s1_years, s1_cs)}
    s2_years = list(range(W0, 2023 + 1))
    s2_cs = [at_by_year[y]["marked_n"] for y in s2_years]
    s2_off = [hrs[y]["all_hours"] for y in s2_years]
    s2 = {"n_marked": sum(s2_cs), "poisson_count": poisson_trend(s2_years, s2_cs),
          "poisson_rate": poisson_trend(s2_years, s2_cs, offset=s2_off),
          "ols_count": ols_loglin(s2_years, s2_cs)}
    s3_years = list(range(2005, 2025))
    s3_cs = [at_by_year[y]["marked_n"] for y in s3_years]
    s3_off = [hrs[y]["all_hours"] for y in s3_years]
    s3 = {"n_marked": sum(s3_cs), "poisson_count": poisson_trend(s3_years, s3_cs),
          "poisson_rate": poisson_trend(s3_years, s3_cs, offset=s3_off),
          "ols_count": ols_loglin(s3_years, s3_cs)}
    s4 = {"coal_only_main": cm_main["coal"], "metal_only_main": cm_main["metal_nonmetal"]}
    # S5 broad severe 01-04 main window
    main_events = [r for r in events if W0 <= int(r["CAL_YR"]) <= W1]
    broad_n = sum(1 for r in main_events if r["DEGREE_INJURY_CD"] in BROAD_SEV_CODES)
    s5 = {"broad_severe_n": broad_n, "pct": pct(broad_n, len(main_events)),
          "n": len(main_events), "ci95": wilson(broad_n, len(main_events))}
    # S6 exclude degree missing
    miss_main = sum(1 for r in main_events if r["degree_missing"] == "1")
    ev_nonmiss = [r for r in events if r["degree_missing"] != "1"]
    nm_noinj_main = sum(1 for r in main_events if r["no_injury_00"] == "1")
    nm_inj_main = sum(1 for r in main_events if r["injury_record"] == "1")
    n_main_nm = len(main_events) - miss_main
    noinj_full = sum(1 for r in events if r["no_injury_00"] == "1")
    inj_full = sum(1 for r in events if r["injury_record"] == "1")
    s6 = {
        "main_missing_n": miss_main,
        "main_n_after_exclusion": n_main_nm,
        "main_no_injury_pct": pct(nm_noinj_main, n_main_nm),
        "main_injury_pct": pct(nm_inj_main, n_main_nm),
        "full_missing_n": sum(1 for r in events if r["degree_missing"] == "1"),
        "full_n_after_exclusion": len(ev_nonmiss),
        "full_no_injury_pct": pct(noinj_full, len(ev_nonmiss)),
        "full_injury_pct": pct(inj_full, len(ev_nonmiss)),
    }
    # S7 exclude small categories from main window
    excl_cats = {"EXPLOSIVES", "IMPOUNDING DAM", "OUTBURST"}
    s7_cs = [sum(cat_year[c][y] for c in CATEGORIES if c not in excl_cats) for y in wyears]
    s7_n = sum(s7_cs)
    s7_share = {c: pct(sum(cat_year[c][y] for y in wyears), s7_n) for c in CATEGORIES if c not in excl_cats}
    s7 = {"n_marked": s7_n, "poisson_count": poisson_trend(wyears, s7_cs),
          "poisson_rate": poisson_trend(wyears, s7_cs, offset=tot_off_w),
          "ols_count": ols_loglin(wyears, s7_cs),
          "shares_pct": s7_share}
    # S8 marked share of all accidents trend main window
    shares_main = [at_by_year[y]["marked_share_pct"] for y in wyears]
    s8 = {"share_2013": shares_main[0], "share_2024": shares_main[-1],
          "ols_loglin": ols_loglin(wyears, shares_main),
          "min": min(shares_main), "max": max(shares_main)}
    sensitivity = {
        "S1_excl_2020": s1, "S2_2013_2023": s2, "S3_2005_2024": s3,
        "S4_coal_only": s4["coal_only_main"], "S4_metal_only": s4["metal_only_main"],
        "S5_broad_severe_01_04": s5, "S6_excl_degree_missing": s6,
        "S7_excl_small_categories": s7, "S8_marked_share_trend": s8,
    }

    # ---------------- 9. year series main ----------------
    year_series = []
    for y in wyears:
        n = at_by_year[y]["marked_n"]
        k = at_by_year[y]["no_injury_00"]
        year_series.append({
            "year": y, "marked_n": n, "no_injury_00": k, "no_injury_share_pct": pct(k, n),
            "no_injury_ci95": wilson(k, n),
            "injury_record": at_by_year[y]["injury_record"],
            "severe_01_02": at_by_year[y]["severe_01_02"],
            "fatal_01": at_by_year[y]["fatal_01"],
            "all_hours": at_by_year[y]["all_hours"],
            "marked_rate_per_200k": at_by_year[y]["marked_rate_per_200k"],
            "injury_rate_per_200k": at_by_year[y]["injury_rate_per_200k"],
            "all_accidents": at_by_year[y]["all_accidents"],
            "marked_share_pct": at_by_year[y]["marked_share_pct"],
        })

    out = {
        "study": "round-016 candidate 2: MSHA immediately reportable events (IMMED_NOTIFY 12 categories), 2000-2024",
        "definitions": {
            "marked_event": "IMMED_NOTIFY in 12 statutory categories (IMMED_NOTIFY_CD 01-12)",
            "no_injury": "DEGREE_INJURY_CD 00 (accident only)",
            "injury_record": "DEGREE_INJURY_CD in 01-07,10",
            "severe": "DEGREE_INJURY_CD in 01,02",
            "fatal": "DEGREE_INJURY_CD 01",
            "primary_window": "2013-2024",
            "background_window": "2000-2024",
            "rate": "events per 200,000 employee-hours, MinesProdYearly all subunits all mine types",
            "trend": "Poisson GLM annual log change; rate trend with log(hours) offset; OLS log-linear sensitivity",
        },
        "sample_flow": sample_flow,
        "main_category_table": main_tbl,
        "full_category_table": full_tbl,
        "category_trends_main": {
            "n_ge_100": [c for c in CATEGORIES if sum(cat_year[c][y] for y in wyears) >= 100],
            "n_lt_100": SMALL_CATS,
            "poisson_count": poisson_count_main,
            "poisson_rate": poisson_rate_main,
            "ols_rate": ols_rate_main,
            "poisson_count_full_period": poisson_count_full,
        },
        "totals_main": totals_main,
        "no_injury_structure": no_injury,
        "coal_metal": coal_metal,
        "breakpoint_diagnostics": breakpoint_diag,
        "mine_fire": mine_fire,
        "sensitivity": sensitivity,
        "year_series_main": year_series,
    }
    res_path = D2 / "results_stage2.json"
    res_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---------------- 10. 结果.md ----------------
    lines = []
    A = lines.append
    A("# 阶段 2 结果 · round-016 候选 2（美国矿山法定立即报告事件 12 类，MSHA 2000–2024）")
    A("")
    A("## 1. 样本与口径")
    A("")
    sf = sample_flow
    A(f"2000–2024 年 MSHA 事故记录 {sf['accidents_2000_2024']:,} 条，"
      f"其中 12 类法定立即报告标记事件 {sf['marked_2000_2024']:,} 条（{sf['marked_share_2000_2024_pct']}%）。"
      f"主窗口 2013–2024 年标记事件 {sf['main_marked_2013_2024']:,} 条，年均 {sf['main_marked_annual_avg']} 条，"
      f"煤矿 {sf['main_coal_n']:,} 条（{sf['main_coal_pct']}%）与金属非金属 {sf['main_metal_n']:,} 条（{sf['main_metal_pct']}%）。"
      f"主窗口无伤害事故 {sf['main_no_injury_n']:,} 条（{sf['main_no_injury_pct']}%，"
      f"95% CI {sf['main_no_injury_ci'][0]:.2f} 至 {sf['main_no_injury_ci'][1]:.2f}），"
      f"伤害记录 {sf['main_injury_n']:,} 条（{sf['main_injury_pct']}%），"
      f"严重伤害 {sf['main_severe_n']} 条（{sf['main_severe_pct']}%），死亡编码 {sf['main_fatal_n']} 条（{sf['main_fatal_pct']}%）。"
      f"主窗口另有自然原因 08 共 {sf['main_deg_08']} 条、非雇员 09 共 {sf['main_deg_09']} 条、问号 {sf['main_deg_question']} 条，不计入伤害口径。")
    A("")
    A(f"主窗口工时 {sf['main_hours']:,} 小时（煤矿 {sf['main_coal_hours']:,} 与金属非金属 {sf['main_metal_hours']:,}），"
      f"2013 年事件率 {sf['main_rate_2013']} 与 2024 年 {sf['main_rate_2024']}/20 万工时，"
      f"2013 年 {sf['main_count_2013']} 条与 2024 年 {sf['main_count_2024']} 条（{sf['main_change_2013_2024_pct']}%）。"
      f"主窗口 12 类中 n 大于等于 100 的 9 类估计趋势，n 小于 100 的 4 类为场外伤害 98、突出 41、爆炸物 39 与尾矿坝 20，只作描述。")
    A("")
    A("## 2. 主窗口类别构成（2013–2024）")
    A("")
    A("| 类别 | n | 构成%（95% CI） | 无伤害（%） | 伤害记录 | 严重 01+02 | 死亡 01 | 煤矿% | 2013 | 2024 | 变化% |")
    A("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in main_cat_rows:
        A(f"| {r['category']} | {r['n']:,} | {r['share_pct']:.2f}（{r['share_ci95_low']:.2f}–{r['share_ci95_high']:.2f}） | "
          f"{r['no_injury_pct']:.2f} | {r['injury_n']:,} | {r['severe_01_02']} | {r['fatal_01']} | "
          f"{r['coal_pct']:.2f} | {r['y2013']} | {r['y2024']} | {r['change_2013_2024_pct']} |")
    r = main_total_tbl
    A(f"| TOTAL | {r['n']:,} | 100.00 | {r['no_injury_pct']:.2f}（{r['no_injury_ci95_low']:.2f}–{r['no_injury_ci95_high']:.2f}） | "
      f"{r['injury_n']:,} | {r['severe_01_02']} | {r['fatal_01']} | {r['coal_pct']:.2f} | {r['y2013']} | {r['y2024']} | {r['change_2013_2024_pct']} |")
    A("")
    A("全期 2000–2024 年 12 类构成与主窗口对照见 `notify_category_table_2000_2024.csv`。")
    A("")
    A("| 类别 | n | 构成%（95% CI） | 无伤害（%） | 伤害记录 | 严重 01+02 | 死亡 01 | 煤矿% | 2000 | 2024 | 变化% |")
    A("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for x in full_cat_rows:
        A(f"| {x['category']} | {x['n']:,} | {x['share_pct']:.2f}（{x['share_ci95_low']:.2f}–{x['share_ci95_high']:.2f}） | "
          f"{x['no_injury_n']:,}（{x['no_injury_pct']:.2f}） | {x['injury_n']:,} | {x['severe_01_02']:,} | {x['fatal_01']:,} | "
          f"{x['coal_pct']:.2f} | {x['y2000']} | {x['y2024']} | {x['change_2000_2024_pct']} |")
    r = full_total_tbl
    A(f"| TOTAL | {r['n']:,} | 100.00 | {r['no_injury_n']:,}（{r['no_injury_pct']:.2f}） | {r['injury_n']:,} | "
      f"{r['severe_01_02']:,} | {r['fatal_01']:,} | {r['coal_pct']:.2f} | {r['y2000']} | {r['y2024']} | {r['change_2000_2024_pct']} |")
    A("")
    A(f"全期合计 {full_total_tbl['n']:,} 条，无伤害 {full_total_tbl['no_injury_n']:,} 条（{full_total_tbl['no_injury_pct']}%），"
      f"伤害记录 {full_total_tbl['injury_n']:,} 条（{full_total_tbl['injury_pct']}%），严重 {full_total_tbl['severe_01_02']:,} 条（{full_total_tbl['severe_pct']:.2f}%），"
      f"死亡编码 {full_total_tbl['fatal_01']:,} 条（{full_total_tbl['fatal_pct']:.2f}%），煤矿占比 {full_total_tbl['coal_pct']}%。")
    A("")
    A("## 3. 类别趋势（2013–2024）")
    A("")
    A("| 类别 | 计数 Poisson 年变化%（95% CI） | p | 率 Poisson 年变化%（95% CI） | p | OLS 计数年变化%（95% CI，R²） |")
    A("|---|---:|---:|---:|---:|---:|")
    for cat in [c for c in CATEGORIES if c not in SMALL_CATS]:
        pc = poisson_count_main[cat]
        pr = poisson_rate_main[cat]
        ol = ols_loglin(wyears, [cat_year[cat][y] for y in wyears])
        A(f"| {cat} | {pc['annual_change_pct']:.3f}（{pc['ci95_pct'][0]:.3f} 至 {pc['ci95_pct'][1]:.3f}） | {pc['p']:.3g} | "
          f"{pr['annual_change_pct']:.3f}（{pr['ci95_pct'][0]:.3f} 至 {pr['ci95_pct'][1]:.3f}） | {pr['p']:.3g} | "
          f"{ol['annual_change_pct']:.3f}（{ol['ci95_pct'][0]:.3f} 至 {ol['ci95_pct'][1]:.3f}，{ol['r2']:.3f}） |")
    A("")
    small_desc = []
    for cat in SMALL_CATS:
        row = next(x for x in main_cat_rows if x["category"] == cat)
        small_desc.append(f"{cat} {row['n']}（2013 年 {row['y2013']} 至 2024 年 {row['y2024']}，变化 {row['change_2013_2024_pct']}%）")
    A("n 小于 100 的 4 类只作描述：" + "，".join(small_desc) + "。")
    A("")
    tm = totals_main
    A(f"主窗口合计标记事件 Poisson 计数趋势 {tm['poisson_count']['annual_change_pct']:.3f}%/年"
      f"（95% CI {fmt_ci(tm['poisson_count']['ci95_pct'])}，p={fmt_p(tm['poisson_count']['p'])}），"
      f"带工时偏移的率 Poisson 趋势 {tm['poisson_rate']['annual_change_pct']:.3f}%/年"
      f"（95% CI {fmt_ci(tm['poisson_rate']['ci95_pct'])}，p={fmt_p(tm['poisson_rate']['p'])}），"
      f"对数线性 OLS 计数 {tm['ols_count']['annual_change_pct']:.3f}%/年（R²={tm['ols_count']['r2']:.4f}），"
      f"率 OLS {tm['ols_rate']['annual_change_pct']:.3f}%/年（R²={tm['ols_rate']['r2']:.4f}）。"
      f"主窗口事件率由 {tm['rate_2013']} 降至 {tm['rate_2024']}（{tm['rate_change_pct']}%），计数由 {tm['count_2013']} 降至 {tm['count_2024']}（{tm['count_change_pct']}%）。")
    A("")
    A(f"主窗口内伤害记录 Poisson 计数趋势 {tm['injury_record_poisson_count']['annual_change_pct']:.3f}%/年"
      f"（95% CI {fmt_ci(tm['injury_record_poisson_count']['ci95_pct'])}，p={tm['injury_record_poisson_count']['p']:.3g}），"
      f"由 {tm['injury_2013']} 降至 {tm['injury_2024']}（{tm['injury_change_pct']}%）。"
      f"严重 01+02 计数趋势 {tm['severe_poisson_count']['annual_change_pct']:.3f}%/年"
      f"（p={tm['severe_poisson_count']['p']:.3g}），死亡 01 计数趋势 {tm['fatal_poisson_count']['annual_change_pct']:.3f}%/年"
      f"（p={tm['fatal_poisson_count']['p']:.3g}）。")
    A("")
    A("## 4. 无伤害事件结构与事件—伤害背离")
    A("")
    ni = no_injury
    oc = ni["category_no_injury_chi2"]
    A(f"主窗口无伤害占比 {ni['overall_main']['pct']}%（95% CI {fmt_ci(ni['overall_main']['ci95'])}，"
      f"{ni['overall_main']['no_injury_n']}/{ni['overall_main']['n']}），全期 {ni['overall_full']['pct']}%"
      f"（{fmt_ci(ni['overall_full']['ci95'])}）。类别与无伤害二分割联表 chi2={oc['chi2']:.3f}，df={oc['df']}，"
      f"p={fmt_p(oc['p'])}，Cramér V={oc['cramer_v']}，最小期望 {oc['min_expected']}。")
    A("")
    high_ni = [r for r in main_cat_rows if r["no_injury_pct"] >= 75.0]
    low_ni = [r for r in main_cat_rows if r["no_injury_pct"] < 75.0]
    A("12 类无伤害占比差异极大：无伤害占比不低于 75% 的 " + str(len(high_ni)) + " 类为 " + "、".join(
        f"{r['category']} {r['no_injury_n']}/{r['n']}（{r['no_injury_pct']}%）" for r in high_ni) +
      "，低于 75% 的 " + str(len(low_ni)) + " 类为 " + "、".join(
        f"{r['category']} {r['no_injury_pct']}%" for r in low_ni) +
      "。前者多为设备设施类事件，后者中 SERIOUS INJURY、DEATH 与 OFFSITE INJURY 按定义以伤害记录为门槛。")
    A("")
    A("年度无伤害占比（2013–2024）：" + "，".join(
        f"{x['year']} 年 {x['pct']}%（{x['ci95'][0]}–{x['ci95'][1]}）" for x in ni["annual_no_injury"]) + "。")
    A("")
    A(f"标记事件与全部伤害记录之比 2013 年 {ni['ratio_2013']} 与 2024 年 {ni['ratio_2024']}，"
      f"主窗口 OLS 对数线性年变化 {ni['ratio_trend_main_ols']['annual_change_pct']:.3f}%"
      f"（95% CI {fmt_ci(ni['ratio_trend_main_ols']['ci95_pct'])}，p={ni['ratio_trend_main_ols']['p']:.3g}）。"
      f"全期 2000 年 {ni['ratio_2000']} 与 2024 年 {ni['ratio_2024']}，全期 OLS 年变化 {ni['ratio_trend_full_ols']['annual_change_pct']:.3f}%"
      f"（95% CI {fmt_ci(ni['ratio_trend_full_ols']['ci95_pct'])}，p={ni['ratio_trend_full_ols']['p']:.3g}）。")
    A("")
    A("## 5. 煤矿与金属非金属")
    A("")
    cmf = coal_metal["full_2000_2024"]
    cmm = coal_metal["main_2013_2024"]
    A(f"全期 2000–2024 年煤矿标记事件 {cmf['coal']['n']:,} 条，率由 {cmf['coal']['rate_first']} 降至 {cmf['coal']['rate_last']}/20 万工时"
      f"（Poisson 率趋势 {cmf['coal']['poisson_rate']['annual_change_pct']:.3f}%/年，p={fmt_p(cmf['coal']['poisson_rate']['p'])}），"
      f"金属非金属 {cmf['metal_nonmetal']['n']:,} 条，率由 {cmf['metal_nonmetal']['rate_first']} 降至 {cmf['metal_nonmetal']['rate_last']}"
      f"（{cmf['metal_nonmetal']['poisson_rate']['annual_change_pct']:.3f}%/年，p={fmt_p(cmf['metal_nonmetal']['poisson_rate']['p'])}）。")
    A("")
    A(f"主窗口 2013–2024 年煤矿标记事件 {cmm['coal']['n']:,} 条（率 {cmm['coal']['rate_first']} 至 {cmm['coal']['rate_last']}，"
      f"趋势 {cmm['coal']['poisson_rate']['annual_change_pct']:.3f}%/年，p={cmm['coal']['poisson_rate']['p']:.3g}），"
      f"金属非金属 {cmm['metal_nonmetal']['n']:,} 条（率 {cmm['metal_nonmetal']['rate_first']} 至 {cmm['metal_nonmetal']['rate_last']}，"
      f"趋势 {cmm['metal_nonmetal']['poisson_rate']['annual_change_pct']:.3f}%/年，p={cmm['metal_nonmetal']['poisson_rate']['p']:.3g}）。")
    cmt = coal_metal["category_x_minetype_main"]
    A("")
    A(f"主窗口类别与矿种列联表 chi2={cmt['chi2']:.3f}，df={cmt['df']}，p={cmt['p']:.3g}，Cramér V={cmt['cramer_v']}（n={cmt['n']:,}）。"
      f"煤矿前五类：" + "、".join(f"{x['category']} {x['n']:,}（{x['share_pct']}%）" for x in coal_metal["top5_by_minetype"]["COAL"]) +
      "。金属非金属前五类：" + "、".join(f"{x['category']} {x['n']:,}（{x['share_pct']}%）" for x in coal_metal["top5_by_minetype"]["METAL_NONMETAL"]) + "。")
    A("")
    csu = coal_metal["coal_share_marked_vs_unmarked_full"]
    A(f"标记记录与未标记记录的煤矿占比：全期 {csu['marked_coal_pct']}% 对 {csu['unmarked_coal_pct']}%，"
      f"主窗口 {coal_metal['coal_share_marked_vs_unmarked_main']['marked_coal_pct']}% 对 "
      f"{coal_metal['coal_share_marked_vs_unmarked_main']['unmarked_coal_pct']}%。")
    A("")
    A("## 6. 断点诊断与全期背景")
    A("")
    fb = breakpoint_diag["full_totals"]
    A(f"全期 2000–2024 年标记事件由 {fb['count_2000']} 降至 {fb['count_2024']}（{fb['change_pct']}%），"
      f"事件率由 {fb['rate_2000']} 降至 {fb['rate_2024']}/20 万工时。全期对数线性 OLS 计数年变化 {fb['ols_count']['annual_change_pct']:.3f}%"
      f"（95% CI {fmt_ci(fb['ols_count']['ci95_pct'])}，p={fmt_p(fb['ols_count']['p'])}，R²={fb['ols_count']['r2']:.4f}），"
      f"Poisson 计数 {fb['poisson_count']['annual_change_pct']:.3f}%/年，带工时偏移率 Poisson {fb['poisson_rate']['annual_change_pct']:.3f}%/年。"
      f"剔除 2020 年后 OLS 计数 {fb['excl_2020_ols_count']['annual_change_pct']:.3f}% 与率 Poisson {fb['excl_2020_poisson_rate']['annual_change_pct']:.3f}%/年。"
      f"全部伤害记录由 {fb['all_injury_records_2000']:,} 降至 {fb['all_injury_records_2024']:,}（{fb['all_injury_records_ols']['annual_change_pct']:.3f}%/年）。")
    A("")
    b2 = breakpoint_diag["break_2002_2003"]
    A(f"2002 至 2003 年：NOT MARKED 由 {b2['not_marked_vs_nvf']['not_marked']['before']:,} 降至 "
      f"{b2['not_marked_vs_nvf']['not_marked']['after']:,}，NO VALUE FOUND 由 {b2['not_marked_vs_nvf']['no_value_found']['before']:,} "
      f"升至 {b2['not_marked_vs_nvf']['no_value_found']['after']:,}，标记总量由 {b2['total_marked']['before']:,} 降至 "
      f"{b2['total_marked']['after']:,}，全部事故由 {b2['all_accidents']['before']:,} 降至 {b2['all_accidents']['after']:,}，"
      f"标记占比 {b2['marked_share_pct']['before']}% 至 {b2['marked_share_pct']['after']}%。分项变化最大：" +
      "、".join(f"{name} {c['before']}→{c['after']}（{c['delta']:+d}）" for name, c in
               sorted(b2['by_category'].items(), key=lambda kv: kv[1]['delta'])[:4]) + "。")
    A("")
    b3 = breakpoint_diag["break_2011_2012"]
    A(f"2011 至 2012 年：标记总量由 {b3['total_marked']['before']:,} 降至 {b3['total_marked']['after']:,}（{b3['total_marked']['delta']:+d}），"
      f"全部事故由 {b3['all_accidents']['before']:,} 降至 {b3['all_accidents']['after']:,}，标记占比 {b3['marked_share_pct']['before']}% 至 {b3['marked_share_pct']['after']}%。"
      f"ROOF FALL {b3['by_category']['ROOF FALL']['before']}→{b3['by_category']['ROOF FALL']['after']}"
      f"（煤矿 {b3['by_category']['ROOF FALL']['coal']['before']}→{b3['by_category']['ROOF FALL']['coal']['after']}，"
      f"金属非金属 {b3['by_category']['ROOF FALL']['metal']['before']}→{b3['by_category']['ROOF FALL']['metal']['after']}），"
      f"SERIOUS INJURY {b3['by_category']['SERIOUS INJURY']['before']}→{b3['by_category']['SERIOUS INJURY']['after']}"
      f"（煤矿 {b3['by_category']['SERIOUS INJURY']['coal']['before']}→{b3['by_category']['SERIOUS INJURY']['coal']['after']}，"
      f"金属非金属 {b3['by_category']['SERIOUS INJURY']['metal']['before']}→{b3['by_category']['SERIOUS INJURY']['metal']['after']}）。")
    A("")
    A("全期与主窗口 Poisson 计数趋势方向相反的类别：" + "，".join(
        f"{x['category']}（全期 {x['full_2000_2024_annual_change_pct']:.3f}% 对主窗口 {x['main_2013_2024_annual_change_pct']:.3f}%）"
        for x in direction_mismatch) if direction_mismatch else "无。")
    A("")
    A("年度序列（全部事故、标记事件、标记占比、NOT MARKED、NO VALUE FOUND、标记与伤害记录比）见 `notify_breakpoint_series.csv`。")
    A("")
    A("## 7. 矿井火灾专项描述")
    A("")
    mf = mine_fire
    A(f"主窗口矿井火灾 {mf['n_main']} 条，煤矿 {mf['coal_n']} 与金属非金属 {mf['metal_n']}，无伤害 {mf['no_injury_n']} 条（{mf['no_injury_pct']}%），"
      f"死亡编码 {mf['fatal_01']} 条。年度序列（2013–2024）" + "、".join(str(x) for x in mf['series_2013_2024']) +
      f"，由 2013 年 {mf['y2013']} 至 2024 年 {mf['y2024']}（{mf['change_2013_2024_pct']}%），"
      f"Poisson 计数趋势 {mf['poisson_count']['annual_change_pct']:.3f}%/年（95% CI {fmt_ci(mf['poisson_count']['ci95_pct'])}，p={mf['poisson_count']['p']:.3g}），"
      f"率 Poisson 趋势 {mf['poisson_rate']['annual_change_pct']:.3f}%/年（p={mf['poisson_rate']['p']:.3g}）。序列非单调，只作描述，不归因于设备、管理或报告规则变化。")
    A("")
    A("## 8. 敏感性分析")
    A("")
    ss = sensitivity
    def tr(blk, key="poisson_count"):
        return f"{blk[key]['annual_change_pct']:.3f}%（{fmt_ci(blk[key]['ci95_pct'])}，p={fmt_p(blk[key]['p'])}）"
    A(f"- S1 主窗口剔除 2020 年：n={ss['S1_excl_2020']['n_marked']:,}，计数 Poisson {tr(ss['S1_excl_2020'])}，"
      f"率 Poisson {tr(ss['S1_excl_2020'], 'poisson_rate')}，OLS {ss['S1_excl_2020']['ols_count']['annual_change_pct']:.3f}%。")
    A(f"- S2 2013–2023 年：n={ss['S2_2013_2023']['n_marked']:,}，计数 Poisson {tr(ss['S2_2013_2023'])}，"
      f"率 Poisson {tr(ss['S2_2013_2023'], 'poisson_rate')}。")
    A(f"- S3 2005–2024 年：n={ss['S3_2005_2024']['n_marked']:,}，计数 Poisson {tr(ss['S3_2005_2024'])}，"
      f"率 Poisson {tr(ss['S3_2005_2024'], 'poisson_rate')}。")
    A(f"- S4 仅煤矿：主窗口 n={ss['S4_coal_only']['n']:,}，率 {ss['S4_coal_only']['rate_first']} 至 {ss['S4_coal_only']['rate_last']}，"
      f"率 Poisson {tr(ss['S4_coal_only'], 'poisson_rate')}。仅金属非金属：n={ss['S4_metal_only']['n']:,}，"
      f"率 {ss['S4_metal_only']['rate_first']} 至 {ss['S4_metal_only']['rate_last']}，率 Poisson {tr(ss['S4_metal_only'], 'poisson_rate')}。")
    A(f"- S5 宽口径严重伤害 01 至 04：{ss['S5_broad_severe_01_04']['broad_severe_n']} 条（{ss['S5_broad_severe_01_04']['pct']}%，"
      f"95% CI {fmt_ci(ss['S5_broad_severe_01_04']['ci95'])}，n={ss['S5_broad_severe_01_04']['n']:,}）。")
    A(f"- S6 剔除问号伤害程度：主窗口问号 {ss['S6_excl_degree_missing']['main_missing_n']} 条，全期问号 "
      f"{ss['S6_excl_degree_missing']['full_missing_n']} 条。剔除后全期无伤害 {ss['S6_excl_degree_missing']['full_no_injury_pct']}% 与"
      f"伤害记录 {ss['S6_excl_degree_missing']['full_injury_pct']}%（n={ss['S6_excl_degree_missing']['full_n_after_exclusion']:,}），"
      f"主窗口无伤害 {ss['S6_excl_degree_missing']['main_no_injury_pct']}% 与伤害记录 {ss['S6_excl_degree_missing']['main_injury_pct']}%。")
    A(f"- S7 剔除爆炸物、尾矿坝与突出：主窗口 n={ss['S7_excl_small_categories']['n_marked']:,}，"
      f"计数 Poisson {tr(ss['S7_excl_small_categories'])}，率 Poisson {tr(ss['S7_excl_small_categories'], 'poisson_rate')}，"
      f"剔除后 ROOF FALL 构成 {ss['S7_excl_small_categories']['shares_pct']['ROOF FALL']}%、"
      f"SERIOUS INJURY {ss['S7_excl_small_categories']['shares_pct']['SERIOUS INJURY']}%、"
      f"HOISTING {ss['S7_excl_small_categories']['shares_pct']['HOISTING']}%。")
    A(f"- S8 以全部事故为分母的标记占比趋势（2013–2024）：2013 年 {ss['S8_marked_share_trend']['share_2013']}% 与 2024 年 "
      f"{ss['S8_marked_share_trend']['share_2024']}%，范围 {ss['S8_marked_share_trend']['min']}% 至 {ss['S8_marked_share_trend']['max']}%，"
      f"OLS 对数线性年变化 {ss['S8_marked_share_trend']['ols_loglin']['annual_change_pct']:.3f}%"
      f"（95% CI {fmt_ci(ss['S8_marked_share_trend']['ols_loglin']['ci95_pct'])}，p={ss['S8_marked_share_trend']['ols_loglin']['p']:.3g}）。")
    A("")
    A("## 9. 逐年序列（2013–2024）")
    A("")
    A("| 年份 | 标记事件 | 无伤害% | 伤害记录 | 严重 | 死亡 01 | 工时 | 事件率/20 万 | 全部事故 | 标记占比% |")
    A("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for x in year_series:
        A(f"| {x['year']} | {x['marked_n']} | {x['no_injury_share_pct']:.2f} | {x['injury_record']} | {x['severe_01_02']} | "
          f"{x['fatal_01']} | {x['all_hours']:,} | {x['marked_rate_per_200k']:.3f} | {x['all_accidents']:,} | {x['marked_share_pct']:.2f} |")
    A("")
    y2020 = next(x for x in year_series if x["year"] == 2020)
    A(f"2020 年标记事件 {y2020['marked_n']} 条，无伤害占比 {y2020['no_injury_share_pct']}%（95% CI "
      f"{y2020['no_injury_ci95'][0]}–{y2020['no_injury_ci95'][1]}），事件率 {y2020['marked_rate_per_200k']}/20 万工时。")
    A("")
    A("## 10. 口径提示")
    A("")
    A("- 主窗口 2013–2024 年用于类别构成、无伤害占比、煤与非煤差异与年度趋势，2000–2024 年全期只作背景与敏感性。")
    A("- 2011 至 2012 年标记总量与顶板垮落、重伤同步跳变，行政原因未在官方规则文件中找到，属未解释口径变化，已用主窗口隔离。")
    A("- 率的分母为全部子单元全部矿种年度工时，事件地点与工时统计单元不完全对应，率只作粗率与年度变化比较。")
    A("- 全部为描述性统计与关联检验，不写因果，不归因于设备、管理或人员因素。")
    A("")

    md_path = D2 / "结果.md"
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print("written", res_path, res_path.stat().st_size)
    print("written", md_path, md_path.stat().st_size)
    print("sample_flow:", json.dumps(sample_flow, ensure_ascii=False)[:600])
    print("totals_main:", json.dumps(totals_main, ensure_ascii=False)[:900])
    print("direction_mismatch:", direction_mismatch)
    print("sensitivity keys ok:", list(sensitivity.keys()))


if __name__ == "__main__":
    main()
