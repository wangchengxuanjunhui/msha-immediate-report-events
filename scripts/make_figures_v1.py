# -*- coding: utf-8 -*-
"""round-016 candidate 2 (MSHA immediately reportable mine events, 12 categories)
Stage 3 Chinese manuscript v1 — Figure 1 to Figure 3.

Reads ONLY stage-2 derived files (no network, no recomputation of the source):
  阶段2-MSHA法定立即报告/results_stage2.json
  阶段2-MSHA法定立即报告/notify_year_panel_2000_2024.csv
  阶段2-MSHA法定立即报告/notify_category_table_2013_2024.csv
  阶段2-MSHA法定立即报告/notify_annual_totals_2000_2024.csv

Writes 论文流水线/阶段3-MSHA法定立即报告/figures/:
  Figure1.png / .tif / Figure1_source.csv
  Figure2.png / .tif / Figure2_source.csv
  Figure3.png / .tif / Figure3_source.csv
  figure_captions.md / figure_sources.json / verify_figures.json
"""
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线")
S2 = BASE / "阶段2-MSHA法定立即报告"
S3 = BASE / "阶段3-MSHA法定立即报告"
OUT = S3 / "figures"
OUT.mkdir(exist_ok=True, parents=True)
RES = S2 / "results_stage2.json"
PANEL_CSV = S2 / "notify_year_panel_2000_2024.csv"
CAT_CSV = S2 / "notify_category_table_2013_2024.csv"
TOTALS_CSV = S2 / "notify_annual_totals_2000_2024.csv"
MANUSCRIPT = S3 / "Manuscript_zh_v1_中国安全科学学报.md"

with open(RES, encoding="utf-8") as fh:
    R = json.load(fh)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def fmt_sp(n):
    return f"{n:,}".replace(",", " ")


# ------------------------------------------------------------------ labels
CAT_ORDER = [
    "ROOF FALL", "SERIOUS INJURY", "HOISTING", "MINE FIRE", "ENTRAPMENT", "DEATH",
    "GAS OF DUST IGNITION", "INNUMDATION", "OFFSITE INJURY", "OUTBURST",
    "EXPLOSIVES", "IMPOUNDING DAM",
]
CAT_CN = {
    "ROOF FALL": "顶板垮落",
    "SERIOUS INJURY": "重伤",
    "HOISTING": "提升",
    "MINE FIRE": "矿井火灾",
    "ENTRAPMENT": "困陷",
    "DEATH": "死亡",
    "GAS OF DUST IGNITION": "瓦斯或煤尘燃烧",
    "INNUMDATION": "淹井",
    "OFFSITE INJURY": "场外伤害",
    "OUTBURST": "突出",
    "EXPLOSIVES": "爆炸物",
    "IMPOUNDING DAM": "尾矿坝",
}
CAT_COLOR = {
    "ROOF FALL": "#4E79A7",
    "SERIOUS INJURY": "#F28E2B",
    "HOISTING": "#59A14F",
    "MINE FIRE": "#E15759",
    "ENTRAPMENT": "#B07AA1",
    "DEATH": "#76B7B2",
    "GAS OF DUST IGNITION": "#EDC948",
    "INNUMDATION": "#9C755F",
    "OFFSITE INJURY": "#FF9DA7",
    "OUTBURST": "#BAB0AC",
    "EXPLOSIVES": "#86BCB6",
    "IMPOUNDING DAM": "#D4A6C8",
}
SMALL4 = ["OFFSITE INJURY", "OUTBURST", "EXPLOSIVES", "IMPOUNDING DAM"]

plt.rcParams.update({
    "font.family": "SimSun",
    "axes.unicode_minus": False,
    "font.size": 7.2,
    "axes.titlesize": 8.0,
    "axes.labelsize": 7.2,
    "xtick.labelsize": 6.8,
    "ytick.labelsize": 6.8,
    "legend.fontsize": 6.0,
    "figure.dpi": 150,
    "axes.linewidth": 0.6,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "xtick.major.size": 2.5,
    "ytick.major.size": 2.5,
    "mathtext.default": "regular",
})


def save(fig, stem):
    p_png = OUT / (stem + ".png")
    p_tif = OUT / (stem + ".tif")
    fig.savefig(p_png, dpi=600, bbox_inches="tight", facecolor="white", pad_inches=0.02)
    fig.savefig(p_tif, dpi=600, bbox_inches="tight", facecolor="white", pad_inches=0.02,
                pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)
    return p_png, p_tif


def write_csv(name, header, rows):
    p = OUT / name
    with open(p, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    return p


# ------------------------------------------------------------------ data checks
MAIN_YEARS = list(range(2013, 2025))
panel_rows = read_csv(PANEL_CSV)
panel = defaultdict(dict)
for r in panel_rows:
    y = int(r["year"])
    if y in MAIN_YEARS:
        panel[y][r["category"]] = {
            "n": int(r["n"]),
            "no_injury": int(r["no_injury_00"]),
            "injury": int(r["injury_record"]),
            "severe": int(r["severe_01_02"]),
            "fatal": int(r["fatal_01"]),
        }
assert sorted(panel) == MAIN_YEARS, sorted(panel)
for y in MAIN_YEARS:
    assert set(panel[y]) == set(CAT_ORDER), (y, set(panel[y]) ^ set(CAT_ORDER))

cat_rows = {r["category"]: r for r in read_csv(CAT_CSV) if r["category"] != "TOTAL"}
assert set(cat_rows) == set(CAT_ORDER)
TOTAL = [r for r in read_csv(CAT_CSV) if r["category"] == "TOTAL"][0]
totals_csv = {int(r["year"]): r for r in read_csv(TOTALS_CSV)}

# row sums against the derived category table
for cat in CAT_ORDER:
    n = sum(panel[y][cat]["n"] for y in MAIN_YEARS)
    ni = sum(panel[y][cat]["no_injury"] for y in MAIN_YEARS)
    t = cat_rows[cat]
    assert n == int(t["n"]), (cat, n, t["n"])
    assert ni == int(t["no_injury_n"]), (cat, ni, t["no_injury_n"])
    if n:
        assert round(ni / n * 100, 2) == float(t["no_injury_pct"]), cat
        assert round(ni / n * 100, 2) == round(float(t["no_injury_ci95_low"]) * 0 + float(t["no_injury_pct"]), 2)

tot_n = sum(panel[y][c]["n"] for y in MAIN_YEARS for c in CAT_ORDER)
tot_ni = sum(panel[y][c]["no_injury"] for y in MAIN_YEARS for c in CAT_ORDER)
assert tot_n == 8377 and tot_ni == 5877, (tot_n, tot_ni)
assert int(TOTAL["n"]) == 8377 and int(TOTAL["no_injury_n"]) == 5877
assert round(tot_ni / tot_n * 100, 2) == float(TOTAL["no_injury_pct"]) == 70.16

# annual totals and series from results JSON
year_series = {int(r["year"]): r for r in R["year_series_main"]}
assert sorted(year_series) == MAIN_YEARS
for y in MAIN_YEARS:
    ys = year_series[y]
    n_year = sum(panel[y][c]["n"] for c in CAT_ORDER)
    ni_year = sum(panel[y][c]["no_injury"] for c in CAT_ORDER)
    assert n_year == ys["marked_n"], (y, n_year, ys["marked_n"])
    assert ni_year == ys["no_injury_00"], (y, ni_year, ys["no_injury_00"])
    assert n_year == int(totals_csv[y]["marked_n"])
    assert abs(round(ni_year / n_year * 100, 2) - ys["no_injury_share_pct"]) < 1e-9
    assert abs(float(totals_csv[y]["marked_rate_per_200k"]) - ys["marked_rate_per_200k"]) < 1e-9
    assert abs(round(n_year / int(totals_csv[y]["all_accidents"]) * 100, 2)
               - ys["marked_share_pct"]) < 1e-9

# four panel-b series
PANEL_B_CATS = ["ROOF FALL", "SERIOUS INJURY", "HOISTING", "MINE FIRE"]
assert PANEL_B_CATS == CAT_ORDER[:4]

# mine fire Poisson fit and cross-check against results JSON
MF = R["mine_fire"]
mf_series = MF["series_2013_2024"]
assert len(mf_series) == 12 and sum(mf_series) == MF["n_main"] == 839
assert [panel[y]["MINE FIRE"]["n"] for y in MAIN_YEARS] == mf_series
t_rel = [y - 2013 for y in MAIN_YEARS]
ty = sum(ti * yi for ti, yi in zip(t_rel, mf_series))
lo, hi = -0.2, 0.3
for _ in range(120):
    b = (lo + hi) / 2
    a = math.log(sum(mf_series) / sum(math.exp(b * ti) for ti in t_rel))
    lhs = sum(ti * math.exp(a + b * ti) for ti in t_rel)
    if lhs < ty:
        lo = b
    else:
        hi = b
b_coef = (lo + hi) / 2
a_int = math.log(sum(mf_series) / sum(math.exp(b_coef * ti) for ti in t_rel))
mf_fitted = [math.exp(a_int + b_coef * ti) for ti in t_rel]
mf_annual_pct = (math.exp(b_coef) - 1) * 100
assert round(mf_annual_pct, 3) == MF["poisson_count"]["annual_change_pct"] == 2.613, mf_annual_pct
assert round(sum(mf_fitted), 1) == 839.0


# ------------------------------------------------------------------ Figure 1
def figure1():
    years_arr = np.array(MAIN_YEARS)
    share = np.zeros((len(MAIN_YEARS), len(CAT_ORDER)))
    counts = {c: np.array([panel[y][c]["n"] for y in MAIN_YEARS]) for c in CAT_ORDER}
    for i, y in enumerate(MAIN_YEARS):
        total = sum(panel[y][c]["n"] for c in CAT_ORDER)
        for j, c in enumerate(CAT_ORDER):
            share[i, j] = counts[c][i] / total * 100

    fig = plt.figure(figsize=(7.1, 4.9))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.18, 1.0], hspace=0.40,
                          left=0.075, right=0.925, top=0.915, bottom=0.205)
    axA = fig.add_subplot(gs[0])
    axB = fig.add_subplot(gs[1])

    # (a) 100% stacked composition of 12 categories
    bottom = np.zeros(len(MAIN_YEARS))
    for j, c in enumerate(CAT_ORDER):
        axA.bar(years_arr, share[:, j], bottom=bottom, width=0.84,
                color=CAT_COLOR[c], edgecolor="white", linewidth=0.22, label=CAT_CN[c])
        bottom += share[:, j]
    assert np.allclose(bottom, 100.0, atol=1e-9)
    axA.set_ylim(0, 100)
    axA.set_yticks([0, 20, 40, 60, 80, 100])
    axA.set_ylabel("类别构成 / %")
    axA.set_xlim(2012.35, 2024.65)
    axA.set_xticks(MAIN_YEARS)
    axA.set_xticklabels([str(y) for y in MAIN_YEARS], fontsize=6.3)
    axA.tick_params(labelbottom=False)
    axA.set_title("(a) 2013—2024年12类法定立即报告事件的年度构成", loc="left", pad=4)
    axA.spines[["top", "right"]].set_visible(False)

    # (b) total events (bars, left) + four category counts (lines, right)
    axB2 = axB.twinx()
    totals_arr = np.array([year_series[y]["marked_n"] for y in MAIN_YEARS])
    axB.bar(years_arr, totals_arr, width=0.64, color="#D9D9D9", edgecolor="#8C8C8C",
            linewidth=0.35, zorder=1)
    for x, v in zip(years_arr, totals_arr):
        axB.text(x, v + 22, fmt_sp(int(v)), ha="center", va="bottom", fontsize=5.5,
                 color="#333333", zorder=4)
    axB.set_ylim(0, 1220)
    axB.set_yticks([0, 300, 600, 900, 1200])
    axB.set_ylabel("标记事件总数 / 例")
    axB.set_xlabel("年份")
    axB.set_xlim(2012.35, 2024.65)
    axB.set_xticks(MAIN_YEARS)
    axB.set_xticklabels([str(y) for y in MAIN_YEARS], fontsize=6.3)
    axB.set_title("(b) 标记事件总数与四类主要事件的年度例数", loc="left", pad=4)
    axB.spines[["top"]].set_visible(False)

    markers = {"ROOF FALL": "s", "SERIOUS INJURY": "o", "HOISTING": "^", "MINE FIRE": "D"}
    axB2.set_ylim(0, 500)
    axB2.set_yticks([0, 100, 200, 300, 400, 500])
    axB2.set_ylabel("四类事件例数 / 例")
    for c in PANEL_B_CATS:
        axB2.plot(years_arr, counts[c], color=CAT_COLOR[c], marker=markers[c],
                  markersize=2.7, linewidth=1.05, label=CAT_CN[c], zorder=3)

    handles_a, labels_a = axA.get_legend_handles_labels()
    fig.legend(handles_a, labels_a, loc="lower center", ncol=6, frameon=False,
               fontsize=5.9, bbox_to_anchor=(0.5, 0.005), handlelength=1.05,
               columnspacing=0.75, handletextpad=0.32, labelspacing=0.75)
    p_png, p_tif = save(fig, "Figure1")

    header = ["panel", "year", "category", "category_cn", "n", "share_pct_of_year",
              "total_year", "panel_b_series"]
    rows = []
    for i, y in enumerate(MAIN_YEARS):
        total = int(totals_arr[i])
        for j, c in enumerate(CAT_ORDER):
            rows.append(["a", y, c, CAT_CN[c], int(counts[c][i]),
                         round(share[i, j], 3), total,
                         "yes" if c in PANEL_B_CATS else "no"])
    for i, y in enumerate(MAIN_YEARS):
        rows.append(["b", y, "TOTAL", "标记事件总数", int(totals_arr[i]), "", "", "yes"])
    csv_p = write_csv("Figure1_source.csv", header, rows)
    return p_png, p_tif, csv_p


# ------------------------------------------------------------------ Figure 2
def figure2():
    fig = plt.figure(figsize=(7.4, 4.4))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.18, 1.0], wspace=0.46,
                          left=0.165, right=0.985, top=0.915, bottom=0.14)
    axA = fig.add_subplot(gs[0])
    axB = fig.add_subplot(gs[1])

    # (a) no-injury share with Wilson 95% CI for 12 categories (linear x)
    ys = np.arange(len(CAT_ORDER))
    for i, c in enumerate(CAT_ORDER):
        t = cat_rows[c]
        pct = float(t["no_injury_pct"])
        lo = float(t["no_injury_ci95_low"])
        hi = float(t["no_injury_ci95_high"])
        if c in SMALL4:
            col = "#9A9A9A"
        elif pct < 1:
            col = "#E15759"
        else:
            col = "#4E79A7"
        axA.hlines(i, lo, hi, color=col, linewidth=0.85, zorder=2)
        axA.plot(lo, i, marker="|", markersize=4.2, color=col, zorder=3)
        axA.plot(hi, i, marker="|", markersize=4.2, color=col, zorder=3)
        axA.plot(pct, i, marker="o", markersize=3.4, color=col, zorder=4)
        axA.text(max(hi + 2.0, 4.0), i, f"{pct:.2f}", fontsize=5.5, color=col,
                 ha="left", va="center", zorder=5)
    axA.axvline(70.16, color="#666666", linestyle=(0, (3, 2)), linewidth=0.7, zorder=1)
    axA.text(71.4, -0.62, "总体 70.16%", fontsize=5.6, color="#666666",
             ha="left", va="bottom")
    axA.set_xlim(-2, 108)
    axA.set_xticks([0, 20, 40, 60, 80, 100])
    axA.set_ylim(len(CAT_ORDER) - 0.42, -0.78)
    axA.set_yticks(ys)
    axA.set_yticklabels([f"{CAT_CN[c]}\n(n={fmt_sp(int(cat_rows[c]['n']))})"
                         for c in CAT_ORDER], linespacing=1.0)
    axA.set_xlabel("类别内无伤害占比 / %")
    axA.set_title("(a) 12类事件的无伤害占比与Wilson 95% CI", loc="left", pad=14)
    axA.grid(axis="x", color="#e3e3e3", linewidth=0.45, zorder=0)
    axA.spines[["top", "right"]].set_visible(False)

    # (b) annual no-injury share with Wilson 95% CI
    years_arr = np.array(MAIN_YEARS)
    shares = np.array([year_series[y]["no_injury_share_pct"] for y in MAIN_YEARS])
    lows = np.array([year_series[y]["no_injury_ci95"][0] for y in MAIN_YEARS])
    highs = np.array([year_series[y]["no_injury_ci95"][1] for y in MAIN_YEARS])
    axB.fill_between(years_arr, lows, highs, color="#4E79A7", alpha=0.18, linewidth=0, zorder=1)
    axB.plot(years_arr, shares, color="#4E79A7", marker="o", markersize=3.0,
             linewidth=1.15, zorder=3)
    axB.axhline(70.16, color="#666666", linestyle=(0, (3, 2)), linewidth=0.7, zorder=2)
    axB.text(2012.95, 77.25, "虚线为主窗口总体 70.16%", fontsize=5.6, color="#666666",
             ha="left", va="top")
    axB.annotate("65.65", xy=(2013, shares[0]), xytext=(0, -11), textcoords="offset points",
                 fontsize=5.7, color="#333333", ha="center", va="top")
    axB.annotate("73.19", xy=(2018, shares[5]), xytext=(0, 4), textcoords="offset points",
                 fontsize=5.7, color="#333333", ha="center", va="bottom")
    axB.annotate("71.55", xy=(2024, shares[-1]), xytext=(0, 5), textcoords="offset points",
                 fontsize=5.7, color="#333333", ha="center", va="bottom")
    axB.set_xlim(2012.35, 2024.65)
    axB.set_ylim(62.0, 77.5)
    axB.set_yticks([62, 64, 66, 68, 70, 72, 74, 76])
    axB.set_xticks([2013, 2015, 2017, 2019, 2022, 2024])
    axB.set_xlabel("年份")
    axB.set_ylabel("无伤害事件占比 / %")
    axB.set_title("(b) 全部标记事件的年度无伤害占比", loc="left", pad=4)
    axB.grid(axis="y", color="#e3e3e3", linewidth=0.45, zorder=0)
    axB.spines[["top", "right"]].set_visible(False)
    p_png, p_tif = save(fig, "Figure2")

    header = ["panel", "year", "category", "category_cn", "n", "no_injury_n",
              "no_injury_pct", "ci95_low", "ci95_high"]
    rows = []
    for c in CAT_ORDER:
        t = cat_rows[c]
        rows.append(["a", "", c, CAT_CN[c], int(t["n"]), int(t["no_injury_n"]),
                     float(t["no_injury_pct"]), float(t["no_injury_ci95_low"]),
                     float(t["no_injury_ci95_high"])])
    for y in MAIN_YEARS:
        ys = year_series[y]
        rows.append(["b", y, "TOTAL", "全部标记事件", ys["marked_n"], ys["no_injury_00"],
                     ys["no_injury_share_pct"], ys["no_injury_ci95"][0], ys["no_injury_ci95"][1]])
    csv_p = write_csv("Figure2_source.csv", header, rows)
    return p_png, p_tif, csv_p


# ------------------------------------------------------------------ Figure 3
def figure3():
    fig = plt.figure(figsize=(7.3, 3.1))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.08, 1.0], wspace=0.42,
                          left=0.085, right=0.925, top=0.90, bottom=0.19)
    axA = fig.add_subplot(gs[0])
    axB = fig.add_subplot(gs[1])
    years_arr = np.array(MAIN_YEARS)

    # (a) event rate per 200 000 hours and marked share
    rates = np.array([year_series[y]["marked_rate_per_200k"] for y in MAIN_YEARS])
    mshare = np.array([year_series[y]["marked_share_pct"] for y in MAIN_YEARS])
    axA2 = axA.twinx()
    axA.plot(years_arr, rates, color="#4E79A7", marker="o", markersize=3.0,
             linewidth=1.2, label="事件率", zorder=3)
    axA2.plot(years_arr, mshare, color="#E15759", marker="s", markersize=2.8,
              linewidth=1.05, linestyle=(0, (4, 1.8)), label="标记占比", zorder=3)
    axA.set_ylim(0.18, 0.46)
    axA.set_yticks([0.20, 0.25, 0.30, 0.35, 0.40, 0.45])
    axA.set_ylabel("每 20 万工时事件率 / 例", color="#4E79A7")
    axA.tick_params(axis="y", colors="#4E79A7")
    axA2.set_ylim(8.0, 12.0)
    axA2.set_yticks([8, 9, 10, 11, 12])
    axA2.set_ylabel("标记事件占全部事故比例 / %", color="#E15759")
    axA2.tick_params(axis="y", colors="#E15759")
    axA.set_xlim(2012.4, 2025.4)
    axA.set_xticks([2013, 2015, 2017, 2019, 2022, 2024])
    axA.set_xlabel("年份")
    axA.set_title("(a) 每20万工时事件率与标记占比（2013—2024）", loc="left", pad=4)
    axA.grid(axis="y", color="#e3e3e3", linewidth=0.45, zorder=0)
    axA.spines[["top"]].set_visible(False)
    axA2.spines[["top"]].set_visible(False)
    axA.annotate("0.376", xy=(2013, rates[0]), xytext=(0, -10), textcoords="offset points",
                 fontsize=5.7, color="#4E79A7", ha="center", va="top")
    axA.annotate("0.262", xy=(2024, rates[-1]), xytext=(4, -1), textcoords="offset points",
                 fontsize=5.7, color="#4E79A7", ha="left", va="center")
    axA2.annotate("9.91", xy=(2013, mshare[0]), xytext=(0, -10), textcoords="offset points",
                  fontsize=5.7, color="#E15759", ha="center", va="top")
    axA2.annotate("9.91", xy=(2024, mshare[-1]), xytext=(4, -2), textcoords="offset points",
                  fontsize=5.7, color="#E15759", ha="left", va="center")
    h1, l1 = axA.get_legend_handles_labels()
    h2, l2 = axA2.get_legend_handles_labels()
    axA.legend(h1 + h2, l1 + l2, loc="lower left", frameon=False, fontsize=5.9,
               handlelength=1.5, borderaxespad=0.3)

    # (b) mine fire annual counts with fitted Poisson trend
    axB.bar(years_arr, mf_series, width=0.62, color="#E15759", alpha=0.62,
            edgecolor="#C74245", linewidth=0.35, zorder=2)
    axB.plot(years_arr, mf_fitted, color="#333333", linestyle=(0, (4, 2)), linewidth=1.15,
             zorder=4, label="Poisson 拟合")
    for x, v in zip(years_arr, mf_series):
        axB.text(x, v + 2.0, str(v), ha="center", va="bottom", fontsize=5.2,
                 color="#333333", zorder=5)
    axB.set_ylim(0, 128)
    axB.set_yticks([0, 20, 40, 60, 80, 100, 120])
    axB.set_xlim(2012.35, 2024.65)
    axB.set_xticks([2013, 2015, 2017, 2019, 2022, 2024])
    axB.set_xlabel("年份")
    axB.set_ylabel("矿井火灾事件数 / 例")
    axB.set_title("(b) 矿井火灾年度例数与Poisson趋势", loc="left", pad=4)
    axB.grid(axis="y", color="#e3e3e3", linewidth=0.45, zorder=0)
    axB.spines[["top", "right"]].set_visible(False)
    axB.text(0.985, 0.965,
             "Poisson 年变化 +2.613%\n(95% CI 0.617% 至 4.649%, p=0.0101)",
             transform=axB.transAxes, ha="right", va="top", fontsize=5.7, color="#333333",
             linespacing=1.35)
    axB.legend(loc="upper left", frameon=False, fontsize=5.9, handlelength=1.6,
               borderaxespad=0.3)
    p_png, p_tif = save(fig, "Figure3")

    header = ["panel", "year", "marked_n", "all_accidents", "marked_share_pct",
              "marked_rate_per_200k", "mine_fire_n", "mine_fire_poisson_fitted"]
    rows = []
    for i, y in enumerate(MAIN_YEARS):
        ys = year_series[y]
        rows.append(["a", y, ys["marked_n"], ys["all_accidents"], ys["marked_share_pct"],
                     ys["marked_rate_per_200k"], "", ""])
    for i, y in enumerate(MAIN_YEARS):
        rows.append(["b", y, "", "", "", "", mf_series[i], round(mf_fitted[i], 3)])
    csv_p = write_csv("Figure3_source.csv", header, rows)
    return p_png, p_tif, csv_p


if __name__ == "__main__":
    r1 = figure1()
    r2 = figure2()
    r3 = figure3()

    # captions: verbatim from the manuscript "## 图注" section
    ms_text = MANUSCRIPT.read_text(encoding="utf-8")
    assert "## 图注" in ms_text, "manuscript missing '## 图注'"
    cap_block = ms_text.split("## 图注", 1)[1].strip()
    for tag in ("**Figure 1**", "**Figure 2**", "**Figure 3**"):
        assert tag in cap_block, tag
    caps = ("# 图注（与 Manuscript_zh_v1_中国安全科学学报.md 图注节逐字一致）\n\n"
            + cap_block + "\n")
    (OUT / "figure_captions.md").write_text(caps, encoding="utf-8")

    from PIL import Image
    checks = []
    meta = {
        "generated_from": str(RES),
        "inputs": {
            "results_stage2.json": sha256(RES),
            "notify_year_panel_2000_2024.csv": sha256(PANEL_CSV),
            "notify_category_table_2013_2024.csv": sha256(CAT_CSV),
            "notify_annual_totals_2000_2024.csv": sha256(TOTALS_CSV),
        },
        "figures": {},
    }
    for stem, csv_path in (("Figure1", r1[2]), ("Figure2", r2[2]), ("Figure3", r3[2])):
        png = OUT / (stem + ".png")
        tif = OUT / (stem + ".tif")
        assert png.exists() and tif.exists() and csv_path.exists()
        im_png = Image.open(png)
        im_tif = Image.open(tif)
        dpi_png = [float(x) for x in im_png.info.get("dpi", (0, 0))]
        dpi_tif = [float(x) for x in im_tif.info.get("dpi", (0, 0))]
        assert abs(dpi_tif[0] - 600) < 1 and abs(dpi_tif[1] - 600) < 1, (stem, dpi_tif)
        assert im_png.size == im_tif.size, stem
        checks.append({"file": png.name, "size": list(im_png.size), "dpi": dpi_png})
        checks.append({"file": tif.name, "size": list(im_tif.size), "dpi": dpi_tif,
                       "compression": im_tif.info.get("compression")})
        meta["figures"][stem] = {
            "png": {"name": png.name, "bytes": png.stat().st_size, "sha256": sha256(png),
                    "size_px": list(im_png.size), "dpi": dpi_png},
            "tif": {"name": tif.name, "bytes": tif.stat().st_size, "sha256": sha256(tif),
                    "size_px": list(im_tif.size), "dpi": dpi_tif,
                    "compression": im_tif.info.get("compression")},
            "source_csv": {"name": csv_path.name, "bytes": csv_path.stat().st_size,
                           "sha256": sha256(csv_path)},
        }

    meta["key_values"] = {
        "main_window_2013_2024_n": tot_n,
        "main_window_no_injury_n": tot_ni,
        "main_window_no_injury_pct": float(TOTAL["no_injury_pct"]),
        "category_order": CAT_ORDER,
        "category_n": {c: int(cat_rows[c]["n"]) for c in CAT_ORDER},
        "category_no_injury_pct": {c: float(cat_rows[c]["no_injury_pct"]) for c in CAT_ORDER},
        "annual_totals": {str(y): year_series[y]["marked_n"] for y in MAIN_YEARS},
        "annual_no_injury_pct": {str(y): year_series[y]["no_injury_share_pct"] for y in MAIN_YEARS},
        "annual_rates": {str(y): year_series[y]["marked_rate_per_200k"] for y in MAIN_YEARS},
        "annual_marked_share_pct": {str(y): year_series[y]["marked_share_pct"] for y in MAIN_YEARS},
        "mine_fire_series": mf_series,
        "mine_fire_poisson_annual_pct": round(mf_annual_pct, 3),
        "mine_fire_poisson_fitted": [round(v, 3) for v in mf_fitted],
    }
    (OUT / "figure_sources.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    verify = {"checks": checks, "n_figures": 3, "assertions_passed": True,
              "captions_verbatim_from_manuscript": True}
    (OUT / "verify_figures.json").write_text(
        json.dumps(verify, ensure_ascii=False, indent=2), encoding="utf-8")
    print("OK: figures written to", OUT)
    for c in checks:
        print(c)
    for f in ("Figure1_source.csv", "Figure2_source.csv", "Figure3_source.csv",
              "figure_captions.md", "figure_sources.json"):
        p = OUT / f
        print(f, p.stat().st_size)
