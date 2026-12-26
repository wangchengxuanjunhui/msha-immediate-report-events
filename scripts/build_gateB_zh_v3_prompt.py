# -*- coding: utf-8 -*-
"""Build the Gate B v3 re-review prompts (3 vendors, 3 roles) for the Chinese
submission manuscript v3 of round-016 candidate 2
(MSHA immediately reportable mine events, 12 categories, United States,
2000-2024 / primary window 2013-2024).
Target journal: 中国安全科学学报 (China Safety Science Journal).
v3 implements the Gate B v1 adjudicated P0/P1/P2 items; this prompt asks the
vendors to re-review v3 and verify P0 closure."""
import hashlib
import os

STAGE3 = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-MSHA法定立即报告"
MS = os.path.join(STAGE3, "Manuscript_zh_v3_中国安全科学学报.md")
OUT_DIR = STAGE3
TAG = "v3"

COMMON = """You are a peer reviewer conducting a Gate B re-review for 中国安全科学学报 \
(China Safety Science Journal, ISSN 1003-3033; Chinese core journal: 北大中文核心, CSCD core, \
Ei Compendex, Scopus, 中国科技核心; Chinese-language journal with no JCR/中科院 quartile; scope covers \
safety science theory and methods, safety technology and engineering, public safety and emergency \
management, disaster prevention and occupational health including occupational hazard identification \
and risk assessment; publishes domestic and international safety research with no geographic \
restriction). The manuscript below is the Chinese submission manuscript v3 prepared for 中国安全科学学报 \
under its Guide for Authors (2026-05-19 revision): research papers must be innovative and complete, \
length 7-8 A4 pages including tables, figures and references, double-column Word, Chinese abstract \
about 400 characters with 【目的】【方法】【结果】【结论】, English abstract about 300 words, 5-8 \
Chinese and English keywords, 10+ references in GB/T 7714-2015 numbered order of first appearance \
(first 3 authors then 等/et al., Chinese references give an English version), figures/tables with \
Chinese and English titles. The journal declined an earlier submission because the first author was \
an undergraduate, so this manuscript lists Weihua Yang as first author and Chengxuan Wang as second \
author and corresponding author (corresponding e-mail 16263597@cumt.edu.cn). Be concrete, terse, and \
evidence-grounded; do not invent literature or numbers. Respond in English; quote short Chinese \
phrases from the manuscript where useful.

STUDY SUMMARY: A descriptive ecological analysis of United States mine events immediately reportable \
under 30 CFR Part 50 using Mine Safety and Health Administration (MSHA) Open Government Data files \
Accidents and MinesProdYearly, 2000-2024 (2025 and 2026 excluded as incomplete: 5,610 and 5,437 \
records; Accidents.txt total 276,489, retained 265,442). Event definition: IMMED_NOTIFY_CD in 01-12, \
the 12 statutory immediately reportable categories (DEATH, SERIOUS INJURY, ENTRAPMENT, INNUMDATION \
[sic, field spelling], GAS OF DUST IGNITION, MINE FIRE, EXPLOSIVES, ROOF FALL, OUTBURST, IMPOUNDING \
DAM, HOISTING, OFFSITE INJURY) = 35,403 records over 2000-2024 (13.34% of 265,442); unmarked = NO \
VALUE FOUND 174,188 + NOT MARKED 55,851; coal 25,464 (71.93%) and metal/non-metal 9,939 (28.07%). \
Primary window 2013-2024: 8,377 marked events, annual average 698.1, coal 5,001 (59.70%) vs \
metal/non-metal 3,376 (40.30%); no-injury 5,877 (70.16%, 95% CI 69.17-71.13), injury records 2,389 \
(28.52%), severe 473 (5.65%), fatal 385 (4.60%), 08 natural cause 86, 09 non-employee 25, question \
marks 0. 12 categories: ROOF FALL 2,648 (31.61%; no-injury 99.13%), SERIOUS INJURY 1,816 (21.68%; \
no-injury 0.00%, 94.99% injury records), HOISTING 1,678 (20.03%; 97.02%), MINE FIRE 839 (10.02%; \
97.97%), ENTRAPMENT 454 (5.42%; 91.63%), DEATH 385 (4.60%), GAS OF DUST IGNITION 222 (2.65%; 86.49%), \
INNUMDATION 137 (1.64%; 84.67%), OFFSITE INJURY 98 (1.17%; 0.00%), OUTBURST 41 (0.49%; 78.05%), \
EXPLOSIVES 39 (0.47%; 66.67%), IMPOUNDING DAM 20 (0.24%; 100.00%); top four = 6,981 (83.34%). Two \
coding/reporting breaks: 2002->2003 and 2011->2012 (marked total 1,675->1,134), unexplained, hence \
primary window 2013-2024. Work-hour denominator = MinesProdYearly ANNUAL_HRS all subunits all mine \
types; primary window 5,451,046,635 h. Methods: category composition (denominator = all primary-window \
marked events), within-category no-injury share, Wilson 95% CIs; category x non-injury 2x12 \
chi-square and Cramer's V; category x mine-type chi-square; Poisson regression of annual counts on \
year and Poisson with log(annual hours) offset for rates; log-linear OLS comparison; 8 categories with \
n>=100 tested for trend, 4 small categories descriptive only; eight pre-specified sensitivity \
analyses S1-S8. Key trend results: total events Poisson count -4.733%/yr (95% CI -5.327 to -4.135, \
p=4.2e-52), rate Poisson -3.561% (-4.154 to -2.965, p=1.03e-30); event rate 0.376 (2013) -> 0.262 \
(2024) per 200,000 h (-30.3%), counts 949->594 (-37.4%). Leading declines: ROOF FALL -6.598%/yr \
(count Poisson, p=8.88e-33), SERIOUS INJURY -5.376% (p=9.03e-16), HOISTING -4.568% (p=5.40e-11), \
GAS OF DUST IGNITION -8.330% (p=1.33e-05), ENTRAPMENT -5.773% (p=1.57e-05); DEATH -0.944% (p=0.521); \
INNUMDATION -1.188% (p=0.629). Coal vs metal/non-metal category x mine-type chi-square 1,961.672, \
df=11, p<0.001, V=0.4839. Sensitivity S1 exclude 2020 n=7,821 count -4.545%; S5 broad severe 01-04 \
1,759 (21.0%). Full period: marked 2,788 (2000)->594 (2024) = -78.7%, Poisson count -7.316%/yr.

WHAT THE FIRST GATE B REVIEW (v1) FOUND AND WHAT v3 CHANGED (v3 is the object of THIS review): \
The v1 Gate B had three vendors (DeepSeek adversarial, Zhipu verification, Kimi independent). The \
adjudicated P0 items were: \
P0-1 (circularity): the 12-category x no-injury chi-square 7,506.763, df=11 and Cramer's V=0.9466 \
are largely determined by the statutory category definitions because three categories (SERIOUS \
INJURY, DEATH, OFFSITE INJURY) are outcome-defined and have 0% no-injury by construction. In v3 \
the authors report that these three categories contribute 5,404.49 of the chi-square (72.0%), and \
they add a restricted test among the 9 hazard-type categories (ROOF FALL, HOISTING, MINE FIRE, GAS \
OF DUST IGNITION, ENTRAPMENT, INNUMDATION, OUTBURST, EXPLOSIVES, IMPOUNDING DAM), n=6,078, \
chi-square 379.955, df=8, p<0.001, Cramer's V=0.2500, and state that the 12-category Cramer's V is \
no longer used as an empirical association strength (manuscript lines L23, L29, L59, L103, L225, \
L239, L249). \
P0-2 (mine-fire trend overclaim): the mine fire count trend of +2.613%/yr (p=0.0101) and rate trend \
+3.659%/yr (p=0.000276) were presented as a sustained increase. In v3 the authors add an \
overdispersion test (residual deviance 24.846, df=10, p=0.0056), Bonferroni correction across the 8 \
tested categories (count p=0.0101 -> 0.0806 not significant; rate p=0.000276 -> 0.00221 \
significant), and year-exclusion sensitivities (excluding 2019 with 102 records: +2.542%, p=0.0142; \
excluding 2024 with 84 records: +2.320%, p=0.0466; excluding both: +1.932%, p=0.1062), and soften \
the claim to a monitoring signal (lines L23, L29, L61, L111, L161, L225, L235, L241, L249). \
P1 items addressed: P1-1 Table 1 note that 8,377 = 5,877 + 2,389 + 86 + 25 (codes 08/09 not in \
injury records); P1-2 crude-rate approximation wording; P1-3 public repository \
https://github.com/wangchengxuanjunhui/msha-immediate-report-events added to data/code availability; \
P1-4 China relevance sentences added (line L41 and section 3.5). P2 items addressed: Table 1 \
rounding note (sum 100.02% from rounding), primary-window NO VALUE FOUND recalculated from \
Accidents.txt (all accidents 84,110; 75,733 NO VALUE FOUND; 0 NOT MARKED), naive full-period \
benchmark (35,403; -7.316%/yr). The v1 review also raised P1-5 (typesetting 7-8 pages not yet done), \
P1-6 (abstract length: Chinese abstract 269 Chinese characters / 496 non-space characters vs about \
400 target; English 307 words vs about 300), and P2 items on binomial/rate CIs and on the 2026 \
references. Those were deferred to typesetting/re-review. Other v1 vendor suggestions that were \
NOT adopted are recorded with reasons.

MANUSCRIPT METADATA (v3): 306 lines, 49,883 bytes, 30,110 characters, 26,091 non-whitespace \
characters, SHA-256 0c9d47b48334fd7000de583660ac7a34be09e83ec3c559187882d32e9030efee; title \
美国矿山法定立即报告事件的类别构成与无伤害占比 (23 Chinese characters); Chinese abstract 496 \
non-space characters including 269 Chinese characters with 【目的】【方法】【结果】【结论】; English \
abstract 307 words with Purpose/Methods/Results/Conclusion; 6 Chinese and English keywords (first \
keyword 安全工程 / Safety engineering); 5 main tables (Table 1 category composition and injury \
outcomes; Table 2 annual series; Table 3 Panel A 8 categories + total trends, Panel B 4 small \
categories; Table 4 coal vs metal/non-metal; Table 5 sensitivity S1-S8); 3 figures with Chinese and \
English captions; 15 references in first-appearance order 1-15 all cited, with 3 journal \
self-citations [8] 付恩三等 2022, [9] 李敏等 2023, [15] 张国玮等 2026; reference [1] the MSHA public \
data source, [2] 30 CFR Part 50, [14] the STROBE statement. Authors: Weihua Yang (first, ORCID \
0000-0002-2849-2786) and Chengxuan Wang (second, corresponding, ORCID 0009-0002-9609-2968), School of \
Safety Engineering, China University of Mining and Technology. Declarations six items complete \
(ethics: public aggregate data, no approval needed; data and code availability: public GitHub \
repository URL; competing interests none; funding none; author contributions; AI-use disclosure). \
Gate evidence for v3: Numbers_traceability.md with 75 assertions PASS 75 FAIL 0 (groups A-N, \
including 9 new assertions for the v3 P0 changes); STROBE checklist 34 subitems: 31 applicable, 30 \
Reported (96.77%), 1 Partial (13c no flow diagram), 3 N/A (6b, 12d, 14c with reasons); writing_check \
pass (0 dashes/semicolons/ellipsis, 1 quote pair); gate_text FAIL 0 / WARN 0; writing-gate PASS \
(AI rate 48.8 low, 2 defensive hits non-blocking); paper_quality_gate PASS 100/100; innovation \
self-assessment 40/40; figures verified 600 dpi PNG + TIFF with source CSV; public repository \
https://github.com/wangchengxuanjunhui/msha-immediate-report-events synced (50 files). STILL \
PENDING: double-column 7-8 page typesetting for 中国安全科学学报, Gate A page-by-page visual check, \
Gate C mechanical check, author information page, copyright transfer signature, submission.

INSTRUCTIONS (re-review of v3):
1. Answer the FOUR gate questions explicitly, each in 2-4 sentences:
   1. Contribution in one sentence: is it supported by the evidence actually shown?
   2. How much stronger is it than the simplest reasonable benchmark (e.g., a plain table of the \
raw MSHA accident counts by immediately reportable category, or the raw annual time series)?
   3. Do the conclusions exceed what the evidence supports (especially any causal, policy, "first", \
"prevention priority", "systematic divergence", "break", trend, rank, coding-break, or overdispersion \
claim)?
   4. Would 中国安全科学学报 send it for review / accept its scope, and what would reviewers demand? \
Consider that this is a United States administrative accident-record analysis in a Chinese safety \
journal.
2. Verify CLOSURE of the two v1 P0 items:
   P0-1: do the numbers in lines L103/L225/L249 and the abstract add up (12-category chi-square \
7,506.763, 3 outcome-defined categories contributing 5,404.49 = 72.0%, restricted 9-category \
n=6,078 chi-square 379.955, df=8, V=0.2500), are 3 + 9 = 12 categories consistent with 8,377 and \
6,078, and does the text still rely on the 12-category Cramer's V anywhere as an empirical \
association strength? Is the restricted test a proper answer?
   P0-2: are the overdispersion, Bonferroni and year-exclusion numbers mutually consistent \
(residual deviance 24.846, df=10, p=0.0056; Bonferroni count p=0.0806, rate p=0.00221; excluding \
2019 102 records -> 2.542%, p=0.0142; excluding 2024 84 records -> 2.320%, p=0.0466; excluding \
both -> 1.932%, p=0.1062), is the corrected p-value consistent with 0.0101 x 8 = 0.0808 and \
0.000276 x 8 = 0.00221, and is the softened wording used consistently throughout (abstract, text, \
table notes, discussion, conclusions)? State explicitly for each P0: CLOSED or NOT CLOSED.
3. List remaining problems as P0 (must fix before submission; fatal to credibility or journal \
acceptance), P1 (should fix; material weakness), P2 (optional improvement), each item tight and \
concrete. If there is no P0, say so explicitly as "No P0".
4. Check the manuscript against its own reported evidence, including at least: abstract numbers vs \
text vs Tables 1-5; 8,377 = 2,648+1,816+1,678+839+454+385+222+137+98+41+39+20; top four 6,981 \
(83.34%); 5,877 (70.16%); 473; 385; the 100.02% rounding note; the restricted 9-category numbers; \
the mine-fire series 61,75,49,65,56,67,102,60,73,65,82,84 and its 2019/2024 points; the 2002->2003 \
and 2011->2012 breakpoint numbers; marked share 9.91% in 2013 and 2024; references first-appearance \
order and self-citation placement; abstract length (269 Chinese characters / 496 non-space \
characters vs about 400 target; English 307 words vs about 300) and the 7-8 page limit; whether \
"类别内无伤害占比差异明显 / clear variation" in the abstract and conclusions is still acceptable \
given the definitional 0% categories; whether the nine-category restricted test should also be \
reflected in the title, keywords or Table 1.
5. Do NOT invent literature or numbers. Quote short Chinese phrases where useful.
6. Finally give: Verdict = Accept / Minor revision / Major revision / Reject (before submission), \
and the top 3 concrete fixes (or state that no further mandatory fix is needed).

Keep the whole answer under 1400 words. Required structure:
## Answers to four gate questions
## P0 closure check (P0-1, P0-2)
## Problems (P0 / P1 / P2)
## Verdict
## Top 3 fixes

--- MANUSCRIPT (Chinese submission manuscript v3, 中国安全科学学报) ---
"""

ROLE_HEAD = {
    "deepseek": """ROLE ASSIGNMENT: You are the ADVERSARIAL re-reviewer. Attack the v3 manuscript \
wherever it is still weak: test whether the new restricted 9-category test is a post hoc patch or a \
valid design fix, whether the mine-fire softening is sufficient or leaves contradictory rate-trend \
claims, whether the remaining 12-category language still smuggles in the circular association, and \
whether a U.S. administrative record analysis with no China data and this abstract length belongs in \
中国安全科学学报. Be skeptical but fair; every objection must cite the manuscript text or numbers.\n\n""",
    "qwen": """ROLE ASSIGNMENT: You are an INDEPENDENT NEW-VENDOR reviewer (first time reviewing this \
manuscript). Give a fresh, balanced assessment of the v3 study's contribution, validity, and fit to \
中国安全科学学报. Independently verify the two former P0 items (the restricted nine-category test and \
the mine-fire overdispersion/Bonferroni/sensitivity treatment), whether any new P0 has been \
introduced by the revision, and whether the manuscript is ready for submission after typesetting.\n\n""",
    "zhipu": """ROLE ASSIGNMENT: You are the VERIFICATION reviewer. Your primary job is to audit internal \
arithmetic and coherence in v3, especially the newly added content: 12-category chi-square \
7,506.763 and the three outcome-defined categories' contribution 5,404.49 (72.0%), restricted \
nine-category n=6,078, chi-square 379.955, df=8, V=0.2500; mine-fire overdispersion residual \
deviance 24.846, df=10, p=0.0056; Bonferroni count p=0.0806 vs 0.0101, rate p=0.00221 vs 0.000276; \
year-exclusion 2.542%/2.320%/1.932%; 84,110 and 75,733 in the primary window; Table 1 note \
8,377=5,877+2,389+86+25; abstract vs text vs tables consistency; reference numbering and \
self-citations; journal requirements (abstract length, keywords 5-8, 10+ references, 7-8 pages). \
Report mismatches you can verify from the text; do not invent numbers.\n\n""",
}


def build():
    ms = open(MS, encoding="utf-8").read()
    sha = hashlib.sha256(open(MS, "rb").read()).hexdigest()
    print("manuscript chars", len(ms), "sha256", sha[:16])
    assert sha.startswith("0c9d47b48334fd70"), "unexpected manuscript sha256: " + sha
    assert "Manuscript_zh_v3" in MS
    for role, head in ROLE_HEAD.items():
        prompt = head + COMMON + ms
        out = os.path.join(OUT_DIR, "gateB_zh_%s_prompt_%s.txt" % (TAG, role))
        open(out, "w", encoding="utf-8", newline="\n").write(prompt)
        print(role, "prompt chars", len(prompt), "sha256", hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:16], "->", out)


if __name__ == "__main__":
    build()
