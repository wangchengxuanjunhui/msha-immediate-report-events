# -*- coding: utf-8 -*-
"""round-016 候选 2 阶段 2 独立核验：直接从原始 MSHA zip 复算并对照 results_stage2.json 与派生 CSV。

断言数不少于 200，失败数必须为 0。输出 verify_stage2_result.json。
"""
import csv
import io
import json
import math
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import statsmodels.api as sm
from scipy import stats

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent.parent.parent
MSHA = PIPE / "_src" / "round014_radar" / "_cache_msha"
D2 = PIPE / "阶段2-MSHA法定立即报告"
Y0, Y1 = 2000, 2024
W0, W1 = 2013, 2024
Z = 1.959963984540054
INJ = {"01", "02", "03", "04", "05", "06", "07", "10"}
SEV = {"01", "02"}
BROAD = {"01", "02", "03", "04"}
CATS = ["ROOF FALL", "SERIOUS INJURY", "HOISTING", "MINE FIRE", "DEATH",
        "GAS OF DUST IGNITION", "ENTRAPMENT", "INNUMDATION", "OFFSITE INJURY",
        "OUTBURST", "EXPLOSIVES", "IMPOUNDING DAM"]
SMALL = ["OFFSITE INJURY", "OUTBURST", "EXPLOSIVES", "IMPOUNDING DAM"]

checks = []


def chk(name, got, exp, tol=0.0011):
    ok = False
    if isinstance(exp, (int, float)) and isinstance(got, (int, float)) and not isinstance(exp, bool):
        ok = abs(float(got) - float(exp)) <= tol
    elif isinstance(exp, (list, tuple)) and isinstance(got, (list, tuple)) and len(got) == len(exp):
        if all(isinstance(x, (int, float)) for x in exp) and all(isinstance(x, (int, float)) for x in got):
            ok = all(abs(float(a) - float(b)) <= tol for a, b in zip(got, exp))
        else:
            ok = list(got) == list(exp)
    else:
        ok = got == exp
    checks.append({"name": name, "ok": bool(ok), "got": got, "expected": exp})


def chk_p(name, got, exp):
    if exp == 0:
        ok = got == 0 or got < 1e-300
    elif got == 0:
        ok = False
    else:
        ok = abs(float(got) - float(exp)) / abs(float(exp)) < 1e-5
    checks.append({"name": name, "ok": bool(ok), "got": got, "expected": exp})


def load(zipname, inner):
    z = zipfile.ZipFile(MSHA / zipname)
    with z.open(inner) as f:
        return list(csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter="|"))


def pct(a, b):
    return round(100.0 * a / b, 2) if b else None


def wilson(k, n):
    if n == 0:
        return [None, None]
    p = k / n
    denom = 1 + Z * Z / n
    center = (p + Z * Z / (2 * n)) / denom
    half = Z * math.sqrt((p * (1 - p) + Z * Z / (4 * n)) / n) / denom
    return [round(100 * (center - half), 2), round(100 * (center + half), 2)]


def rlist(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def poisson(years, counts, offset=None):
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
            "p": float(m.pvalues[1])}


def ols(years, vals):
    x = np.array(years, dtype=float) - 2000.0
    y = np.log(np.array(vals, dtype=float))
    m = sm.OLS(y, sm.add_constant(x)).fit()
    b = m.params[1]
    ci = m.conf_int()[1]
    return {"annual_change_pct": round(float((math.exp(b) - 1) * 100), 3),
            "ci95_pct": [round(float((math.exp(ci[0]) - 1) * 100), 3),
                         round(float((math.exp(ci[1]) - 1) * 100), 3)],
            "p": float(m.pvalues[1]), "r2": round(float(m.rsquared), 4)}


def chi2_v(tab):
    arr = np.array(tab, dtype=float)
    chi2, p, dof, ex = stats.chi2_contingency(arr, correction=False)
    n = arr.sum()
    v = math.sqrt(chi2 / (n * (min(arr.shape) - 1)))
    return round(float(chi2), 3), int(dof), float(p), round(float(v), 4), round(float(ex.min()), 3)


def main():
    A = load("Accidents.zip", "Accidents.txt")
    M = load("MinesProdYearly.zip", "MinesProdYearly.txt")
    res = json.loads((D2 / "results_stage2.json").read_text(encoding="utf-8"))

    allw = [r for r in A if Y0 <= int(r["CAL_YR"]) <= Y1]
    marked = [r for r in allw if r["IMMED_NOTIFY"] in CATS]
    main_marked = [r for r in marked if W0 <= int(r["CAL_YR"]) <= W1]

    # ---- A. raw integrity ----
    chk("raw_total_rows", len(A), 276489, 0)
    chk("raw_kept_2000_2024", len(allw), 265442, 0)
    chk("raw_excluded_2025", sum(1 for r in A if int(r["CAL_YR"]) == 2025), 5610, 0)
    chk("raw_excluded_2026", sum(1 for r in A if int(r["CAL_YR"]) == 2026), 5437, 0)
    chk("marked_n", len(marked), 35403, 0)
    chk("unmarked_not_marked", sum(1 for r in allw if r["IMMED_NOTIFY"] == "NOT MARKED"), 55851, 0)
    chk("unmarked_nvf", sum(1 for r in allw if r["IMMED_NOTIFY"] == "NO VALUE FOUND"), 174188, 0)
    chk("marked_coal", sum(1 for r in marked if r["COAL_METAL_IND"] == "C"), 25464, 0)
    chk("marked_metal", sum(1 for r in marked if r["COAL_METAL_IND"] == "M"), 9939, 0)
    chk("main_marked_n", len(main_marked), 8377, 0)
    chk("full_no_injury", sum(1 for r in marked if r["DEGREE_INJURY_CD"] == "00"), 24704, 0)
    chk("full_injury", sum(1 for r in marked if r["DEGREE_INJURY_CD"] in INJ), 10484, 0)
    chk("full_severe", sum(1 for r in marked if r["DEGREE_INJURY_CD"] in SEV), 1453, 0)
    chk("full_fatal", sum(1 for r in marked if r["DEGREE_INJURY_CD"] == "01"), 1151, 0)
    chk("main_deg_08", sum(1 for r in main_marked if r["DEGREE_INJURY_CD"] == "08"), 86, 0)
    chk("main_deg_09", sum(1 for r in main_marked if r["DEGREE_INJURY_CD"] == "09"), 25, 0)
    chk("main_deg_missing", sum(1 for r in main_marked if r["DEGREE_INJURY_CD"] in ("?", "")), 0, 0)
    chk("full_deg_08", sum(1 for r in marked if r["DEGREE_INJURY_CD"] == "08"), 142, 0)
    chk("full_deg_09", sum(1 for r in marked if r["DEGREE_INJURY_CD"] == "09"), 68, 0)
    chk("full_deg_missing", sum(1 for r in marked if r["DEGREE_INJURY_CD"] in ("?", "")), 5, 0)

    # hours
    hrs_all, hrs_c, hrs_m = defaultdict(int), defaultdict(int), defaultdict(int)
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
    chk("hours_total", sum(hrs_all.values()), 12245091081, 0)
    chk("hours_coal", sum(hrs_c.values()), 3840255554, 0)
    chk("hours_metal", sum(hrs_m.values()), 8404835527, 0)
    chk("hours_25_years", len(hrs_all), 25, 0)
    chk("hours_closure", all(hrs_all[y] == hrs_c[y] + hrs_m[y] for y in range(Y0, Y1 + 1)), True)

    # ---- B. derived CSV checks ----
    ev = rlist(D2 / "msha_immed_notify_events_2000_2024.csv")
    yp = rlist(D2 / "notify_year_panel_2000_2024.csv")
    hc = rlist(D2 / "hours_year_2000_2024.csv")
    mt = rlist(D2 / "notify_category_table_2013_2024.csv")
    ft = rlist(D2 / "notify_category_table_2000_2024.csv")
    an = rlist(D2 / "notify_annual_totals_2000_2024.csv")
    cmt = rlist(D2 / "notify_coal_metal_table.csv")
    bps = rlist(D2 / "notify_breakpoint_series.csv")
    chk("csv_events_rows", len(ev), 35403, 0)
    chk("csv_year_panel_rows", len(yp), 300, 0)
    chk("csv_hours_rows", len(hc), 25, 0)
    chk("csv_main_table_rows", len(mt), 13, 0)
    chk("csv_full_table_rows", len(ft), 13, 0)
    chk("csv_annual_rows", len(an), 25, 0)
    chk("csv_cm_rows", len(cmt), 27, 0)
    chk("csv_bp_rows", len(bps), 25, 0)
    chk("csv_yp_sum", sum(int(r["n"]) for r in yp), 35403, 0)
    chk("csv_yp_coal_sum", sum(int(r["coal_n"]) for r in yp), 25464, 0)
    chk("csv_yp_metal_sum", sum(int(r["metal_n"]) for r in yp), 9939, 0)
    chk("csv_hours_sum", sum(int(r["all_hours"]) for r in hc), 12245091081, 0)
    chk("csv_annual_all_sum", sum(int(r["all_accidents"]) for r in an), 265442, 0)
    chk("csv_annual_marked_sum", sum(int(r["marked_n"]) for r in an), 35403, 0)
    chk("csv_main_table_sum", sum(int(r["n"]) for r in mt if r["category"] != "TOTAL"), 8377, 0)
    chk("csv_full_table_sum", sum(int(r["n"]) for r in ft if r["category"] != "TOTAL"), 35403, 0)
    chk("csv_bp_sum", sum(int(r["marked_n"]) for r in bps), 35403, 0)
    chk("csv_cm_sum", sum(int(r["n"]) for r in cmt if r["mine_type"] in ("COAL", "METAL_NONMETAL") and r["category"] != "TOTAL"), 8377, 0)
    chk("csv_ev_injury_sum", sum(int(r["injury_record"]) for r in ev), 10484, 0)
    chk("csv_ev_noinj_sum", sum(int(r["no_injury_00"]) for r in ev), 24704, 0)
    chk("csv_ev_severe_sum", sum(int(r["severe_01_02"]) for r in ev), 1453, 0)
    chk("csv_ev_fatal_sum", sum(int(r["fatal_01"]) for r in ev), 1151, 0)
    chk("csv_ev_doc_unique", len({r["DOCUMENT_NO"] for r in ev}), 35403, 0)
    chk("csv_bp_closure", all(
        sum(int(r[f"cat_{s}"]) for s in ["roof_fall", "serious_injury", "hoisting", "mine_fire", "death",
                                          "gas_of_dust_ignition", "entrapment", "innundation", "offsite_injury",
                                          "outburst", "explosives", "impounding_dam"]) == int(r["marked_n"])
        for r in bps), True)
    chk("csv_bp_coal_closure", all(
        int(r["all_coal_n"]) == int(r["coal_marked_n"]) + int(r["unmarked_coal_n"]) for r in bps), True)

    # ---- C. recompute main category table from raw ----
    sf = res["sample_flow"]
    chk("json_accidents", sf["accidents_2000_2024"], 265442, 0)
    chk("json_marked", sf["marked_2000_2024"], 35403, 0)
    chk("json_marked_share", sf["marked_share_2000_2024_pct"], 13.34)
    chk("json_main_marked", sf["main_marked_2013_2024"], 8377, 0)
    chk("json_main_coal", sf["main_coal_n"], 5001, 0)
    chk("json_main_coal_pct", sf["main_coal_pct"], 59.7)
    chk("json_main_metal", sf["main_metal_n"], 3376, 0)
    chk("json_main_metal_pct", sf["main_metal_pct"], 40.3)
    chk("json_main_noinj_n", sf["main_no_injury_n"], 5877, 0)
    chk("json_main_noinj_pct", sf["main_no_injury_pct"], 70.16)
    chk("json_main_noinj_ci", sf["main_no_injury_ci"], [69.17, 71.13])
    chk("json_main_injury_n", sf["main_injury_n"], 2389, 0)
    chk("json_main_injury_pct", sf["main_injury_pct"], 28.52)
    chk("json_main_severe", sf["main_severe_n"], 473, 0)
    chk("json_main_severe_pct", sf["main_severe_pct"], 5.65)
    chk("json_main_fatal", sf["main_fatal_n"], 385, 0)
    chk("json_main_fatal_pct", sf["main_fatal_pct"], 4.6)
    chk("json_main_hours", sf["main_hours"], sum(hrs_all[y] for y in range(W0, W1 + 1)), 0)
    rate13 = round(200000.0 * sum(1 for r in marked if int(r["CAL_YR"]) == 2013) / hrs_all[2013], 3)
    rate24 = round(200000.0 * sum(1 for r in marked if int(r["CAL_YR"]) == 2024) / hrs_all[2024], 3)
    chk("json_main_rate_2013", sf["main_rate_2013"], rate13)
    chk("json_main_rate_2024", sf["main_rate_2024"], rate24)

    json_main = {r["category"]: r for r in res["main_category_table"]}
    json_full = {r["category"]: r for r in res["full_category_table"]}
    for cat in CATS:
        sub = [r for r in main_marked if r["IMMED_NOTIFY"] == cat]
        n = len(sub)
        j = json_main[cat]
        chk(f"main_{cat}_n", j["n"], n, 0)
        chk(f"main_{cat}_share", j["share_pct"], pct(n, len(main_marked)))
        sh = wilson(n, len(main_marked))
        chk(f"main_{cat}_share_ci", [j["share_ci95_low"], j["share_ci95_high"]], sh)
        ni = sum(1 for r in sub if r["DEGREE_INJURY_CD"] == "00")
        chk(f"main_{cat}_noinj_n", j["no_injury_n"], ni, 0)
        chk(f"main_{cat}_noinj_pct", j["no_injury_pct"], pct(ni, n))
        chk(f"main_{cat}_noinj_ci", [j["no_injury_ci95_low"], j["no_injury_ci95_high"]], wilson(ni, n))
        inj = sum(1 for r in sub if r["DEGREE_INJURY_CD"] in INJ)
        chk(f"main_{cat}_injury_n", j["injury_n"], inj, 0)
        chk(f"main_{cat}_injury_pct", j["injury_pct"], pct(inj, n))
        sev = sum(1 for r in sub if r["DEGREE_INJURY_CD"] in SEV)
        chk(f"main_{cat}_severe", j["severe_01_02"], sev, 0)
        chk(f"main_{cat}_severe_pct", j["severe_pct"], pct(sev, n))
        fat = sum(1 for r in sub if r["DEGREE_INJURY_CD"] == "01")
        chk(f"main_{cat}_fatal", j["fatal_01"], fat, 0)
        coal = sum(1 for r in sub if r["COAL_METAL_IND"] == "C")
        chk(f"main_{cat}_coal_n", j["coal_n"], coal, 0)
        chk(f"main_{cat}_coal_pct", j["coal_pct"], pct(coal, n))
        y13 = sum(1 for r in sub if int(r["CAL_YR"]) == 2013)
        y24 = sum(1 for r in sub if int(r["CAL_YR"]) == 2024)
        chk(f"main_{cat}_y2013", j["y2013"], y13, 0)
        chk(f"main_{cat}_y2024", j["y2024"], y24, 0)
        chk(f"main_{cat}_change", j["change_2013_2024_pct"],
            round(100.0 * (y24 - y13) / y13, 1) if y13 else None)
        # full period
        subf = [r for r in marked if r["IMMED_NOTIFY"] == cat]
        jf = json_full[cat]
        chk(f"full_{cat}_n", jf["n"], len(subf), 0)
        chk(f"full_{cat}_share", jf["share_pct"], pct(len(subf), len(marked)))
        chk(f"full_{cat}_noinj_n", jf["no_injury_n"], sum(1 for r in subf if r["DEGREE_INJURY_CD"] == "00"), 0)
        chk(f"full_{cat}_severe", jf["severe_01_02"], sum(1 for r in subf if r["DEGREE_INJURY_CD"] in SEV), 0)
        chk(f"full_{cat}_fatal", jf["fatal_01"], sum(1 for r in subf if r["DEGREE_INJURY_CD"] == "01"), 0)
        chk(f"full_{cat}_coal_n", jf["coal_n"], sum(1 for r in subf if r["COAL_METAL_IND"] == "C"), 0)

    # ---- D. trends ----
    wyears = list(range(W0, W1 + 1))
    cat_year = defaultdict(lambda: defaultdict(int))
    for r in marked:
        cat_year[r["IMMED_NOTIFY"]][int(r["CAL_YR"])] += 1
    for cat in CATS:
        if cat in SMALL:
            continue
        cs = [cat_year[cat][y] for y in wyears]
        off = [hrs_all[y] for y in wyears]
        p1 = poisson(wyears, cs)
        p2 = poisson(wyears, cs, off)
        jt = res["category_trends_main"]
        j1 = jt["poisson_count"][cat]
        j2 = jt["poisson_rate"][cat]
        chk(f"trend_{cat}_count_pct", j1["annual_change_pct"], p1["annual_change_pct"])
        chk(f"trend_{cat}_count_ci", j1["ci95_pct"], p1["ci95_pct"])
        chk_p(f"trend_{cat}_count_p", j1["p"], p1["p"])
        chk(f"trend_{cat}_rate_pct", j2["annual_change_pct"], p2["annual_change_pct"])
        chk(f"trend_{cat}_rate_ci", j2["ci95_pct"], p2["ci95_pct"])
        chk_p(f"trend_{cat}_rate_p", j2["p"], p2["p"])
        ol = ols(wyears, [200000.0 * c / h for c, h in zip(cs, off)])
        j3 = jt["ols_rate"][cat]
        chk(f"trend_{cat}_ols_pct", j3["annual_change_pct"], ol["annual_change_pct"])
        chk(f"trend_{cat}_ols_r2", j3["r2"], ol["r2"])
    chk("n_ge_100_list", sorted(res["category_trends_main"]["n_ge_100"]), sorted([c for c in CATS if c not in SMALL]))
    chk("n_lt_100_list", sorted(res["category_trends_main"]["n_lt_100"]), sorted(SMALL))

    # totals main
    tm = res["totals_main"]
    tcs = [sum(1 for r in marked if int(r["CAL_YR"]) == y) for y in wyears]
    toff = [hrs_all[y] for y in wyears]
    pt1 = poisson(wyears, tcs)
    pt2 = poisson(wyears, tcs, toff)
    chk("total_main_pc_pct", tm["poisson_count"]["annual_change_pct"], pt1["annual_change_pct"])
    chk_p("total_main_pc_p", tm["poisson_count"]["p"], pt1["p"])
    chk("total_main_pr_pct", tm["poisson_rate"]["annual_change_pct"], pt2["annual_change_pct"])
    chk_p("total_main_pr_p", tm["poisson_rate"]["p"], pt2["p"])
    olt = ols(wyears, tcs)
    chk("total_main_ols_pct", tm["ols_count"]["annual_change_pct"], olt["annual_change_pct"])
    chk("total_main_ols_r2", tm["ols_count"]["r2"], olt["r2"])
    rates_w = [200000.0 * c / h for c, h in zip(tcs, toff)]
    chk("total_main_rate_2013", tm["rate_2013"], round(rates_w[0], 3))
    chk("total_main_rate_2024", tm["rate_2024"], round(rates_w[-1], 3))
    chk("total_main_count_2013", tm["count_2013"], tcs[0], 0)
    chk("total_main_count_2024", tm["count_2024"], tcs[-1], 0)
    inj_w = [sum(1 for r in marked if int(r["CAL_YR"]) == y and r["DEGREE_INJURY_CD"] in INJ) for y in wyears]
    sev_w = [sum(1 for r in marked if int(r["CAL_YR"]) == y and r["DEGREE_INJURY_CD"] in SEV) for y in wyears]
    fat_w = [sum(1 for r in marked if int(r["CAL_YR"]) == y and r["DEGREE_INJURY_CD"] == "01") for y in wyears]
    chk("total_main_inj_trend", tm["injury_record_poisson_count"]["annual_change_pct"],
        poisson(wyears, inj_w)["annual_change_pct"])
    chk("total_main_sev_trend", tm["severe_poisson_count"]["annual_change_pct"],
        poisson(wyears, sev_w)["annual_change_pct"])
    chk("total_main_fat_trend", tm["fatal_poisson_count"]["annual_change_pct"],
        poisson(wyears, fat_w)["annual_change_pct"])

    # ---- E. no-injury structure ----
    ni = res["no_injury_structure"]
    chk("ni_overall_pct", ni["overall_main"]["pct"], pct(5877, 8377))
    chk("ni_overall_ci", ni["overall_main"]["ci95"], wilson(5877, 8377))
    tab_ni = []
    for cat in CATS:
        sub = [r for r in main_marked if r["IMMED_NOTIFY"] == cat]
        k = sum(1 for r in sub if r["DEGREE_INJURY_CD"] == "00")
        tab_ni.append([k, len(sub) - k])
    c2, df2, p2, v2, me2 = chi2_v(tab_ni)
    jni = ni["category_no_injury_chi2"]
    chk("ni_chi2", jni["chi2"], c2, 0.01)
    chk("ni_chi2_df", jni["df"], df2, 0)
    chk_p("ni_chi2_p", jni["p"], p2)
    chk("ni_cramers_v", jni["cramer_v"], v2, 0.0002)
    chk("ni_min_expected", jni["min_expected"], me2, 0.01)
    for x, y in zip(ni["annual_no_injury"], wyears):
        k = sum(1 for r in marked if int(r["CAL_YR"]) == y and r["DEGREE_INJURY_CD"] == "00")
        n = sum(1 for r in marked if int(r["CAL_YR"]) == y)
        chk(f"ni_year_{y}_n", x["n"], n, 0)
        chk(f"ni_year_{y}_k", x["no_injury_n"], k, 0)
        chk(f"ni_year_{y}_pct", x["pct"], pct(k, n))
        chk(f"ni_year_{y}_ci", x["ci95"], wilson(k, n))
    # ratio series
    for y in range(Y0, Y1 + 1):
        mk = sum(1 for r in marked if int(r["CAL_YR"]) == y)
        allinj = sum(1 for r in allw if int(r["CAL_YR"]) == y and r["DEGREE_INJURY_CD"] in INJ)
        jr = next(x for x in ni["ratio_series"] if x["year"] == y)
        chk(f"ratio_{y}_marked", jr["marked_n"], mk, 0)
        chk(f"ratio_{y}_allinj", jr["all_injury_records"], allinj, 0)
        chk(f"ratio_{y}_ratio", jr["ratio"], round(mk / allinj, 3))
    ratios_w = [round(sum(1 for r in marked if int(r["CAL_YR"]) == y) /
                      sum(1 for r in allw if int(r["CAL_YR"]) == y and r["DEGREE_INJURY_CD"] in INJ), 3)
                for y in wyears]
    chk("ratio_trend_main_pct", ni["ratio_trend_main_ols"]["annual_change_pct"],
        ols(wyears, ratios_w)["annual_change_pct"])
    chk_p("ratio_trend_main_p", ni["ratio_trend_main_ols"]["p"], ols(wyears, ratios_w)["p"])

    # ---- F. coal vs metal ----
    cm = res["coal_metal"]
    for ind, label in (("C", "coal"), ("M", "metal_nonmetal")):
        for yl, key in ((range(Y0, Y1 + 1), "full_2000_2024"), (wyears, "main_2013_2024")):
            yl = list(yl)
            cs = [sum(1 for r in marked if int(r["CAL_YR"]) == y and r["COAL_METAL_IND"] == ind) for y in yl]
            hs = [hrs_c[y] if ind == "C" else hrs_m[y] for y in yl]
            rs = [200000.0 * c / h for c, h in zip(cs, hs)]
            jb = cm[key][label]
            chk(f"cm_{key}_{label}_n", jb["n"], sum(cs), 0)
            chk(f"cm_{key}_{label}_rfirst", jb["rate_first"], round(rs[0], 3))
            chk(f"cm_{key}_{label}_rlast", jb["rate_last"], round(rs[-1], 3))
            chk(f"cm_{key}_{label}_pr_pct", jb["poisson_rate"]["annual_change_pct"],
                poisson(yl, cs, hs)["annual_change_pct"])
            chk_p(f"cm_{key}_{label}_pr_p", jb["poisson_rate"]["p"], poisson(yl, cs, hs)["p"])
    tab_cm = [[sum(1 for r in main_marked if r["IMMED_NOTIFY"] == cat and r["COAL_METAL_IND"] == x)
               for x in ("C", "M")] for cat in CATS]
    c3, d3, p3, v3, me3 = chi2_v(tab_cm)
    jcm = cm["category_x_minetype_main"]
    chk("cm_chi2", jcm["chi2"], c3, 0.01)
    chk("cm_df", jcm["df"], d3, 0)
    chk_p("cm_p", jcm["p"], p3)
    chk("cm_v", jcm["cramer_v"], v3, 0.0002)
    mkcoal = sum(1 for r in marked if r["COAL_METAL_IND"] == "C")
    um = [r for r in allw if r["IMMED_NOTIFY"] not in CATS]
    chk("cm_marked_coal_share", cm["coal_share_marked_vs_unmarked_full"]["marked_coal_pct"], pct(mkcoal, len(marked)))
    chk("cm_unmarked_coal_share", cm["coal_share_marked_vs_unmarked_full"]["unmarked_coal_pct"],
        pct(sum(1 for r in um if r["COAL_METAL_IND"] == "C"), len(um)))
    mkcoal_w = sum(1 for r in main_marked if r["COAL_METAL_IND"] == "C")
    umw = [r for r in allw if W0 <= int(r["CAL_YR"]) <= W1 and r["IMMED_NOTIFY"] not in CATS]
    chk("cm_main_marked_coal_share", cm["coal_share_marked_vs_unmarked_main"]["marked_coal_pct"],
        pct(mkcoal_w, len(main_marked)))
    chk("cm_main_unmarked_coal_share", cm["coal_share_marked_vs_unmarked_main"]["unmarked_coal_pct"],
        pct(sum(1 for r in umw if r["COAL_METAL_IND"] == "C"), len(umw)))
    for label in ("COAL", "METAL_NONMETAL"):
        rows_sorted = sorted(CATS, key=lambda c: -sum(
            1 for r in main_marked if r["IMMED_NOTIFY"] == c and
            r["COAL_METAL_IND"] == ("C" if label == "COAL" else "M")))[:5]
        got = [x["category"] for x in cm["top5_by_minetype"][label]]
        chk(f"cm_top5_{label}", got, rows_sorted)

    # ---- G. breakpoint ----
    bp = res["breakpoint_diagnostics"]
    fb = bp["full_totals"]
    fcs = [sum(1 for r in marked if int(r["CAL_YR"]) == y) for y in range(Y0, Y1 + 1)]
    foff = [hrs_all[y] for y in range(Y0, Y1 + 1)]
    chk("bp_count_2000", fb["count_2000"], fcs[0], 0)
    chk("bp_count_2024", fb["count_2024"], fcs[-1], 0)
    chk("bp_change", fb["change_pct"], round(100.0 * (fcs[-1] - fcs[0]) / fcs[0], 1))
    chk("bp_rate_2000", fb["rate_2000"], round(200000.0 * fcs[0] / foff[0], 3))
    chk("bp_rate_2024", fb["rate_2024"], round(200000.0 * fcs[-1] / foff[-1], 3))
    fo = ols(range(Y0, Y1 + 1), fcs)
    chk("bp_ols_pct", fb["ols_count"]["annual_change_pct"], fo["annual_change_pct"])
    chk_p("bp_ols_p", fb["ols_count"]["p"], fo["p"])
    chk("bp_ols_r2", fb["ols_count"]["r2"], fo["r2"])
    fp = poisson(range(Y0, Y1 + 1), fcs)
    chk("bp_poisson_pct", fb["poisson_count"]["annual_change_pct"], fp["annual_change_pct"])
    fpr = poisson(range(Y0, Y1 + 1), fcs, foff)
    chk("bp_rate_poisson_pct", fb["poisson_rate"]["annual_change_pct"], fpr["annual_change_pct"])
    allinj_f = [sum(1 for r in allw if int(r["CAL_YR"]) == y and r["DEGREE_INJURY_CD"] in INJ)
                for y in range(Y0, Y1 + 1)]
    chk("bp_allinj_2000", fb["all_injury_records_2000"], allinj_f[0], 0)
    chk("bp_allinj_2024", fb["all_injury_records_2024"], allinj_f[-1], 0)
    chk("bp_allinj_ols", fb["all_injury_records_ols"]["annual_change_pct"],
        ols(range(Y0, Y1 + 1), allinj_f)["annual_change_pct"])
    # 2002->2003
    b2 = bp["break_2002_2003"]
    for cat in ["SERIOUS INJURY", "ROOF FALL", "DEATH"]:
        a = sum(1 for r in marked if int(r["CAL_YR"]) == 2002 and r["IMMED_NOTIFY"] == cat)
        b = sum(1 for r in marked if int(r["CAL_YR"]) == 2003 and r["IMMED_NOTIFY"] == cat)
        chk(f"bp02_{cat}_before", b2["by_category"][cat]["before"], a, 0)
        chk(f"bp02_{cat}_after", b2["by_category"][cat]["after"], b, 0)
        chk(f"bp02_{cat}_delta", b2["by_category"][cat]["delta"], b - a, 0)
    chk("bp02_notmarked", b2["not_marked_vs_nvf"]["not_marked"]["before"],
        sum(1 for r in allw if int(r["CAL_YR"]) == 2002 and r["IMMED_NOTIFY"] == "NOT MARKED"), 0)
    chk("bp02_nvf_after", b2["not_marked_vs_nvf"]["no_value_found"]["after"],
        sum(1 for r in allw if int(r["CAL_YR"]) == 2003 and r["IMMED_NOTIFY"] == "NO VALUE FOUND"), 0)
    # 2011->2012
    b3 = bp["break_2011_2012"]
    for cat in CATS:
        a = sum(1 for r in marked if int(r["CAL_YR"]) == 2011 and r["IMMED_NOTIFY"] == cat)
        b = sum(1 for r in marked if int(r["CAL_YR"]) == 2012 and r["IMMED_NOTIFY"] == cat)
        chk(f"bp11_{cat}_before", b3["by_category"][cat]["before"], a, 0)
        chk(f"bp11_{cat}_after", b3["by_category"][cat]["after"], b, 0)
    for cat in ("ROOF FALL", "SERIOUS INJURY"):
        for ind in ("C", "M"):
            a = sum(1 for r in marked if int(r["CAL_YR"]) == 2011 and r["IMMED_NOTIFY"] == cat and r["COAL_METAL_IND"] == ind)
            b = sum(1 for r in marked if int(r["CAL_YR"]) == 2012 and r["IMMED_NOTIFY"] == cat and r["COAL_METAL_IND"] == ind)
            key = "coal" if ind == "C" else "metal"
            chk(f"bp11_{cat}_{key}_before", b3["by_category"][cat][key]["before"], a, 0)
            chk(f"bp11_{cat}_{key}_after", b3["by_category"][cat][key]["after"], b, 0)
    chk("bp11_total_before", b3["total_marked"]["before"], 1675, 0)
    chk("bp11_total_after", b3["total_marked"]["after"], 1134, 0)
    dm = bp["direction_mismatch_main_vs_full"]
    chk("bp_direction_mismatch_count", len(dm), 1, 0)
    chk("bp_direction_mismatch_cat", dm[0]["category"], "ENTRAPMENT")

    # ---- H. mine fire ----
    mf = res["mine_fire"]
    mfs = [sum(1 for r in marked if int(r["CAL_YR"]) == y and r["IMMED_NOTIFY"] == "MINE FIRE") for y in wyears]
    chk("mf_series", mf["series_2013_2024"], mfs)
    chk("mf_n", mf["n_main"], sum(mfs), 0)
    chk("mf_coal", mf["coal_n"], sum(1 for r in main_marked if r["IMMED_NOTIFY"] == "MINE FIRE" and r["COAL_METAL_IND"] == "C"), 0)
    chk("mf_metal", mf["metal_n"], sum(1 for r in main_marked if r["IMMED_NOTIFY"] == "MINE FIRE" and r["COAL_METAL_IND"] == "M"), 0)
    chk("mf_noinj", mf["no_injury_n"], sum(1 for r in main_marked if r["IMMED_NOTIFY"] == "MINE FIRE" and r["DEGREE_INJURY_CD"] == "00"), 0)
    chk("mf_count_trend", mf["poisson_count"]["annual_change_pct"], poisson(wyears, mfs)["annual_change_pct"])
    chk("mf_rate_trend", mf["poisson_rate"]["annual_change_pct"], poisson(wyears, mfs, toff)["annual_change_pct"])

    # ---- I. sensitivity ----
    ss = res["sensitivity"]
    s1y = [y for y in wyears if y != 2020]
    s1c = [sum(1 for r in marked if int(r["CAL_YR"]) == y) for y in s1y]
    s1o = [hrs_all[y] for y in s1y]
    chk("s1_n", ss["S1_excl_2020"]["n_marked"], sum(s1c), 0)
    chk("s1_pc", ss["S1_excl_2020"]["poisson_count"]["annual_change_pct"], poisson(s1y, s1c)["annual_change_pct"])
    chk("s1_pr", ss["S1_excl_2020"]["poisson_rate"]["annual_change_pct"], poisson(s1y, s1c, s1o)["annual_change_pct"])
    s2y = list(range(W0, 2024))
    s2c = [sum(1 for r in marked if int(r["CAL_YR"]) == y) for y in s2y]
    s2o = [hrs_all[y] for y in s2y]
    chk("s2_n", ss["S2_2013_2023"]["n_marked"], sum(s2c), 0)
    chk("s2_pc", ss["S2_2013_2023"]["poisson_count"]["annual_change_pct"], poisson(s2y, s2c)["annual_change_pct"])
    chk("s2_pr", ss["S2_2013_2023"]["poisson_rate"]["annual_change_pct"], poisson(s2y, s2c, s2o)["annual_change_pct"])
    s3y = list(range(2005, 2025))
    s3c = [sum(1 for r in marked if int(r["CAL_YR"]) == y) for y in s3y]
    s3o = [hrs_all[y] for y in s3y]
    chk("s3_n", ss["S3_2005_2024"]["n_marked"], sum(s3c), 0)
    chk("s3_pc", ss["S3_2005_2024"]["poisson_count"]["annual_change_pct"], poisson(s3y, s3c)["annual_change_pct"])
    chk("s3_pr", ss["S3_2005_2024"]["poisson_rate"]["annual_change_pct"], poisson(s3y, s3c, s3o)["annual_change_pct"])
    for ind, key in (("C", "S4_coal_only"), ("M", "S4_metal_only")):
        cs = [sum(1 for r in marked if int(r["CAL_YR"]) == y and r["COAL_METAL_IND"] == ind) for y in wyears]
        hs = [hrs_c[y] if ind == "C" else hrs_m[y] for y in wyears]
        chk(f"{key}_n", ss[key]["n"], sum(cs), 0)
        chk(f"{key}_pr_pct", ss[key]["poisson_rate"]["annual_change_pct"], poisson(wyears, cs, hs)["annual_change_pct"])
        chk(f"{key}_pc_pct", ss[key]["poisson_count"]["annual_change_pct"], poisson(wyears, cs)["annual_change_pct"])
    broad_n = sum(1 for r in main_marked if r["DEGREE_INJURY_CD"] in BROAD)
    chk("s5_n", ss["S5_broad_severe_01_04"]["broad_severe_n"], broad_n, 0)
    chk("s5_pct", ss["S5_broad_severe_01_04"]["pct"], pct(broad_n, len(main_marked)))
    chk("s5_ci", ss["S5_broad_severe_01_04"]["ci95"], wilson(broad_n, len(main_marked)))
    miss_full = sum(1 for r in marked if r["DEGREE_INJURY_CD"] in ("?", ""))
    chk("s6_missing_full", ss["S6_excl_degree_missing"]["full_missing_n"], miss_full, 0)
    ev_nm = [r for r in marked if r["DEGREE_INJURY_CD"] not in ("?", "")]
    chk("s6_n", ss["S6_excl_degree_missing"]["full_n_after_exclusion"], len(ev_nm), 0)
    chk("s6_noinj", ss["S6_excl_degree_missing"]["full_no_injury_pct"],
        pct(sum(1 for r in ev_nm if r["DEGREE_INJURY_CD"] == "00"), len(ev_nm)))
    chk("s6_inj", ss["S6_excl_degree_missing"]["full_injury_pct"],
        pct(sum(1 for r in ev_nm if r["DEGREE_INJURY_CD"] in INJ), len(ev_nm)))
    ex = {"EXPLOSIVES", "IMPOUNDING DAM", "OUTBURST"}
    s7c = [sum(1 for r in marked if int(r["CAL_YR"]) == y and r["IMMED_NOTIFY"] not in ex) for y in wyears]
    chk("s7_n", ss["S7_excl_small_categories"]["n_marked"], sum(s7c), 0)
    chk("s7_pc", ss["S7_excl_small_categories"]["poisson_count"]["annual_change_pct"], poisson(wyears, s7c)["annual_change_pct"])
    chk("s7_pr", ss["S7_excl_small_categories"]["poisson_rate"]["annual_change_pct"], poisson(wyears, s7c, toff)["annual_change_pct"])
    s7_rf = round(100.0 * sum(1 for r in main_marked if r["IMMED_NOTIFY"] == "ROOF FALL") / sum(s7c), 2)
    chk("s7_rf_share", ss["S7_excl_small_categories"]["shares_pct"]["ROOF FALL"], s7_rf)
    shares = [round(100.0 * sum(1 for r in marked if int(r["CAL_YR"]) == y) /
                    sum(1 for r in allw if int(r["CAL_YR"]) == y), 2) for y in wyears]
    chk("s8_share_2013", ss["S8_marked_share_trend"]["share_2013"], shares[0])
    chk("s8_share_2024", ss["S8_marked_share_trend"]["share_2024"], shares[-1])
    chk("s8_pct", ss["S8_marked_share_trend"]["ols_loglin"]["annual_change_pct"],
        ols(wyears, shares)["annual_change_pct"])

    # ---- J. year series ----
    for x in res["year_series_main"]:
        y = x["year"]
        nn = sum(1 for r in marked if int(r["CAL_YR"]) == y)
        kk = sum(1 for r in marked if int(r["CAL_YR"]) == y and r["DEGREE_INJURY_CD"] == "00")
        chk(f"ys_{y}_n", x["marked_n"], nn, 0)
        chk(f"ys_{y}_noinj", x["no_injury_00"], kk, 0)
        chk(f"ys_{y}_share", x["no_injury_share_pct"], pct(kk, nn))
        chk(f"ys_{y}_rate", x["marked_rate_per_200k"], round(200000.0 * nn / hrs_all[y], 3))
        chk(f"ys_{y}_sev", x["severe_01_02"], sum(1 for r in marked if int(r["CAL_YR"]) == y and r["DEGREE_INJURY_CD"] in SEV), 0)
        chk(f"ys_{y}_fat", x["fatal_01"], sum(1 for r in marked if int(r["CAL_YR"]) == y and r["DEGREE_INJURY_CD"] == "01"), 0)
        chk(f"ys_{y}_all", x["all_accidents"], sum(1 for r in allw if int(r["CAL_YR"]) == y), 0)

    # ---- K. results.md spot checks (key numbers present) ----
    md = (D2 / "结果.md").read_text(encoding="utf-8")
    key_tokens = ["8,377", "35,403", "265,442", "70.16", "5,877", "2,389", "5.65", "59.70",
                  "31.61", "21.68", "20.03", "10.02", "4.60", "2.65", "5.42", "1.64",
                  "| ROOF FALL | 2,648", "| SERIOUS INJURY | 1,816", "| HOISTING | 1,678",
                  "| MINE FIRE | 839", "| DEATH | 385", "| GAS OF DUST IGNITION | 222",
                  "| ENTRAPMENT | 454", "| INNUMDATION | 137", "| OFFSITE INJURY | 98",
                  "| OUTBURST | 41", "| EXPLOSIVES | 39", "| IMPOUNDING DAM | 20",
                  "-4.733", "-3.561", "97.97", "99.13", "70.68",
                  "-7.472", "-7.316", "-6.534", "-37.4", "5,451,046,635",
                  "2020 年标记事件 556 条"]
    for tok in key_tokens:
        chk(f"md_token_{tok}", tok in md, True)

    failed = [c for c in checks if not c["ok"]]
    out = {"n_checks": len(checks), "n_failed": len(failed), "checks": checks}
    (HERE / "verify_stage2_result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"checks={len(checks)} failed={len(failed)}")
    for c in failed[:30]:
        print("FAIL:", c)
    assert len(checks) >= 200, len(checks)
    assert len(failed) == 0, len(failed)


if __name__ == "__main__":
    main()
