# -*- coding: utf-8 -*-
"""round-016 候选 2 阶段 2 数据构建：从 MSHA OGD 原始缓存生成 9 份派生文件。

输入（只读）：
  _src/round014_radar/_cache_msha/Accidents.zip
  _src/round014_radar/_cache_msha/MinesProdYearly.zip
输出（阶段2-MSHA法定立即报告/）：
  msha_immed_notify_events_2000_2024.csv
  notify_year_panel_2000_2024.csv
  hours_year_2000_2024.csv
  notify_category_table_2013_2024.csv
  notify_category_table_2000_2024.csv
  notify_annual_totals_2000_2024.csv
  notify_coal_metal_table.csv
  notify_breakpoint_series.csv
  build_meta.json
"""
import csv
import hashlib
import io
import json
import math
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent.parent.parent
MSHA = PIPE / "_src" / "round014_radar" / "_cache_msha"
OUT = PIPE / "阶段2-MSHA法定立即报告"
OUT.mkdir(parents=True, exist_ok=True)
Y0, Y1 = 2000, 2024
W0, W1 = 2013, 2024
INJ_CODES = ("01", "02", "03", "04", "05", "06", "07", "10")
SEV_CODES = ("01", "02")
Z = 1.959963984540054

CATEGORIES = [
    "ROOF FALL", "SERIOUS INJURY", "HOISTING", "MINE FIRE", "DEATH",
    "GAS OF DUST IGNITION", "ENTRAPMENT", "INNUMDATION", "OFFSITE INJURY",
    "OUTBURST", "EXPLOSIVES", "IMPOUNDING DAM",
]
SLUG = {
    "ROOF FALL": "roof_fall", "SERIOUS INJURY": "serious_injury", "HOISTING": "hoisting",
    "MINE FIRE": "mine_fire", "DEATH": "death", "GAS OF DUST IGNITION": "gas_of_dust_ignition",
    "ENTRAPMENT": "entrapment", "INNUMDATION": "innundation", "OFFSITE INJURY": "offsite_injury",
    "OUTBURST": "outburst", "EXPLOSIVES": "explosives", "IMPOUNDING DAM": "impounding_dam",
}
UNMARKED = ("NO VALUE FOUND", "NOT MARKED")


def load(zipname, inner):
    z = zipfile.ZipFile(MSHA / zipname)
    with z.open(inner) as f:
        return list(csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter="|"))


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


def write_csv(path, rows, fieldnames):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fieldnames})


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def category_table(marked, y0, y1):
    """主窗口/全期类别表（12 类 + TOTAL）。"""
    years = list(range(y0, y1 + 1))
    sub_all = [r for r in marked if y0 <= int(r["CAL_YR"]) <= y1]
    n_total = len(sub_all)
    rows = []
    for cat in CATEGORIES:
        sub = [r for r in sub_all if r["IMMED_NOTIFY"] == cat]
        n = len(sub)
        byy = Counter(int(r["CAL_YR"]) for r in sub)
        noinj = sum(1 for r in sub if r["DEGREE_INJURY_CD"] == "00")
        inj = sum(1 for r in sub if r["DEGREE_INJURY_CD"] in INJ_CODES)
        sev = sum(1 for r in sub if r["DEGREE_INJURY_CD"] in SEV_CODES)
        fat = sum(1 for r in sub if r["DEGREE_INJURY_CD"] == "01")
        coal = sum(1 for r in sub if r["COAL_METAL_IND"] == "C")
        metal = sum(1 for r in sub if r["COAL_METAL_IND"] == "M")
        sh_ci = wilson(n, n_total)
        ni_ci = wilson(noinj, n)
        c0 = byy.get(y0, 0)
        c1 = byy.get(y1, 0)
        row = {
            "category": cat, "n": n,
            "share_pct": pct(n, n_total),
            "share_ci95_low": sh_ci[0], "share_ci95_high": sh_ci[1],
            "no_injury_n": noinj,
            "no_injury_pct": pct(noinj, n),
            "no_injury_ci95_low": ni_ci[0], "no_injury_ci95_high": ni_ci[1],
            "injury_n": inj, "injury_pct": pct(inj, n),
            "severe_01_02": sev, "severe_pct": pct(sev, n),
            "fatal_01": fat, "fatal_pct": pct(fat, n),
            "coal_n": coal, "coal_pct": pct(coal, n),
            "metal_n": metal, "metal_pct": pct(metal, n),
            f"y{y0}": c0, f"y{y1}": c1,
            f"change_{y0}_{y1}_pct": round(100.0 * (c1 - c0) / c0, 1) if c0 else None,
            "min_year_count": min(byy.get(y, 0) for y in years),
        }
        rows.append(row)
    # TOTAL row
    all_byy = Counter(int(r["CAL_YR"]) for r in sub_all)
    noinj = sum(1 for r in sub_all if r["DEGREE_INJURY_CD"] == "00")
    inj = sum(1 for r in sub_all if r["DEGREE_INJURY_CD"] in INJ_CODES)
    sev = sum(1 for r in sub_all if r["DEGREE_INJURY_CD"] in SEV_CODES)
    fat = sum(1 for r in sub_all if r["DEGREE_INJURY_CD"] == "01")
    coal = sum(1 for r in sub_all if r["COAL_METAL_IND"] == "C")
    metal = sum(1 for r in sub_all if r["COAL_METAL_IND"] == "M")
    ni_ci = wilson(noinj, n_total)
    c0 = all_byy.get(y0, 0)
    c1 = all_byy.get(y1, 0)
    rows.append({
        "category": "TOTAL", "n": n_total,
        "share_pct": 100.0, "share_ci95_low": "", "share_ci95_high": "",
        "no_injury_n": noinj, "no_injury_pct": pct(noinj, n_total),
        "no_injury_ci95_low": ni_ci[0], "no_injury_ci95_high": ni_ci[1],
        "injury_n": inj, "injury_pct": pct(inj, n_total),
        "severe_01_02": sev, "severe_pct": pct(sev, n_total),
        "fatal_01": fat, "fatal_pct": pct(fat, n_total),
        "coal_n": coal, "coal_pct": pct(coal, n_total),
        "metal_n": metal, "metal_pct": pct(metal, n_total),
        f"y{y0}": c0, f"y{y1}": c1,
        f"change_{y0}_{y1}_pct": round(100.0 * (c1 - c0) / c0, 1) if c0 else None,
        "min_year_count": min(all_byy.get(y, 0) for y in years),
    })
    return rows


def main():
    A_raw = load("Accidents.zip", "Accidents.txt")
    M = load("MinesProdYearly.zip", "MinesProdYearly.txt")

    yr_counts_all = Counter(int(r["CAL_YR"]) for r in A_raw)
    excluded = {str(y): c for y, c in yr_counts_all.items() if y > Y1}
    A = [r for r in A_raw if Y0 <= int(r["CAL_YR"]) <= Y1]
    marked = [r for r in A if r["IMMED_NOTIFY"] in CATEGORIES]
    assert len(A) == 265442, len(A)
    assert len(marked) == 35403, len(marked)
    assert sum(1 for r in A if r["IMMED_NOTIFY"] not in CATEGORIES) == len(A) - len(marked)
    assert set(r["IMMED_NOTIFY"] for r in A) == set(CATEGORIES) | set(UNMARKED)

    # 3.1 events table (35,403 rows)
    event_fields = [
        "DOCUMENT_NO", "MINE_ID", "CAL_YR", "CAL_QTR", "ACCIDENT_DT", "SUBUNIT_CD", "SUBUNIT",
        "COAL_METAL_IND", "IMMED_NOTIFY_CD", "IMMED_NOTIFY", "DEGREE_INJURY_CD", "DEGREE_INJURY",
        "NO_INJURIES", "CLASSIFICATION_CD", "CLASSIFICATION", "ACCIDENT_TYPE_CD", "ACCIDENT_TYPE",
        "DAYS_LOST", "DAYS_RESTRICT", "injury_record", "no_injury_00", "severe_01_02", "fatal_01",
        "degree_missing",
    ]
    event_rows = []
    for r in marked:
        event_rows.append({
            "DOCUMENT_NO": r.get("DOCUMENT_NO", ""), "MINE_ID": r.get("MINE_ID", ""),
            "CAL_YR": int(r["CAL_YR"]), "CAL_QTR": r.get("CAL_QTR", ""),
            "ACCIDENT_DT": r.get("ACCIDENT_DT", ""), "SUBUNIT_CD": r.get("SUBUNIT_CD", ""),
            "SUBUNIT": r.get("SUBUNIT", ""), "COAL_METAL_IND": r.get("COAL_METAL_IND", ""),
            "IMMED_NOTIFY_CD": r.get("IMMED_NOTIFY_CD", ""), "IMMED_NOTIFY": r.get("IMMED_NOTIFY", ""),
            "DEGREE_INJURY_CD": r.get("DEGREE_INJURY_CD", ""), "DEGREE_INJURY": r.get("DEGREE_INJURY", ""),
            "NO_INJURIES": r.get("NO_INJURIES", ""), "CLASSIFICATION_CD": r.get("CLASSIFICATION_CD", ""),
            "CLASSIFICATION": r.get("CLASSIFICATION", ""), "ACCIDENT_TYPE_CD": r.get("ACCIDENT_TYPE_CD", ""),
            "ACCIDENT_TYPE": r.get("ACCIDENT_TYPE", ""), "DAYS_LOST": r.get("DAYS_LOST", ""),
            "DAYS_RESTRICT": r.get("DAYS_RESTRICT", ""),
            "injury_record": int(r["DEGREE_INJURY_CD"] in INJ_CODES),
            "no_injury_00": int(r["DEGREE_INJURY_CD"] == "00"),
            "severe_01_02": int(r["DEGREE_INJURY_CD"] in SEV_CODES),
            "fatal_01": int(r["DEGREE_INJURY_CD"] == "01"),
            "degree_missing": int(r["DEGREE_INJURY_CD"] in ("?", "")),
        })
    write_csv(OUT / "msha_immed_notify_events_2000_2024.csv", event_rows, event_fields)

    # 3.2 year x category panel (25 x 12 = 300 rows)
    years = list(range(Y0, Y1 + 1))
    yp_rows = []
    for y in years:
        for cat in CATEGORIES:
            sub = [r for r in marked if int(r["CAL_YR"]) == y and r["IMMED_NOTIFY"] == cat]
            yp_rows.append({
                "year": y, "category": cat, "n": len(sub),
                "no_injury_00": sum(1 for r in sub if r["DEGREE_INJURY_CD"] == "00"),
                "injury_record": sum(1 for r in sub if r["DEGREE_INJURY_CD"] in INJ_CODES),
                "severe_01_02": sum(1 for r in sub if r["DEGREE_INJURY_CD"] in SEV_CODES),
                "fatal_01": sum(1 for r in sub if r["DEGREE_INJURY_CD"] == "01"),
                "degree_missing": sum(1 for r in sub if r["DEGREE_INJURY_CD"] in ("?", "")),
                "coal_n": sum(1 for r in sub if r["COAL_METAL_IND"] == "C"),
                "metal_n": sum(1 for r in sub if r["COAL_METAL_IND"] == "M"),
            })
    assert sum(r["n"] for r in yp_rows) == len(marked)
    write_csv(OUT / "notify_year_panel_2000_2024.csv", yp_rows,
              ["year", "category", "n", "no_injury_00", "injury_record", "severe_01_02",
               "fatal_01", "degree_missing", "coal_n", "metal_n"])

    # 3.3 hours by year
    hrs_all, hrs_c, hrs_m = defaultdict(int), defaultdict(int), defaultdict(int)
    mines_with = defaultdict(set)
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
        if h > 0:
            mines_with[yy].add(r.get("MINE_ID", ""))
    hrs_rows = []
    for y in years:
        assert hrs_all[y] == hrs_c[y] + hrs_m[y]
        hrs_rows.append({
            "year": y, "all_hours": int(hrs_all[y]), "coal_hours": int(hrs_c[y]),
            "metal_hours": int(hrs_m[y]), "n_mines_with_hours": len(mines_with[y]),
        })
    write_csv(OUT / "hours_year_2000_2024.csv", hrs_rows,
              ["year", "all_hours", "coal_hours", "metal_hours", "n_mines_with_hours"])

    # 3.4 / 3.5 category tables
    ctab_fields_w = [
        "category", "n", "share_pct", "share_ci95_low", "share_ci95_high",
        "no_injury_n", "no_injury_pct", "no_injury_ci95_low", "no_injury_ci95_high",
        "injury_n", "injury_pct", "severe_01_02", "severe_pct", "fatal_01", "fatal_pct",
        "coal_n", "coal_pct", "metal_n", "metal_pct", "y2013", "y2024", "change_2013_2024_pct",
    ]
    main_tbl = category_table(marked, W0, W1)
    write_csv(OUT / "notify_category_table_2013_2024.csv", main_tbl, ctab_fields_w)
    full_tbl = category_table(marked, Y0, Y1)
    ctab_fields_f = [
        "category", "n", "share_pct", "share_ci95_low", "share_ci95_high",
        "no_injury_n", "no_injury_pct", "no_injury_ci95_low", "no_injury_ci95_high",
        "injury_n", "injury_pct", "severe_01_02", "severe_pct", "fatal_01", "fatal_pct",
        "coal_n", "coal_pct", "metal_n", "metal_pct", "y2000", "y2024", "change_2000_2024_pct",
    ]
    write_csv(OUT / "notify_category_table_2000_2024.csv", full_tbl, ctab_fields_f)

    # 3.6 annual totals (25 rows)
    at_rows = []
    for y in years:
        rows_y = [r for r in A if int(r["CAL_YR"]) == y]
        mk = [r for r in rows_y if r["IMMED_NOTIFY"] in CATEGORIES]
        all_inj = sum(1 for r in rows_y if r["DEGREE_INJURY_CD"] in INJ_CODES)
        inj_mk = sum(1 for r in mk if r["DEGREE_INJURY_CD"] in INJ_CODES)
        at_rows.append({
            "year": y, "all_accidents": len(rows_y), "marked_n": len(mk),
            "marked_share_pct": pct(len(mk), len(rows_y)),
            "not_marked_n": sum(1 for r in rows_y if r["IMMED_NOTIFY"] == "NOT MARKED"),
            "no_value_found_n": sum(1 for r in rows_y if r["IMMED_NOTIFY"] == "NO VALUE FOUND"),
            "no_injury_00": sum(1 for r in mk if r["DEGREE_INJURY_CD"] == "00"),
            "injury_record": inj_mk,
            "severe_01_02": sum(1 for r in mk if r["DEGREE_INJURY_CD"] in SEV_CODES),
            "fatal_01": sum(1 for r in mk if r["DEGREE_INJURY_CD"] == "01"),
            "coal_n": sum(1 for r in mk if r["COAL_METAL_IND"] == "C"),
            "metal_n": sum(1 for r in mk if r["COAL_METAL_IND"] == "M"),
            "all_hours": int(hrs_all[y]),
            "marked_rate_per_200k": round(200000.0 * len(mk) / hrs_all[y], 3),
            "injury_rate_per_200k": round(200000.0 * inj_mk / hrs_all[y], 3),
        })
    assert sum(r["marked_n"] for r in at_rows) == len(marked)
    assert sum(r["all_accidents"] for r in at_rows) == len(A)
    write_csv(OUT / "notify_annual_totals_2000_2024.csv", at_rows,
              ["year", "all_accidents", "marked_n", "marked_share_pct", "not_marked_n",
               "no_value_found_n", "no_injury_00", "injury_record", "severe_01_02", "fatal_01",
               "coal_n", "metal_n", "all_hours", "marked_rate_per_200k", "injury_rate_per_200k"])

    # 3.7 coal / metal table (main window 2013-2024)
    cm_rows = []
    main_marked = [r for r in marked if W0 <= int(r["CAL_YR"]) <= W1]
    main_byy = Counter(int(r["CAL_YR"]) for r in main_marked)
    wn = len(main_marked)
    for ind, label in (("C", "COAL"), ("M", "METAL_NONMETAL")):
        sub_all = [r for r in main_marked if r["COAL_METAL_IND"] == ind]
        ns = len(sub_all)
        hrs_g = hrs_c if ind == "C" else hrs_m
        total_h = sum(hrs_g[y] for y in range(W0, W1 + 1))
        for cat in CATEGORIES + ["TOTAL"]:
            if cat == "TOTAL":
                sub = sub_all
            else:
                sub = [r for r in sub_all if r["IMMED_NOTIFY"] == cat]
            n = len(sub)
            noinj = sum(1 for r in sub if r["DEGREE_INJURY_CD"] == "00")
            sev = sum(1 for r in sub if r["DEGREE_INJURY_CD"] in SEV_CODES)
            fat = sum(1 for r in sub if r["DEGREE_INJURY_CD"] == "01")
            inj = sum(1 for r in sub if r["DEGREE_INJURY_CD"] in INJ_CODES)
            cm_rows.append({
                "mine_type": label, "category": cat, "n": n,
                "share_within_type_pct": pct(n, ns) if cat != "TOTAL" else 100.0,
                "share_of_category_pct": pct(n, int(next(
                    (x["n"] for x in main_tbl if x["category"] == cat), 0))),
                "no_injury_n": noinj, "no_injury_pct": pct(noinj, n),
                "injury_n": inj, "injury_pct": pct(inj, n),
                "severe_01_02": sev, "severe_pct": pct(sev, n),
                "fatal_01": fat, "fatal_pct": pct(fat, n),
                "rate_per_200k_2013_2024": round(200000.0 * n / total_h, 3) if total_h else None,
                "hours_2013_2024": int(total_h) if cat == "TOTAL" else "",
            })
    # contingency test rows: category x mine type (12 x 2)
    from scipy import stats as _st
    tab = [[sum(1 for r in main_marked if r["IMMED_NOTIFY"] == c and r["COAL_METAL_IND"] == x)
            for x in ("C", "M")] for c in CATEGORIES]
    import numpy as _np
    arr = _np.array(tab, dtype=float)
    chi2, p, dof, ex = _st.chi2_contingency(arr, correction=False)
    n_chi = arr.sum()
    v = math.sqrt(chi2 / (n_chi * (min(arr.shape) - 1)))
    for label, stat_val in (("CHI2_CATEGORY_X_MINETYPE", chi2),):
        cm_rows.append({
            "mine_type": "TEST", "category": label, "n": int(n_chi),
            "test_chi2": round(float(chi2), 3), "test_df": int(dof), "test_p": float(p),
            "test_cramer_v": round(float(v), 4), "test_min_expected": round(float(ex.min()), 3),
        })
    write_csv(OUT / "notify_coal_metal_table.csv", cm_rows,
              ["mine_type", "category", "n", "share_within_type_pct", "share_of_category_pct",
               "no_injury_n", "no_injury_pct", "injury_n", "injury_pct", "severe_01_02",
               "severe_pct", "fatal_01", "fatal_pct", "rate_per_200k_2013_2024", "hours_2013_2024",
               "test_chi2", "test_df", "test_p", "test_cramer_v", "test_min_expected"])

    # 3.8 breakpoint series (25 rows)
    bp_rows = []
    for y in years:
        rows_y = [r for r in A if int(r["CAL_YR"]) == y]
        mk = [r for r in rows_y if r["IMMED_NOTIFY"] in CATEGORIES]
        all_inj = sum(1 for r in rows_y if r["DEGREE_INJURY_CD"] in INJ_CODES)
        row = {
            "year": y, "all_accidents": len(rows_y), "marked_n": len(mk),
            "marked_share_pct": pct(len(mk), len(rows_y)),
            "not_marked_n": sum(1 for r in rows_y if r["IMMED_NOTIFY"] == "NOT MARKED"),
            "no_value_found_n": sum(1 for r in rows_y if r["IMMED_NOTIFY"] == "NO VALUE FOUND"),
            "all_injury_records": all_inj,
            "marked_to_injury_ratio": round(len(mk) / all_inj, 3) if all_inj else None,
            "coal_marked_n": sum(1 for r in mk if r["COAL_METAL_IND"] == "C"),
            "metal_marked_n": sum(1 for r in mk if r["COAL_METAL_IND"] == "M"),
            "unmarked_coal_n": sum(1 for r in rows_y if r["IMMED_NOTIFY"] in UNMARKED and r["COAL_METAL_IND"] == "C"),
            "unmarked_metal_n": sum(1 for r in rows_y if r["IMMED_NOTIFY"] in UNMARKED and r["COAL_METAL_IND"] == "M"),
            "all_coal_n": sum(1 for r in rows_y if r["COAL_METAL_IND"] == "C"),
        }
        for cat in CATEGORIES:
            row[f"cat_{SLUG[cat]}"] = sum(1 for r in mk if r["IMMED_NOTIFY"] == cat)
        bp_rows.append(row)
    bp_fields = ["year", "all_accidents", "marked_n", "marked_share_pct", "not_marked_n",
                 "no_value_found_n", "all_injury_records", "marked_to_injury_ratio",
                 "coal_marked_n", "metal_marked_n", "unmarked_coal_n", "unmarked_metal_n",
                 "all_coal_n"] + [f"cat_{SLUG[c]}" for c in CATEGORIES]
    write_csv(OUT / "notify_breakpoint_series.csv", bp_rows, bp_fields)

    # 3.9 build_meta.json
    meta = {
        "study": "round-016 candidate 2: MSHA immediately reportable events (IMMED_NOTIFY) 12 categories, 2000-2024",
        "built_at": "2026-12-26",
        "sources": {
            "Accidents.zip": {"sha256": sha256(MSHA / "Accidents.zip"),
                              "bytes": (MSHA / "Accidents.zip").stat().st_size,
                              "raw_rows": len(A_raw), "kept_2000_2024": len(A),
                              "excluded_after_2024": excluded},
            "MinesProdYearly.zip": {"sha256": sha256(MSHA / "MinesProdYearly.zip"),
                                    "bytes": (MSHA / "MinesProdYearly.zip").stat().st_size,
                                    "rows_2000_2024": sum(1 for r in M if Y0 <= int(r["CALENDAR_YR"]) <= Y1)},
        },
        "windows": {"full": [Y0, Y1], "main": [W0, W1]},
        "field_mapping": {
            "IMMED_NOTIFY_CD": "01-12 statutory immediately reportable categories",
            "IMMED_NOTIFY": "text label of the same field (12 categories + NOT MARKED + NO VALUE FOUND)",
            "DEGREE_INJURY_CD": "00 accident only; 01-07,10 injury record; 01+02 severe; 01 fatal; 08/09/? separate",
            "COAL_METAL_IND": "C coal, M metal/non-metal",
            "ANNUAL_HRS": "MinesProdYearly hours summed over all subunits and both mine types",
        },
        "counts": {
            "accidents_2000_2024": len(A),
            "marked_n": len(marked),
            "marked_share_pct": pct(len(marked), len(A)),
            "unmarked_not_marked": sum(1 for r in A if r["IMMED_NOTIFY"] == "NOT MARKED"),
            "unmarked_no_value_found": sum(1 for r in A if r["IMMED_NOTIFY"] == "NO VALUE FOUND"),
            "marked_coal_n": sum(1 for r in marked if r["COAL_METAL_IND"] == "C"),
            "marked_metal_n": sum(1 for r in marked if r["COAL_METAL_IND"] == "M"),
            "marked_main_2013_2024": len(main_marked),
            "hours_total_2000_2024": int(sum(hrs_all.values())),
            "hours_coal_2000_2024": int(sum(hrs_c.values())),
            "hours_metal_2000_2024": int(sum(hrs_m.values())),
        },
        "derived_files": {
            "msha_immed_notify_events_2000_2024.csv": len(event_rows),
            "notify_year_panel_2000_2024.csv": len(yp_rows),
            "hours_year_2000_2024.csv": len(hrs_rows),
            "notify_category_table_2013_2024.csv": len(main_tbl),
            "notify_category_table_2000_2024.csv": len(full_tbl),
            "notify_annual_totals_2000_2024.csv": len(at_rows),
            "notify_coal_metal_table.csv": len(cm_rows),
            "notify_breakpoint_series.csv": len(bp_rows),
        },
        "closure_checks": {
            "events_rows_equals_marked": len(event_rows) == len(marked),
            "year_panel_sum_equals_marked": sum(r["n"] for r in yp_rows) == len(marked),
            "main_table_sum_equals_main_marked": sum(r["n"] for r in main_tbl[:-1]) == len(main_marked),
            "full_table_sum_equals_marked": sum(r["n"] for r in full_tbl[:-1]) == len(marked),
            "annual_totals_sum_equals_accidents": sum(r["all_accidents"] for r in at_rows) == len(A),
            "hours_sum_closure": all(r["all_hours"] == r["coal_hours"] + r["metal_hours"] for r in hrs_rows),
            "coal_metal_total_closure": (sum(r["n"] for r in cm_rows if r["mine_type"] == "COAL" and r["category"] != "TOTAL")
                                         + sum(r["n"] for r in cm_rows if r["mine_type"] == "METAL_NONMETAL" and r["category"] != "TOTAL")) == len(main_marked),
            "breakpoint_sum_equals_marked": sum(r["marked_n"] for r in bp_rows) == len(marked),
            "breakpoint_cat_sum_closure": all(
                sum(r[f"cat_{SLUG[c]}"] for c in CATEGORIES) == r["marked_n"] for r in bp_rows),
            "breakpoint_coal_closure": all(
                r["all_coal_n"] == r["coal_marked_n"] + r["unmarked_coal_n"] and
                (r["all_accidents"] - r["all_coal_n"]) == r["metal_marked_n"] + r["unmarked_metal_n"]
                for r in bp_rows),
        },
    }
    assert all(meta["closure_checks"].values()), meta["closure_checks"]
    (OUT / "build_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print("written derived files to", OUT)
    print(json.dumps(meta["counts"], ensure_ascii=False, indent=1))
    print("closure:", all(meta["closure_checks"].values()))
    print("main total row:", [x for x in main_tbl if x["category"] == "TOTAL"])
    print("chi2 test:", {"chi2": round(float(chi2), 3), "df": int(dof), "p": float(p),
                         "v": round(float(v), 4), "min_exp": round(float(ex.min()), 3)})


if __name__ == "__main__":
    main()
