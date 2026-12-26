# -*- coding: utf-8 -*-
"""Build the Gate B adversarial review prompts (3 vendors, 3 roles) for the
Chinese submission manuscript v2 of round-016 candidate 2
(MSHA immediately reportable mine events, 12 categories, United States,
2000-2024 / primary window 2013-2024).
Target journal: 中国安全科学学报 (China Safety Science Journal)."""
import os

STAGE3 = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-MSHA法定立即报告"
MS = os.path.join(STAGE3, "Manuscript_zh_v2_中国安全科学学报.md")
OUT_DIR = STAGE3

COMMON = """You are a peer reviewer conducting a Gate B adversarial review for 中国安全科学学报 \
(China Safety Science Journal, ISSN 1003-3033; Chinese core journal: 北大中文核心, CSCD core, \
Ei Compendex, Scopus, 中国科技核心; Chinese-language journal with no JCR/中科院 quartile; scope covers \
safety science theory and methods, safety technology and engineering, public safety and emergency \
management, disaster prevention and occupational health including occupational hazard identification \
and risk assessment; publishes domestic and international safety research with no geographic \
restriction). The manuscript below is the Chinese submission manuscript v2 prepared for 中国安全科学学报 \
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
DAM, HOISTING, OFFSITE INJURY) = 35,403 records (13.34% of 265,442); unmarked = NO VALUE FOUND \
174,188 + NOT MARKED 55,851; coal 25,464 (71.93%) and metal/non-metal 9,939 (28.07%). DEGREE_INJURY_CD \
in the 35,403 marked records: 00 accident without injury 24,704 (69.78%); 01 death 1,151 (3.25%); 02 \
permanent total/partial disability 302; 03-07 and 10 = 9,031; 08 natural cause 142; 09 non-employee \
68; question mark 5. Injury definition 01-07 and 10 = 10,484 (29.61%); severe 01+02 = 1,453 (4.10%); \
fatal 01 = 1,151 (3.25%). Two coding/reporting breaks: 2002->2003 NOT MARKED 13,484->10,051 and NO \
VALUE FOUND 33->2,354 (marked 2,492->2,076, all accidents 16,009->14,481, marked share 15.57%->14.34%, \
SERIOUS INJURY 853->480), and 2011->2012 marked total 1,675->1,134 (-541; all accidents 11,038->10,036; \
marked share 15.17%->11.30%; ROOF FALL 804->456, coal 784->439, metal/non-metal 20->17; SERIOUS INJURY \
389->310, coal 225->163, metal 164->147; HOISTING 240->165; MINE FIRE 74->51). Administrative causes \
of either break not found in official rule documents; treated as unexplained definitional change; \
primary window restricted to 2013-2024 (NOT MARKED = 0 in 2013-2024), 2000-2024 used only as \
background and sensitivity. Work-hour denominator: MinesProdYearly all subunits all mine types \
ANNUAL_HRS, 2000-2024 total 12,245,091,081 h; primary window 5,451,046,635 h (coal 1,461,590,616; \
metal/non-metal 3,989,456,019). Event site and work-hour unit do not correspond exactly, so rate is a \
crude rate and annual change only. Methods: category composition (denominator = all primary-window \
marked events), within-category no-injury share (numerator 00), injury-record, severe and fatal \
shares with Wilson 95% CIs; category x non-injury 2x12 chi-square and Cramer's V with minimum \
expected count; category composition by mine type and category x mine-type chi-square; Poisson \
regression of annual counts on year and Poisson with log(annual hours) offset for rates (annual % \
change = exp(beta)-1, 95% CI, p), log-linear OLS as comparison; 8 categories with n>=100 and total \
tested for trend, 4 small categories (n<100) descriptive only; eight pre-specified sensitivity \
analyses S1-S8. Key primary-window results (2013-2024, 8,377 marked events, annual average 698.1, \
coal 5,001 59.70% vs metal/non-metal 3,376 40.30%): no-injury 5,877 (70.16%, 95% CI 69.17-71.13), \
injury records 2,389 (28.52%), severe 473 (5.65%), fatal 385 (4.60%), 08 natural cause 86, 09 \
non-employee 25, question marks 0. 12 categories: ROOF FALL 2,648 (31.61%; no-injury 99.13%, 2,625; \
annual 330->186), SERIOUS INJURY 1,816 (21.68%; no-injury 0.00%, injury records 1,725 94.99%, severe \
code 85 4.68%, deaths 0), HOISTING 1,678 (20.03%; 97.02%), MINE FIRE 839 (10.02%; 97.97%; annual \
61->84, +37.7%; coal 419 vs metal 420; deaths 0), ENTRAPMENT 454 (5.42%; 91.63%), DEATH 385 (4.60%; \
all death codes), GAS OF DUST IGNITION 222 (2.65%; 86.49%), INNUMDATION 137 (1.64%; 84.67%), OFFSITE \
INJURY 98 (1.17%; 0.00%), OUTBURST 41 (0.49%; 78.05%), EXPLOSIVES 39 (0.47%; 66.67%), IMPOUNDING DAM \
20 (0.24%; 100.00%). Top four categories = 6,981 (83.34%). Category x non-injury chi-square 7,506.763, \
df=11, p<0.001, Cramer's V=0.9466, minimum expected 5.969. Annual no-injury share 65.65% (2013) to \
73.19% (2018), 2020 70.68%, 2024 71.55%, no monotonic trend. Ratio of marked events to all injury \
records 0.110 in both 2013 and 2024, main-window OLS annual change +0.082% (-0.98 to 1.16, p=0.868); \
full period 0.165 (2000) to 0.110 (2024), OLS -2.613%/yr (-3.38 to -1.84, p=4.24e-07). Total events \
Poisson count -4.733%/yr (95% CI -5.327 to -4.135, p=4.2e-52), rate Poisson with hours offset \
-3.561% (-4.154 to -2.965, p=1.03e-30), OLS count -4.352% (95% CI -6.467 to -2.189, R2=0.6629), OLS \
rate -3.303% (R2=0.7053); event rate 0.376 (2013) to 0.262 (2024) per 200,000 h (-30.3%), counts \
949->594 (-37.4%). Injury-record count Poisson -5.250% (-6.355 to -4.131, p=2.18e-19), rate Poisson \
-4.070% (p=1.97e-12); severe 01+02 count Poisson -1.279% (-3.824 to 1.334, p=0.334); death count \
Poisson -0.944% (-3.770 to 1.965, p=0.521). Category trends (count Poisson / rate Poisson / OLS count): \
ROOF FALL -6.598% (-7.640 to -5.544, p=8.88e-33) / -5.398% (p=8.34e-23) / -5.991% (R2=0.682); SERIOUS \
INJURY -5.376% (p=9.03e-16) / -4.194% (p=2.58e-10) / -4.788% (R2=0.564); HOISTING -4.568% (p=5.40e-11) \
/ -3.399% (p=8.64e-07) / -4.392% (R2=0.540); MINE FIRE +2.613% (0.617 to 4.649, p=0.0101) / +3.659% \
(1.671 to 5.686, p=0.000276) / +2.660% (R2=0.227); DEATH -0.944% (p=0.521) / +0.165% (p=0.910) / \
-0.778% (R2=0.023); GAS OF DUST IGNITION -8.330% (-11.850 to -4.670, p=1.33e-05) / -7.105% \
(p=0.000183) / -7.301% (R2=0.398); ENTRAPMENT -5.773% (-8.282 to -3.196, p=1.57e-05) / -4.586% \
(p=0.000546) / -5.481% (R2=0.562); INNUMDATION -1.188% (p=0.629) / -0.074% (p=0.976) / -1.839% \
(R2=0.054). Small classes: OFFSITE INJURY 98 (7->7, 0.0%), OUTBURST 41 (7->2, -71.4%), EXPLOSIVES 39 \
(9->0, -100.0%), IMPOUNDING DAM 20 (2->0, -100.0%). Coal vs metal/non-metal: category x mine type \
chi-square 1,961.672, df=11, p<0.001, V=0.4839, min expected 8.06. Coal top five: ROOF FALL 2,460 \
(49.19%), HOISTING 892 (17.84%), SERIOUS INJURY 666 (13.32%), MINE FIRE 419 (8.38%), ENTRAPMENT 157 \
(3.14%); metal top five: SERIOUS INJURY 1,150 (34.06%), HOISTING 786 (23.28%), MINE FIRE 420 \
(12.44%), ENTRAPMENT 297 (8.80%), DEATH 245 (7.26%). Coal share of ROOF FALL 92.90%; metal share of \
DEATH 63.64%. Marked vs unmarked coal share: full period 71.93% vs 43.29%, primary window 59.70% vs \
39.34%. Primary-window rates: coal 0.688->0.637 (rate Poisson -1.327%/yr, 95% CI -2.103 to -0.544, \
p=0.000923); metal 0.200->0.155 (-1.820%, -2.772 to -0.859, p=0.000219). Full period coal 2.542->0.637 \
(-7.013%/yr), metal 0.418->0.155 (-4.318%/yr). Full period: marked 2,788 (2000)->594 (2024) = -78.7%, \
rate 1.043->0.262, OLS count -7.472% (95% CI -8.353 to -6.582, R2=0.9246, p=2.11e-14), Poisson count \
-7.316%, rate Poisson -6.534%/yr; excluding 2020 OLS -7.377%, rate Poisson -6.502%; all injury \
records 16,901->5,414 (-4.982%/yr, R2=0.959, p=1.89e-17). Full-period vs primary-window Poisson count \
trends point in opposite directions only for ENTRAPMENT (+2.540%/yr, p=4.97e-07 vs -5.773%/yr). \
Sensitivities: S1 exclude 2020 n=7,821 count -4.545%, rate -3.487%; S2 2013-2023 n=7,783 -5.269%, \
-3.808%; S3 2005-2024 n=23,079 -8.480%, -7.149%; S4a coal n=5,001 rate -1.327%, S4b metal n=3,376 rate \
-1.820%; S5 broad severe 01-04 1,759 (21.0%, 95% CI 20.14-21.88); S6 full period excluding 5 question \
marks n=35,398 no-injury 69.79%, injury 29.62%; S7 exclude 3 small categories n=8,277 count -4.632%, \
rate -3.462%, after exclusion ROOF FALL 31.99%, SERIOUS INJURY 21.94%, HOISTING 20.27%; S8 marked share \
of all accidents 2013 and 2024 both 9.91%, range 9.22-10.88%, OLS +0.163% (-0.83 to 1.16, p=0.723). \
All deterministic Python 3.14; analysis plan pre-locked in the stage 2 directory; eight sensitivity \
analyses pre-specified.

MANUSCRIPT METADATA: 306 lines, 45,164 bytes, title 美国矿山法定立即报告事件的类别构成与无伤害占比 \
(23 Chinese characters), English title "Category composition and non-injury share of immediately \
reportable mine events in the United States, 2013-2024", Chinese abstract 423 non-space characters \
including 236 Chinese characters with 【目的】【方法】【结果】【结论】, English abstract 291 words with \
Purpose/Methods/Results/Conclusion, 6 Chinese and English keywords (first Chinese keyword 安全工程, \
first English keyword Safety engineering), 5 main tables (Table 1 category composition and injury \
outcomes 12 categories + total; Table 2 annual series 2013-2024; Table 3 Panel A 8 categories + total \
trends, Panel B 4 small categories; Table 4 coal vs metal/non-metal stratification; Table 5 \
sensitivity S1-S8), 3 figures with Chinese and English captions (Figure 1 annual composition and \
category counts; Figure 2 no-injury shares for 12 categories and annual no-injury share; Figure 3 \
event rate, marked share and mine-fire series), 15 references in first-appearance order 1-15 all \
cited, with 3 journal self-citations [8] 付恩三等 2022, [9] 李敏等 2023, [15] 张国玮等 2026, reference \
[1] the MSHA public data source, [2] 30 CFR Part 50, [14] the STROBE statement. Authors: Weihua Yang \
(first, ORCID 0000-0002-2849-2786) and Chengxuan Wang (second, corresponding, ORCID \
0009-0002-9609-2968), School of Safety Engineering, China University of Mining and Technology. \
Declarations six items complete (ethics: public aggregate data, no approval needed; data and code \
availability: "derived data tables, analysis scripts and result files are provided with the \
submission as supplementary material" - no public repository URL yet; competing interests none; \
funding none; author contributions; AI-use disclosure). Gate evidence so far: Numbers_traceability.md \
with 66 assertions PASS 66 FAIL 0 for v2 (v1 had 1 FAIL: the breakpoint year wording in 3.2, fixed \
in v2), auditing Table 1-5 cells, abstract numbers, figure source CSV rows (156/24/24) and captions; \
STROBE checklist 34 subitems: 31 applicable, 30 Reported (96.77%), 1 Partial (13c no flow diagram, \
text gives stepwise counts), 3 N/A (6b, 12d, 14c with reasons); writing_check pass (0 dashes/ \
semicolons/ellipsis); gate_text FAIL 0 / WARN 0; writing-gate PASS (AI rate 49.0 low, 2 defensive \
hits non-blocking); paper_quality_gate 92/100 FAIL with the single FAIL being this Gate B review \
report not yet generated; innovation self-assessment 34/40; figures verified 600 dpi PNG + TIFF with \
source CSV and captions matching the manuscript; observations already recorded: Table 1 twelve \
category shares round to 100.02% (total row 100.00 by definition), Chinese abstract 236 Chinese \
characters / 423 non-space characters, English abstract 291 words. NOT YET DONE for this candidate \
and planned as immediate next steps: Gate B (this review), revision to v3 after Gate B, public \
repository URL, double-column Word/PDF typesetting and author information page for 中国安全科学学报 \
(7-8 pages limit), Gate A page-by-page visual check, Gate C mechanical check, copyright transfer \
agreement signatures, submission.

INSTRUCTIONS:
1. Answer the FOUR gate questions explicitly, each in 2-4 sentences:
   1. Contribution in one sentence: is it supported by the evidence actually shown?
   2. How much stronger is it than the simplest reasonable benchmark (e.g., a plain table of the \
raw MSHA accident counts by immediately reportable category, or the raw annual time series that the \
manuscript itself reports), and does the main analysis contain the appropriate comparison?
   3. Do the conclusions exceed what the evidence supports (especially any causal, policy, "first", \
"prevention priority", "systematic divergence", "break", trend, rank, or coding-break claim)?
   4. Would 中国安全科学学报 send it for review / accept its scope, and what would reviewers demand? \
Consider that this is a United States administrative accident-record analysis in a Chinese safety \
journal, with no China data except three journal self-citations.
2. List problems as P0 (must fix before submission; fatal to credibility or journal acceptance), \
P1 (should fix; material weakness), P2 (optional improvement), each item tight and concrete. If \
there is no P0, say so explicitly.
3. Check the manuscript against its own reported evidence: abstract numbers vs text vs Tables 1-5; \
category counts and sums (8,377 = 2,648+1,816+1,678+839+454+385+222+137+98+41+39+20; top four 6,981 = \
83.34%; no-injury 5,877 = 70.16% and its CI; severe 473; fatal 385); Table 1 twelve category shares \
rounding to 100.02%; no-injury shares and Wilson CIs where checkable; chi-square df and values; \
Cramer's V; Poisson and OLS annual changes with CIs; percentage changes (949->594 = -37.4%; 0.376->\
0.262 = -30.3%; 61->84 = +37.7%; 2,788->594 = -78.7%); 2020 vs adjacent years; sensitivity scenario \
counts and shares (S1-S8, e.g. S1 n=7,821 = 8,377-556); marked share of all accidents; the 2002->2003 \
and 2011->2012 breakpoint numbers; whether "2013-2024 NOT MARKED all 0" is consistent with the \
statement that rates/marked share are 9.22-10.88% in 2013-2024; references 1-15 first-appearance \
order and self-citation placement; whether 15 references satisfy the journal's 10+ requirement; \
author arrangement per journal rule; whether the missing public repository URL, the abstract length \
(236 Chinese characters / 423 non-space characters vs ~400 target; English 291 words) and the 7-8 \
page limit are acceptance risks.
4. Do NOT invent literature or numbers. Quote short Chinese phrases where useful.
5. Finally give: Verdict = Accept / Minor revision / Major revision / Reject (before submission), \
and the top 3 concrete fixes (or state that no further mandatory fix is needed).

Keep the whole answer under 1400 words. Required structure:
## Answers to four gate questions
## Problems (P0 / P1 / P2)
## Verdict
## Top 3 fixes

--- MANUSCRIPT (Chinese submission manuscript v2, 中国安全科学学报) ---
"""

ROLE_HEAD = {
    "deepseek": """ROLE ASSIGNMENT: You are the ADVERSARIAL reviewer. Your primary job is to attack the manuscript: \
try to refute its main claims, question the data and definitions (self-reported administrative \
records, IMMED_NOTIFY_CD coding, DEGREE_INJURY_CD definitions, the 2002->2003 and 2011->2012 coding \
breaks and the 2013-2024 window choice, the absence of a site-level work-hour denominator, the ratio \
of marked events to all injury records, multiple testing, the Cramer's V=0.9466 and its interpretation, \
the mine-fire trend based on 12 points, small category counts), identify fatal flaws and overclaims, \
and test whether it deserves publication in 中国安全科学学报. Be skeptical but fair; every objection \
must cite the manuscript text or numbers.\n\n""",
    "zhipu": """ROLE ASSIGNMENT: You are the VERIFICATION reviewer. Your primary job is to audit internal coherence: \
check abstract numbers against text and Tables 1-5, category counts and sums, no-injury shares and \
Wilson CIs, chi-square and Cramer's V, Poisson and log-linear trend estimates with CIs, percentage \
changes, sensitivity scenario arithmetic (S1-S8), sample/count consistency (35,403, 8,377, 5,877, \
2,389, 473, 385; 5,001 + 3,376; 24,704 + 10,484 + 1,453 + 1,151 etc.), reference numbering and \
self-citations, and whether the journal's requirements (abstract length, keywords 5-8, 10+ \
references, 7-8 pages) are met. Report any mismatch you can verify from the text; do not invent \
numbers.\n\n""",
    "kimi": """ROLE ASSIGNMENT: You are an INDEPENDENT third-vendor reviewer. Give a fresh, balanced assessment of \
the study's contribution, validity, and fit to 中国安全科学学报, focusing on whether treating the \
IMMED_NOTIFY 12-category flag as a separate event definition, quantifying the ~70% no-injury share \
and the category differentiation (Cramer's V=0.9466), detecting the 2002->2003 and 2011->2012 \
coding/reporting breaks and restricting the primary window, and the coal vs metal/non-metal profiles \
are a genuine, non-trivial addition over the raw MSHA accident tables, and whether the study meets \
the journal's scope and quality expectations.\n\n""",
}


def build():
    ms = open(MS, encoding="utf-8").read()
    for role, head in ROLE_HEAD.items():
        prompt = head + COMMON + ms
        out = os.path.join(OUT_DIR, "gateB_zh_v1_prompt_%s.txt" % role)
        open(out, "w", encoding="utf-8").write(prompt)
        print(role, "prompt chars", len(prompt), "->", out)
    print("manuscript chars", len(ms))


if __name__ == "__main__":
    build()
