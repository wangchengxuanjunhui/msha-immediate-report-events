# -*- coding: utf-8 -*-
"""Build Manuscript_zh_v4_中国安全科学学报.md from v3 (round-016 candidate 2).

Implements gate B v3 re-review rulings (minimal revision):
- P1-1: mine fire rate-model overdispersion (deviance 20.409, df=10, p=0.0256, phi 2.041),
  quasi-Poisson p=0.0291, negative binomial p=0.0056 (3.682%), rate trend sensitivity
  excluding 2019 / 2024 / both (3.593 / 3.715 / 3.358 %, Bonferroni p 0.00369 / 0.0109 / 0.0375).
- P1-2: Chinese abstract compressed to <=450 non-ws chars, English to ~300 words.
- P1-3: China classification mapping sentence referencing GB 6441-2025, new ref [16].
- P1-4: Table 1 adds a grouping column (9 hazard-type / 3 outcome-defined) and notes.
- P1-6: "危险源型类别内无伤害占比差异明显" in abstract, 3.1 and conclusion.
- P2-1: Bonferroni rounding note (unrounded p x 8).
- P2-2: nine hazard-type categories placed before the 12-category V in abstract.
- P2-3: main-window 84,110 / 75,733 added to section 1.1.
- P2-4: keyword "编码断点" added (7 keywords, journal allows 5-8).
v3 原稿不动；v4 逐行以旧行关键串核验后替换，另在 [15] 后插入 1 行 [16]。
"""
import hashlib
import io
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

D3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-MSHA法定立即报告")
V3 = D3 / "Manuscript_zh_v3_中国安全科学学报.md"
V4 = D3 / "Manuscript_zh_v4_中国安全科学学报.md"
SRC = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round016_msha_notify\stage3")

V3_SHA = "0c9d47b48334fd7000de583660ac7a34be09e83ec3c559187882d32e9030efee"
V3_BYTES = 49883
V3_LINES = 306
REPO = "https://github.com/wangchengxuanjunhui/msha-immediate-report-events"

src = io.open(V3, encoding="utf-8").read()
assert hashlib.sha256(V3.read_bytes()).hexdigest() == V3_SHA
assert V3.stat().st_size == V3_BYTES
lines = src.splitlines()
assert len(lines) == V3_LINES

NEW = {}

NEW[1] = (
    "> 中文投稿稿 v3（《中国安全科学学报》格式源稿）",
    "> 中文投稿稿 v4（《中国安全科学学报》格式源稿）",
)

NEW[23] = (
    "【目的】分析2013—2024年美国矿山法定立即报告事件的类别构成",
    "【目的】分析2013—2024年美国矿山法定立即报告事件的类别构成、无伤害占比与趋势。【方法】基于MSHA 2000—2024年事故与工时数据，以8 377条事件为主窗口，用Wilson区间、卡方、Poisson模型与9类限制性检验。【结果】事件以顶板垮落2 648条（31.61%）、重伤1 816条与矿井火灾839条（10.02%）为主。无伤害事件5 877条（70.16%），9个危险源型类别Cramér V仅0.2500，12类0.9466中72.0%源于3个结局定义型类别，顶板垮落无伤害占比99.13%。总事件计数与工时偏移率年变化−4.733%与−3.561%。矿井火灾计数趋势2.613%/年过度离散且校正后不显著，率趋势3.659%/年校正及剔除2019、2024年后仍显著（3.358%/年），只作监测提示。2011→2012年标记总量由1 675条降至1 134条，为未解释断点。【结论】立即报告事件以无伤害事故为主，危险源型类别内无伤害占比差异明显，统计宜区分事件与伤害口径并核查编码断点。",
)

NEW[25] = (
    "**关键词：** 安全工程，矿山安全，法定立即报告，事故统计，无伤害事件，矿井火灾",
    "**关键词：** 安全工程，矿山安全，法定立即报告，事故统计，无伤害事件，矿井火灾，编码断点",
)

NEW[29] = (
    "**Purpose:** To examine the category composition, non-injury share and annual trends",
    "**Purpose:** To examine the category composition, non-injury share and annual trends of immediately reportable mine events in the United States, 2013–2024. **Methods:** Mine Safety and Health Administration (MSHA) accident and work-hour records for 2000–2024 were analysed, with 8,377 events in 2013–2024 as the primary window. Wilson 95% confidence intervals (CIs), chi-square tests, Cramér's V, Poisson count and work-hour-offset rate models, log-linear and negative binomial models were used, with eight sensitivity analyses and a restricted test among nine hazard-type categories. **Results:** Roof fall (2,648; 31.61%), serious injury (1,816; 21.68%), hoisting (1,678; 20.03%) and mine fire (839; 10.02%) led the categories. No-injury events were 5,877 (70.16%; 95% CI 69.17%–71.13%). The 12-category Cramér's V was 0.9466, with 72.0% of the chi-square from three outcome-defined categories, whereas nine hazard-type categories showed a weaker association (chi-square 379.955, df=8, Cramér's V=0.2500, n=6,078). In roof fall, 99.13% were recorded as no injury. Total events declined by 4.733% per year (95% CI −5.33% to −4.13%) and the adjusted rate by 3.561% (−4.15% to −2.96%). Mine fire showed a count trend of 2.613% per year (p=0.0101) with overdispersion (p=0.0056), not significant after Bonferroni correction (p=0.0806) and 1.932% per year (p=0.1062) after excluding 2019 and 2024. Its rate trend (3.659% per year) was also overdispersed (p=0.0256) but remained significant after correction (p=0.00221) and year exclusion (3.358% per year, corrected p=0.0375). This signal warrants monitoring only. Death was stable (−0.944% per year, p=0.521). Marked events fell from 1,675 to 1,134 between 2011 and 2012, an unexplained coding break. **Conclusion:** Immediately reportable mine events consisted mainly of non-injury accidents, with clear variation in no-injury share across hazard-type categories. Accident statistics should distinguish event and injury definitions, verify coding breaks and apply overdispersion and multiple-comparison checks to small-sample trends.",
)

NEW[31] = (
    "**Keywords:** Safety engineering; Mine safety; Immediately reportable accident; Accident statistics; Non-injury event; Mine fire",
    "**Keywords:** Safety engineering; Mine safety; Immediately reportable accident; Accident statistics; Non-injury event; Mine fire; Coding break",
)

NEW[51] = (
    "主窗口为 2013—2024 年，共 8 377 条标记事件",
    "主窗口为 2013—2024 年，共 8 377 条标记事件，年均 698.1 条，其中煤矿 5 001 条（59.70%），金属非金属矿 3 376 条（40.30%）。主窗口无伤害事故 5 877 条（70.16%，95% CI 69.17% 至 71.13%），伤害记录 2 389 条（28.52%），严重伤害 473 条（5.65%），死亡编码 385 条（4.60%），另有 08 自然原因 86 条、09 非雇员 25 条与问号 0 条。主窗口全部事故记录 84 110 条，其中未标记记录 75 733 条均为 NO VALUE FOUND，NOT MARKED 为 0 条。",
)

NEW[61] = (
    "年度趋势有两种口径。计数趋势用 Poisson 回归",
    "年度趋势有两种口径。计数趋势用 Poisson 回归，以年度标记事件数为因变量，年份为自变量。率趋势用带对数工时偏移项的 Poisson 回归，因变量为年度标记事件数，偏移项为 log（年度全部工时）。年变化百分比为回归系数的指数变换减 1，报告 95% 置信区间与 p 值。另用年度计数与年度率的对数线性回归（OLS）作对照。主窗口内 n 大于等于 100 的 8 类与合计序列估计趋势，n 小于 100 的 4 类（场外伤害 98 条、突出 41 条、爆炸物 39 条、尾矿坝 20 条）只报告计数、构成与首末年变化，不估计趋势。对 8 个类别的趋势检验做 Bonferroni 校正，用残差偏差对自由度的卡方检验判断计数与率 Poisson 模型是否过度离散，并以准 Poisson 与负二项模型复核，对矿井火灾另做剔除 2019 年、剔除 2024 年与同时剔除两年的敏感性。",
)

# Table 1 block (lines 81-95, 1-based)
T1_BLOCK = """| 分组 | 类别 | 例数 | 构成/%（95% CI） | 无伤害/例 | 无伤害占比/%（95% CI） | 伤害记录 | 严重 01+02 | 死亡 01 | 煤矿占比/% |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 危险源型 | ROOF FALL | 2 648 | 31.61（30.62—32.61） | 2 625 | 99.13（98.70—99.42） | 23 | 0 | 0 | 92.90 |
| 结局定义型 | SERIOUS INJURY | 1 816 | 21.68（20.81—22.57） | 0 | 0.00（0.00—0.21） | 1 725 | 85 | 0 | 36.67 |
| 危险源型 | HOISTING | 1 678 | 20.03（19.19—20.90） | 1 628 | 97.02（96.09—97.73） | 50 | 0 | 0 | 53.16 |
| 危险源型 | MINE FIRE | 839 | 10.02（9.39—10.68） | 822 | 97.97（96.78—98.73） | 17 | 0 | 0 | 49.94 |
| 危险源型 | ENTRAPMENT | 454 | 5.42（4.95—5.93） | 416 | 91.63（88.72—93.84） | 37 | 2 | 0 | 34.58 |
| 结局定义型 | DEATH | 385 | 4.60（4.17—5.07） | 0 | 0.00（0.00—0.99） | 385 | 385 | 385 | 36.36 |
| 危险源型 | GAS OF DUST IGNITION | 222 | 2.65（2.33—3.02） | 192 | 86.49（81.36—90.37） | 30 | 0 | 0 | 54.05 |
| 危险源型 | INNUMDATION | 137 | 1.64（1.39—1.93） | 116 | 84.67（77.70—89.75） | 21 | 1 | 0 | 62.04 |
| 结局定义型 | OFFSITE INJURY | 98 | 1.17（0.96—1.42） | 0 | 0.00（0.00—3.77） | 81 | 0 | 0 | 32.65 |
| 危险源型 | OUTBURST | 41 | 0.49（0.36—0.66） | 32 | 78.05（63.29—88.00） | 9 | 0 | 0 | 46.34 |
| 危险源型 | EXPLOSIVES | 39 | 0.47（0.34—0.64） | 26 | 66.67（50.98—79.37） | 11 | 0 | 0 | 12.82 |
| 危险源型 | IMPOUNDING DAM | 20 | 0.24（0.15—0.37） | 20 | 100.00（83.89—100.00） | 0 | 0 | 0 | 30.00 |
| — | 合计 | 8 377 | 100.00 | 5 877 | 70.16（69.17—71.13） | 2 389 | 473 | 385 | 59.70 |""".splitlines()

NEW[97] = (
    "注：主窗口 2013—2024 年，共 8 377 条法定立即报告事件",
    "注：主窗口 2013—2024 年，共 8 377 条法定立即报告事件，按例数降序排列。类别名称为 MSHA IMMED_NOTIFY 字段原文，对应中文名称见 1.1 节。分组列按法定类别定义划分，危险源型 9 类合计 6 078 条，结局定义型 3 类（重伤、死亡与场外伤害）按定义无伤害为 0。对 9 个危险源型类别的卡方与 Cramér V 为补充限制性检验，不在预设敏感性 S1 至 S8 内。无伤害为 DEGREE_INJURY_CD 00，伤害记录为 01 至 07 与 10，严重伤害为 01 与 02，死亡为 01。构成与无伤害占比的 95% CI 为 Wilson 区间。煤矿占比为该类别煤矿事件占该类别全部事件的百分比。合计 8 377 等于无伤害 5 877、伤害记录 2 389、自然原因 86 与非雇员 25 之和，后两类（08 与 09）未计入伤害记录列。12 类构成二位小数之和为 100.02%，属舍入差，合计按定义记 100.00%。",
)

NEW[111] = (
    "表 3 与图 3 给出 8 类与合计的趋势",
    "表 3 与图 3 给出 8 类与合计的趋势。显著下降的类别为瓦斯或煤尘燃烧（−8.330%/年，95% CI −11.850% 至 −4.670%，p=1.33e-05）、顶板垮落（−6.598%/年，95% CI −7.640% 至 −5.544%，p=8.88e-33）、困陷（−5.773%/年，p=1.57e-05）、重伤（−5.376%/年，p=9.03e-16）与提升（−4.568%/年，p=5.40e-11）。矿井火灾计数 Poisson 年变化 2.613%（95% CI 0.617% 至 4.649%，p=0.0101），率 Poisson 年变化 3.659%（95% CI 1.671% 至 5.686%，p=0.000276），2013 年 61 条至 2024 年 84 条（+37.7%），年度序列为 61、75、49、65、56、67、102、60、73、65、82 与 84 条，煤矿 419 条与金属非金属矿 420 条近乎各半，无伤害 822 条（97.97%），死亡编码 0 条。该类计数模型存在过度离散（残差偏差 24.846，df=10，p=0.0056），率模型同样存在过度离散（残差偏差 20.409，df=10，p=0.0256，离散系数 2.041），以准 Poisson 与负二项模型复核的率趋势 p 分别为 0.0291 与 0.0056（负二项年变化 3.682%，95% CI 1.062% 至 6.371%）。对 8 个类别做 Bonferroni 校正后计数趋势 p=0.0806 不显著（由未舍入 p=0.010077 乘 8 得 0.0806）、率趋势 p=0.00221 仍显著。计数趋势在剔除 2019 年 102 条后为 2.542%（95% CI 0.505% 至 4.620%，p=0.0142，校正后 p=0.114），剔除 2024 年 84 条后为 2.320%（95% CI 0.035% 至 4.658%，p=0.0466，校正后 p=0.373），同时剔除两年后为 1.932%（95% CI −0.407% 至 4.325%，p=0.1062，校正后 p=0.849）。率趋势在同样剔除后分别为 3.593%（95% CI 1.566% 至 5.660%，校正后 p=0.00369）、3.715%（95% CI 1.425% 至 6.057%，校正后 p=0.0109）与 3.358%（95% CI 1.019% 至 5.752%，校正后 p=0.0375），仍保持显著。据此，矿井火灾计数趋势在过度离散与多重比较校正后不稳定，率趋势虽对过度离散校正与年份剔除稳健，但两类模型方向与量级不一致且依赖单一年份，只作需持续监测的提示性信号，不作持续上升的结论。淹井计数 Poisson 年变化 −1.188%（p=0.629），与死亡同属不显著。",
)

NEW[161] = (
    "注：计数趋势为年度标记事件数对年份的 Poisson 回归",
    "注：计数趋势为年度标记事件数对年份的 Poisson 回归。率趋势为带 log（年度全部工时）偏移项的 Poisson 回归，因事件地点与工时统计单元不完全对应，率结果为粗率操作近似，计数趋势为主结果。年变化百分比由回归系数的指数变换减 1 得到。OLS 计数年变化为年度计数对数线性回归。p<0.001 记为格式上限，极小 p 以科学计数法给出。矿井火灾计数模型残差偏差 24.846（df=10），过度离散 p=0.0056，率模型残差偏差 20.409（df=10），过度离散 p=0.0256，8 类 Bonferroni 校正后计数 p=0.0806、率 p=0.00221，校正 p 由未舍入原始 p 乘 8 得（计数 0.010077×8=0.0806），剔除 2019 与 2024 年敏感性见 2.3 节。",
)

NEW[225] = (
    "本文把 MSHA 的 IMMED_NOTIFY 法定立即报告标记作为独立事件口径",
    "本文把 MSHA 的 IMMED_NOTIFY 法定立即报告标记作为独立事件口径，测量了 2013—2024 年 8 377 条立即报告事件的类别构成、无伤害占比与年度趋势，得到四点发现。第一，立即报告事件以顶板垮落 2 648 条（31.61%）、重伤 1 816 条（21.68%）、提升 1 678 条（20.03%）与矿井火灾 839 条（10.02%）为主，四类合计 83.34%。第二，总体无伤害事件 5 877 条（70.16%，95% CI 69.17%—71.13%），危险源型类别内无伤害占比差异明显，12 类列联表的 Cramér V=0.9466 中 72.0% 由重伤、死亡与场外伤害 3 个结局定义型类别贡献，9 个危险源型类别的限制性检验 Cramér V=0.2500（卡方 379.955，df=8，p<0.001，n=6 078），顶板垮落 99.13%、提升 97.02% 与矿井火灾 97.97% 以无伤害事故为主，重伤与死亡类别按定义几乎全部为伤害记录，事件口径与伤害口径互补。第三，主窗口总事件计数 Poisson 年变化 −4.733%、工时偏移率年变化 −3.561%，类别间趋势分化：顶板垮落 −6.598%/年、重伤 −5.376%/年、提升 −4.568%/年、瓦斯或煤尘燃烧 −8.330%/年与困陷 −5.773%/年下降，矿井火灾计数趋势 2.613%/年（p=0.0101）存在过度离散（p=0.0056），率模型同样存在过度离散（p=0.0256，准 Poisson p=0.0291、负二项 p=0.0056），Bonferroni 校正后计数 p=0.0806 不显著而率 3.659%/年（校正后 p=0.00221）显著，剔除 2019 与 2024 年后计数趋势 1.932%/年（p=0.1062）不显著、率趋势 3.358%/年（校正后 p=0.0375）仍显著，两类模型方向与量级不一致，只作监测提示，死亡基本持平（−0.944%/年，p=0.521）。第四，煤矿与金属非金属矿类别构成差异显著（卡方 1 961.672，Cramér V=0.4839），标记记录的煤矿占比高于未标记记录，2011→2012 年断点使全期趋势不可直接用于类别变化推断。",
)

NEW[235] = (
    "上述结果有五条竞争性解释。其一，报告行为与执法强度",
    "上述结果有五条竞争性解释。其一，报告行为与执法强度。若事件下降主要来自报告文化与执法强度变化，则标记事件占全部事故的份额应同步下降。敏感性 S8 显示 2013 年与 2024 年标记占比同为 9.91%（范围 9.22%—10.88%，OLS 年变化 0.163%，p=0.723），份额稳定提示总下降并非主要来自报告率变化，可检验含义是若报告率下降则标记占比应逐年走低。其二，工时与产量结构变化。煤矿事件率由 0.688 降至 0.637（−1.327%/年）与金属非金属矿由 0.200 降至 0.155（−1.820%/年）均下降但幅度小于计数趋势，说明工时收缩贡献了一部分计数下降。其三，采矿技术与管理改进。顶板垮落（−6.598%/年）与瓦斯或煤尘燃烧（−8.330%/年）下降快于总事件，与技术与管理改进方向相容，但数据中无干预变量，只能作描述性对照。其四，矿井火灾的统计与报告口径解释。该类别计数模型存在过度离散（p=0.0056），率模型同样存在过度离散（p=0.0256，准 Poisson p=0.0291、负二项 p=0.0056），Bonferroni 校正后计数趋势不显著（p=0.0806），剔除 2019 与 2024 年后计数趋势为 1.932%/年（p=0.1062），率趋势在过度离散校正与年份剔除后仍显著（校正后 p=0.00221 与 0.0375），但计数与率模型方向与量级不一致且同样依赖单一年份，不作持续上升的结论。若上升来自报告定义扩展或门槛降低，则在 2006 年规则扩展后的主窗口 2013—2024 年内不应持续上升。观察序列为 61、75、49、65、56、67、102、60、73、65、82 与 84 条，煤矿 419 条与金属非金属矿 420 条近乎各半，既不能归因于单一矿种或单一设备，也不能排除报告敏感性上升。其五，2020 年疫情冲击。2020 年事件 556 条与率 0.271/20 万工时低于相邻年份，剔除 2020 年后总趋势 −4.545%/年与率 −3.487%/年，与主结果同向。",
)

NEW[239] = (
    "本文有九项主要局限。第一，数据为行政报告记录",
    "本文有九项主要局限。第一，数据为行政报告记录，研究为描述性生态分析，不推断个体风险或因果效应。第二，IMMED_NOTIFY 是法定立即报告标记，未标记记录（NO VALUE FOUND 174 188 条与 NOT MARKED 55 851 条）不等于未发生应急事件，不能计算漏报率。第三，2011→2012 年断点的行政原因未在官方规则文件中找到，按未解释口径变化披露，主窗口限于 2013—2024 年。第四，率的分母为全部子单元与全部矿种年度工时，事件发生地点与工时统计单元不完全对应，率只作粗率与年度变化比较。第五，突出 41 条、爆炸物 39 条与尾矿坝 20 条在稳定窗口规模很小，只作描述，不估计趋势。第六，严重伤害定义为 01 死亡与 02 永久失能，宽口径 01 至 04 为 1 759 条（21.0%，95% CI 20.14%—21.88%），未调整年龄、工龄、任务类型与报告习惯。第七，2025 年 5 610 条与 2026 年 5 437 条因年份不完整剔除，分析窗口截至 2024 年。第八，数据可能被 MSHA 回溯修订，稳健性依赖 2026-12-26 本地缓存版本。第九，12 类与无伤害的卡方关联受法定类别定义结构影响，Cramér V=0.9466 不作实证关联强度，已补报 9 个危险源型类别的限制性检验，矿井火灾的计数与率模型均已报告过度离散检验、准 Poisson 与负二项复核、Bonferroni 校正与年份剔除敏感性。",
)

NEW[241] = (
    "政策与管理含义需要审慎表述。立即报告事件的类别构成与无伤害占比应同时报告",
    "政策与管理含义需要审慎表述。立即报告事件的类别构成与无伤害占比应同时报告，只用伤害记录排序会把顶板垮落、提升与矿井火灾三类设备设施相关事件的大部分计数漏掉。矿井火灾的计数趋势经 Bonferroni 校正与年份剔除后不稳定，率趋势在过度离散校正与年份剔除后仍显著，但两类模型方向与量级不一致，提示对火灾与死亡两类分别监测并持续关注，不构成因果结论。公开行政统计的发布方宜同时标注字段编码断点与数据版本，使用者在作长期比较前应先完成字段一致性核查与断点登记。",
)

NEW[245] = (
    "美国 MSHA 数据与中国矿山事故统计在报告制度、分类与指标口径上不同",
    "美国 MSHA 数据与中国矿山事故统计在报告制度、分类与指标口径上不同，本文构成与占比不能外推到中国。可迁移的是三项程序性做法：把法定立即报告事件与伤害记录作为两个口径分别统计并各自计算构成与无伤害占比，在作长期趋势前对报告标记字段按年度与类别核对计数、登记编码断点并据此限定窗口，对类别趋势同时报告过度离散检验、多重比较校正与剔除高峰年的敏感性。具体映射应以中国现行事故分类官方文本（如《生产安全事故分类与编码》GB 6441—2025[16]，该标准自 2026 年 7 月 1 日起实施并替代《企业职工伤亡事故分类》GB/T 6441—1986）为据逐项建立类别对照表，对无法对应的类别单列并说明，不以 MSHA 12 类直接替代或作数量比较。中国矿山安全研究已有按事故类型与时空特征分解的方法基础[8-9]与顶板事故致因敏感性分析[15]，若要开展类似的立即报告事件口径分析，前提是先完成统计分类映射与字段一致性核查。",
)

NEW[249] = (
    "1) 2013—2024 年美国矿山法定立即报告事件 8 377 条",
    "1) 2013—2024 年美国矿山法定立即报告事件 8 377 条，年均 698.1 条，顶板垮落 2 648 条（31.61%）、重伤 1 816 条（21.68%）、提升 1 678 条（20.03%）与矿井火灾 839 条（10.02%）居前，四类合计 83.34%。2) 无伤害事件 5 877 条（70.16%，95% CI 69.17%—71.13%），危险源型类别内无伤害占比差异明显，12 类列联表的 Cramér V=0.9466 中 72.0% 由 3 个结局定义型类别贡献，9 个危险源型类别限制性检验 Cramér V=0.2500（卡方 379.955，df=8，p<0.001），顶板垮落、提升与矿井火灾的无伤害占比均高于 97%，重伤与死亡类别按定义几乎全部为伤害记录。3) 总事件计数 Poisson 年变化 −4.733%，率 Poisson 年变化 −3.561%，顶板垮落、重伤、提升、瓦斯或煤尘燃烧与困陷显著下降。矿井火灾计数趋势 2.613%/年（p=0.0101）存在过度离散，Bonferroni 校正后计数 p=0.0806 不显著，率趋势 3.659%/年（校正后 p=0.00221）虽亦存在过度离散（p=0.0256，准 Poisson p=0.0291、负二项 p=0.0056）但在过度离散校正与剔除 2019、2024 年后仍显著（3.358%/年，校正后 p=0.0375），而计数趋势剔除两年后为 1.932%/年（p=0.1062），两类模型方向与量级不一致，只作监测提示，死亡基本持平（−0.944%/年，p=0.521）。4) 2011→2012 年标记总量由 1 675 条降至 1 134 条，为未解释口径断点，主窗口 2013—2024 年用于类别构成与趋势，2000—2024 年全期只作背景与敏感性。事故统计宜区分事件口径与伤害口径，核查字段编码断点，并对小样本趋势做过度离散与多重比较校正。",
)

REF16 = "[16] 国家市场监督管理总局, 国家标准化管理委员会. 生产安全事故分类与编码: GB 6441—2025[S]. 2025."

out_lines = list(lines)
for ln, (guard, new) in NEW.items():
    old = out_lines[ln - 1]
    assert guard in old, f"guard miss L{ln}: {guard}"
    out_lines[ln - 1] = new

# Table 1 block replacement lines 81..95 (1-based)
start, end = 81, 95
old_block = out_lines[start - 1:end]
assert any("构成/%（95% CI）" in c for c in old_block) and len(T1_BLOCK) == 15, len(T1_BLOCK)
assert old_block[0].startswith("| 类别 | 例数 |")
out_lines[start - 1:end] = T1_BLOCK

# insert reference [16] after [15] English line (original line 298)
idx298 = next(i for i, l in enumerate(out_lines) if l.startswith("ZHANG Guowei, JIA Dongxu"))
assert "[15]" in out_lines[idx298 - 1] or "张国玮" in out_lines[idx298 - 1]
out_lines.insert(idx298 + 1, REF16)

new_text = "\n".join(out_lines) + "\n"
V4.write_text(new_text, encoding="utf-8", newline="\n")

# checks
v4_lines = new_text.splitlines()
sha = hashlib.sha256(V4.read_bytes()).hexdigest()
changed = []
for i in range(max(len(lines), len(v4_lines))):
    a = lines[i] if i < len(lines) else None
    b = v4_lines[i] if i < len(v4_lines) else None
    if a != b:
        changed.append(i + 1)
zh_start = new_text.index("## 摘要")
zh_end = new_text.index("**关键词：**")
zh_abs = new_text[zh_start + len("## 摘要"):zh_end].strip()
en_start = new_text.index("## Abstract")
en_end = new_text.index("**Keywords:**")
en_abs = new_text[en_start + len("## Abstract"):en_end].strip()
en_plain = re.sub(r"\*\*[^*]+\*\*", " ", en_abs)
words = re.findall(r"[A-Za-z][A-Za-z'\-]*|\d[\d,\.\-]*", en_plain)
info = {
    "v3_sha256": V3_SHA,
    "v4_bytes": V4.stat().st_size,
    "v4_lines": len(v4_lines),
    "v4_sha256": sha,
    "changed_lines_v3_vs_v4": changed,
    "zh_abstract_nonws": len(re.sub(r"\s", "", zh_abs)),
    "zh_abstract_han": len(re.findall(r"[\u4e00-\u9fff]", zh_abs)),
    "en_abstract_words": len(words),
    "ref_lines": len([l for l in v4_lines if re.match(r"^\[\d+\] ", l)]),
}
(SRC / "build_manuscript_zh_v4_check.json").write_text(
    json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(info, ensure_ascii=False, indent=2))
