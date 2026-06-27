# MedTech Evidence Radar

Live demo: [https://medtech-evidence-radar.streamlit.app/](https://medtech-evidence-radar.streamlit.app/)

MedTech Evidence Radar 是一个面向医疗科技产品的可交互证据尽调工具。MVP 先用三张 Evidence Card 打通工作流：

- 脊柱导航/机器人技术路线
- 椎体强化相关技术路线
- 替尔泊肽 / GLP-1-GIP 双受体激动剂

项目的核心交互是“厂家宣传 vs 证据结论”：把常见商业叙事、临床证据、GRADE-lite outcome、MAUDE/标签安全风险信号和 VC 风格投资判断放在同一界面中比较。

第三张卡用于验证项目可从医疗器械扩展到创新药：优先呈现关键临床终点、长期用药、安全性、患者价值、支付准入和同类竞争。

## 当前状态

这是 MVP 开发样例。首批卡片已接入第一批 PubMed、ClinicalTrials.gov、FDA 标签或注册信息。所有证据评级尚未完成逐篇全文复核，不构成医疗建议、投资建议或正式循证医学评价。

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
- 三张 Evidence Card
- 厂家宣传 vs 证据结论对比视图
- GRADE-lite outcome 可视化
- Outcome tab 可展开关键研究数字：每张卡 5-6 个核心 RCT、标签或安全性数字
- RoB2-lite/研究局限性摘要字段
- 器械 MAUDE / 药品标签安全风险信号概览
- 商业采用 tab：医生推进意愿、医院采购/经济账、卫生经济学价值、患者偏好、政策/集采/医保风险
- 简化回本周期估算器
- 短投资 memo
- 6 个 ClinEvidenceBench-Med 样例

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
