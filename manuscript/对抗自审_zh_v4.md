# 门 B 对抗自审复评记录（round-016 候选 2 · 美国矿山法定立即报告事件 12 类 · 中文投稿稿 v4）

- 日期：2026-12-26
- 审稿对象：`Manuscript_zh_v4_中国安全科学学报.md`（307 行，52,587 字节，31,415 字符，27,261 非空白字符，SHA-256 0b61e4bed95d7e6192b90aefb165f8abd117c26f7997759137de82f27eb019f7），《中国安全科学学报》中文投稿稿 v4。v4 相对 v3 改动 31 行（L1、L23、L25、L29、L31、L51、L61、L81 至 L95、L97、L111、L161、L225、L235、L239、L241、L245、L249），并在 [15] 之后插入 L299 [16]，原 L299 至 L306 顺延为 L300 至 L307，用于落实 v3 门 B 复评裁决的 P1 六项与 P2 五项，v1、v2 与 v3 原稿未改。
- 依据：`00_运行手册.md` 第六节、`质量标准.md` 第七节与第八节。门 B 对抗审稿不少于 3 家不同厂商独立作答四问，指定至少一家对抗角色与一家复核角色，分歧逐条裁决，修改后的稿件由至少 2 家含 1 家与原审不同厂商复评确认 P0 清零。
- 审稿轮次：中文投稿稿 v4 复评（门 B 第三轮，初评记录 `对抗自审_zh_v1.md` 审 v2，第二轮 `对抗自审_zh_v3.md` 审 v3）。本次四家厂商分别为对抗角色 deepseek-v4-pro（DeepSeek API）、复核角色 Qwen3.6-27B（SiliconFlow）、独立第三家 glm-4-flash（智谱 API）与额外独立复核 Kimi-K2.6（SiliconFlow），其中 Qwen3.6-27B 为 v1 初评三家之外的新厂商，四家均参与过 v3 复评。

## 一、审稿厂商与调用记录

1. 对抗角色 deepseek-v4-pro（DeepSeek API，https://api.deepseek.com/chat/completions）：prompt 73,200 字节（SHA-256 ddc484e8342ee9ca801c1ef2efb7766e0a67e8a047d379d1d9a4aa454a065cbd），prompt_tokens 23,225，completion_tokens 14,310（reasoning 12,623），max_tokens 20,000，temperature 0.2，elapsed 196.7 秒，finish stop。原始回复 `gateB_zh_v4_deepseek_raw.json`（7,330 字节，SHA-256 27df663e29ccc4021e20bde6bcc94f7e6145a0a5c2a41caacc7746f4ed5a8cfa），文本转存 `gateB_zh_v4_deepseek_text.txt`（6,615 字节，6,145 字符，SHA-256 83c526d528b14bb82df427186f1e181999dd91ea5cc250a006f7a52044572127）。Verdict = Minor revision (before submission)，明示 No P0。
2. 复核角色 Qwen3.6-27B（SiliconFlow，Qwen/Qwen3.6-27B）：prompt 73,481 字节（SHA-256 4965adff32b885800707e7434bf79d2ebca6c271ee0f20a8d3f35d92a130e5ef），prompt_tokens 27,781，completion_tokens 5,850（reasoning 4,617），max_tokens 12,000，temperature 0.2，elapsed 146.1 秒，finish stop。原始回复 `gateB_zh_v4_qwen_raw.json`（4,484 字节，SHA-256 c05537de180b81f24f48bbd6eebed93803eab540d8ea118cfc0653a66584234c），文本转存 `gateB_zh_v4_qwen_text.txt`（3,819 字节，3,648 字符，SHA-256 9d933a3bbb0ed4e7a7acbbebe36d738e3a0d4f0b041500bd41716129b24be2c9）。Verdict = Accept (pending typesetting)，明示 P0 None。
3. 独立第三家 glm-4-flash（智谱 API，https://open.bigmodel.cn/api/paas/v4/chat/completions）：prompt 73,063 字节（SHA-256 de7c5f0722a7739353d8f829af1ae30def3ac1293642bbe25612ad1b4d9e9e51），prompt_tokens 23,572，completion_tokens 802，max_tokens 8,000，temperature 0.2，elapsed 33.9 秒，finish stop。原始回复 `gateB_zh_v4_zhipu_raw.json`（4,018 字节，SHA-256 fd46c1466bc34db00c10dcbf05f31938fb66c8bec4aebf09fe17d8c0d65464c1），文本转存 `gateB_zh_v4_zhipu_text.txt`（3,572 字节，3,548 字符，SHA-256 72ca792ec5868f259dfdb65a27d53b90c9d02870c16c4812a7b2e60fa35538c9）。Verdict = Accept，明示 P0 None。
4. 额外独立复核 Kimi-K2.6（SiliconFlow，Pro/moonshotai/Kimi-K2.6）：prompt 72,988 字节（SHA-256 943ac128c9abb59740f2055bde422fb70faacef8945f1a7fcd1b0522c05aab9f），prompt_tokens 23,053，completion_tokens 12,683（reasoning 11,463），max_tokens 12,000，temperature 0.2，elapsed 422.4 秒，finish stop。原始回复 `gateB_zh_v4_kimi_raw.json`（5,050 字节，SHA-256 192e2c5a5deff1a70a0e8f537f5bfcec62734bb71bdaae3f838896d99cc4eeae），文本转存 `gateB_zh_v4_kimi_text.txt`（4,374 字节，4,142 字符，SHA-256 578181cf5ddae5e6ff33094d8e3dd949b7f3cf5d91b5be69d1a29c8cfcf95edc）。Verdict = Accept (before submission)，明示 No P0 remains。
- 四家提示词均含 v4 全文（31,415 字符）、研究摘要、v1 与 v3 复评裁决、v4 修订要点、期刊规范、四问与 v3 复评项核查要求，角色分工不同，互不引用。四家均一次调用成功，无截断与重试。
- 构建脚本 `_src/round016_msha_notify/stage3/build_gateB_zh_v4_prompt.py`，调用脚本 `run_gateB_zh_v4_all.py` 与 `run_gateB_zh_v1_vendor.py`，元数据 `gateB_zh_v4_meta.json`，运行日志 `_src/round016_msha_notify/stage3/gateB_zh_v4_{deepseek,qwen,zhipu,kimi}_run.log`。
- 确定性复核脚本 `_src/round016_msha_notify/stage3/verify_gateB_zh_v4_verify.py`，输出 `gateB_zh_v4_verify.json`，83 项全部 PASS、0 FAIL：确认 v4 稿件 SHA-256、行数、字节数与 measure 记录，v4 新写入的率模型过度离散与年份剔除数值与 `rate_model_extra_v4.json` 逐项一致（20.409、df=10、p=0.0256、离散系数 2.041、准 Poisson p=0.0291、负二项 3.682% 与 95% CI 1.062% 至 6.371%、p=0.0056、剔除 2019 为 3.593% 与校正后 p=0.00369、剔除 2024 为 3.715% 与 0.0109、同剔为 3.358% 与 0.0375、计数校正后 p 0.114 与 0.373 与 0.849），确认 v3 复评 P1 与 P2 落实项、v1 与 v3 的 P0 数值保留、旧表述“逆势上升”“类别分化明显”“strongly differentiated”均 0 命中，v1 至 v3 原稿 SHA-256 未变。

## 二、P0 清零与 v3 复评项核查

1. 四家均明示无成立 P0（deepseek 写 No P0，Qwen 写 P0 None，glm-4-flash 写 P0 None，Kimi 写 No P0 remains）。四家均确认 v1 与 v3 的 P0 防守未回退：9 个危险源型类别限制性检验 n=6,078、卡方 379.955、df=8、Cramér V=0.2500，12 类卡方 7,506.763 中 3 个结局定义型类别贡献 5,404.49 占 72.0%，矿井火灾计数与率趋势均按监测提示表述。
2. v3 复评 P1 与 P2 落实核查：P1-1 至 P1-6 与 P2-1 至 P2-5 均为 4/4 FIXED。deepseek 对 P1-1 标 PARTIAL 并另提率趋势稳健性措辞问题，列为新增 P1-2，见第四节。
3. 确定性复核 83 项全部 PASS，摘要 449 非空白字符与 243 汉字、英文 301 词、关键词 7 与 7、参考文献 16 条首现顺序 1 至 16 严格递增、本刊自引 [8][9][15] 各 2 处、摘要数字 token 正文缺失 0 均与 measure 记录一致。

## 三、四问回答摘要

1. 贡献一句话
- deepseek：对 MSHA 30 CFR Part 50 立即报告事件的计数、类别构成、无伤害占比与年度趋势做了经断点核查的描述性分解，表 1 至表 3 与 S1 至 S8 支持这一有限贡献。
- Qwen：严格量化了 MSHA IMMED_NOTIFY 的事件与伤害口径背离（70.16% 无伤害），并以工时偏移、过度离散诊断、限制性卡方与编码断点窗口化展示方法透明度。
- glm-4-flash：对美国法定立即报告事件的类别构成、无伤害占比与趋势做了细致分析，方法选择与证据相称。
- Kimi：对 2013—2024 年 8,377 条事件给出无伤害占比、危险源型与结局定义型类别分化与矿井火灾监测信号，均有 Wilson 区间、限制性检验、过度离散校正与 8 项预设敏感性支撑。
2. 相对最笨合理基准的增量
- deepseek：明显强于原始计数表，增量在推断审慎与工时偏移率趋势，而非因果深度。
- Qwen：显著超出原始计数表，增加工时偏移率模型、Bonferroni 校正、9 类限制性检验与过度离散及异常年敏感性。
- glm-4-flash：显著强于原始计数表。
- Kimi：明显更强，增加 9 类限制性检验、过度离散与 Bonferroni 校正趋势模型、矿种分层与编码断点记录。
3. 结论是否超出证据
- deepseek：多数未超出，残余两处为矿井火灾“方向与量级不一致”的表述错误与率趋势“过度离散校正后仍显著”的措辞偏强。
- Qwen：未见过度声称，监测提示、计数与率模型分歧与窗口限定均一致。
- glm-4-flash：结论未超证据，局限与告诫写明。
- Kimi：结论被证据严格限定，因果与政策语言避免，监测提示与未解释断点标注一致。
4. 目标刊是否接收
- deepseek：很可能送审，期刊无地域限制，但审稿人会要求更直接的中国衔接，如 GB 6441—2025 映射表或中国数据示例。
- Qwen：符合安全统计、风险评估与公共安全数据分析范围，审稿人主要要求双栏 7 至 8 页排版、核对仓库与一条比率措辞。
- glm-4-flash：范围与质量符合期刊期待。
- Kimi：范围适合，审稿人会接受美国数据与 3.5 节中国衔接，要求完成双栏 7 至 8 页排版与作者版权手续。

## 四、问题清单与逐条裁决

### P0（必须改完方可提交）

- 本次无新增 P0，四家均明示无 P0。

### P1（应改，实质弱点）

1. P1-1“方向与量级不一致”措辞错误（deepseek P1-1）。核对：v4 在 L111、L225、L235、L241 与 L249 共 5 处写“两类模型方向与量级不一致”，但矿井火灾计数趋势为 +2.613%/年，率趋势为 +3.659%/年，两者均为正向，差异在量级与显著性而非方向。裁决：采信为 P1，v5 统一改为“计数与率模型均为正向，但量级与显著性不一致”，中文摘要、英文 Abstract、结果、讨论与结论同步。这是本次唯一涉及事实表述的 P1，需在提交前修完。
2. P1-2 率趋势“过度离散校正后仍显著”措辞偏强（deepseek P1-2）。核对：v4 的校正后 p=0.00221 为 Poisson 率 p=0.000276 经 8 类 Bonferroni 校正所得，p=0.0375 为 Poisson 率模型剔除 2019 与 2024 年后的 Bonferroni 校正值。准 Poisson p=0.0291 未作多重比较校正，乘 8 为 0.2328 不显著，负二项 p=0.0056 未作多重比较校正，乘 8 为 0.0448。v4 未报告过度离散校正与年份剔除联合调整的率趋势。裁决：采信为 P1，v5 改写 L23、L29、L111、L161、L225、L235、L239、L241 与 L249 的率趋势表述，明确 Poisson 率模型在 Bonferroni 校正与年份剔除后仍显著，但准 Poisson 经 8 类校正后不显著（0.2328），负二项校正后为 0.0448，率趋势方向与显著性依过度离散处理方式而异，仍只作监测提示，不作“对过度离散校正稳健”的结论。若 v5 补算联合调整，按实际结果报告，不改变主结论。
3. P1-3 中国相关性仍偏程序性（deepseek P1-3）。核对：v3 已补 L41 与 L245 的 GB 6441—2025 映射句与三项程序性做法，v4 保留并新增 [16]，未做中美 12 类映射表，也未给中国数据。裁决：采信其存在但列为残余受理风险，不作 v5 阻断项。理由为期刊无地域限制并在 3.5 节明确不作直接替代或数量比较，新增映射表或中国数据需另立数据来源且超出本稿题目与 7 至 8 页上限。若编辑或审阅意见提出，再按官方分类原文补映射表。

### P2（可选改进）

4. P2-1 表 1 行内分项与合计透明度（deepseek P2-1）。核对：重伤类别 1,816 条中无伤害 0、伤害记录 1,725，差 91 条为 08 与 09 类。场外伤害 98 条中伤害记录 81，差 17 条为 08 与 09 类。表 1 注 L97 仅说明合计行的 08 与 09 未计入伤害记录列，未逐行说明。裁决：采信为 P2，v5 可在表 1 注补一句行内 08 与 09 类未计入伤害记录列，或在相关行加注，不列为阻断。
5. P2-2 双栏 7 至 8 页排版未验（deepseek P2-2，Qwen 与 Kimi 亦提及）。核对：v4 源稿为 307 行 Markdown 源稿，双栏排版尚未做。裁决：属排版阶段既定步骤，下一环节按《中国安全科学学报》须知排版并由门 A 与门 C 核对。
6. P2-3 2.2 节“标记事件与全部伤害记录之比 0.110”被 Qwen 判为笔误。核对：阶段 2 结果 `all_injury_records` 2013 年为 8,660、2024 年为 5,414，标记事件 2013 年 949、2024 年 594，949/8,660=0.1096，594/5,414=0.1097，均约 0.110，该比值口径为全部事故的伤害记录。Qwen 对照的是表 2 的伤害记录列（标记事件中伤害记录 321 与 164），属口径误读。裁决：非错误，数字不修改。v5 可把“全部伤害记录”改为“全部事故伤害记录”以消除歧义。
7. P2-4 公开仓库提交号核对（Qwen Top 3 第 3 条）。核对：公开仓库已同步 v4，commit 458fb4337bd8d40ce0d35f55193eb07d116ff410，54 个文件 5,053,927 字节，GitHub API 回读 tree 54/54 全匹配。裁决：提交前随最终版再核对一次，不属稿件问题。
8. P2-5 glm-4-flash 与 Kimi 未提问题，确认数字自洽：Kimi 逐项核对 8,377 = 6,078 + 2,299、前四类 6,981 与 83.34%、无伤害 5,877 与 70.16%、矿井火灾年序列 12 项合计 839、表 2 合计 8,377、Bonferroni 算术与率模型过度离散 p=0.0256 均一致。

## 五、分歧与裁决

- Verdict 分歧：deepseek 判 Minor revision，Qwen 判 Accept (pending typesetting)，glm-4-flash 判 Accept，Kimi 判 Accept (before submission)。裁决：综合判 Minor revision，P0 清零成立，原因不是 P0，而是 deepseek 指出的两项 P1 涉及事实表述与统计稳健性措辞，需 v5 修完。四家对 P0 清零与 v3 复评项落实无分歧。
- Qwen 的 0.110 笔误指认与阶段 2 结果不符，裁决为非错误，见 P2-3。其余三家均未认为该处存在矛盾。
- P1-3 中国相关性仅在 deepseek 提出，其余三家认为 3.5 节已足够，裁决为残余受理风险，不改稿。
- P0 清零判定：四家均明示无 P0，满足至少 2 家含 1 家与原审不同厂商确认 P0 清零。

## 六、结论与下一步

- 结论：`Manuscript_zh_v4_中国安全科学学报.md` 通过门 B 第三轮复评，P0 清零由四家不同厂商确认，v3 复评的 P1 与 P2 均 FIXED，无新增 P0。综合判 Minor revision，新增两项 P1 为“方向与量级不一致”措辞错误与率趋势稳健性表述偏强，另有表 1 行内 08 与 09 口径透明度一项 P2 可选项。
- 下一步：
  1) 出 Manuscript v5，落实 P1-1 五处措辞与 P1-2 率趋势表述，评审核对后再跑 writing_check、gate_text、writing-gate、paper_quality_gate 与 check_numbers，并同步 Numbers_traceability、STROBE 与公开仓库。
  2) 按《中国安全科学学报》双栏 7 至 8 页排版，门 A 逐页目检，门 C 机械检查。
  3) 按 PENDING 办理作者信息页、版权协议签署，复核在投锁后投稿。
  4) 本次未改 v1 至 v4 稿件、阶段 1 与阶段 2 文件、图件与源数据、其他候选稿件、在投稿件、投稿台账与投稿锁，未投稿，未推飞书。
