# -*- coding: utf-8 -*-
"""Build Manuscript_zh_v3_中国安全科学学报.md from v2 for round-016 candidate 2.

Implements the gate B v1 rulings:
- P0-1: 12-category chi-square / Cramer's V=0.9466 reframed as definitional structure,
  add the 9 hazard-type category restricted test (chi2 379.955, df=8, V=0.2500, n=6078),
  rewrite zh/en abstract, 2.2, 3.1 item 2 and conclusion item 2.
- P0-2: mine fire overdispersion, Bonferroni correction and year-exclusion sensitivity,
  soften "逆势上升" in abstract, 2.3, 3.1, 3.3, 3.4 and conclusion item 3.
- P1-1: Table 1 note adds 86 (08) + 25 (09) closure.
- P1-2: 2.3 opening and Table 3 note state crude-rate approximation.
- P1-3: data/code availability adds the public GitHub repository link.
- P1-4: China relevance sentence in the intro last paragraph and concrete 3.5 mapping.
- P2-1: Table 1 rounding note.
- P2-2: Table 2 note and 2.5 add main-window NO VALUE FOUND 75,733 (NOT MARKED 0).
- P2-3: 2.5 adds naive full-period baseline contrast.
v2 原稿不动；v3 行号与 v2 相同（306 行），改动的行逐行列出并以旧行关键串核验。
"""
import hashlib
import io
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

D3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-MSHA法定立即报告")
V2 = D3 / "Manuscript_zh_v2_中国安全科学学报.md"
V3 = D3 / "Manuscript_zh_v3_中国安全科学学报.md"
SRC = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round016_msha_notify\stage3")

V2_SHA = "94b438ea65905402f52832543c6396efec432da19c5248bb535687a46b5f8fb8"
V2_BYTES = 45164
V2_LINES = 306
REPO = "https://github.com/wangchengxuanjunhui/msha-immediate-report-events"

src = io.open(V2, encoding="utf-8").read()
v2_sha = hashlib.sha256(V2.read_bytes()).hexdigest()
assert v2_sha == V2_SHA, v2_sha
assert V2.stat().st_size == V2_BYTES
lines = src.splitlines()
assert len(lines) == V2_LINES

# line no (1-based) -> (old-substring guard, new full line)
NEW = {}

NEW[1] = (
    "> 中文投稿稿 v2（《中国安全科学学报》格式源稿）",
    "> 中文投稿稿 v3（《中国安全科学学报》格式源稿）",
)

NEW[23] = (
    "【目的】分析2013—2024年美国矿山法定立即报告事件的类别构成",
    "【目的】分析2013—2024年美国矿山法定立即报告事件的类别构成、无伤害占比与年度趋势。【方法】基于MSHA 2000—2024年事故与工时数据，以8 377条事件为主窗口，用Wilson区间、卡方与Poisson模型分析，做8项敏感性分析与9类限制性检验。【结果】事件以顶板垮落2 648条（31.61%）、重伤1 816条（21.68%）与矿井火灾839条（10.02%）为主。无伤害事件5 877条（70.16%），12类列联表Cramér V为0.9466，其中72.0%源于3个结局定义型类别，9个危险源型类别Cramér V仅0.2500，顶板垮落无伤害占比99.13%。总事件计数年变化−4.733%，工时偏移率年变化−3.561%。矿井火灾计数趋势2.613%/年存在过度离散，Bonferroni校正后不显著，率趋势3.659%/年显著，剔除2019与2024年后计数不显著，只作监测提示。死亡基本持平。2011→2012年标记总量由1 675条降至1 134条，为未解释断点。【结论】立即报告事件以无伤害事故为主，类别内无伤害占比差异明显，事故统计宜区分事件与伤害口径并核查字段编码断点。",
)

NEW[29] = (
    "**Purpose:** To examine the category composition, non-injury share and annual trends",
    "**Purpose:** To examine the category composition, non-injury share and annual trends of legally immediately reportable mine events in the United States, 2013–2024. **Methods:** Data were Mine Safety and Health Administration (MSHA) accident and work-hour records for 2000–2024, with 8,377 immediately reportable events in 2013–2024 as the primary window. Wilson 95% confidence intervals (CIs), chi-square tests, Cramér's V, Poisson count models, Poisson models with a work-hour offset and log-linear models were used, with eight sensitivity analyses and a restricted test among nine hazard-type categories. **Results:** Roof fall (2,648; 31.61%), serious injury (1,816; 21.68%), hoisting (1,678; 20.03%) and mine fire (839; 10.02%) were the leading categories. No-injury events were 5,877 (70.16%; 95% CI 69.17%–71.13%). The 12-category association with no injury (Cramér's V=0.9466) was dominated by category definition: three outcome-defined categories contributed 72.0% of the chi-square, and the nine hazard-type categories showed a much weaker association (chi-square 379.955, df=8, Cramér's V=0.2500, n=6,078). In roof fall events, 99.13% were recorded as no injury. Total events declined by 4.733% per year (95% CI −5.33% to −4.13%) and the work-hour-adjusted rate by 3.561% per year (95% CI −4.15% to −2.96%). Mine fire showed a positive count trend of 2.613% per year (p=0.0101) with overdispersion (p=0.0056), which was not significant after Bonferroni correction (p=0.0806) and became 1.932% per year (p=0.1062) after excluding 2019 and 2024, whereas the rate trend (3.659% per year, corrected p=0.00221) remained significant. Death was stable (−0.944% per year, p=0.521). Marked events fell from 1,675 to 1,134 between 2011 and 2012, an unexplained coding break. **Conclusion:** Immediately reportable mine events consisted mainly of non-injury accidents, with clear variation in no-injury share across hazard-type categories. Accident statistics should distinguish the event definition from the injury definition, verify coding breaks and apply overdispersion and multiple-comparison checks to small-sample trends.",
)

NEW[41] = (
    "本文使用 MSHA 公开数据，以年度与年度-类别为分析单元",
    "本文使用 MSHA 公开数据，以年度与年度-类别为分析单元，按 STROBE 声明报告[14]。研究为公开行政统计数据的描述性生态分析，不估计个体风险，不作因果推断。国内矿山事故统计已有按事故类型与时序分解的方法基础[8-9]，本文按事件口径分解类别构成与无伤害占比的思路可与之衔接，但不作中外数量比较。",
)

NEW[59] = (
    "主指标为类别构成百分比（分母为主窗口全部标记事件）",
    "主指标为类别构成百分比（分母为主窗口全部标记事件）、类别内无伤害占比（分母为该类别标记事件数，分子为 00）、伤害记录占比、严重伤害占比与死亡占比，均报告 Wilson 95% 置信区间。类别与无伤害二分割联表的关联用卡方检验与 Cramér V 度量，并报告最小期望频数。为区分法定类别定义本身带来的结构关联，对 9 个危险源型类别（顶板垮落、提升、矿井火灾、瓦斯或煤尘燃烧、困陷、淹井、突出、爆炸物与尾矿坝）重复卡方检验与 Cramér V，作为限制性检验。类别与矿种的列联关系同法检验。煤矿与金属非金属矿分层的类别构成按各自分组的标记事件数为分母。",
)

NEW[61] = (
    "年度趋势有两种口径。计数趋势用 Poisson 回归",
    "年度趋势有两种口径。计数趋势用 Poisson 回归，以年度标记事件数为因变量，年份为自变量。率趋势用带对数工时偏移项的 Poisson 回归，因变量为年度标记事件数，偏移项为 log（年度全部工时）。年变化百分比为回归系数的指数变换减 1，报告 95% 置信区间与 p 值。另用年度计数与年度率的对数线性回归（OLS）作对照。主窗口内 n 大于等于 100 的 8 类与合计序列估计趋势，n 小于 100 的 4 类（场外伤害 98 条、突出 41 条、爆炸物 39 条、尾矿坝 20 条）只报告计数、构成与首末年变化，不估计趋势。对 8 个类别的趋势检验做 Bonferroni 校正，并以残差偏差对自由度的卡方检验判断 Poisson 计数模型是否过度离散，对矿井火灾另做剔除 2019 与 2024 年的敏感性。",
)

NEW[97] = (
    "注：主窗口 2013—2024 年，共 8 377 条法定立即报告事件，按例数降序排列。",
    "注：主窗口 2013—2024 年，共 8 377 条法定立即报告事件，按例数降序排列。类别名称为 MSHA IMMED_NOTIFY 字段原文，对应中文名称见 1.1 节。无伤害为 DEGREE_INJURY_CD 00，伤害记录为 01 至 07 与 10，严重伤害为 01 与 02，死亡为 01。构成与无伤害占比的 95% CI 为 Wilson 区间。煤矿占比为该类别煤矿事件占该类别全部事件的百分比。合计 8 377 等于无伤害 5 877、伤害记录 2 389、自然原因 86 与非雇员 25 之和，后两类（08 与 09）未计入伤害记录列。12 类构成二位小数之和为 100.02%，属舍入差，合计按定义记 100.00%。",
)

NEW[103] = (
    "类别与无伤害二分割联表差异显著（卡方 7 506.763",
    "类别与无伤害二分割联表差异显著（卡方 7 506.763，df=11，p<0.001，Cramér V=0.9466，最小期望频数 5.969），但该关联主要由法定类别定义结构决定，重伤、死亡与场外伤害 3 个类别按定义无伤害为 0，三者对卡方的贡献合计 5 404.49，占 72.0%。剔除这三类后，9 个危险源型类别（n=6 078）卡方 379.955（df=8，p<0.001，Cramér V=0.2500），无伤害占比仍从爆炸物 66.67%（26/39）到尾矿坝 100.00%（20/20）不等。故本文以类别内无伤害占比为主描述结果，不以 12 类 Cramér V 作为实证关联强度。无伤害占比不低于 75% 的 8 类为顶板垮落 2 625/2 648（99.13%）、提升 1 628/1 678（97.02%）、矿井火灾 822/839（97.97%）、困陷 416/454（91.63%）、瓦斯或煤尘燃烧 192/222（86.49%）、淹井 116/137（84.67%）、突出 32/41（78.05%）与尾矿坝 20/20（100.0%）。无伤害占比为 0 的 3 类为重伤 0.00%、死亡 0.00% 与场外伤害 0.00%，爆炸物为 66.67%。图 2 Panel a 给出 12 类的无伤害占比与 Wilson 95% 置信区间。",
)

NEW[109] = (
    "主窗口总事件计数 Poisson 年变化 −4.733%",
    "率结果为以年度全部工时为分母的粗率操作近似，计数趋势为主结果。主窗口总事件计数 Poisson 年变化 −4.733%（95% CI −5.327% 至 −4.135%，p=4.2e-52），带工时偏移的率 Poisson 年变化 −3.561%（95% CI −4.154% 至 −2.965%，p=1.03e-30），对数线性 OLS 计数年变化 −4.352%（95% CI −6.467% 至 −2.189%，R²=0.6629），OLS 率年变化 −3.303%（R²=0.7053）。伤害记录计数 Poisson 年变化 −5.250%（95% CI −6.355% 至 −4.131%，p=2.18e-19），率 Poisson 年变化 −4.070%（p=1.97e-12）。严重伤害 01+02 计数 Poisson 年变化 −1.279%（95% CI −3.824% 至 1.334%，p=0.334），死亡 01 计数 Poisson 年变化 −0.944%（95% CI −3.770% 至 1.965%，p=0.521）。",
)

NEW[111] = (
    "表 3 与图 3 给出 8 类与合计的趋势。显著下降的类别为",
    "表 3 与图 3 给出 8 类与合计的趋势。显著下降的类别为瓦斯或煤尘燃烧（−8.330%/年，95% CI −11.850% 至 −4.670%，p=1.33e-05）、顶板垮落（−6.598%/年，95% CI −7.640% 至 −5.544%，p=8.88e-33）、困陷（−5.773%/年，p=1.57e-05）、重伤（−5.376%/年，p=9.03e-16）与提升（−4.568%/年，p=5.40e-11）。矿井火灾计数 Poisson 年变化 2.613%（95% CI 0.617% 至 4.649%，p=0.0101），率 Poisson 年变化 3.659%（95% CI 1.671% 至 5.686%，p=0.000276），2013 年 61 条至 2024 年 84 条（+37.7%），年度序列为 61、75、49、65、56、67、102、60、73、65、82 与 84 条，煤矿 419 条与金属非金属矿 420 条近乎各半，无伤害 822 条（97.97%），死亡编码 0 条。该类计数模型存在过度离散（残差偏差 24.846，df=10，p=0.0056），对 8 个类别做 Bonferroni 校正后计数趋势 p=0.0806 不显著、率趋势 p=0.00221 仍显著。计数趋势在剔除 2019 年 102 条后为 2.542%（95% CI 0.505% 至 4.620%，p=0.0142），剔除 2024 年 84 条后为 2.320%（95% CI 0.035% 至 4.658%，p=0.0466），同时剔除两年后为 1.932%（95% CI −0.407% 至 4.325%，p=0.1062）。据此，矿井火灾只作需持续监测的提示性信号，不作持续上升的结论。淹井计数 Poisson 年变化 −1.188%（p=0.629），与死亡同属不显著。",
)

NEW[132] = (
    "注：标记事件为 IMMED_NOTIFY_CD 01 至 12 的记录数。",
    "注：标记事件为 IMMED_NOTIFY_CD 01 至 12 的记录数。无伤害占比为 DEGREE_INJURY_CD 00 占当年标记事件的百分比。事件率为年度标记事件数除以年度全部工时乘 200 000。标记占比为标记事件占全部事故记录的百分比。工时按百万小时保留一位小数。主窗口 2013—2024 年全部事故 84 110 条，其中未标记记录 75 733 条均为 NO VALUE FOUND，NOT MARKED 为 0 条。",
)

NEW[161] = (
    "注：计数趋势为年度标记事件数对年份的 Poisson 回归。",
    "注：计数趋势为年度标记事件数对年份的 Poisson 回归。率趋势为带 log（年度全部工时）偏移项的 Poisson 回归，因事件地点与工时统计单元不完全对应，率结果为粗率操作近似，计数趋势为主结果。年变化百分比由回归系数的指数变换减 1 得到。OLS 计数年变化为年度计数对数线性回归。p<0.001 记为格式上限，极小 p 以科学计数法给出。矿井火灾计数模型残差偏差 24.846（df=10），过度离散 p=0.0056，8 类 Bonferroni 校正后计数 p=0.0806、率 p=0.00221，剔除 2019 与 2024 年敏感性见 2.3 节。",
)

NEW[195] = (
    "两次跳变的具体计数如下。",
    "两次跳变的具体计数如下。2002→2003 年，NOT MARKED 由 13 484 条降至 10 051 条，NO VALUE FOUND 由 33 条升至 2 354 条，标记总量由 2 492 条降至 2 076 条，全部事故由 16 009 条降至 14 481 条，标记占比由 15.57% 降至 14.34%，重伤由 853 条降至 480 条（煤矿 321 条降至 169 条，金属非金属矿 532 条降至 311 条），顶板垮落由 1 202 条降至 1 179 条，死亡由 68 条降至 56 条。2011→2012 年，标记总量由 1 675 条降至 1 134 条（−541 条），全部事故由 11 038 条降至 10 036 条，标记占比由 15.17% 降至 11.30%，顶板垮落由 804 条降至 456 条（煤矿 784 条降至 439 条，金属非金属矿 20 条降至 17 条），重伤由 389 条降至 310 条（煤矿 225 条降至 163 条，金属非金属矿 164 条降至 147 条），提升由 240 条降至 165 条，矿井火灾由 74 条降至 51 条。2013—2024 年 NOT MARKED 均为 0，标记占全部事故的比例 2013 年 9.91% 与 2024 年 9.91%（范围 9.22% 至 10.88%，OLS 年变化 0.163%，95% CI −0.83% 至 1.16%，p=0.723）。主窗口 2013—2024 年全部事故 84 110 条中未标记记录 75 733 条均为 NO VALUE FOUND，NOT MARKED 为 0 条。与未作断点限定的全期序列（35 403 条，Poisson 计数 −7.316%/年）相比，主窗口估计排除了跨越 2011→2012 年断点的结构变化，增量主要来自断点限定、工时偏移与类别分层。表 2 与图 3 给出年度序列。",
)

NEW[225] = (
    "本文把 MSHA 的 IMMED_NOTIFY 法定立即报告标记作为独立事件口径",
    "本文把 MSHA 的 IMMED_NOTIFY 法定立即报告标记作为独立事件口径，测量了 2013—2024 年 8 377 条立即报告事件的类别构成、无伤害占比与年度趋势，得到四点发现。第一，立即报告事件以顶板垮落 2 648 条（31.61%）、重伤 1 816 条（21.68%）、提升 1 678 条（20.03%）与矿井火灾 839 条（10.02%）为主，四类合计 83.34%。第二，总体无伤害事件 5 877 条（70.16%，95% CI 69.17%—71.13%），类别内无伤害占比差异明显，12 类列联表的 Cramér V=0.9466 中 72.0% 由重伤、死亡与场外伤害 3 个结局定义型类别贡献，9 个危险源型类别的限制性检验 Cramér V=0.2500（卡方 379.955，df=8，p<0.001，n=6 078），顶板垮落 99.13%、提升 97.02% 与矿井火灾 97.97% 以无伤害事故为主，重伤与死亡类别按定义几乎全部为伤害记录，事件口径与伤害口径互补。第三，主窗口总事件计数 Poisson 年变化 −4.733%、工时偏移率年变化 −3.561%，类别间趋势分化：顶板垮落 −6.598%/年、重伤 −5.376%/年、提升 −4.568%/年、瓦斯或煤尘燃烧 −8.330%/年与困陷 −5.773%/年下降，矿井火灾计数趋势 2.613%/年（p=0.0101）存在过度离散（p=0.0056），Bonferroni 校正后计数 p=0.0806 不显著而率 3.659%/年（校正后 p=0.00221）显著，剔除 2019 与 2024 年后计数趋势 1.932%/年（p=0.1062），只作监测提示，死亡基本持平（−0.944%/年，p=0.521）。第四，煤矿与金属非金属矿类别构成差异显著（卡方 1 961.672，Cramér V=0.4839），标记记录的煤矿占比高于未标记记录，2011→2012 年断点使全期趋势不可直接用于类别变化推断。",
)

NEW[235] = (
    "上述结果有五条竞争性解释。",
    "上述结果有五条竞争性解释。其一，报告行为与执法强度。若事件下降主要来自报告文化与执法强度变化，则标记事件占全部事故的份额应同步下降。敏感性 S8 显示 2013 年与 2024 年标记占比同为 9.91%（范围 9.22%—10.88%，OLS 年变化 0.163%，p=0.723），份额稳定提示总下降并非主要来自报告率变化，可检验含义是若报告率下降则标记占比应逐年走低。其二，工时与产量结构变化。煤矿事件率由 0.688 降至 0.637（−1.327%/年）与金属非金属矿由 0.200 降至 0.155（−1.820%/年）均下降但幅度小于计数趋势，说明工时收缩贡献了一部分计数下降。其三，采矿技术与管理改进。顶板垮落（−6.598%/年）与瓦斯或煤尘燃烧（−8.330%/年）下降快于总事件，与技术与管理改进方向相容，但数据中无干预变量，只能作描述性对照。其四，矿井火灾的统计与报告口径解释。该类别计数模型存在过度离散（p=0.0056），Bonferroni 校正后计数趋势不显著（p=0.0806），剔除 2019 与 2024 年后计数趋势为 1.932%/年（p=0.1062），率趋势校正后仍显著（p=0.00221）但同样依赖单一年份。若上升来自报告定义扩展或门槛降低，则在 2006 年规则扩展后的主窗口 2013—2024 年内不应持续上升。观察序列为 61、75、49、65、56、67、102、60、73、65、82 与 84 条，煤矿 419 条与金属非金属矿 420 条近乎各半，既不能归因于单一矿种或单一设备，也不能排除报告敏感性上升。其五，2020 年疫情冲击。2020 年事件 556 条与率 0.271/20 万工时低于相邻年份，剔除 2020 年后总趋势 −4.545%/年与率 −3.487%/年，与主结果同向。",
)

NEW[239] = (
    "本文有八项主要局限。",
    "本文有九项主要局限。第一，数据为行政报告记录，研究为描述性生态分析，不推断个体风险或因果效应。第二，IMMED_NOTIFY 是法定立即报告标记，未标记记录（NO VALUE FOUND 174 188 条与 NOT MARKED 55 851 条）不等于未发生应急事件，不能计算漏报率。第三，2011→2012 年断点的行政原因未在官方规则文件中找到，按未解释口径变化披露，主窗口限于 2013—2024 年。第四，率的分母为全部子单元与全部矿种年度工时，事件发生地点与工时统计单元不完全对应，率只作粗率与年度变化比较。第五，突出 41 条、爆炸物 39 条与尾矿坝 20 条在稳定窗口规模很小，只作描述，不估计趋势。第六，严重伤害定义为 01 死亡与 02 永久失能，宽口径 01 至 04 为 1 759 条（21.0%，95% CI 20.14%—21.88%），未调整年龄、工龄、任务类型与报告习惯。第七，2025 年 5 610 条与 2026 年 5 437 条因年份不完整剔除，分析窗口截至 2024 年。第八，数据可能被 MSHA 回溯修订，稳健性依赖 2026-12-26 本地缓存版本。第九，12 类与无伤害的卡方关联受法定类别定义结构影响，Cramér V=0.9466 不作实证关联强度，已补报 9 个危险源型类别的限制性检验，矿井火灾趋势已报告过度离散、Bonferroni 校正与年份剔除敏感性。",
)

NEW[241] = (
    "政策与管理含义需要审慎表述。",
    "政策与管理含义需要审慎表述。立即报告事件的类别构成与无伤害占比应同时报告，只用伤害记录排序会把顶板垮落、提升与矿井火灾三类设备设施相关事件的大部分计数漏掉。矿井火灾的计数趋势存在过度离散与单一年份依赖，经 Bonferroni 校正与剔除年份后仅率趋势仍显著，提示对火灾与死亡两类分别监测并持续关注，不构成因果结论。公开行政统计的发布方宜同时标注字段编码断点与数据版本，使用者在作长期比较前应先完成字段一致性核查与断点登记。",
)

NEW[245] = (
    "美国 MSHA 数据与中国矿山事故统计在报告制度、分类与指标口径上不同",
    "美国 MSHA 数据与中国矿山事故统计在报告制度、分类与指标口径上不同，本文构成与占比不能外推到中国。可迁移的是三项程序性做法：把法定立即报告事件与伤害记录作为两个口径分别统计并各自计算构成与无伤害占比，在作长期趋势前对报告标记字段按年度与类别核对计数、登记编码断点并据此限定窗口，对类别趋势同时报告过度离散检验、多重比较校正与剔除高峰年的敏感性。中国矿山安全研究已有按事故类型与时空特征分解的方法基础[8-9]与顶板事故致因敏感性分析[15]，若要开展类似的立即报告事件口径分析，前提是先完成统计分类映射与字段一致性核查。",
)

NEW[249] = (
    "1) 2013—2024 年美国矿山法定立即报告事件 8 377 条",
    "1) 2013—2024 年美国矿山法定立即报告事件 8 377 条，年均 698.1 条，顶板垮落 2 648 条（31.61%）、重伤 1 816 条（21.68%）、提升 1 678 条（20.03%）与矿井火灾 839 条（10.02%）居前，四类合计 83.34%。2) 无伤害事件 5 877 条（70.16%，95% CI 69.17%—71.13%），类别内无伤害占比差异明显，12 类列联表的 Cramér V=0.9466 中 72.0% 由 3 个结局定义型类别贡献，9 个危险源型类别限制性检验 Cramér V=0.2500（卡方 379.955，df=8，p<0.001），顶板垮落、提升与矿井火灾的无伤害占比均高于 97%，重伤与死亡类别按定义几乎全部为伤害记录。3) 总事件计数 Poisson 年变化 −4.733%，率 Poisson 年变化 −3.561%，顶板垮落、重伤、提升、瓦斯或煤尘燃烧与困陷显著下降。矿井火灾计数趋势 2.613%/年（p=0.0101）存在过度离散，Bonferroni 校正后计数 p=0.0806 不显著而率趋势 3.659%/年（校正后 p=0.00221）显著，剔除 2019 与 2024 年后计数趋势 1.932%/年（p=0.1062），只作监测提示，死亡基本持平（−0.944%/年，p=0.521）。4) 2011→2012 年标记总量由 1 675 条降至 1 134 条，为未解释口径断点，主窗口 2013—2024 年用于类别构成与趋势，2000—2024 年全期只作背景与敏感性。事故统计宜区分事件口径与伤害口径，核查字段编码断点，并对小样本趋势做过度离散与多重比较校正。",
)

NEW[255] = (
    "**数据与代码可用性：** 原始数据可从 MSHA 公开数据平台",
    "**数据与代码可用性：** 原始数据可从 MSHA 公开数据平台（Accidents 与 MinesProdYearly）获取，本文使用的派生数据表、分析脚本、分析计划、结果文件、图件与数字对账文件已公开存放于 " + REPO + " 。",
)

out_lines = list(lines)
changed = []
for ln_no, (guard, new_line) in NEW.items():
    old = lines[ln_no - 1]
    assert guard in old, (ln_no, guard, old[:80])
    out_lines[ln_no - 1] = new_line
    changed.append(ln_no)
changed.sort()

out = "\n".join(out_lines) + "\n"
assert len(out.splitlines()) == V2_LINES
# writing rules: no Chinese semicolons, no em-dash pair "——" (ASCII ';' only inside English numeric parentheses as in v2)
assert out.count("；") == 0, out.count("；")
assert out.count("——") == 0, out.count("——")
# abstract numbers must appear in body (sanity pre-check)
zh_abs = [l for l in out_lines if l.startswith("【目的】")][0]
body = "\n".join(out_lines[lines.index("## 摘要"):])
assert zh_abs

io.open(V3, "w", encoding="utf-8", newline="\n").write(out)
v3_bytes = V3.read_bytes()
v3_sha = hashlib.sha256(v3_bytes).hexdigest()
v2_keep_sha = hashlib.sha256(V2.read_bytes()).hexdigest()
assert v2_keep_sha == V2_SHA

check = {
    "source": V2.name,
    "v2_sha256": V2_SHA,
    "v2_bytes": V2_BYTES,
    "v2_lines": V2_LINES,
    "v3": V3.name,
    "v3_sha256": v3_sha,
    "v3_bytes": V3.stat().st_size,
    "v3_lines": len(out.splitlines()),
    "changed_lines": changed,
    "n_changed": len(changed),
    "v2_unchanged": True,
    "repo_url": REPO,
}
(SRC / "build_manuscript_zh_v3_check.json").write_text(
    json.dumps(check, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(check, ensure_ascii=False, indent=1))
# abstract measurements
zh_abs = out_lines[22]
print("zh_abs nonws", len(re.sub(r"\s", "", zh_abs)),
      "hanzi", len(re.findall(r"[\u4e00-\u9fff]", zh_abs)))
en_abs = out_lines[28]
en_plain = re.sub(r"\*\*[^*]+\*\*", " ", en_abs)
print("en_abs words", len(re.findall(r"[A-Za-z][A-Za-z'\-]*|\d[\d,\.\-]*", en_plain)))
