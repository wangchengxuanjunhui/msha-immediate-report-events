# -*- coding: utf-8 -*-
"""Build the Gate B v4 re-review prompts (4 vendors, 4 roles) for the Chinese
submission manuscript v4 of round-016 candidate 2
(MSHA immediately reportable mine events, 12 categories, United States,
2000-2024 / primary window 2013-2024).
Target journal: 中国安全科学学报 (China Safety Science Journal).

v4 implements the adjudicated P1/P2 items of the v3 Gate B re-review
(对抗自审_zh_v3.md) and adds the rate-model overdispersion / year-exclusion
sensitivity analysis. This prompt asks four vendors to re-review v4 and verify
P0 closure and the v3 P1/P2 fixes."""
import hashlib
import os

STAGE3 = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-MSHA法定立即报告"
SRC = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round016_msha_notify\stage3"
MS = os.path.join(STAGE3, "Manuscript_zh_v4_中国安全科学学报.md")
OUT_DIR = STAGE3
V3_BUILDER = os.path.join(SRC, "build_gateB_zh_v3_prompt.py")

_ns = {}
with open(V3_BUILDER, encoding="utf-8") as _f:
    exec(compile(_f.read(), V3_BUILDER, "exec"), _ns)
_prefix = _ns["COMMON"].split("MANUSCRIPT METADATA (v3):")[0]
_prefix = _prefix.replace("Chinese submission manuscript v3", "Chinese submission manuscript v4")

V4_META_REVISION = """MANUSCRIPT METADATA (v4): 307 lines, 52,587 bytes, 31,415 characters, 27,261 non-whitespace \
characters, SHA-256 0b61e4bed95d7e6192b90aefb165f8abd117c26f7997759137de82f27eb019f7; title 美国矿山法定立即报告事件的类别构成与无伤害占比 (23 Chinese characters), English title Category composition and non-injury share of immediately reportable mine events in the United States, 2013-2024; Chinese abstract 449 non-space characters including 243 Chinese characters with 【目的】【方法】【结果】【结论】; English abstract 301 words with Purpose/Methods/Results/Conclusion (bold structure); 7 Chinese and English keywords (zh: 安全工程，矿山安全，法定立即报告，事故统计，无伤害事件，矿井火灾，编码断点; en: Safety engineering; Mine safety; Immediately reportable accident; Accident statistics; Non-injury event; Mine fire; Coding break), first keyword 安全工程 / Safety engineering; 5 main tables (Table 1 now 10 columns: 分组, 类别, 例数, 构成/%（95% CI）, 无伤害/例, 无伤害占比/%（95% CI）, 伤害记录, 严重 01+02, 死亡 01, 煤矿占比/%, with grouping column 危险源型/结局定义型 and total row 合计; Table 2 annual series; Table 3 Panel A 8 categories + total trends and Panel B 4 small categories; Table 4 coal vs metal/non-metal; Table 5 sensitivity S1-S8); 3 figures with Chinese and English captions; 16 references in first-appearance order 1-16 all cited (new [16] GB 6441-2025 生产安全事故分类与编码[S], inserted after [15] so old L299-306 shifted to L300-307), with 3 journal self-citations [8] 付恩三等 2022, [9] 李敏等 2023, [15] 张国玮等 2026; reference [1] the MSHA public data source, [2] 30 CFR Part 50, [14] the STROBE statement. Authors: Weihua Yang (first, ORCID 0000-0002-2849-2786) and Chengxuan Wang (second, corresponding, ORCID 0009-0002-9609-2968), School of Safety Engineering, China University of Mining and Technology. Declarations six items complete (ethics: public aggregate data, no approval needed; data and code availability: public GitHub repository https://github.com/wangchengxuanjunhui/msha-immediate-report-events; competing interests none; funding none; author contributions; AI-use disclosure).

V4 REVISION (v4 implements the adjudicated items of the v3 Gate B re-review; the v3 manuscript 49,883 bytes \
SHA-256 0c9d47b48334fd7000de583660ac7a34be09e83ec3c559187882d32e9030efee was reviewed by three vendors: \
deepseek-v4-pro adversarial, Qwen3.6-27B new-vendor independent, glm-4-flash verification; all three confirmed \
P0-1 and P0-2 CLOSED, and the v3 review adjudicated 6 P1 and 5 P2 items; v4 changes 31 lines (L1, L23, L25, L29, \
L31, L51, L61, L81-L95, L97, L111, L161, L225, L235, L239, L241, L245, L249) and inserts [16] after [15], shifting \
old L299-L306 to L300-L307): \
P1-1 rate-model overdispersion and year-exclusion sensitivity: new analysis script reading only the stage 2 annual \
panel and work-hour table gives rate Poisson residual deviance 20.409 (df=10), overdispersion p=0.0256, dispersion \
coefficient 2.041; quasi-Poisson rate-trend p=0.0291; negative binomial rate-trend p=0.0056 (3.682%/yr, 95% CI \
1.062% to 6.371%); rate trend excluding 2019 = 3.593% (95% CI 1.566% to 5.660%, corrected p=0.00369); excluding \
2024 = 3.715% (1.425% to 6.057%, corrected p=0.0109); excluding both = 3.358% (1.019% to 5.752%, corrected \
p=0.0375), all still significant; count trend corrected p = 0.114 / 0.373 / 0.849 all not significant. Written into \
L61 methods and Table 3 note L161; L23 abstract, L29 English abstract, 3.1 L225, 3.3 L235, 3.4 L239, policy L241 and \
conclusion item 3) L249 now state that the count trend is unstable, the rate trend is robust to overdispersion \
correction and year exclusion but the two models disagree in direction and magnitude, and the signal is monitoring \
only, not a sustained increase. \
P1-2 abstract length compressed: Chinese abstract from 496 non-space characters / 269 hanzi to 449 non-space \
characters / 243 hanzi (400-450 range, keeping the four elements and P0 key numbers); English abstract from 307 to \
301 words. \
P1-3 China classification mapping sentence: L245 (3.5) adds that a concrete mapping must be based on the current \
Chinese official accident classification text (《生产安全事故分类与编码》GB 6441—2025, effective 2026-07-01, \
replacing 《企业职工伤亡事故分类》GB/T 6441—1986), with item-by-item mapping and non-matchable categories listed \
separately, not substituting or quantity-comparing MSHA 12 categories; reference [16] added; all 16 references now \
in strict first-appearance order 1-16, journal self-citations still [8][9][15] with 2 mentions each. \
P1-4 Table 1 grouping column and restricted-test annotation: L81-L95 Table 1 expanded from 9 to 10 columns, first \
column 分组 labels 9 hazard-type categories (顶板垮落、提升、矿井火灾、困陷、瓦斯或煤尘燃烧、淹井、突出、爆炸物、尾矿坝) \
as 危险源型 (total 6,078) and 3 outcome-defined categories (重伤、死亡、场外伤害) as 结局定义型 (2,299), total row "—"; \
Table 1 note L97 defines the grouping, states hazard-type n=6,078, outcome-defined 3 categories have by-definition \
zero no-injury, and states the hazard-type chi-square and Cramer's V is a supplementary restricted test not among \
prespecified S1-S8. \
P1-5 reference [15] publication status: retained as 2026, 36(10): 174-183 (verified 2026-12-26), unchanged. \
P1-6 wording tightened: L23 abstract, L225 (3.1 second point) and L249 conclusion item 2) now read "危险源型类别内\
无伤害占比差异明显", keeping that the 3 outcome-defined categories are 0 by definition. \
P2-1 Bonferroni rounding note: L111 and Table 3 note L161 state corrected p is computed from the unrounded raw \
p, count raw p=0.010077 x 8 = 0.0806 (0.0101 x 8 = 0.0808 is display rounding). \
P2-2 restricted 9-category result placed first: L23 Chinese abstract and L29 English abstract state the 9 hazard-type \
categories' Cramer's V 0.2500 first, then that 72.0% of the 12-category 0.9466 comes from the 3 outcome-defined \
categories. \
P2-3 primary-window denominator placed earlier: L51 (1.1) adds that the primary window has 84,110 all accident \
records, of which 75,733 unmarked are all NO VALUE FOUND and NOT MARKED 0, consistent with Table 2 note L132 and \
2.5 L195. \
P2-4 keywords: Chinese adds 编码断点 and English adds Coding break, 7 keywords each (within 5-8), first keyword \
unchanged. \
P2-5 English abstract bold structure and Table 1 rounding note retained from v3.

Not changed in v4: reference [15] publication status (verified, P1-5); the v3 review's glm-4-flash P0 label on \
"类别内无伤害占比差异明显" was not accepted as P0 and handled as P1-6 wording tightening; no v1/v2/v3 text was \
altered.

GATE EVIDENCE FOR v4 (as reported by the authors; verify what you can from the text): numbers audit \
check_numbers_v04 87 PASS / 0 FAIL (new assertions cover Table 1 grouping column and rate-model overdispersion and \
year-exclusion sensitivity); measure_manuscript_zh_v4: Chinese abstract 449 non-space / 243 hanzi, English 301 \
words, 7/7 keywords, 16 references in strict first-appearance order, 0 abstract number tokens missing from the \
main text; writing_check pass (0 dashes/semicolons/ellipsis, 1 quote pair, no AI-tone); gate_text FAIL 0 / WARN 0; \
writing-gate PASS (AI rate 48.9 low, 2 defensive hits non-blocking); paper_quality_gate PASS 100/100 (innovation \
40/40, academic 30/30, quality 30/30); STROBE checklist updated to v4 (Reported 30/31 = 96.77%, 1 Partial 13c no \
flow diagram, 3 N/A 6b/12d/14c with reasons); figures 600 dpi PNG + TIFF with source CSV; public repository \
https://github.com/wangchengxuanjunhui/msha-immediate-report-events synced to v4 (commit 458fb4337bd8d40ce0d35f55193eb07d116ff410, \
54 files 5,053,927 bytes, GitHub API read-back private=false, tree 54/54 blob match). NOT YET DONE for this candidate \
and planned after this re-review: double-column 7-8 page typesetting for 中国安全科学学报, Gate A page-by-page \
visual check on the typeset file, Gate C mechanical check on the typeset output, author information page, copyright \
transfer agreement handwritten signatures, submission.

"""

INSTRUCTIONS = """INSTRUCTIONS (re-review of v4):
1. Answer the FOUR gate questions explicitly, each in 2-4 sentences:
   1. Contribution in one sentence: is it supported by the evidence actually shown?
   2. How much stronger is it than the simplest reasonable benchmark (e.g., a plain table of the raw MSHA accident \
counts by immediately reportable category, or the raw annual time series)?
   3. Do the conclusions exceed what the evidence supports (especially any causal, policy, "first", "prevention \
priority", "systematic divergence", "break", trend, rank, coding-break, or overdispersion claim)?
   4. Would 中国安全科学学报 send it for review / accept its scope, and what would reviewers demand? Consider that \
this is a United States administrative accident-record analysis in a Chinese safety journal.
2. Verify independently from the v4 text whether any P0 remains (if none, say so explicitly as "No P0"). Then for \
each v3 re-review item state FIXED / PARTIAL / NOT FIXED with quoted evidence:
   P1-1 rate-model overdispersion and year-exclusion sensitivity integrated into L61, L111, L161, L23, L29, L225, \
L235, L239, L241, L249 with consistent monitoring-only wording;
   P1-2 Chinese abstract 449 non-space characters / 243 hanzi and English abstract 301 words;
   P1-3 China classification mapping sentence in 3.5 L245 citing GB 6441-2025, plus new reference [16] and \
strict 1-16 first-appearance order with journal self-citations [8][9][15];
   P1-4 Table 1 10-column grouping column (9 hazard-type 6,078; 3 outcome-defined 2,299; total 8,377) and note L97 \
marking the restricted test as supplementary not prespecified S1-S8;
   P1-5 reference [15] retained;
   P1-6 "危险源型类别内无伤害占比差异明显" wording in L23, L225 and L249;
   P2-1 Bonferroni rounding note (0.010077 x 8 = 0.0806);
   P2-2 9-category Cramer's V 0.2500 stated before 12-category 0.9466 in both abstracts;
   P2-3 84,110 and 75,733 placed at L51;
   P2-4 7 Chinese and 7 English keywords including 编码断点 / Coding break;
   P2-5 English abstract bold structure and Table 1 rounding note retained.
   Also check that the v1/v3 P0 fixes did not regress (9 hazard-type restricted test chi-square 379.955, df=8, \
V=0.2500, n=6,078; 12-category chi-square 7,506.763 with 5,404.49 = 72.0% from three outcome-defined categories; \
mine-fire count trend overdispersion and Bonferroni correction; no "逆势上升" or "类别分化明显" or "strongly \
differentiated" remains).
3. Check the manuscript against its own reported evidence, including at least: abstract numbers vs text vs Tables \
1-5; 8,377 = 2,648+1,816+1,678+839+454+385+222+137+98+41+39+20; 6,078 = 2,648+1,678+839+222+454+137+41+39+20; \
2,299 = 1,816+385+98; 6,078+2,299=8,377; top four 6,981 (83.34%); 5,877 (70.16%); 473; 385; the 100.02% rounding \
note; the mine-fire series 61,75,49,65,56,67,102,60,73,65,82,84 and its 2019/2024 points; the rate-model \
overdispersion numbers (residual deviance 20.409, df=10, p=0.0256, dispersion 2.041; quasi-Poisson p=0.0291; NB \
p=0.0056, 3.682%/yr CI 1.062-6.371) and year-exclusion numbers (count raw 2.542/2.320/1.932% with corrected \
0.114/0.373/0.849; rate 3.593/3.715/3.358% with corrected 0.00369/0.0109/0.0375, where 0.0142x8=0.1136, \
0.0466x8=0.3728, 0.1062x8=0.8496 and rate raw p x 8 should equal the reported corrected p); the 2002->2003 and \
2011->2012 breakpoint numbers; marked share 9.91% in 2013 and 2024; reference numbering and self-citation \
placement; abstract lengths; 7-8 page limit; whether "类别内无伤害占比" language is acceptable given the \
definitional 0% categories; whether the rate trend significance given overdispersion is accurately qualified; and \
whether any v4 wording introduces a new error, overclaim or internal contradiction.
4. Do NOT invent literature or numbers. Quote short Chinese phrases where useful.
5. Finally give: Verdict = Accept / Minor revision / Major revision / Reject (before submission), and the top 3 \
concrete fixes (or state that no further mandatory fix is needed).

Keep the whole answer under 1500 words. Required structure:
## Answers to four gate questions
## v3 re-review P1/P2 verification
## Problems (P0 / P1 / P2)
## Verdict
## Top 3 fixes

--- MANUSCRIPT (Chinese submission manuscript v4, 中国安全科学学报) ---
"""

ROLE_HEAD = {
    "deepseek": """ROLE ASSIGNMENT: You are the ADVERSARIAL re-reviewer (v4 round). Attack the v4 manuscript wherever \
it is still weak: test whether the new rate-model overdispersion / quasi-Poisson / negative-binomial / \
year-exclusion analysis actually resolves the mine-fire overclaim or leaves contradictory count-vs-rate claims; \
whether the compressed abstract and the 9-vs-12-category framing still smuggle in the circular association; \
whether Table 1 grouping and the restricted-test annotation are proper or post hoc; whether the China mapping \
sentence stays procedural; and whether a U.S. administrative record analysis with no China data belongs in \
中国安全科学学报. Every objection must cite the manuscript text or numbers.\n\n""",
    "qwen": """ROLE ASSIGNMENT: You are the VERIFICATION reviewer (v4 re-review panel, new vendor relative to the v1 \
initial review). Your primary job is to audit internal arithmetic and coherence in v4, especially the newly added \
content: rate-model overdispersion (residual deviance 20.409, df=10, p=0.0256, dispersion 2.041), quasi-Poisson \
p=0.0291, negative binomial p=0.0056 and 3.682%/yr CI 1.062-6.371; year-exclusion rate trends 3.593%/3.715%/3.358% \
with corrected p 0.00369/0.0109/0.0375 and count corrected p 0.114/0.373/0.849; Chinese abstract 449 non-space / \
243 hanzi and English abstract 301 words; Table 1 10-column grouping column (9 hazard-type 6,078; 3 outcome-defined \
2,299; total 8,377); 84,110 and 75,733 at L51; reference [16] and strict 1-16 first-appearance order with \
self-citations [8][9][15]; consistency of abstract vs text vs tables and of the monitoring-only wording across \
L23/L29/L111/L161/L225/L235/L239/L241/L249. Report mismatches you can verify from the text; do not invent \
numbers.\n\n""",
    "zhipu": """ROLE ASSIGNMENT: You are the INDEPENDENT third-vendor reviewer. Give a fresh, balanced assessment of \
the v4 study's contribution, validity, and fit to 中国安全科学学报, focusing on whether the category composition, \
no-injury share, event-injury divergence, coding-break detection and mine-fire overdispersion analysis constitute \
a genuine, non-trivial addition over the raw MSHA accident tables, whether the v3 re-review P1/P2 fixes are \
present and adequate, whether any new P0 has been introduced, and whether the manuscript meets the journal's scope \
and quality expectations.\n\n""",
    "kimi": """ROLE ASSIGNMENT: You are an ADDITIONAL INDEPENDENT reviewer from a model vendor outside the v1 review \
paths, reading the v4 manuscript fresh. Assess (a) whether v4 genuinely implements the adjudicated v3 re-review \
items P1-1 through P1-6 and P2-1 through P2-5 without introducing new errors or contradictions, (b) whether any P0 \
remains, and (c) the overall contribution, evidence limits and fit to 中国安全科学学报. Be concrete and cite \
manuscript text or numbers; do not invent literature or numbers.\n\n""",
}


def build():
    ms = open(MS, encoding="utf-8").read()
    ms_bytes = open(MS, "rb").read()
    sha = hashlib.sha256(ms_bytes).hexdigest()
    print("manuscript", len(ms), "chars", len(ms_bytes), "bytes", "sha256", sha)
    assert sha == "0b61e4bed95d7e6192b90aefb165f8abd117c26f7997759137de82f27eb019f7", "unexpected sha"
    common = _prefix + V4_META_REVISION
    for role, head in ROLE_HEAD.items():
        prompt = head + common + INSTRUCTIONS + ms
        out = os.path.join(OUT_DIR, "gateB_zh_v4_prompt_%s.txt" % role)
        open(out, "w", encoding="utf-8", newline="\n").write(prompt)
        print(role, "prompt chars", len(prompt), "bytes", len(prompt.encode("utf-8")),
              "sha256", hashlib.sha256(prompt.encode("utf-8")).hexdigest(), "->", out)


if __name__ == "__main__":
    build()
