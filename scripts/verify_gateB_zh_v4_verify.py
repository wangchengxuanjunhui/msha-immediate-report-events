# -*- coding: utf-8 -*-
"""Deterministic verification for v4 of round-016 candidate 2 (MSHA immediately
reportable mine events, 12 categories, Chinese submission manuscript v4).

Confirms that:
- the manuscript SHA-256 and line count match the recorded v4 metadata;
- the new rate-model overdispersion and year-exclusion sensitivity numbers
  written into v4 match rate_model_extra_v4.json (which is derived only from
  stage 2 annual panel and work-hour table);
- the v3 -> v4 P1/P2 fixes and the v1/v3 P0 numbers are present;
- old overclaim phrases are absent;
- v1, v2, v3 manuscripts were not modified."""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-MSHA法定立即报告")
SRC = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round016_msha_notify\stage3")
MS = S3 / "Manuscript_zh_v4_中国安全科学学报.md"

txt = MS.read_text(encoding="utf-8")
raw = MS.read_bytes()
sha = hashlib.sha256(raw).hexdigest()
extra = json.loads((SRC / "rate_model_extra_v4.json").read_text(encoding="utf-8"))
meas = json.loads((S3 / "measure_manuscript_zh_v4.json").read_text(encoding="utf-8"))

checks = []


def chk(name, ok, detail=""):
    checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})


chk("sha256_v4", sha == "0b61e4bed95d7e6192b90aefb165f8abd117c26f7997759137de82f27eb019f7", sha)
chk("lines_307", len(txt.splitlines()) == 307, len(txt.splitlines()))
chk("bytes_52587", len(raw) == 52587, len(raw))

# measure metadata matches
chk("measure_sha_matches", meas["sha256"] == sha, meas["sha256"][:16])
chk("measure_zh_abs_449", meas["abstract_zh_chars_nonws"] == 449, meas["abstract_zh_chars_nonws"])
chk("measure_zh_hanzi_243", meas["abstract_zh_chinese_chars"] == 243, meas["abstract_zh_chinese_chars"])
chk("measure_en_301", meas["abstract_en_words"] == 301, meas["abstract_en_words"])
chk("measure_kw_7_7", meas["keywords_zh_n"] == 7 and meas["keywords_en_n"] == 7,
    (meas["keywords_zh_n"], meas["keywords_en_n"]))
chk("measure_ref_16_order", meas["ref_n"] == 16 and meas["cite_first_order_strict"], (meas["ref_n"], meas["cite_first_order_strict"]))
chk("measure_self_cite_8_9_15", meas["self_cite_ids"] == [8, 9, 15], meas["self_cite_ids"])
chk("measure_refs_all_cited", meas["refs_all_cited"], meas["refs_all_cited"])
chk("measure_punct_clean", meas["punct_semicolon"] == 0 and meas["punct_dash"] == 0 and meas["punct_ellipsis"] == 0,
    (meas["punct_semicolon"], meas["punct_dash"], meas["punct_ellipsis"]))

# rate-model new numbers vs derived JSON
r = extra["poisson_rate_main"]
chk("rate_deviance_20.409", abs(r["deviance"] - 20.409) < 0.001, r["deviance"])
chk("rate_dev_p_0.0256", abs(r["p_deviance"] - 0.02561116207933252) < 1e-9, r["p_deviance"])
chk("rate_phi_2.041", abs(extra["rate_overdispersion"]["phi"] - 2.0409) < 0.0001, extra["rate_overdispersion"]["phi"])
qp = extra["quasi_poisson_rate"]
chk("quasi_p_0.0291", abs(qp["p_t_df10"] - 0.029085415469457778) < 1e-9, qp["p_t_df10"])
nb = extra["negative_binomial_rate"]
chk("nb_3.682_ci", abs(nb["annual_change_pct"] - 3.682) < 0.001 and nb["ci95_pct"] == [1.062, 6.371], (nb["annual_change_pct"], nb["ci95_pct"]))
chk("nb_p_0.0056", abs(nb["p"] - 0.005632464666543682) < 1e-9, nb["p"])
for key, pct, lo, hi, pcorr, ccorr in [
    ("excl_2019", 3.593, 1.566, 5.660, 0.00369, 0.114),
    ("excl_2024", 3.715, 1.425, 6.057, 0.0109, 0.373),
    ("excl_2019_2024", 3.358, 1.019, 5.752, 0.0375, 0.849),
]:
    p = extra["year_exclusion_sensitivity"][key]["poisson_rate"]
    c = extra["year_exclusion_sensitivity"][key]["poisson_count"]
    chk("rate_%s_change" % key, abs(p["annual_change_pct"] - pct) < 0.001, p["annual_change_pct"])
    chk("rate_%s_ci" % key, p["ci95_pct"] == [lo, hi], p["ci95_pct"])
    chk("rate_%s_pcorr" % key, abs(p["p_bonferroni8"] - pcorr) < 0.00005, p["p_bonferroni8"])
    chk("count_%s_pcorr" % key, abs(c["p_bonferroni8"] - ccorr) < 0.0005, c["p_bonferroni8"])

# v4 text carries the new numbers and P1/P2 items
needles = [
    "20.409", "0.0256", "2.041", "0.0291", "0.0056", "3.682", "1.062", "6.371",
    "3.593", "1.566", "5.660", "0.00369", "3.715", "1.425", "6.057", "0.0109",
    "3.358", "1.019", "5.752", "0.0375", "0.114", "0.373", "0.849",
    "危险源型", "结局定义型", "6 078", "GB 6441—2025", "[16]", "编码断点", "Coding break",
    "危险源型类别内无伤害占比差异明显",
    "只作监测提示", "过度离散", "0.2500", "379.955", "5 404.49", "72.0%", "7 506.763", "0.9466",
    "84 110", "75 733", "0.010077", "msha-immediate-report-events",
]
for n in needles:
    chk("v4_has_" + n, n in txt, txt.count(n))

# Table 1 header 10 columns (分组 first column)
chk("table1_header_has_group", "| 分组 | 类别 | 例数 |" in txt)
chk("table1_has_hazard_row", "| 危险源型 |" in txt)
chk("table1_has_outcome_row", "| 结局定义型 |" in txt)

# abstract lengths in text match measure
m = re.search(r"【目的】([\s\S]*?)【结论】", txt)
chk("zh_abstract_section_present", bool(m))

# old overclaim phrases absent
for bad in ["逆势上升", "strongly differentiated", "类别分化明显"]:
    chk("absent_" + bad, bad not in txt)

# v1-v3 unchanged
for name, h in [
    ("Manuscript_zh_v1_中国安全科学学报.md", "9a4fb787b37ff8151ec01833a953fcac90c9f969df3502878db854847e2431e6"),
    ("Manuscript_zh_v2_中国安全科学学报.md", "94b438ea65905402f52832543c6396efec432da19c5248bb535687a46b5f8fb8"),
    ("Manuscript_zh_v3_中国安全科学学报.md", "0c9d47b48334fd7000de583660ac7a34be09e83ec3c559187882d32e9030efee"),
]:
    chk("unchanged_" + name.split("_")[1], hashlib.sha256((S3 / name).read_bytes()).hexdigest() == h)

fails = [c for c in checks if not c["ok"]]
out = {"total": len(checks), "pass": len(checks) - len(fails), "fail": len(fails), "failures": fails, "checks": checks}
(SRC / "gateB_zh_v4_verify.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
print("PASS %d / %d, FAIL %d" % (len(checks) - len(fails), len(checks), len(fails)))
for c in fails:
    print("FAIL:", c)
