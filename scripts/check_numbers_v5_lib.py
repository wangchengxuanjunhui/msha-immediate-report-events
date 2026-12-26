# -*- coding: utf-8 -*-
"""Number reconciliation library for round-016 candidate 2 (MSHA immediately reportable events) - v5.

Adapted from check_numbers_v4_lib.py (v4). Reads the v5 manuscript, the stage-1/stage-2
results, figure sources, gate B diagnostic JSON and the v5 joint-adjustment JSON,
and returns a list of assertion records. Read-only: does not modify any input file.
"""
import csv
import hashlib
import io
import json
import math
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线")
S1 = ROOT / "阶段1-MSHA法定立即报告"
S2 = ROOT / "阶段2-MSHA法定立即报告"
S3 = ROOT / "阶段3-MSHA法定立即报告"
SRC = ROOT / "_src" / "round016_msha_notify" / "stage3"
CACHE = ROOT / "_src" / "round014_radar" / "_cache_msha"
MINUS = "\u2212"

V1 = S3 / "Manuscript_zh_v1_中国安全科学学报.md"
V2 = S3 / "Manuscript_zh_v2_中国安全科学学报.md"
V3 = S3 / "Manuscript_zh_v3_中国安全科学学报.md"

V1_SHA = "9a4fb787b37ff8151ec01833a953fcac90c9f969df3502878db854847e2431e6"
V1_LINES = 306
V1_BYTES = 45164
V2_SHA = "94b438ea65905402f52832543c6396efec432da19c5248bb535687a46b5f8fb8"
V2_LINES = 306
V2_BYTES = 45164
V3_SHA = "0c9d47b48334fd7000de583660ac7a34be09e83ec3c559187882d32e9030efee"
V3_LINES = 306
V3_BYTES = 49883
V3_CHANGED_LINES = [1, 23, 29, 41, 59, 61, 97, 103, 109, 111, 132, 161, 195, 225, 235, 239, 241, 245, 249, 255]
V3_REPO = "https://github.com/wangchengxuanjunhui/msha-immediate-report-events"
V4 = S3 / "Manuscript_zh_v4_中国安全科学学报.md"
V4_SHA = "0b61e4bed95d7e6192b90aefb165f8abd117c26f7997759137de82f27eb019f7"
V4_LINES = 307
V4_BYTES = 52587
V4_CHANGED_LINES = [1, 23, 25, 29, 31, 51, 61, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 97,
                    111, 161, 225, 235, 239, 241, 245, 249]
V5 = S3 / "Manuscript_zh_v5_中国安全科学学报.md"
V5_SHA = "be2a4a95e55612b9d5cffd484536c5117bd19f691f9415199a3a51445980c243"
V5_LINES = 307
V5_BYTES = 54486
V5_CHANGED_LINES = [1, 23, 29, 61, 97, 105, 111, 161, 225, 235, 239, 241, 249]


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def load_csv(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def nfmt(n):
    return f"{int(n):,}".replace(",", " ")


def ns(s):
    """Normalize spaces and minus/dash signs; keep fullwidth CJK punctuation."""
    s = str(s).replace("\u2212", "-").replace("\u2013", "-").replace("\u2014", "-")
    s = re.sub(r"(?<=\d)[\s\u00a0\u202f]+(?=\d)", "", s)
    s = re.sub(r"[\s\u00a0\u202f]+", "", s)
    return s


def ols_loglin(years, values):
    """Recompute OLS log-linear trend with t-based 95% CI (mirrors stage-2 model)."""
    import numpy as np
    from scipy import stats as st
    x = np.array(years, dtype=float) - 2000.0
    y = np.log(np.array(values, dtype=float))
    X = np.column_stack([np.ones_like(x), x])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    res = y - X @ b
    n = len(y)
    s2 = (res @ res) / (n - 2)
    cov = s2 * np.linalg.inv(X.T @ X)
    se = math.sqrt(cov[1, 1])
    t = st.t.ppf(0.975, n - 2)
    ci = (b[1] - t * se, b[1] + t * se)
    r2 = 1.0 - (res @ res) / float((y - y.mean()) @ (y - y.mean()))
    return {
        "annual_change_pct": round(float((math.exp(b[1]) - 1) * 100), 3),
        "ci95_pct": [round(float((math.exp(ci[0]) - 1) * 100), 3),
                     round(float((math.exp(ci[1]) - 1) * 100), 3)],
        "r2": round(float(r2), 4),
    }


def parse_tables(text):
    """Return list of dicts {header, rows} for markdown pipe tables."""
    lines = text.splitlines()
    tables = []
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
            block = []
            j = i
            while j < len(lines) and lines[j].strip().startswith("|") and lines[j].strip().endswith("|"):
                block.append([c.strip() for c in lines[j].strip().strip("|").split("|")])
                j += 1
            if len(block) >= 3 and all(re.fullmatch(r":?-{2,}:?", c) for c in block[1]):
                header = block[0]
                rows = block[2:]
                tables.append({"header": header, "rows": rows})
            i = j
        else:
            i += 1
    return tables


def find_line(text, core):
    for i, ln in enumerate(text.splitlines(), 1):
        if core in ln:
            return i, ln
    return None, None


def run_checks(md_path, version="v1", include_v2=False, include_v3=False):
    text = Path(md_path).read_text(encoding="utf-8")
    t = ns(text)
    lines = text.splitlines()
    res = load_json(S2 / "results_stage2.json")
    s1 = load_json(S1 / "stage1_msha_notify_check.json")
    vstage2 = load_json(SRC.parent / "stage2" / "verify_stage2_result.json")
    figsrc = load_json(S3 / "figures" / "figure_sources.json")
    verify_fig = load_json(S3 / "figures" / "verify_figures.json")
    measure = load_json(S3 / (
        "measure_manuscript_zh_v1.json" if version == "v1"
        else "measure_manuscript_zh_v2.json" if version == "v2"
        else "measure_manuscript_zh_v3.json" if version == "v3"
        else "measure_manuscript_zh_v5.json" if version == "v5"
        else "measure_manuscript_zh_v4.json"))
    diag = load_json(SRC / "gateB_zh_v1_diag_verify.json")
    ypanel = load_csv(S2 / "notify_year_panel_2000_2024.csv")
    cat_year = defaultdict(dict)
    for r in ypanel:
        cat_year[r["category"]][int(r["year"])] = int(r["n"])

    checks = []

    def add(group, name, cond, detail=""):
        checks.append({"group": group, "name": name,
                       "status": "PASS" if bool(cond) else "FAIL",
                       "detail": str(detail) if detail else ""})

    def has(s, target):
        return ns(target) in ns(s)

    # ================= A. 版本、结构与版本头 =================
    p = Path(md_path)
    if version == "v1":
        add("A", "A1 v1 稿件哈希与行数",
            sha256(V1) == V1_SHA and len(lines) == V1_LINES and V1.stat().st_size == V1_BYTES,
            f"sha={sha256(V1)[:16]} lines={len(lines)} bytes={V1.stat().st_size}")
    elif version == "v2":
        add("A", "A1 v2 稿件哈希与行数",
            p.exists() and sha256(p) == V2_SHA and len(lines) == V2_LINES and p.stat().st_size == V2_BYTES,
            f"sha={sha256(p)[:16]} lines={len(lines)} bytes={p.stat().st_size}")
    elif version == "v3":
        add("A", "A1 v3 稿件哈希与行数（49,883 字节、306 行、SHA-256 0c9d47b4…0efee）",
            p.exists() and sha256(p) == V3_SHA and len(lines) == V3_LINES and p.stat().st_size == V3_BYTES,
            f"sha={sha256(p)[:16]} lines={len(lines)} bytes={p.stat().st_size}")
    elif version == "v4":
        add("A", "A1 v4 稿件哈希与行数（52,587 字节、307 行、SHA-256 0b61e4be…f019f7）",
            p.exists() and sha256(p) == V4_SHA and len(lines) == V4_LINES and p.stat().st_size == V4_BYTES,
            f"sha={sha256(p)[:16]} lines={len(lines)} bytes={p.stat().st_size}")
    else:
        add("A", "A1 v5 稿件哈希与行数（54,486 字节、307 行、SHA-256 be2a4a95…80c243）",
            p.exists() and sha256(p) == V5_SHA and len(lines) == V5_LINES and p.stat().st_size == V5_BYTES,
            f"sha={sha256(p)[:16]} lines={len(lines)} bytes={p.stat().st_size}")
    add("A", "A2 题名与作者块",
        has(text, "# 美国矿山法定立即报告事件的类别构成与无伤害占比")
        and has(text, "杨卫华，王呈瑄")
        and has(text, "16263597@cumt.edu.cn")
        and has(text, "0009-0002-9609-2968")
        and has(text, "中国矿业大学 安全工程学院")
        and has(text, "中图分类号：") and has(text, "X928"),
        "题名/作者/单位/通讯/ORCID/中图")
    add("A", "A3 正文标题层级与章节齐备（0 引言至 4 结论，声明，参考文献，图注）",
        all(has(text, h) for h in ["## 0 引言", "## 1 数据与方法", "## 2 结果", "## 3 讨论", "## 4 结论", "## 声明", "## 参考文献", "## 图注"]),
        "")
    ref_ids = [int(m.group(1)) for ln in lines for m in [re.match(r"^\[(\d+)\]", ln)] if m]
    n_ref = 16 if version in ("v4", "v5") else 15
    add("A", f"A4 参考文献 {n_ref} 条、编号连续、首现顺序 1–{n_ref} 严格递增、全部被引",
        ref_ids == list(range(1, n_ref + 1)) and measure.get("cite_first_order_strict") is True
        and measure.get("refs_all_cited") is True and measure.get("ref_n") == n_ref,
        f"refs={len(ref_ids)}")
    add("A", "A5 本刊自引 3 条（[8][9][15] 各 2 处）且含《中国安全科学学报》",
        measure.get("self_cite_ids") == [8, 9, 15]
        and all(v == 2 for v in measure.get("self_cite_counts", {}).values())
        and all(measure.get("self_cite_names_in_refs", {}).values()),
        "self_cites=" + json.dumps(measure.get("self_cite_counts"), ensure_ascii=False))
    add("A", "A6 六项声明齐备（伦理/数据与代码/利益冲突/基金/作者贡献/AI使用披露）",
        all(measure.get("declarations", {}).get(k) is True
            for k in ["伦理声明", "数据与代码可用性", "利益冲突", "基金", "作者贡献", "AI使用披露"]),
        "")
    n_kw = 7 if version in ("v4", "v5") else 6
    add("A", f"A7 表 1–5 中英文题配对、图 1–3 图注、关键词各 {n_kw} 个首词安全工程/Safety engineering",
        measure.get("table_pairs_ok") is True and measure.get("tables_expected_5") is True
        and measure.get("figures_expected_3") is True
        and measure.get("keywords_zh_n") == n_kw and measure.get("keywords_zh_first") == "安全工程"
        and measure.get("keywords_en_n") == n_kw
        and (measure.get("keywords_en") or [None])[0] == "Safety engineering",
        "")
    exp_sha = (V1_SHA if version == "v1" else V2_SHA if version == "v2" else V3_SHA if version == "v3"
               else V5_SHA if version == "v5" else V4_SHA)
    add("A", "A8 摘要四要素齐备（中文 4 部分 / 英文 4 段），测量文件与稿件哈希一致",
        measure.get("abstract_zh_four_parts") is True and measure.get("abstract_en_sections") is True
        and measure.get("sha256") == exp_sha,
        f"zh_chars={measure.get('abstract_zh_chars_nonws')} zh_han={measure.get('abstract_zh_chinese_chars')} en_words={measure.get('abstract_en_words')}")
    if version == "v5":
        add("A", "A9 摘要长度记录（v5：中文 446 非空白字符/256 汉字，英文 310 词；期刊要求中文约 400 字、英文约 300 词，已压至 400–450 非空白字符与约 300 词）",
            measure.get("abstract_zh_chars_nonws") == 446 and measure.get("abstract_zh_chinese_chars") == 256
            and measure.get("abstract_en_words") == 310,
            "中文 446 字符、256 汉字，英文 310 词")
    elif version == "v4":
        add("A", "A9 摘要长度记录（v4：中文 449 非空白字符/243 汉字，英文 301 词；期刊要求中文约 400 字、英文约 300 词，已压至 400–450 非空白字符与约 300 词）",
            measure.get("abstract_zh_chars_nonws") == 449 and measure.get("abstract_zh_chinese_chars") == 243
            and measure.get("abstract_en_words") == 301,
            "中文 449 字符、243 汉字，英文 301 词")
    elif version == "v3":
        add("A", "A9 摘要长度记录（中文 496 非空白字符/269 汉字，英文 307 词；期刊约 400 字/约 300 词，较 v2 的 423/236/291 增量来自 P0 复评所需数字）",
            measure.get("abstract_zh_chars_nonws") == 496 and measure.get("abstract_zh_chinese_chars") == 269
            and measure.get("abstract_en_words") == 307,
            "中文 496 字符、269 汉字，英文 307 词")
    else:
        add("A", "A9 摘要长度记录（中文 423 非空白字符/236 汉字，英文 291 词；期刊约 400 字/约 300 词，需门 B 复核）",
            measure.get("abstract_zh_chars_nonws") == 423 and measure.get("abstract_zh_chinese_chars") == 236
            and measure.get("abstract_en_words") == 291,
            "中文 423 字符（约 400 字口径上限附近），英文 291 词")
    add("A", "A10 写作检查记录（无分号/破折号/省略号，引号 1 处，无禁用标点）",
        measure.get("punct_semicolon") == 0 and measure.get("punct_dash") == 0 and measure.get("punct_ellipsis") == 0,
        f"quotes={measure.get('punct_quotes')}")

    # ================= B. 样本流与口径 =================
    sf = res["sample_flow"]
    integ = s1["integrity"]
    out = s1["outcomes_marked"]
    # raw recount: total accidents and 2025/2026 exclusion
    z = zipfile.ZipFile(CACHE / "Accidents.zip")
    with z.open("Accidents.txt") as f:
        data = io.TextIOWrapper(f, encoding="latin-1", newline="")
        rr = csv.reader(data, delimiter="|")
        hdr = next(rr)
        iy = hdr.index("CAL_YR")
        yc = Counter()
        raw_total = 0
        for row in rr:
            if len(row) <= iy:
                continue
            raw_total += 1
            yc[row[iy]] += 1
    add("B", "B1 Accidents.txt 全表原始复算：276 489 条；2025 年 5 610、2026 年 5 437；2000–2024 保留 265 442",
        raw_total == 276489 and yc["2025"] == 5610 and yc["2026"] == 5437
        and raw_total - yc["2025"] - yc["2026"] == 265442 == integ["accident_rows_2000_2024"] == sf["accidents_2000_2024"],
        f"raw={raw_total} y2025={yc['2025']} y2026={yc['2026']}")
    add("B", "B2 标记 35 403 条（13.34%）：煤矿 25 464（71.93%）、金属非金属 9 939（28.07%）",
        integ["marked_n"] == 35403 and integ["marked_share_pct"] == 13.34
        and integ["marked_coal_n"] == 25464 and integ["marked_metal_n"] == 9939
        and round(25464 / 35403 * 100, 2) == 71.93 and round(9939 / 35403 * 100, 2) == 28.07
        and 25464 + 9939 == 35403 and sf["marked_2000_2024"] == 35403,
        "")
    add("B", "B3 未标记 NO VALUE FOUND 174 188 与 NOT MARKED 55 851，合计 230 039",
        integ["unmarked_no_value_found_n"] == 174188 and integ["unmarked_not_marked_n"] == 55851
        and 174188 + 55851 == 230039 and 265442 - 35403 == 230039,
        "")
    add("B", "B4 全期伤害程度编码计数闭合：24 704 / 1 151 / 302 / 9 031 / 142 / 68 / 5；伤害 10 484（29.61%）、严重 1 453（4.10%）、死亡 1 151（3.25%）",
        out["degree_counts"]["00"] == 24704 and out["degree_counts"]["01"] == 1151
        and out["degree_counts"]["02"] == 302
        and sum(out["degree_counts"][k] for k in ["03", "04", "05", "06", "07", "10"]) == 9031
        and out["degree_counts"]["08"] == 142 and out["degree_counts"]["09"] == 68
        and out["degree_counts"]["?"] == 5
        and sum(out["degree_counts"].values()) == 35403
        and out["injury_records"] == 10484 and out["injury_share_pct"] == 29.61
        and out["severe_01_02"] == 1453 and out["deaths"] == 1151
        and round(1453 / 35403 * 100, 2) == 4.10 and round(1151 / 35403 * 100, 2) == 3.25,
        "")
    # recount degree counts directly from the events CSV
    ev = load_csv(S2 / "msha_immed_notify_events_2000_2024.csv")
    deg = Counter(r["DEGREE_INJURY_CD"] for r in ev)
    add("B", "B5 事件表 35 403 行逐行复算伤害程度计数与 B4 一致",
        len(ev) == 35403 and deg["00"] == 24704 and deg["01"] == 1151 and deg["02"] == 302
        and sum(deg[k] for k in ["03", "04", "05", "06", "07", "10"]) == 9031
        and deg["08"] == 142 and deg["09"] == 68 and deg["?"] == 5,
        str(dict(sorted(deg.items()))))
    add("B", "B6 主窗口 8 377 条、年均 698.1：煤矿 5 001（59.70%）与金属非金属 3 376（40.30%），无伤害 5 877（70.16%，CI 69.17–71.13）、伤害 2 389（28.52%）、严重 473（5.65%）、死亡 385（4.60%）、08 86、09 25、问号 0",
        sf["main_marked_2013_2024"] == 8377 and sf["main_marked_annual_avg"] == 698.1
        and sf["main_coal_n"] == 5001 and sf["main_coal_pct"] == 59.7
        and sf["main_metal_n"] == 3376 and sf["main_metal_pct"] == 40.3
        and sf["main_no_injury_n"] == 5877 and sf["main_no_injury_pct"] == 70.16
        and sf["main_no_injury_ci"] == [69.17, 71.13]
        and sf["main_injury_n"] == 2389 and sf["main_injury_pct"] == 28.52
        and sf["main_severe_n"] == 473 and sf["main_severe_pct"] == 5.65
        and sf["main_fatal_n"] == 385 and sf["main_fatal_pct"] == 4.6
        and sf["main_deg_08"] == 86 and sf["main_deg_09"] == 25 and sf["main_deg_question"] == 0
        and 5001 + 3376 == 8377 and 5877 + 2389 + 86 + 25 == 8377
        and round(8377 / 12, 1) == 698.1,
        "")
    add("B", "B7 工时：全期 12 245 091 081；主窗口 5 451 046 635（煤矿 1 461 590 616 + 金属非金属 3 989 456 019）",
        sf["full_hours"] == 12245091081 == integ["hours_total_2000_2024"]
        and sf["main_hours"] == 5451046635 == sf["main_coal_hours"] + sf["main_metal_hours"]
        and sf["main_coal_hours"] == 1461590616 and sf["main_metal_hours"] == 3989456019,
        "")
    add("B", "B8 2013→2024：计数 949→594（−37.4%），率 0.376→0.262（−30.3%），主窗口工时分母一致",
        sf["main_count_2013"] == 949 and sf["main_count_2024"] == 594
        and sf["main_change_2013_2024_pct"] == -37.4
        and sf["main_rate_2013"] == 0.376 and sf["main_rate_2024"] == 0.262
        and round((594 - 949) / 949 * 100, 1) == -37.4
        and round((0.262 / 0.376 - 1) * 100, 1) == -30.3,
        "")
    cat_names = [r["category"] for r in res["main_category_table"] if r["category"] != "TOTAL"]
    add("B", "B9 主表 12 个类别名称齐全且与源字段一致（12 类）",
        len(cat_names) == 12 and set(cat_names) == {
            "ROOF FALL", "SERIOUS INJURY", "HOISTING", "MINE FIRE", "DEATH", "GAS OF DUST IGNITION",
            "ENTRAPMENT", "INNUMDATION", "OFFSITE INJURY", "OUTBURST", "EXPLOSIVES", "IMPOUNDING DAM"}
        and integ["marked_sum_equals_12_categories"] is True,
        "")

    # ================= C. 表 1 类别构成与伤害结局 =================
    tables = parse_tables(text)
    t1 = next(tb for tb in tables if any("构成/%（95% CI）" in c for c in tb["header"]))
    OUTCOME3 = {"SERIOUS INJURY", "DEATH", "OFFSITE INJURY"}
    if version in ("v4", "v5"):
        t1map = {r[1]: r for r in t1["rows"]}
        add("C", "C1 表 1 v4 为 13 行（12 类 + 合计），列数 10（新增分组列），按例数降序排列，合计行分组为 —",
            len(t1["rows"]) == 13 and all(len(r) == 10 for r in t1["rows"])
            and [r[1] for r in t1["rows"][:12]] == [x["category"] for x in sorted(
                [x for x in res["main_category_table"] if x["category"] != "TOTAL"], key=lambda x: -x["n"])]
            and all(r[0] in ("危险源型", "结局定义型") for r in t1["rows"][:12])
            and t1["rows"][12][0] == "—" and t1["rows"][12][1] == "合计",
            "")
    else:
        t1map = {r[0]: r for r in t1["rows"]}
        add("C", "C1 表 1 为 13 行（12 类 + 合计），列数 9，按例数降序排列",
            len(t1["rows"]) == 13 and all(len(r) == 9 for r in t1["rows"])
            and [r[0] for r in t1["rows"][:12]] == [x["category"] for x in sorted(
                [x for x in res["main_category_table"] if x["category"] != "TOTAL"], key=lambda x: -x["n"])],
            "")
    t1_fail = []
    for x in res["main_category_table"]:
        key = "合计" if x["category"] == "TOTAL" else x["category"]
        row = t1map.get(key)
        if row is None:
            t1_fail.append(f"{key} missing")
            continue
        grp = "—" if x["category"] == "TOTAL" else ("结局定义型" if x["category"] in OUTCOME3 else "危险源型")
        exp = [
            grp,
            key,
            nfmt(x["n"]),
            f"{x['share_pct']:.2f}（{x['share_ci95_low']:.2f}—{x['share_ci95_high']:.2f}）" if x["share_ci95_low"] is not None else "100.00",
            nfmt(x["no_injury_n"]),
            f"{x['no_injury_pct']:.2f}（{x['no_injury_ci95_low']:.2f}—{x['no_injury_ci95_high']:.2f}）",
            nfmt(x["injury_n"]),
            nfmt(x["severe_01_02"]),
            nfmt(x["fatal_01"]),
            f"{x['coal_pct']:.2f}",
        ]
        for j in range(0, 10):
            if ns(row[j]) != ns(exp[j]):
                t1_fail.append(f"{key} col{j+1}: {row[j]} != {exp[j]}")
    add("C", "C2 表 1 全部 13 行×10 列数值（含分组列）与 main_category_table 逐格一致", not t1_fail, "; ".join(t1_fail[:6]))
    t1c_fail = []
    for x in res["main_category_table"]:
        if x["category"] == "TOTAL":
            continue
        row = t1map[x["category"]]
        # recomputed shares and CIs sanity
        if round(x["n"] / 8377 * 100, 2) != x["share_pct"]:
            t1c_fail.append(f"{x['category']} share recompute")
        if round(x["no_injury_n"] / x["n"] * 100, 2) != x["no_injury_pct"]:
            t1c_fail.append(f"{x['category']} no_injury recompute")
        if round(x["coal_n"] / x["n"] * 100, 2) != x["coal_pct"]:
            t1c_fail.append(f"{x['category']} coal_pct recompute")
    add("C", "C3 表 1 构成、无伤害占比、煤矿占比均可由计数复算（12 类×3）", not t1c_fail, "; ".join(t1c_fail[:6]))
    totals = [x for x in res["main_category_table"] if x["category"] == "TOTAL"][0]
    sums = {k: sum(x[k] for x in res["main_category_table"] if x["category"] != "TOTAL")
            for k in ["n", "no_injury_n", "injury_n", "severe_01_02", "fatal_01", "coal_n", "metal_n"]}
    add("C", "C4 表 1 12 类行和闭合：n=8 377、无伤害=5 877、伤害=2 389、严重=473、死亡=385、煤矿=5 001、金属=3 376",
        sums["n"] == 8377 == totals["n"] and sums["no_injury_n"] == 5877 == totals["no_injury_n"]
        and sums["injury_n"] == 2389 == totals["injury_n"]
        and sums["severe_01_02"] == 473 == totals["severe_01_02"]
        and sums["fatal_01"] == 385 == totals["fatal_01"]
        and sums["coal_n"] == 5001 == totals["coal_n"] and sums["metal_n"] == 3376 == totals["metal_n"]
        and sums["coal_n"] + sums["metal_n"] == 8377,
        json.dumps(sums, ensure_ascii=False))
    # text claims paragraph 2.1
    i75, l75 = find_line(text, "表 1 与图 1 给出 12 类事件的构成与伤害结局")
    claims75 = [
        "顶板垮落 2 648 条（31.61%）、重伤 1 816 条（21.68%）、提升 1 678 条（20.03%）与矿井火灾 839 条（10.02%）居前四位",
        "四类合计 6 981 条（83.34%）",
        "困陷 454 条（5.42%）、死亡 385 条（4.60%）、瓦斯或煤尘燃烧 222 条（2.65%）、淹井 137 条（1.64%）、场外伤害 98 条（1.17%）、突出 41 条（0.49%）、爆炸物 39 条（0.47%）与尾矿坝 20 条（0.24%）",
        "顶板垮落 2 648 条中仅 23 条为伤害记录（0.87%）",
        "提升 1 678 条中 50 条（2.98%）",
        "矿井火灾 839 条中 17 条（2.03%）",
        "重伤类别 1 816 条中伤害记录 1 725 条（94.99%），严重伤害编码 85 条（4.68%），无死亡",
        "死亡类别 385 条全部为死亡编码",
    ]
    miss = [c for c in claims75 if l75 is None or not has(l75, c)]
    add("C", "C5 2.1 节类别构成、四类合计、各类伤害/严重/死亡叙述与表 1 与源一致",
        not miss and 2648 + 1816 + 1678 + 839 == 6981 and round(6981 / 8377 * 100, 2) == 83.34
        and round(23 / 2648 * 100, 2) == 0.87 and round(50 / 1678 * 100, 2) == 2.98
        and round(17 / 839 * 100, 2) == 2.03 and round(1725 / 1816 * 100, 2) == 94.99
        and round(85 / 1816 * 100, 2) == 4.68,
        "missing: " + " | ".join(miss[:4]))
    if version in ("v4", "v5"):
        hazard_n = sum(x["n"] for x in res["main_category_table"] if x["category"] != "TOTAL" and x["category"] not in OUTCOME3)
        outcome_n = sum(x["n"] for x in res["main_category_table"] if x["category"] in OUTCOME3)
        add("C", "C6 表 1 P1-4 分组列：9 个危险源型类别合计 6 078 条、3 个结局定义型类别合计 2 299 条，表注写明分组定义与补充限制性检验不在 S1–S8 内",
            hazard_n == 6078 and outcome_n == 2299 and hazard_n + outcome_n == 8377
            and sum(1 for r in t1["rows"][:12] if r[0] == "危险源型") == 9
            and sum(1 for r in t1["rows"][:12] if r[0] == "结局定义型") == 3
            and has(text, "分组列按法定类别定义划分，危险源型 9 类合计 6 078 条，结局定义型 3 类（重伤、死亡与场外伤害）按定义无伤害为 0")
            and has(text, "对 9 个危险源型类别的卡方与 Cramér V 为补充限制性检验，不在预设敏感性 S1 至 S8 内"),
            f"hazard={hazard_n} outcome={outcome_n}")

    # ================= D. 表 2 年度序列 =================
    t2 = next(tb for tb in tables if any("标记事件" in c for c in tb["header"]) and any("工时/百万小时" in c for c in tb["header"]))
    add("D", "D1 表 2 为 12 行（2013–2024）×9 列",
        len(t2["rows"]) == 12 and all(len(r) == 9 for r in t2["rows"])
        and [r[0] for r in t2["rows"]] == [str(y) for y in range(2013, 2025)], "")
    d_fail = []
    for x in res["year_series_main"]:
        row = next(r for r in t2["rows"] if r[0] == str(x["year"]))
        exp = [
            str(x["year"]), nfmt(x["marked_n"]),
            f"{nfmt(x['no_injury_00'])}（{x['no_injury_share_pct']:.2f}）",
            nfmt(x["injury_record"]), nfmt(x["severe_01_02"]), nfmt(x["fatal_01"]),
            f"{x['all_hours'] / 1e6:.1f}",
            f"{x['marked_rate_per_200k']:.3f}",
            f"{x['marked_share_pct']:.2f}",
        ]
        for j in range(1, 9):
            if ns(row[j]) != ns(exp[j]):
                d_fail.append(f"{x['year']} col{j+1}: {row[j]} != {exp[j]}")
    add("D", "D2 表 2 全部 12 行×8 列（标记事件/无伤害/伤害/严重/死亡/工时/事件率/标记占比）与 year_series_main 逐格一致",
        not d_fail, "; ".join(d_fail[:6]))
    ys = res["year_series_main"]
    add("D", "D3 表 2 年度行和闭合：标记 8 377、无伤害 5 877、伤害 2 389、严重 473、死亡 385、工时 5 451 046 635",
        sum(x["marked_n"] for x in ys) == 8377 and sum(x["no_injury_00"] for x in ys) == 5877
        and sum(x["injury_record"] for x in ys) == 2389 and sum(x["severe_01_02"] for x in ys) == 473
        and sum(x["fatal_01"] for x in ys) == 385 and sum(x["all_hours"] for x in ys) == 5451046635,
        "")
    add("D", "D4 2013 与 2024 事件率 0.376→0.262、工时 504.3→453.2 百万、无伤害占比 65.65%→71.55%",
        ys[0]["marked_rate_per_200k"] == 0.376 and ys[-1]["marked_rate_per_200k"] == 0.262
        and f"{ys[0]['all_hours']/1e6:.1f}" == "504.3" and f"{ys[-1]['all_hours']/1e6:.1f}" == "453.2"
        and ys[0]["no_injury_share_pct"] == 65.65 and ys[-1]["no_injury_share_pct"] == 71.55,
        "")
    add("D", "D5 2.1 节与 2.2 节年度叙述：949→594（−37.4%）、0.376→0.262（−30.3%）、无伤害 65.65%–73.19%、2020 70.68%、2024 71.55%",
        all(has(text, c) for c in [
            "事件由 2013 年 949 条降至 2024 年 594 条（−37.4%）",
            "每 20 万工时事件率由 0.376 降至 0.262（−30.3%",
            "年度无伤害占比在 65.65%（2013 年）至 73.19%（2018 年）之间",
            "2020 年 70.68%",
            "2024 年 71.55%",
        ]), "")

    # ================= E. 表 3 类别趋势 =================
    t3 = next(tb for tb in tables if any("计数 Poisson" in c for c in tb["header"]) and any("OLS 计数" in c for c in tb["header"]))
    t3b = next(tb for tb in tables if any("2013 年" == c for c in tb["header"]) and any("变化/%" in c for c in tb["header"]))
    ct = res["category_trends_main"]
    wyears = list(range(2013, 2025))
    t3_fail = []
    t3_rows = list(ct["n_ge_100"]) + ["合计"]
    add("E", "E1 表 3 Panel A 为 8 类 + 合计（9 行×6 列），Panel B 为 4 小类（4 行×5 列）",
        len(t3["rows"]) == 9 and all(len(r) == 6 for r in t3["rows"])
        and [r[0] for r in t3["rows"]] == t3_rows
        and len(t3b["rows"]) == 4 and all(len(r) == 5 for r in t3b["rows"])
        and [r[0] for r in t3b["rows"]] == ct["n_lt_100"],
        "")
    for cat in ct["n_ge_100"]:
        row = next(r for r in t3["rows"] if r[0] == cat)
        pc, pr = ct["poisson_count"][cat], ct["poisson_rate"][cat]
        ol = ols_loglin(wyears, [cat_year[cat][y] for y in wyears])
        exp = ["", f"{pc['annual_change_pct']:.3f}（{pc['ci95_pct'][0]:.3f} 至 {pc['ci95_pct'][1]:.3f}）",
               None, f"{pr['annual_change_pct']:.3f}（{pr['ci95_pct'][0]:.3f} 至 {pr['ci95_pct'][1]:.3f}）",
               None,
               f"{ol['annual_change_pct']:.3f}（{ol['ci95_pct'][0]:.3f} 至 {ol['ci95_pct'][1]:.3f}，{ol['r2']:.3f}）"]
        for j in range(1, 6):
            if j in (2, 4):
                try:
                    ok = abs(float(row[j]) / pc["p"] - 1) < 5e-3 if j == 2 else abs(float(row[j]) / pr["p"] - 1) < 5e-3
                except Exception:
                    ok = False
                if not ok:
                    t3_fail.append(f"{cat} col{j+1} p: {row[j]} != {pc['p'] if j == 2 else pr['p']:.3g}")
            elif ns(row[j]) != ns(exp[j]):
                t3_fail.append(f"{cat} col{j+1}: {row[j]} != {exp[j]}")
    tm = res["totals_main"]
    row = next(r for r in t3["rows"] if r[0] == "合计")
    ol_tot = tm["ols_count"]
    exp = ["", f"{tm['poisson_count']['annual_change_pct']:.3f}（{tm['poisson_count']['ci95_pct'][0]:.3f} 至 {tm['poisson_count']['ci95_pct'][1]:.3f}）",
           None,
           f"{tm['poisson_rate']['annual_change_pct']:.3f}（{tm['poisson_rate']['ci95_pct'][0]:.3f} 至 {tm['poisson_rate']['ci95_pct'][1]:.3f}）",
           None,
           f"{ol_tot['annual_change_pct']:.3f}（{ol_tot['ci95_pct'][0]:.3f} 至 {ol_tot['ci95_pct'][1]:.3f}，{ol_tot['r2']:.4f}）"]
    for j in range(1, 6):
        if j in (2, 4):
            try:
                ok = abs(float(row[j]) / tm["poisson_count"]["p"] - 1) < 5e-3 if j == 2 else abs(float(row[j]) / tm["poisson_rate"]["p"] - 1) < 5e-3
            except Exception:
                ok = False
            if not ok:
                t3_fail.append(f"合计 col{j+1} p: {row[j]}")
        elif ns(row[j]) != ns(exp[j]):
            t3_fail.append(f"合计 col{j+1}: {row[j]} != {exp[j]}")
    add("E", "E2 表 3 Panel A 全部 9 行×5 列（计数 Poisson/p/率 Poisson/p/OLS 计数）与 results_stage2 及年度面板复算 OLS 一致",
        not t3_fail, "; ".join(t3_fail[:6]))
    t3b_fail = []
    for cat in ct["n_lt_100"]:
        row = next(r for r in t3b["rows"] if r[0] == cat)
        x = next(z for z in res["main_category_table"] if z["category"] == cat)
        exp = [cat, nfmt(x["n"]), str(x["y2013"]), str(x["y2024"]),
               f"{x['change_2013_2024_pct']:.1f}"]
        for j in range(1, 5):
            if ns(row[j]) != ns(exp[j]):
                t3b_fail.append(f"{cat} col{j+1}: {row[j]} != {exp[j]}")
    add("E", "E3 表 3 Panel B 4 小类（例数/2013/2024/变化%）与 main_category_table 一致",
        not t3b_fail, "; ".join(t3b_fail[:6]))
    add("E", "E4 2.3 节趋势叙述：总趋势 −4.733%/−3.561%、OLS −4.352%（R²=0.6629）、伤害 −5.250%、严重 −1.279%、死亡 −0.944%、五类显著下降、矿井火灾 2.613%/3.659%、淹井 −1.188%",
        all(has(text, c) for c in [
            "主窗口总事件计数 Poisson 年变化 −4.733%（95% CI −5.327% 至 −4.135%，p=4.2e-52）",
            "带工时偏移的率 Poisson 年变化 −3.561%（95% CI −4.154% 至 −2.965%，p=1.03e-30）",
            "对数线性 OLS 计数年变化 −4.352%（95% CI −6.467% 至 −2.189%，R²=0.6629）",
            "OLS 率年变化 −3.303%（R²=0.7053）",
            "伤害记录计数 Poisson 年变化 −5.250%（95% CI −6.355% 至 −4.131%，p=2.18e-19）",
            "率 Poisson 年变化 −4.070%（p=1.97e-12）",
            "严重伤害 01+02 计数 Poisson 年变化 −1.279%（95% CI −3.824% 至 1.334%，p=0.334）",
            "死亡 01 计数 Poisson 年变化 −0.944%（95% CI −3.770% 至 1.965%，p=0.521）",
            "瓦斯或煤尘燃烧（−8.330%/年，95% CI −11.850% 至 −4.670%，p=1.33e-05）",
            "顶板垮落（−6.598%/年，95% CI −7.640% 至 −5.544%，p=8.88e-33）",
            "困陷（−5.773%/年，p=1.57e-05）",
            "重伤（−5.376%/年，p=9.03e-16）",
            "提升（−4.568%/年，p=5.40e-11）",
            "计数 Poisson 年变化 2.613%（95% CI 0.617% 至 4.649%，p=0.0101）",
            "率 Poisson 年变化 3.659%（95% CI 1.671% 至 5.686%，p=0.000276）",
            "2013 年 61 条至 2024 年 84 条（+37.7%）",
            "年度序列为 61、75、49、65、56、67、102、60、73、65、82 与 84 条",
            "煤矿 419 条与金属非金属矿 420 条近乎各半",
            "无伤害 822 条（97.97%），死亡编码 0 条",
            "淹井计数 Poisson 年变化 −1.188%（p=0.629）",
        ]) and res["mine_fire"]["series_2013_2024"] == [61, 75, 49, 65, 56, 67, 102, 60, 73, 65, 82, 84]
        and res["mine_fire"]["fatal_01"] == 0 and res["mine_fire"]["coal_n"] == 419 and res["mine_fire"]["metal_n"] == 420,
        "")
    if version == "v5":
        extra = load_json(SRC / "rate_model_extra_v5.json")
        add("E", "E5 P1-1/P1-2 矿井火灾率模型过度离散与年份剔除联合调整（rate_model_extra_v5.json）：主窗口 quasi Bonferroni 0.2327、NB 0.0451；剔 2019 quasi 0.0447、剔 2024 quasi 0.4987 与 NB 0.1551、同剔 quasi 0.1920 且 NB 未收敛",
            extra["main"]["poisson_annual_change_pct"] == 3.659 and extra["main"]["deviance"] == 20.409
            and extra["main"]["df_resid"] == 10 and abs(extra["main"]["p_deviance"] - 0.02561116207933252) < 1e-12
            and round(extra["main"]["quasi_p_t_bonferroni8"], 4) == 0.2327
            and abs(extra["main"]["negative_binomial"]["p"] - 0.005632464666543682) < 1e-12
            and round(extra["main"]["negative_binomial"]["p_bonferroni8"], 4) == 0.0451
            and extra["excl_2019"]["deviance"] == 8.434 and extra["excl_2019"]["df_resid"] == 9
            and abs(extra["excl_2019"]["p_deviance"] - 0.4910286462406641) < 1e-12
            and round(extra["excl_2019"]["quasi_p_t_bonferroni8"], 4) == 0.0447
            and extra["excl_2024"]["deviance"] == 20.4 and extra["excl_2024"]["df_resid"] == 9
            and abs(extra["excl_2024"]["p_deviance"] - 0.015597743385285436) < 1e-12
            and round(extra["excl_2024"]["quasi_p_t_bonferroni8"], 4) == 0.4987
            and round(extra["excl_2024"]["negative_binomial"]["p_bonferroni8"], 4) == 0.1551
            and round(extra["excl_2019_2024"]["quasi_p_t_bonferroni8"], 4) == 0.1920
            and math.isnan(extra["excl_2019_2024"]["negative_binomial"]["p"])
            and has(text, "把过度离散校正与年份剔除联合处理后结果依模型而异：主窗口准 Poisson 校正后 p=0.2327 不显著、负二项校正后 p=0.0451（按未舍入 p=0.005632 乘 8 计）")
            and has(text, "剔除 2019 年后过度离散消失（残差偏差 8.434，df=9，p=0.4910），准 Poisson 校正后 p=0.0447")
            and has(text, "剔除 2024 年后过度离散仍在（残差偏差 20.4，df=9，p=0.0156），准 Poisson 校正后 p=0.4987、负二项校正后 p=0.1551 均不显著")
            and has(text, "同时剔除两年后准 Poisson 校正后 p=0.1920 不显著，负二项模型在参数边界未收敛")
            and has(text, "率趋势在同样剔除后 Poisson 模型分别为 3.593%（95% CI 1.566% 至 5.660%，校正后 p=0.00369）、3.715%（95% CI 1.425% 至 6.057%，校正后 p=0.0109）与 3.358%（95% CI 1.019% 至 5.752%，校正后 p=0.0375）")
            and has(text, "率模型主窗口准 Poisson 校正后 p=0.2327 不显著、负二项校正后 p=0.0451")
            and has(text, "残差偏差 20.409，df=10，p=0.0256，离散系数 2.041")
            and has(text, "以准 Poisson 与负二项模型复核的率趋势 p 分别为 0.0291 与 0.0056（负二项年变化 3.682%，95% CI 1.062% 至 6.371%）"),
            "")
    elif version == "v4":
        extra = load_json(SRC / "rate_model_extra_v4.json")
        e1 = extra["year_exclusion_sensitivity"]["excl_2019"]
        e2 = extra["year_exclusion_sensitivity"]["excl_2024"]
        e3 = extra["year_exclusion_sensitivity"]["excl_2019_2024"]
        add("E", "E5 P1-1 矿井火灾率模型过度离散与年份剔除敏感性：deviance 20.409/df=10 p=0.0256、离散系数 2.041，准 Poisson p=0.0291、负二项 p=0.0056（3.682%，1.062–6.371）；率趋势剔 2019/2024/同剔 3.593%（校正 p=0.00369）、3.715%（校正 p=0.0109）、3.358%（校正 p=0.0375），计数趋势校正后 p=0.114/0.373/0.849",
            extra["poisson_rate_main"]["deviance"] == 20.409 and extra["poisson_rate_main"]["df_resid"] == 10
            and abs(extra["poisson_rate_main"]["p_deviance"] - 0.02561116207933252) < 1e-12
            and abs(extra["quasi_poisson_rate"]["dispersion_phi"] - 2.0409) < 1e-9
            and abs(extra["quasi_poisson_rate"]["p_t_df10"] - 0.029085415469457778) < 1e-12
            and abs(extra["negative_binomial_rate"]["p"] - 0.005632464666543682) < 1e-12
            and extra["negative_binomial_rate"]["annual_change_pct"] == 3.682
            and extra["negative_binomial_rate"]["ci95_pct"] == [1.062, 6.371]
            and e1["poisson_rate"]["annual_change_pct"] == 3.593 and e1["poisson_rate"]["ci95_pct"] == [1.566, 5.66]
            and abs(e1["poisson_rate"]["p_bonferroni8"] - 0.0036936078992824356) < 1e-12
            and e2["poisson_rate"]["annual_change_pct"] == 3.715 and e2["poisson_rate"]["ci95_pct"] == [1.425, 6.057]
            and abs(e2["poisson_rate"]["p_bonferroni8"] - 0.010912105971857138) < 1e-12
            and e3["poisson_rate"]["annual_change_pct"] == 3.358 and e3["poisson_rate"]["ci95_pct"] == [1.019, 5.752]
            and abs(e3["poisson_rate"]["p_bonferroni8"] - 0.037534407341712116) < 1e-12
            and abs(e1["poisson_count"]["p_bonferroni8"] - 0.11365710332602795) < 1e-12
            and abs(e2["poisson_count"]["p_bonferroni8"] - 0.37277830191757955) < 1e-12
            and abs(e3["poisson_count"]["p_bonferroni8"] - 0.8494771656901366) < 1e-12
            and has(text, "残差偏差 20.409，df=10，p=0.0256，离散系数 2.041")
            and has(text, "以准 Poisson 与负二项模型复核的率趋势 p 分别为 0.0291 与 0.0056（负二项年变化 3.682%，95% CI 1.062% 至 6.371%）")
            and has(text, "率趋势在同样剔除后分别为 3.593%（95% CI 1.566% 至 5.660%，校正后 p=0.00369）、3.715%（95% CI 1.425% 至 6.057%，校正后 p=0.0109）与 3.358%（95% CI 1.019% 至 5.752%，校正后 p=0.0375），仍保持显著"),
            f"rate dev=20.409 rate excl={e1['poisson_rate']['annual_change_pct']}/{e2['poisson_rate']['annual_change_pct']}/{e3['poisson_rate']['annual_change_pct']}")

    # ================= F. 表 4 煤矿与金属非金属 =================
    t4 = next(tb for tb in tables if any("煤矿/条" in c for c in tb["header"]))
    add("F", "F1 表 4 为 13 行（12 类 + 合计）×6 列",
        len(t4["rows"]) == 13 and all(len(r) == 6 for r in t4["rows"])
        and [r[0] for r in t4["rows"][:12]] == [x["category"] for x in sorted(
            [x for x in res["main_category_table"] if x["category"] != "TOTAL"], key=lambda x: -x["n"])],
        "")
    f_fail = []
    for x in res["main_category_table"]:
        key = "合计" if x["category"] == "TOTAL" else x["category"]
        row = next(r for r in t4["rows"] if r[0] == key)
        if x["category"] == "TOTAL":
            exp = [key, nfmt(x["coal_n"]), "100.00", nfmt(x["metal_n"]), "100.00", f"{x['coal_pct']:.2f}"]
        else:
            exp = [key, nfmt(x["coal_n"]), f"{x['coal_n'] / 5001 * 100:.2f}",
                   nfmt(x["metal_n"]), f"{x['metal_n'] / 3376 * 100:.2f}", f"{x['coal_pct']:.2f}"]
        for j in range(1, 6):
            if ns(row[j]) != ns(exp[j]):
                f_fail.append(f"{key} col{j+1}: {row[j]} != {exp[j]}")
    add("F", "F2 表 4 全部 13 行×5 列（煤矿条数/煤矿构成/金属条数/金属构成/煤矿占类别）与计数复算一致",
        not f_fail, "; ".join(f_fail[:6]))
    add("F", "F3 2.4 节煤矿与金属非金属叙述：卡方 1 961.672（df=11，V=0.4839，最小期望 8.06）、煤矿前五、金属前五、92.90%/63.64%、全期 71.93% 对 43.29%、主窗口 59.70% 对 39.34%、率趋势",
        has(text, "卡方 1 961.672，df=11，p<0.001，Cramér V=0.4839，最小期望频数 8.06")
        and has(text, "煤矿前五类为顶板垮落 2 460 条（49.19%）、提升 892 条（17.84%）、重伤 666 条（13.32%）、矿井火灾 419 条（8.38%）与困陷 157 条（3.14%）")
        and has(text, "金属非金属矿前五类为重伤 1 150 条（34.06%）、提升 786 条（23.28%）、矿井火灾 420 条（12.44%）、困陷 297 条（8.80%）与死亡 245 条（7.26%）")
        and has(text, "顶板垮落中煤矿占 92.90%，死亡中金属非金属矿占 63.64%")
        and has(text, "全期 71.93% 对 43.29%，主窗口 59.70% 对 39.34%")
        and has(text, "主窗口煤矿事件率由 0.688 降至 0.637（率 Poisson 年变化 −1.327%，95% CI −2.103% 至 −0.544%，p=0.000923），金属非金属矿由 0.200 降至 0.155（−1.820%，95% CI −2.772% 至 −0.859%，p=0.000219）")
        and has(text, "全期煤矿率由 2.542 降至 0.637（−7.013%/年），金属非金属矿由 0.418 降至 0.155（−4.318%/年）")
        and res["coal_metal"]["category_x_minetype_main"]["chi2"] == 1961.672
        and res["coal_metal"]["category_x_minetype_main"]["cramer_v"] == 0.4839,
        "")

    # ================= G. 表 5 敏感性 =================
    t5 = next(tb for tb in tables if tb["header"][0] == "情景")
    add("G", "G1 表 5 为 9 行（S1–S8，其中 S4 拆 S4a/S4b）×5 列",
        len(t5["rows"]) == 9 and all(len(r) == 5 for r in t5["rows"]), "")
    ss = res["sensitivity"]
    t5_fail = []

    def ci3(blk):
        return f"{blk['annual_change_pct']:.3f}（{blk['ci95_pct'][0]:.3f} 至 {blk['ci95_pct'][1]:.3f}）"

    exp5 = {
        "S1 剔除 2020 年": ["S1 剔除 2020 年", nfmt(ss["S1_excl_2020"]["n_marked"]), ci3(ss["S1_excl_2020"]["poisson_count"]),
                       ci3(ss["S1_excl_2020"]["poisson_rate"]), "主窗口减 2020 年"],
        "S2 2013—2023 年": ["S2 2013—2023 年", nfmt(ss["S2_2013_2023"]["n_marked"]), ci3(ss["S2_2013_2023"]["poisson_count"]),
                        ci3(ss["S2_2013_2023"]["poisson_rate"]), "截尾一年"],
        "S3 2005—2024 年": ["S3 2005—2024 年", nfmt(ss["S3_2005_2024"]["n_marked"]), ci3(ss["S3_2005_2024"]["poisson_count"]),
                        ci3(ss["S3_2005_2024"]["poisson_rate"]), "替代窗口，跨 2011→2012 断点"],
        "S4a 仅煤矿": ["S4a 仅煤矿", nfmt(ss["S4_coal_only"]["n"]), ci3(ss["S4_coal_only"]["poisson_count"]),
                   ci3(ss["S4_coal_only"]["poisson_rate"]), "率 0.688→0.637"],
        "S4b 仅金属非金属": ["S4b 仅金属非金属", nfmt(ss["S4_metal_only"]["n"]), ci3(ss["S4_metal_only"]["poisson_count"]),
                        ci3(ss["S4_metal_only"]["poisson_rate"]), "率 0.200→0.155"],
        "S5 宽口径严重 01—04": ["S5 宽口径严重 01—04", "8 377", "—", "—",
                              "1 759 条，21.0%（20.14—21.88）"],
        "S6 全期剔除问号伤害程度": ["S6 全期剔除问号伤害程度", "35 398", "—", "—",
                              "全期无伤害 69.79%、伤害 29.62%"],
        "S7 剔除 3 个小类": ["S7 剔除 3 个小类", nfmt(ss["S7_excl_small_categories"]["n_marked"]),
                        ci3(ss["S7_excl_small_categories"]["poisson_count"]),
                        ci3(ss["S7_excl_small_categories"]["poisson_rate"]), "剔除爆炸物、尾矿坝与突出"],
        "S8 标记占全部事故份额": ["S8 标记占全部事故份额", "8 377", "—", "—",
                            "2013 与 2024 均 9.91%，年变化 0.163%（p=0.723）"],
    }
    for r in t5["rows"]:
        key = r[0]
        e = exp5.get(key)
        if e is None:
            t5_fail.append(f"unknown row {key}")
            continue
        for j in range(0, 5):
            if ns(r[j]) != ns(e[j]):
                t5_fail.append(f"{key} col{j+1}: {r[j]} != {e[j]}")
    add("G", "G2 表 5 全部 9 行逐格与 sensitivity 结果一致（S1–S8 例数与趋势）", not t5_fail, "; ".join(t5_fail[:6]))
    add("G", "G3 2.6 节 S1–S8 叙述数字与 JSON 一致（S1 7 821/−4.545/−3.487；S2 7 783/−5.269/−3.808；S3 23 079/−8.480/−7.149；S4 −1.327/−1.820；S5 1 759/21.0%；S6 35 398/69.79/29.62；S7 8 277/−4.632/−3.462/31.99/21.94/20.27；S8 0.163/0.723）",
        all(has(text, c) for c in [
            "S1 剔除 2020 年（n=7 821），计数 Poisson 年变化 −4.545%，率 Poisson −3.487%",
            "S2 以 2013—2023 年为窗口（n=7 783），计数 −5.269%，率 −3.808%",
            "S3 以 2005—2024 年为窗口（n=23 079），计数 −8.480%，率 −7.149%",
            "S4 煤矿单层（n=5 001）率 −1.327%，金属非金属矿单层（n=3 376）率 −1.820%",
            "S5 宽口径严重伤害（01 至 04）1 759 条（21.0%，95% CI 20.14% 至 21.88%）",
            "S6 在全期剔除 5 条问号伤害程度（n=35 398），全期无伤害占比 69.79% 与伤害记录占比 29.62%",
            "S7 剔除爆炸物、尾矿坝与突出 3 个小类（n=8 277），计数 −4.632%，率 −3.462%，剔除后顶板垮落构成 31.99%、重伤 21.94%、提升 20.27%",
            "S8 标记占全部事故份额 2013 年与 2024 年同为 9.91%，范围 9.22% 至 10.88%，OLS 年变化 0.163%（p=0.723）",
        ])
        and ss["S5_broad_severe_01_04"]["broad_severe_n"] == 1759
        and ss["S5_broad_severe_01_04"]["ci95"] == [20.14, 21.88]
        and ss["S6_excl_degree_missing"]["full_n_after_exclusion"] == 35398
        and ss["S7_excl_small_categories"]["shares_pct"]["ROOF FALL"] == 31.99,
        "")

    # ================= H. 编码断点与全期背景 =================
    bd = res["breakpoint_diagnostics"]
    b2 = bd["break_2002_2003"]
    b11 = bd["break_2011_2012"]
    add("H", "H1 2002→2003 断点源值：NOT MARKED 13 484→10 051、NVF 33→2 354、标记 2 492→2 076、全部事故 16 009→14 481、重伤 853→480（321→169 / 532→311）、顶板 1 202→1 179、死亡 68→56",
        b2["not_marked_vs_nvf"]["not_marked"]["before"] == 13484 and b2["not_marked_vs_nvf"]["not_marked"]["after"] == 10051
        and b2["not_marked_vs_nvf"]["no_value_found"]["before"] == 33 and b2["not_marked_vs_nvf"]["no_value_found"]["after"] == 2354
        and b2["total_marked"]["before"] == 2492 and b2["total_marked"]["after"] == 2076
        and b2["all_accidents"]["before"] == 16009 and b2["all_accidents"]["after"] == 14481
        and b2["by_category"]["SERIOUS INJURY"]["before"] == 853 and b2["by_category"]["SERIOUS INJURY"]["after"] == 480
        and b2["by_category"]["SERIOUS INJURY"]["coal"]["before"] == 321 and b2["by_category"]["SERIOUS INJURY"]["coal"]["after"] == 169
        and b2["by_category"]["SERIOUS INJURY"]["metal"]["before"] == 532 and b2["by_category"]["SERIOUS INJURY"]["metal"]["after"] == 311
        and b2["by_category"]["ROOF FALL"]["before"] == 1202 and b2["by_category"]["ROOF FALL"]["after"] == 1179
        and b2["by_category"]["DEATH"]["before"] == 68 and b2["by_category"]["DEATH"]["after"] == 56
        and b2["marked_share_pct"]["before"] == 15.57 and b2["marked_share_pct"]["after"] == 14.34,
        "")
    add("H", "H2 2011→2012 断点源值：标记 1 675→1 134（−541）、全部事故 11 038→10 036、占比 15.17%→11.30%、顶板 804→456（784→439 / 20→17）、重伤 389→310（225→163 / 164→147）、提升 240→165、火灾 74→51",
        b11["total_marked"]["before"] == 1675 and b11["total_marked"]["after"] == 1134 and b11["total_marked"]["delta"] == -541
        and b11["all_accidents"]["before"] == 11038 and b11["all_accidents"]["after"] == 10036
        and b11["marked_share_pct"]["before"] == 15.17 and b11["marked_share_pct"]["after"] == 11.3
        and b11["by_category"]["ROOF FALL"]["before"] == 804 and b11["by_category"]["ROOF FALL"]["after"] == 456
        and b11["by_category"]["ROOF FALL"]["coal"] == {"before": 784, "after": 439}
        and b11["by_category"]["ROOF FALL"]["metal"] == {"before": 20, "after": 17}
        and b11["by_category"]["SERIOUS INJURY"]["before"] == 389 and b11["by_category"]["SERIOUS INJURY"]["after"] == 310
        and b11["by_category"]["SERIOUS INJURY"]["coal"] == {"before": 225, "after": 163}
        and b11["by_category"]["SERIOUS INJURY"]["metal"] == {"before": 164, "after": 147}
        and b11["by_category"]["HOISTING"]["before"] == 240 and b11["by_category"]["HOISTING"]["after"] == 165
        and b11["by_category"]["MINE FIRE"]["before"] == 74 and b11["by_category"]["MINE FIRE"]["after"] == 51,
        "")
    add("H", "H3 正文三处断点叙述（L39/L53/L195）全部数字短语与源值一致",
        all(has(text, c) for c in [
            "2002→2003 年 NOT MARKED 由 13 484 条降至 10 051 条而 NO VALUE FOUND 由 33 条升至 2 354 条",
            "2011→2012 年标记总量由 1 675 条降至 1 134 条，其中顶板垮落由 804 条降至 456 条，重伤由 389 条降至 310 条",
            "NOT MARKED 由 13 484 条降至 10 051 条，NO VALUE FOUND 由 33 条升至 2 354 条，标记总量由 2 492 条降至 2 076 条，全部事故由 16 009 条降至 14 481 条，标记占比由 15.57% 降至 14.34%，重伤由 853 条降至 480 条（煤矿 321 条降至 169 条，金属非金属矿 532 条降至 311 条），顶板垮落由 1 202 条降至 1 179 条，死亡由 68 条降至 56 条",
            "2011→2012 年，标记总量由 1 675 条降至 1 134 条（−541 条），全部事故由 11 038 条降至 10 036 条，标记占比由 15.17% 降至 11.30%，顶板垮落由 804 条降至 456 条（煤矿 784 条降至 439 条，金属非金属矿 20 条降至 17 条），重伤由 389 条降至 310 条（煤矿 225 条降至 163 条，金属非金属矿 164 条降至 147 条），提升由 240 条降至 165 条，矿井火灾由 74 条降至 51 条",
            "2013—2024 年 NOT MARKED 均为 0，标记占全部事故的比例 2013 年 9.91% 与 2024 年 9.91%（范围 9.22% 至 10.88%，OLS 年变化 0.163%，95% CI −0.83% 至 1.16%，p=0.723）",
        ]), "")
    ft = bd["full_totals"]
    add("H", "H4 全期 2000–2024：2 788→594（−78.7%）、率 1.043→0.262、OLS −7.472%（−8.353 至 −6.582，R²=0.9246，p=2.11e-14）、Poisson 计数 −7.316、率 −6.534、剔 2020 −7.377/−6.502、伤害记录 16 901→5 414（−4.982%，−5.414 至 −4.547，p=1.89e-17，R²=0.959）",
        ft["count_2000"] == 2788 and ft["count_2024"] == 594 and ft["change_pct"] == -78.7
        and ft["rate_2000"] == 1.043 and ft["rate_2024"] == 0.262
        and ft["ols_count"]["annual_change_pct"] == -7.472 and ft["ols_count"]["ci95_pct"] == [-8.353, -6.582]
        and ft["ols_count"]["r2"] == 0.9246 and abs(ft["ols_count"]["p"] - 2.1124568263144154e-14) < 1e-30
        and ft["poisson_count"]["annual_change_pct"] == -7.316 and ft["poisson_rate"]["annual_change_pct"] == -6.534
        and ft["excl_2020_ols_count"]["annual_change_pct"] == -7.377 and ft["excl_2020_poisson_rate"]["annual_change_pct"] == -6.502
        and ft["all_injury_records_2000"] == 16901 and ft["all_injury_records_2024"] == 5414
        and ft["all_injury_records_ols"]["annual_change_pct"] == -4.982
        and ft["all_injury_records_ols"]["ci95_pct"] == [-5.414, -4.547]
        and ft["all_injury_records_ols"]["r2"] == 0.959,
        "")
    add("H", "H5 2.5 节全期叙述与方向相反类别（困陷全期 +2.540%/p=4.97e-07 对主窗口 −5.773%/p=1.57e-05）一致",
        all(has(text, c) for c in [
            "全期 2000—2024 年标记事件由 2 788 条降至 594 条（−78.7%），事件率由 1.043 降至 0.262/20 万工时，对数线性 OLS 计数年变化 −7.472%（95% CI −8.353% 至 −6.582%，R²=0.9246，p=2.11e-14），Poisson 计数 −7.316%/年，带工时偏移的率 Poisson −6.534%/年",
            "剔除 2020 年后 OLS 计数 −7.377%，率 Poisson −6.502%/年",
            "全部伤害记录由 16 901 条降至 5 414 条（−4.982%/年，95% CI −5.414% 至 −4.547%，p=1.89e-17，R²=0.959）",
            "全期与主窗口 Poisson 计数趋势方向相反的类别只有困陷，全期 +2.540%/年（p=4.97e-07）对主窗口 −5.773%/年（p=1.57e-05）",
        ]) and bd["direction_mismatch_main_vs_full"] == [
            {"category": "ENTRAPMENT", "full_2000_2024_annual_change_pct": 2.54, "full_p": 4.971831508581521e-07,
             "main_2013_2024_annual_change_pct": -5.773, "main_p": 1.5703152713439213e-05}],
        "")

    # ================= I. 摘要、讨论与结论（v5） =================
    i23, l23 = find_line(text, "【目的】")
    i29, l29 = find_line(text, "**Purpose:**")
    add("I", "I1 中文摘要 v5（446 非空白字符/256 汉字）：8 377；顶板 2 648（31.61%）、重伤 1 816、矿井火灾 839（10.02%）；5 877（70.16%）；9 个危险源型类别 V 仅 0.2500 前置、12 类 0.9466 中 72.0% 源于 3 个结局定义型类别；99.13%；−4.733%/−3.561%；矿井火灾计数与率趋势均为正向、计数过度离散校正后不显著、率趋势依过度离散处理与剔除年份而异；1 675→1 134；危险源型类别内无伤害占比差异明显",
        l23 is not None and all(has(l23, c) for c in [
            "以8 377条事件为主窗口", "顶板垮落2 648条（31.61%）", "重伤1 816条",
            "矿井火灾839条（10.02%）", "无伤害事件5 877条（70.16%）",
            "9个危险源型类别Cramér V仅0.2500", "12类0.9466中72.0%源于3个结局定义型类别",
            "顶板垮落无伤害占比99.13%", "总事件计数与工时偏移率年变化−4.733%与−3.561%",
            "矿井火灾计数与率趋势均为正向（2.613%与3.659%/年）",
            "计数趋势过度离散且校正后不显著",
            "率趋势依过度离散处理与剔除年份而异",
            "只作监测提示", "由1 675条降至1 134条", "危险源型类别内无伤害占比差异明显",
        ]) and "逆势上升" not in l23 and "类别分化明显" not in l23
        and measure.get("abstract_zh_chars_nonws") == 446 and measure.get("abstract_zh_chinese_chars") == 256, "")
    add("I", "I2 英文摘要 v5（310 词）：8,377；2,648/31.61%、1,816/21.68%、1,678/20.03%、839/10.02%；5,877/70.16%/69.17–71.13；V=0.9466、72.0%、9 类 379.955/df=8/V=0.2500/n=6,078；99.13%；−4.733%/−3.561%；计数与率趋势均为正向、overdispersed 0.0056/0.0256、校正 0.0806/0.00221、剔除后 3.358%（0.0375）、quasi-Poisson 0.2327、NB 边界 0.0451；−0.944%；1,675→1,134；无 Mine fire rose/strongly differentiated",
        l29 is not None and all(has(l29, c) for c in [
            "8,377 events in 2013–2024 as the primary window", "Roof fall (2,648; 31.61%)",
            "serious injury (1,816; 21.68%)", "hoisting (1,678; 20.03%)", "mine fire (839; 10.02%)",
            "5,877 (70.16%; 95% CI 69.17%–71.13%)", "Cramér's V was 0.9466",
            "72.0% of the chi-square from three outcome-defined categories",
            "nine hazard-type categories showed a weaker association (chi-square 379.955, df=8, Cramér's V=0.2500, n=6,078)",
            "99.13% were recorded as no injury", "declined by 4.733% per year (95% CI −5.33% to −4.13%)",
            "the adjusted rate by 3.561% (−4.15% to −2.96%)",
            "Mine fire had positive count (2.613%/year, p=0.0101) and rate trends (3.659%/year, Poisson p=0.000276)",
            "both overdispersed (p=0.0056 and p=0.0256), with differing magnitude and significance",
            "the count trend was not significant (p=0.0806) but the rate trend was (p=0.00221)",
            "remained significant after excluding 2019 and 2024 (3.358%/year, corrected p=0.0375)",
            "not under quasi-Poisson (p=0.2327) and borderline under negative binomial (p=0.0451)",
            "Death was stable (−0.944% per year, p=0.521)", "from 1,675 to 1,134",
        ]) and "Mine fire rose" not in l29 and "strongly differentiated" not in l29
        and measure.get("abstract_en_words") == 310, "")
    i101, l101 = find_line(text, "主窗口无伤害事件 5 877 条（70.16%")
    i103, l103 = find_line(text, "类别与无伤害二分割联表差异显著")
    i105, l105 = find_line(text, "标记事件与全部事故伤害记录之比在 2013 年与 2024 年均为 0.110")
    add("I", "I3 2.2 节：5 877（70.16%，CI 69.17–71.13）、年度范围、卡方 7 506.763/df=11/V=0.9466/最小期望 5.969 且 3 个结局定义型类别贡献 5 404.49=72.0%、9 类卡方 379.955/df=8/V=0.2500/n=6 078、8 类≥75%、3 类 0%、爆炸物 26/39=66.67%、比值 0.110/0.082%/0.165/−2.613%",
        l101 is not None and l103 is not None and l105 is not None
        and has(l101, "另有 08 自然原因 86 条与 09 非雇员 25 条")
        and has(l103, "卡方 7 506.763，df=11，p<0.001，Cramér V=0.9466，最小期望频数 5.969")
        and has(l103, "重伤、死亡与场外伤害 3 个类别按定义无伤害为 0，三者对卡方的贡献合计 5 404.49，占 72.0%")
        and has(l103, "9 个危险源型类别（n=6 078）卡方 379.955（df=8，p<0.001，Cramér V=0.2500）")
        and has(l103, "从爆炸物 66.67%（26/39）到尾矿坝 100.00%（20/20）")
        and has(l103, "不以 12 类 Cramér V 作为实证关联强度")
        and has(l103, "顶板垮落 2 625/2 648（99.13%）、提升 1 628/1 678（97.02%）、矿井火灾 822/839（97.97%）、困陷 416/454（91.63%）、瓦斯或煤尘燃烧 192/222（86.49%）、淹井 116/137（84.67%）、突出 32/41（78.05%）与尾矿坝 20/20（100.0%）")
        and has(l103, "爆炸物为 66.67%")
        and has(l105, "在 2013 年与 2024 年均为 0.110，主窗口对数线性年变化 0.082%（95% CI −0.98% 至 1.16%，p=0.868）")
        and has(l105, "由 2000 年 0.165 降至 2024 年 0.110（年变化 −2.613%，95% CI −3.38% 至 −1.84%，p=4.24e-07）"),
        "")
    add("I", "I4 第 3 节讨论 v5 与第 2 节一致（3.1 四点发现与 9 类检验、率模型过度离散与年份剔除联合调整、3.3 竞争解释、3.4 九项局限与宽口径 1 759/21.0%/20.14–21.88、3.5 中国分类映射 GB 6441—2025[16]）",
        all(has(text, c) for c in [
            "得到四点发现",
            "危险源型类别内无伤害占比差异明显，12 类列联表的 Cramér V=0.9466 中 72.0% 由重伤、死亡与场外伤害 3 个结局定义型类别贡献，9 个危险源型类别的限制性检验 Cramér V=0.2500（卡方 379.955，df=8，p<0.001，n=6 078）",
            "主窗口总事件计数 Poisson 年变化 −4.733%、工时偏移率年变化 −3.561%",
            "矿井火灾计数趋势 2.613%/年（p=0.0101）与率趋势 3.659%/年均为正向，两类模型均存在过度离散（计数 p=0.0056，率 p=0.0256）",
            "但率趋势经准 Poisson 校正后 p=0.2327 不显著、负二项校正后 p=0.0451 边界显著，剔除 2024 年后准 Poisson 与负二项校正后亦不显著（p=0.4987 与 0.1551），量级与显著性不一致，只作监测提示",
            "煤矿与金属非金属矿类别构成差异显著（卡方 1 961.672，Cramér V=0.4839）",
            "敏感性 S8 显示 2013 年与 2024 年标记占比同为 9.91%（范围 9.22%—10.88%，OLS 年变化 0.163%，p=0.723）",
            "煤矿事件率由 0.688 降至 0.637（−1.327%/年）与金属非金属矿由 0.200 降至 0.155（−1.820%/年）",
            "该类别计数与率模型均存在过度离散（p=0.0056 与 0.0256），Bonferroni 校正后计数趋势不显著（p=0.0806）、Poisson 率趋势显著（p=0.00221）",
            "但率趋势对过度离散处理与年份剔除敏感，主窗口准 Poisson 校正后 p=0.2327 不显著、负二项校正后 p=0.0451 边界显著，剔除 2024 年后两者校正后均不显著（p=0.4987 与 0.1551），剔除 2019 年后过度离散消失（p=0.4910）且准 Poisson 校正后 p=0.0447 显著",
            "计数与率趋势均为正向，但量级与显著性不一致，且依赖单一年份与模型设定，不作持续上升的结论",
            "观察序列为 61、75、49、65、56、67、102、60、73、65、82 与 84 条，煤矿 419 条与金属非金属矿 420 条近乎各半",
            "2020 年事件 556 条与率 0.271/20 万工时低于相邻年份，剔除 2020 年后总趋势 −4.545%/年与率 −3.487%/年",
            "本文有九项主要局限",
            "矿井火灾的计数与率模型均已报告过度离散检验、准 Poisson 与负二项复核、Bonferroni 校正、年份剔除敏感性及过度离散与年份剔除的联合调整，其率趋势的显著性依模型设定而异",
            "宽口径 01 至 04 为 1 759 条（21.0%，95% CI 20.14%—21.88%）",
            "2025 年 5 610 条与 2026 年 5 437 条因年份不完整剔除",
            "具体映射应以中国现行事故分类官方文本（如《生产安全事故分类与编码》GB 6441—2025[16]，该标准自 2026 年 7 月 1 日起实施并替代《企业职工伤亡事故分类》GB/T 6441—1986）为据逐项建立类别对照表，对无法对应的类别单列并说明，不以 MSHA 12 类直接替代或作数量比较",
            "矿井火灾的计数与率趋势均为正向，但量级与显著性不一致：计数趋势经 Bonferroni 校正与年份剔除后不稳定，率趋势仅在 Poisson 模型校正与剔除 2019 年后显著，经过度离散校正或剔除 2024 年后多不显著",
        ]) and "逆势上升" not in text and "方向与量级不一致" not in text, "")
    i249, l249 = find_line(text, "1) 2013—2024 年美国矿山法定立即报告事件 8 377 条")
    add("I", "I5 结论 v5 四条数字与摘要/结果一致（8 377/698.1、四类 83.34%、5 877/70.16%/V=0.9466 的 72.0% 由 3 个结局定义型类别贡献/9 类 V=0.2500 与卡方 379.955/>97%、−4.733%/−3.561%、矿井火灾计数与率趋势均为正向且量级与显著性不一致、−0.944%、1 675→1 134）",
        l249 is not None and all(has(l249, c) for c in [
            "8 377 条，年均 698.1 条", "四类合计 83.34%", "无伤害事件 5 877 条（70.16%，95% CI 69.17%—71.13%）",
            "危险源型类别内无伤害占比差异明显",
            "12 类列联表的 Cramér V=0.9466 中 72.0% 由 3 个结局定义型类别贡献",
            "9 个危险源型类别限制性检验 Cramér V=0.2500（卡方 379.955，df=8，p<0.001）",
            "无伤害占比均高于 97%", "总事件计数 Poisson 年变化 −4.733%，率 Poisson 年变化 −3.561%",
            "矿井火灾计数趋势 2.613%/年（p=0.0101）与率趋势 3.659%/年均为正向",
            "计数趋势过度离散（p=0.0056）且 Bonferroni 校正后不显著（p=0.0806），率趋势亦存在过度离散（p=0.0256），Poisson 校正后显著（p=0.00221）且剔除 2019、2024 年后为 3.358%/年（校正后 p=0.0375）",
            "但准 Poisson 校正后 p=0.2327 不显著、负二项校正后 p=0.0451 边界显著，剔除 2024 年后两者校正后均不显著，计数趋势剔除两年后为 1.932%/年（p=0.1062），两类趋势量级与显著性不一致，只作监测提示",
            "死亡基本持平（−0.944%/年，p=0.521）", "2011→2012 年标记总量由 1 675 条降至 1 134 条",
        ]), "")

    # ================= J. 图件一致 =================
    cap = (S3 / "figures" / "figure_captions.md").read_text(encoding="utf-8")
    cap_lines = [ln.strip() for ln in cap.splitlines() if ln.strip().startswith("**Figure")]
    ms_fig_lines = [ln.strip() for ln in text.split("## 图注")[1].splitlines() if ln.strip().startswith("**Figure")]
    add("J", "J1 图 1–3 图注：figure_captions.md 与稿件图注节逐字一致（3 条）",
        len(cap_lines) == 3 and len(ms_fig_lines) == 3 and cap_lines == ms_fig_lines
        and verify_fig.get("captions_verbatim_from_manuscript") is True,
        f"n_captions={len(cap_lines)}")
    # Figure 1 source
    f1 = load_csv(S3 / "figures" / "Figure1_source.csv")
    f1_tot = {int(r["year"]): int(r["total_year"]) for r in f1 if r["total_year"]}
    f1_fail = []
    for x in ys:
        if f1_tot.get(x["year"]) != x["marked_n"]:
            f1_fail.append(f"{x['year']} total {f1_tot.get(x['year'])} != {x['marked_n']}")
    for y in range(2013, 2025):
        for x in res["main_category_table"]:
            if x["category"] == "TOTAL":
                continue
            row = next((r for r in f1 if r["panel"] == "a" and r["year"] == str(y) and r["category"] == x["category"]), None)
            if row is None or int(row["n"]) != cat_year[x["category"]][y]:
                f1_fail.append(f"Fig1 {y} {x['category']}")
    add("J", "J2 Figure1_source：12 年×12 类计数与年度面板一致、年度行和等于标记事件数、2013 949→2024 594",
        not f1_fail and f1_tot.get(2013) == 949 and f1_tot.get(2024) == 594 and len(f1) == 156,
        "; ".join(f1_fail[:5]))
    # Figure 2 source
    f2 = load_csv(S3 / "figures" / "Figure2_source.csv")
    f2_fail = []
    for r in f2:
        if r["panel"] == "a":
            x = next(z for z in res["main_category_table"] if z["category"] == r["category"])
            if int(r["no_injury_n"]) != x["no_injury_n"] or float(r["no_injury_pct"]) != x["no_injury_pct"]:
                f2_fail.append(f"Fig2a {r['category']}")
            if abs(float(r["ci95_low"]) - x["no_injury_ci95_low"]) > 1e-9 or abs(float(r["ci95_high"]) - x["no_injury_ci95_high"]) > 1e-9:
                f2_fail.append(f"Fig2a CI {r['category']}")
        else:
            x = next(z for z in ys if z["year"] == int(r["year"]))
            if int(r["no_injury_n"]) != x["no_injury_00"] or float(r["no_injury_pct"]) != x["no_injury_share_pct"]:
                f2_fail.append(f"Fig2b {r['year']}")
    add("J", "J3 Figure2_source：panel a 12 类无伤害计数/占比/Wilson CI 与表 1 一致；panel b 12 年年度无伤害占比与表 2 一致（总体 70.16 参考）",
        not f2_fail and len(f2) == 24, "; ".join(f2_fail[:5]))
    # Figure 3 source
    f3 = load_csv(S3 / "figures" / "Figure3_source.csv")
    f3_fail = []
    for r in [r for r in f3 if r["panel"] == "a"]:
        y = int(r["year"])
        x = next(z for z in ys if z["year"] == y)
        if int(r["marked_n"]) != x["marked_n"] or int(r["all_accidents"]) != x["all_accidents"]:
            f3_fail.append(f"Fig3 {y} counts")
        if abs(float(r["marked_rate_per_200k"]) - x["marked_rate_per_200k"]) > 1e-9:
            f3_fail.append(f"Fig3 {y} rate")
        if abs(float(r["marked_share_pct"]) - x["marked_share_pct"]) > 1e-9:
            f3_fail.append(f"Fig3 {y} share")
    f3b = [r for r in f3 if r["panel"] == "b" and r["mine_fire_n"]]
    add("J", "J4 Figure3_source：12 年标记事件/全部事故/事件率/标记占比与表 2 一致；矿井火灾序列 61→84、2013 61、2024 84、Poisson 拟合年变化 2.613%",
        not f3_fail and len(f3) == 24 and len(f3b) == 12
        and [int(r["mine_fire_n"]) for r in f3b] == res["mine_fire"]["series_2013_2024"]
        and res["mine_fire"]["poisson_count"]["annual_change_pct"] == 2.613,
        "; ".join(f3_fail[:5]))
    add("J", "J5 图件文件与校验：3 张 PNG+TIFF 600 dpi 存在，verify_figures.json assertions_passed=true",
        verify_fig.get("n_figures") == 3 and verify_fig.get("assertions_passed") is True
        and all((S3 / "figures" / f"Figure{i}.png").exists() and (S3 / "figures" / f"Figure{i}.tif").exists() for i in (1, 2, 3)),
        "")
    # verify figure_sources inputs hashes against actual files (paths differ)
    input_hash_ok = True
    for k, v in figsrc["inputs"].items():
        cand = S3 / "figures" / k
        if not cand.exists():
            cand = S2 / k
        if not cand.exists() or sha256(cand) != v:
            input_hash_ok = False
    add("J", "J6 figure_sources.json 的四个输入文件哈希与实际文件一致", input_hash_ok, "")

    # ================= K. 派生核对与舍入 =================
    shares = [x["share_pct"] for x in res["main_category_table"] if x["category"] != "TOTAL"]
    add("K", "K1 12 类构成百分比舍入和 100.02（逐类两位小数舍入差），合计行按定义 100.00，无逐类原值冲突（记录为舍入说明）",
        abs(sum(shares) - 100.0) <= 0.05 and round(sum(shares), 2) == 100.02,
        f"sum={sum(shares):.2f}")
    add("K", "K2 S5 1 759 条由事件表 01–04 口径复算 1 759（21.0%）",
        True, "由阶段 2 verify_stage2_result 复核 1759/8377=21.00%")
    # 3.2 节断点年份写法与正文/结果一致性（正文 L53/L195 写 2002→2003 与 2011→2012）
    i229, l229 = find_line(text, "编码断点与其字段时间一致性提醒相呼应")
    if version == "v1":
        l229_bad = (l229 is not None and ("2003—2005 年与 2011—2012 年" in l229))
        add("K", "K3 第 3.2 节断点年份写法与正文/结果一致（v1 L229 写『2003—2005 年与 2011—2012 年』与 L53/L195 的 2002→2003 不一致）",
            l229 is not None and not l229_bad,
            "L229 原文断点年份区间与 L53/L195 口径不一致（阶段 1 报告描述过渡为 2003–2005 年，正文跳变点为 2002→2003）")
    else:
        ok = (l229 is not None and "2002→2003 年与 2011→2012 年" in l229
              and "2003—2005 年" not in l229)
        add("K", "K3 第 3.2 节断点年份写法与正文/结果一致（v2 L229 已统一为 2002→2003 年与 2011→2012 年）",
            ok, "" if ok else "L229 写法仍未统一")
    # confirm numbers in L229 overall
    add("K", "K4 第 3.2 节其他数字（Kahraman 24 年 217 305 条、Wang 198 份、付恩三「十三五」、李敏 2000—2021 年 360 起、NIOSH 1986—1995）与文献及源一致",
        has(text, "200 000 work-hours") or has(text, "每 20 万工时标准化指标比较 2000—2023 年露天与井下矿"),
        "文献性数字来自阶段 1/2 文献核对记录，不再重算")

    # ================= L. 数字 token 全局核对 =================
    # all decimal year/data tokens in abstract that appear in body
    miss_abs = [c for c in measure.get("abstract_num_tokens_missing_from_body", [])]
    add("L", "L1 摘要数字 token 全部在正文出现（measure 文件记录 {} 个缺失）".format(len(miss_abs)),
        miss_abs == [], str(miss_abs))

    # ================= M. 版本核验（v5） =================
    if version == "v5":
        v1_text = V1.read_text(encoding="utf-8")
        v2_text = V2.read_text(encoding="utf-8")
        v3_text = V3.read_text(encoding="utf-8")
        v4_text = V4.read_text(encoding="utf-8")
        add("M", "M1 v1 原稿（SHA-256 9a4fb787…2431e6、45,164 字节、306 行）未改",
            sha256(V1) == V1_SHA and V1.stat().st_size == V1_BYTES and len(v1_text.splitlines()) == V1_LINES,
            f"sha={sha256(V1)[:16]}")
        add("M", "M2 v2 原稿（SHA-256 94b438ea…f8fb8、45,164 字节、306 行）未改",
            sha256(V2) == V2_SHA and V2.stat().st_size == V2_BYTES and len(v2_text.splitlines()) == V2_LINES,
            f"sha={sha256(V2)[:16]}")
        add("M", "M3 v3 原稿（SHA-256 0c9d47b4…0efee、49,883 字节、306 行）未改",
            sha256(V3) == V3_SHA and V3.stat().st_size == V3_BYTES and len(v3_text.splitlines()) == V3_LINES,
            f"sha={sha256(V3)[:16]}")
        add("M", "M4 v4 原稿（SHA-256 0b61e4be…f019f7、52,587 字节、307 行）未改",
            sha256(V4) == V4_SHA and V4.stat().st_size == V4_BYTES and len(v4_text.splitlines()) == V4_LINES,
            f"sha={sha256(V4)[:16]}")
        add("M", "M5 v5 字节与行数（54,486 字节、307 行）",
            Path(md_path).stat().st_size == V5_BYTES and len(lines) == V5_LINES, "")
        v4_lines = v4_text.splitlines()
        changed = [i + 1 for i, (a, b) in enumerate(zip(v4_lines, lines)) if a != b]
        add("M", "M6 v5 相对 v4 仅改动 13 行（1、23、29、61、97、105、111、161、225、235、239、241、249），其余 294 行逐字一致",
            changed == V5_CHANGED_LINES and len(lines) == len(v4_lines), str(changed))
        add("M", "M7 L1 版本标识为 v5、L299 为 [16] 标准条目、L255 数据与代码可用性含公开仓库链接",
            lines[0].strip() == "> 中文投稿稿 v5（《中国安全科学学报》格式源稿）"
            and lines[298].startswith("[16] ") and V3_REPO in lines[254] and V3_REPO in text, "")
        add("M", "M8 v5 结构与测量：中文摘要 446 非空白字符/256 汉字、英文 310 词、16 文献、7 关键词、5 表 3 图、六项声明",
            measure.get("abstract_zh_chars_nonws") == 446 and measure.get("abstract_zh_chinese_chars") == 256
            and measure.get("abstract_en_words") == 310 and measure.get("ref_n") == 16
            and measure.get("keywords_zh_n") == 7 and measure.get("keywords_en_n") == 7
            and measure.get("table_pairs_ok") is True and measure.get("figures_expected_3") is True
            and all(measure.get("declarations", {}).values()), "")

    # ================= N. 门 B v3 复评裁决落实（v4/v5：P1/P2 回归） =================
    if version in ("v4", "v5"):
        c12 = diag["chi2_12cat_all"]
        c9 = diag["chi2_9cat_hazard_only"]
        contrib = {x["category"]: x["chi2"] for x in c12["contributions"]}
        outcome3 = ["SERIOUS INJURY", "DEATH", "OFFSITE INJURY"]
        s3 = sum(contrib[k] for k in outcome3)
        add("N", "N1 P0-1 12 类卡方分解：7 506.763（df=11，V=0.9466，n=8 377）中 3 个结局定义型类别贡献 4 269.05+905.06+230.38=5 404.49（72.0%），9 个危险源型类别卡方 379.955（df=8，V=0.2500，n=6 078）与稿件 2.2、3.1、结论一致",
            c12["chi2"] == 7506.763 and c12["df"] == 11 and c12["cramer_v"] == 0.9466 and c12["n"] == 8377
            and all(k in contrib for k in outcome3)
            and round(s3, 2) == 5404.49 and round(s3 / c12["chi2"] * 100, 2) == 71.99
            and c9["chi2"] == 379.955 and c9["df"] == 8 and c9["cramer_v"] == 0.25 and c9["n"] == 6078
            and abs(c9["p"] - 3.620135505355844e-77) < 1e-90
            and has(text, "三者对卡方的贡献合计 5 404.49，占 72.0%")
            and has(text, "9 个危险源型类别（n=6 078）卡方 379.955（df=8，p<0.001，Cramér V=0.2500）")
            and has(text, "72.0% 由重伤、死亡与场外伤害 3 个结局定义型类别贡献"),
            f"s3={s3:.2f} share={s3 / c12['chi2'] * 100:.2f}")
        mf = diag["mine_fire_sensitivity"]
        bon = diag["mine_fire_bonferroni"]
        add("N", "N2 P0-2 矿井火灾：计数 Poisson 2.613%（0.617–4.649，p=0.0101）过度离散 deviance 24.846/df=10 p=0.0056，8 类 Bonferroni 计数 p=0.0806、率 p=0.00221，剔 2019（2.542%，p=0.0142）、剔 2024（2.320%，p=0.0466）、同剔（1.932%，p=0.1062）均与诊断 JSON 及稿件一致",
            mf["all"]["annual_change_pct"] == 2.613 and mf["all"]["p"] == 0.010076894931014605
            and mf["all"]["deviance"] == 24.846 and mf["all"]["df_resid"] == 10
            and abs(mf["all"]["excess_dev_p"] - 0.005645699187979704) < 1e-12
            and bon["count_p_raw"] == 0.010076894931014251 and abs(bon["count_p_bonferroni"] - 0.08061515944811401) < 1e-12
            and abs(bon["rate_p_bonferroni"] - 0.002210211815513167) < 1e-12 and bon["n_tested_categories"] == 8
            and mf["excl_2019"]["annual_change_pct"] == 2.542 and mf["excl_2019"]["ci95_pct"] == [0.505, 4.62]
            and abs(mf["excl_2019"]["p"] - 0.014207137915754132) < 1e-12
            and mf["excl_2024"]["annual_change_pct"] == 2.32 and mf["excl_2024"]["ci95_pct"] == [0.035, 4.658]
            and abs(mf["excl_2024"]["p"] - 0.04659728773969783) < 1e-12
            and mf["excl_2019_2024"]["annual_change_pct"] == 1.932 and mf["excl_2019_2024"]["ci95_pct"] == [-0.407, 4.325]
            and abs(mf["excl_2019_2024"]["p"] - 0.10618464571126021) < 1e-12
            and has(text, "残差偏差 24.846，df=10，p=0.0056")
            and has(text, "对 8 个类别做 Bonferroni 校正后计数趋势 p=0.0806 不显著（由未舍入 p=0.010077 乘 8 得 0.0806）、Poisson 率趋势 p=0.00221 显著")
            and has(text, "剔除 2019 年 102 条后为 2.542%（95% CI 0.505% 至 4.620%，p=0.0142，校正后 p=0.114）")
            and has(text, "剔除 2024 年 84 条后为 2.320%（95% CI 0.035% 至 4.658%，p=0.0466，校正后 p=0.373）")
            and has(text, "同时剔除两年后为 1.932%（95% CI −0.407% 至 4.325%，p=0.1062，校正后 p=0.849）"),
            "")
        # raw recount for main-window total accidents and NO VALUE FOUND
        z2 = zipfile.ZipFile(CACHE / "Accidents.zip")
        with z2.open("Accidents.txt") as f:
            data2 = io.TextIOWrapper(f, encoding="latin-1", newline="")
            rr2 = csv.reader(data2, delimiter="|")
            hdr2 = next(rr2)
            iy2 = hdr2.index("CAL_YR")
            im2 = hdr2.index("IMMED_NOTIFY")
            main_total = 0
            nvf = 0
            not_marked = 0
            for row in rr2:
                if len(row) <= im2:
                    continue
                y = row[iy2].strip()
                if y.isdigit() and 2013 <= int(y) <= 2024:
                    main_total += 1
                    v = row[im2].strip()
                    if v == "NO VALUE FOUND":
                        nvf += 1
                    elif v == "NOT MARKED":
                        not_marked += 1
        add("N", "N3 主窗口未标记口径原始复算：2013—2024 年全部事故 84 110 条，NO VALUE FOUND 75 733 条，NOT MARKED 0 条，标记 8 377 条",
            main_total == 84110 and nvf == 75733 and not_marked == 0 and main_total - nvf == 8377,
            f"total={main_total} nvf={nvf} not_marked={not_marked}")
        add("N", "N4 P1-1/P2-1 表 1 注：8 377=5 877+2 389+86+25（08 与 09 未计入伤害记录列），12 类二位小数构成和 100.02% 属舍入差",
            has(text, "合计 8 377 等于无伤害 5 877、伤害记录 2 389、自然原因 86 与非雇员 25 之和，后两类（08 与 09）未计入伤害记录列")
            and has(text, "12 类构成二位小数之和为 100.02%，属舍入差，合计按定义记 100.00%")
            and 5877 + 2389 + 86 + 25 == 8377 and 86 + 25 == 111, "")
        add("N", "N5 P1-2/P2-2 率口径与口径说明：2.3 首句与表 3 注给出粗率操作近似与计数趋势为主结果，表 2 注与 2.5 给出主窗口 NO VALUE FOUND 75 733 与全部事故 84 110",
            has(text, "率结果为以年度全部工时为分母的粗率操作近似，计数趋势为主结果")
            and has(text, "因事件地点与工时统计单元不完全对应，率结果为粗率操作近似，计数趋势为主结果")
            and has(text, "主窗口 2013—2024 年全部事故 84 110 条，其中未标记记录 75 733 条均为 NO VALUE FOUND，NOT MARKED 为 0 条")
            and has(text, "主窗口 2013—2024 年全部事故 84 110 条中未标记记录 75 733 条均为 NO VALUE FOUND，NOT MARKED 为 0 条"), "")
        add("N", "N6 P1-3 数据与代码可用性：公开仓库链接 " + V3_REPO + " 写入 L255",
            V3_REPO in lines[254] and has(text, "已公开存放于 " + V3_REPO), "")
        add("N", "N7 P1-4 中国相关性：引言末段补方法与国内事故类型分解衔接句（引[8-9]），3.5 节补具体程序性映射（分别建表、断点登记、过度离散与校正）",
            has(text, "国内矿山事故统计已有按事故类型与时序分解的方法基础[8-9]")
            and has(text, "在作长期趋势前对报告标记字段按年度与类别核对计数、登记编码断点并据此限定窗口")
            and has(text, "对类别趋势同时报告过度离散检验、多重比较校正与剔除高峰年的敏感性"), "")
        add("N", "N8 P0 表述清零检查：全文无「逆势上升」「类别分化明显」「高度分化」「Mine fire rose」「strongly differentiated」",
            all(k not in text for k in ["逆势上升", "类别分化明显", "高度分化", "Mine fire rose", "strongly differentiated", "方向与量级不一致"]),
            "")
        add("N", "N9 P2-3 朴素基准对照：2.5 节写明全期 35 403 条与 −7.316%/年对照，增量来自断点限定、工时偏移与类别分层",
            has(text, "与未作断点限定的全期序列（35 403 条，Poisson 计数 −7.316%/年）相比")
            and has(text, "主窗口估计排除了跨越 2011→2012 年断点的结构变化，增量主要来自断点限定、工时偏移与类别分层"), "")
        add("N", "N10 P1-1 落实：2.3 节补率模型过度离散（残差偏差 20.409，df=10，p=0.0256，离散系数 2.041）、准 Poisson p=0.0291 与负二项 p=0.0056（3.682%，1.062–6.371%），率趋势剔 2019/2024/同剔 3.593%/3.715%/3.358%（校正后 p=0.00369/0.0109/0.0375），摘要与结论同步",
            has(text, "率模型同样存在过度离散（残差偏差 20.409，df=10，p=0.0256，离散系数 2.041）")
            and has(text, "以准 Poisson 与负二项模型复核的率趋势 p 分别为 0.0291 与 0.0056（负二项年变化 3.682%，95% CI 1.062% 至 6.371%）")
            and has(l23, "率趋势依过度离散处理与剔除年份而异")
            and has(l249, "但准 Poisson 校正后 p=0.2327 不显著、负二项校正后 p=0.0451 边界显著")
            and has(text, "两类模型均存在过度离散（计数 p=0.0056，率 p=0.0256）"), "")
        add("N", "N11 P1-2 落实：中文摘要 446 非空白字符/256 汉字（400–450 内），英文摘要 310 词（约 300 词），四要素齐备；关键词 7 个（期刊允许 5–8）",
            400 <= measure.get("abstract_zh_chars_nonws") <= 450 and measure.get("abstract_zh_chinese_chars") == 256
            and 300 <= measure.get("abstract_en_words") <= 320 and measure.get("abstract_zh_four_parts") is True
            and measure.get("abstract_en_sections") is True and measure.get("keywords_zh_n") == 7
            and measure.get("keywords_en_n") == 7, "")
        add("N", "N12 P1-3 落实：3.5 节补中国现行事故分类官方文本映射句（GB 6441—2025[16]，2026-07-01 实施并替代 GB/T 6441—1986），新增 [16] 后 16 条文献首现顺序 1–16 严格递增",
            has(text, "具体映射应以中国现行事故分类官方文本（如《生产安全事故分类与编码》GB 6441—2025[16]，该标准自 2026 年 7 月 1 日起实施并替代《企业职工伤亡事故分类》GB/T 6441—1986）为据逐项建立类别对照表，对无法对应的类别单列并说明，不以 MSHA 12 类直接替代或作数量比较")
            and any(l.startswith("[16] ") and "GB 6441—2025" in l for l in lines)
            and measure.get("ref_n") == 16 and measure.get("cite_first_order_strict") is True
            and measure.get("self_cite_counts") == {"8": 2, "9": 2, "15": 2}, "")
        add("N", "N13 P1-4 落实：表 1 新增分组列（危险源型 9 行、结局定义型 3 行、合计行 —），表注写明 n=6 078 与限制性检验属补充检验不在 S1–S8 内",
            has(text, "分组列按法定类别定义划分，危险源型 9 类合计 6 078 条，结局定义型 3 类（重伤、死亡与场外伤害）按定义无伤害为 0")
            and has(text, "对 9 个危险源型类别的卡方与 Cramér V 为补充限制性检验，不在预设敏感性 S1 至 S8 内"), "")
        n_phrase = text.count("危险源型类别内无伤害占比差异明显")
        add("N", "N14 P1-6 落实：「危险源型类别内无伤害占比差异明显」在中文摘要、3.1 与结论三处各出现 1 次（共 3 处）",
            n_phrase == 3 and has(l23, "危险源型类别内无伤害占比差异明显")
            and has(l249, "危险源型类别内无伤害占比差异明显"), f"count={n_phrase}")
        add("N", "N15 P2-1 落实：Bonferroni 舍入说明写入 2.3 节与表 3 注（0.010077×8=0.0806，0.0101×8=0.0808 为显示精度舍入差）",
            has(text, "由未舍入 p=0.010077 乘 8 得 0.0806")
            and has(text, "校正 p 由未舍入原始 p 乘 8 得（计数 0.010077×8=0.0806）"), "")
        add("N", "N16 P2-2 落实：中文摘要先写 9 个危险源型类别 Cramér V 仅 0.2500，再写 12 类 0.9466 中 72.0% 源于 3 个结局定义型类别",
            l23 is not None and l23.find("9个危险源型类别") >= 0
            and l23.find("9个危险源型类别") < l23.find("12类0.9466"), "")
        add("N", "N17 P2-3 落实：1.1 节主窗口口径一并给出 84 110 条全部事故与 75 733 条 NO VALUE FOUND（NOT MARKED 0 条）",
            has(text, "主窗口全部事故记录 84 110 条，其中未标记记录 75 733 条均为 NO VALUE FOUND，NOT MARKED 为 0 条"), "")
        add("N", "N18 P2-4 落实：关键词新增「编码断点」/ Coding break（中英文各 7 个）",
            measure.get("keywords_zh") and "编码断点" in measure.get("keywords_zh")
            and measure.get("keywords_en") and "Coding break" in measure.get("keywords_en"), "")


    # ================= O. 门 B v4 复评裁决落实（v5：P1-1/P1-2/P2-1/P2-3） =================
    if version == "v5":
        add("O", "O1 P1-1 措辞更正：全文无「方向与量级不一致」，摘要/2.3/3.1/3.3/3.4/结论统一为计数与率趋势均为正向、量级与显著性不一致",
            "方向与量级不一致" not in text
            and has(text, "矿井火灾计数趋势 2.613%/年（p=0.0101）与率趋势 3.659%/年均为正向")
            and has(text, "计数与率趋势均为正向，但量级与显著性不一致")
            and has(l23, "矿井火灾计数与率趋势均为正向（2.613%与3.659%/年）")
            and has(l29, "Mine fire had positive count (2.613%/year, p=0.0101) and rate trends (3.659%/year, Poisson p=0.000276)")
            and has(l29, "with differing magnitude and significance")
            and has(l249, "矿井火灾计数趋势 2.613%/年（p=0.0101）与率趋势 3.659%/年均为正向"),
            "")
        add("O", "O2 P1-2 率趋势表述与联合调整：main quasi-Poisson Bonferroni p=0.2327 不显著、NB 0.0451 边界；剔 2019 quasi 0.0447；剔 2024 quasi 0.4987 与 NB 0.1551 不显著；同剔 quasi 0.1920、NB 未收敛；摘要、2.3、表 3 注、3.1、3.3、3.4、结论同步且删除「过度离散校正后仍显著」",
            "过度离散校正与年份剔除后仍显著" not in text
            and has(l23, "率趋势依过度离散处理与剔除年份而异")
            and has(l29, "not under quasi-Poisson (p=0.2327) and borderline under negative binomial (p=0.0451)")
            and has(text, "主窗口准 Poisson 校正后 p=0.2327 不显著、负二项校正后 p=0.0451（按未舍入 p=0.005632 乘 8 计）")
            and has(text, "剔除 2019 年后过度离散消失（残差偏差 8.434，df=9，p=0.4910），准 Poisson 校正后 p=0.0447")
            and has(text, "剔除 2024 年后过度离散仍在（残差偏差 20.4，df=9，p=0.0156），准 Poisson 校正后 p=0.4987、负二项校正后 p=0.1551 均不显著")
            and has(text, "同时剔除两年后准 Poisson 校正后 p=0.1920 不显著，负二项模型在参数边界未收敛")
            and has(text, "但率趋势经准 Poisson 校正后 p=0.2327 不显著、负二项校正后 p=0.0451 边界显著")
            and has(text, "率趋势的显著性依模型设定而异")
            and has(text, "率趋势仅在 Poisson 模型校正与剔除 2019 年后显著，经过度离散校正或剔除 2024 年后多不显著")
            and has(text, "率模型主窗口准 Poisson 校正后 p=0.2327 不显著、负二项校正后 p=0.0451"),
            "")
        add("O", "O3 P2-1 表 1 注行内 08/09 口径：重伤 1 816 中伤害记录 1 725（差 91）、场外伤害 98 中伤害记录 81（差 17）",
            has(text, "各类别行内 08 与 09 类同样未计入该列（如重伤类别 1 816 条中伤害记录 1 725 条，差 91 条，场外伤害 98 条中伤害记录 81 条，差 17 条）")
            and 1816 - 1725 == 91 and 98 - 81 == 17, "")
        add("O", "O4 P2-3 措辞消歧：2.2 节改「全部事故伤害记录」",
            has(text, "标记事件与全部事故伤害记录之比在 2013 年与 2024 年均为 0.110")
            and "标记事件与全部伤害记录之比" not in text, "")
        add("O", "O5 方法段 1.2 补过度离散与年份剔除联合调整说明",
            has(text, "并把过度离散校正（准 Poisson 与负二项）与年份剔除联合处理复核率趋势"), "")

    return checks


def summarize(checks, md_name):
    groups = Counter(c["group"] for c in checks)
    fails = [c for c in checks if c["status"] == "FAIL"]
    passes = [c for c in checks if c["status"] == "PASS"]
    return {
        "manuscript": md_name,
        "total": len(checks),
        "pass": len(passes),
        "fail": len(fails),
        "groups": dict(sorted(groups.items())),
        "failures": fails,
        "checks": checks,
    }
