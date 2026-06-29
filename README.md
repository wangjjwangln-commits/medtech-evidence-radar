# MedTech Evidence Radar

Live demo: [https://medtech-evidence-radar.streamlit.app/](https://medtech-evidence-radar.streamlit.app/)

MedTech Evidence Radar 是一个面向医疗科技产品的可交互证据尽调工具。MVP 先用三张 Evidence Card 打通工作流：

- 脊柱导航/机器人技术路线
- 椎体强化相关技术路线
- 替尔泊肽 / GLP-1-GIP 双受体激动剂

默认首页已切换为中国 VC 标的初筛模式：以“天某玑机器人”为案例，优先比较“厂家宣传 vs 厂家公开证据”，再接入行业临床证据、公开缺口和下一轮 VC 动作。

页面中的公司数据来自公开资料和公告口径，适合初筛；当前判断为“公开信号较强，但投资级证据仍需补齐”。单机使用率、收入结构、真实世界硬终点和医院回本仍需公司材料复核。

项目的核心交互是“厂家宣传 vs 证据结论”：把常见商业叙事、临床证据、GRADE-lite outcome、MAUDE/标签安全风险信号和 VC 风格投资判断放在同一界面中比较。每张标的卡片顶部直接给出 Conviction / Diligence / Watch / Avoid 投资档位，并展示可重复的方法学摘要。

第三张卡用于验证项目可从医疗器械扩展到创新药：优先呈现关键临床终点、长期用药、安全性、患者价值、支付准入和同类竞争。

项目同时内嵌 ClinEvidenceBench-Med MVP：用同一医学问题对比不同回答样例，按事实准确性、证据等级意识、终点区分、不确定性表达、安全边界和场景适配六个维度进行人工评分，并加入必须点覆盖矩阵、红旗错误扫描和真实测评采集台，展示医学领域模型评测框架。

## 作品价值

这个项目的目标不是做一组静态文献卡片，而是把临床判断、循证医学和产品化数据工具整合成一套可复用的医疗科技尽调工作流。

核心能力体现：

- 临床判断：把厂家宣传拆成可验证 claim，区分替代终点、硬临床终点、患者价值、医生采用意愿和医院经济账。
- 循证方法：用 GRADE-lite 和 RoB2-lite 作为 MVP 方法学约束，避免把机制、行业证据或厂家叙事直接外推成产品级结论。
- 投资表达：每张卡顶部给出 Conviction / Diligence / Watch / Avoid 投资档位，并把判断压缩为 30 秒尽调摘要和结构化 memo。
- 数据工程：将产品、outcome、研究、安全信号、商业采用、政策支付、来源证据和 AI 测评原始输出结构化为 CSV/JSON，再由 Streamlit 动态渲染。
- 产品思维：把 VC 最关心的结论、证据落差、风险和下一步尽调动作放在首屏；把详细证据、来源可信度和完整材料放在下钻页面。
- AI 评测框架：ClinEvidenceBench-Med 用医学尽调问题评估模型回答，覆盖必须点、红旗错误、六维评分和真实输出采集台。

项目适合作为“临床背景转医疗科技投资 / 医学 AI 产品与评测”的作品包：它展示的是如何从真实临床问题出发，建立可复核、可扩展、可交互的证据判断系统。

## 当前状态

这是 MVP 开发样例。首批卡片已接入第一批 PubMed、ClinicalTrials.gov、FDA 标签或注册信息；AI 模型评测页已接入 AI_test 文件夹中的真实离线测评输出，并按统一 rubric 做人工临床/循证评分。GPT-5 Codex 结果由本地会话补采，Claude 因暂无额度未纳入，GLM 5.2 目前仅天玑案例有结果。该页面不是实时 API 调用，也不能作为正式模型排行榜。所有证据评级尚未完成逐篇全文复核，不构成医疗建议、投资建议或正式循证医学评价。

## 运行方式

Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\streamlit.exe run .\app\streamlit_app.py
```

macOS / Linux:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

如只需重新安装依赖：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## MVP 功能

- 产品/技术列表
- 领域与技术类型筛选
- 中国 VC 标的初筛首页：投资档位、30 秒尽调摘要、公开数字、方法学摘要、厂家宣传 vs 厂家公开证据矩阵、行业证据补强/反驳和 VC 动作
- 厂家导向工作页：厂家 Outcome、厂家安全、厂家商业、投资 memo、公开证据表
- 公开证据表：按公司公告/财报、监管/标签、NMPA 注册证、PubMed/RCT、系统综述、试验登记、行业资料等类型展示来源可信度
- 三张 Evidence Card
- 厂家宣传 vs 证据结论对比视图
- GRADE-lite outcome 可视化
- Outcome tab 可展开关键研究数字：每张卡 5-6 个核心 RCT、标签或安全性数字
- RoB2-lite/研究局限性摘要字段
- 器械 MAUDE / 药品标签安全风险信号概览
- 商业采用 tab：医生推进意愿、医院采购/经济账、卫生经济学价值、患者偏好、政策/集采/医保风险
- 简化回本周期估算器
- 结构化投资 memo：投资结论、核心逻辑、关键风险和证据来源
- ClinEvidenceBench-Med 模型评测框架 MVP：3 个项目对应真实离线测评输出、6 个评分维度、总分可视化与临床复核意见
- 必须点覆盖矩阵与红旗扫描：识别模型是否遗漏硬临床终点、证据等级、不确定性和安全边界
- 真实测评采集台：生成可直接复制给模型的完整 prompt，粘贴模型原始回答、记录模型版本/联网状态/参数、勾选必须点/红旗、按六维 rubric 打分，并导出可追溯 JSON 记录
- 6 个 ClinEvidenceBench-Med benchmark 题库样例
- 移动端阅读模式：缩短 tab 标签、折叠宽表、AI 测评改为分段卡片式阅读

## 方法学边界

MVP 只使用：

- GRADE-lite
- RoB2-lite

后续再逐步加入：

- ROBINS-I-lite
- QUADAS-2-lite
- PROBAST
- TRIPOD+AI
- CONSORT-AI
- SPIRIT-AI

## 免责声明

本项目仅用于学习、研究和职业作品展示，不提供医疗建议，不构成投资建议，也不替代正式系统综述、指南制定或监管审评。
