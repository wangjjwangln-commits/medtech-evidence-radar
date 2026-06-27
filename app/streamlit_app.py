from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"

GRADE_SCORE = {
    "高": 4.0,
    "中": 3.0,
    "低到中": 2.5,
    "低": 2.0,
    "极低": 1.0,
    "证据不足": 0.4,
}

SUPPORT_LABELS = {
    "supported": "证据支持",
    "partially_supported": "部分支持",
    "not_proven": "尚未证明",
    "insufficient": "证据不足",
}

SUPPORT_HELP = {
    "supported": "当前证据较直接支持该宣传点。",
    "partially_supported": "证据支持部分情境或替代终点，但不能完整覆盖宣传强度。",
    "not_proven": "现有证据尚不能证明该宣传点成立。",
    "insufficient": "证据不足，需继续补充硬终点、样本量或真实世界资料。",
}

SUPPORT_BADGE_COLORS = {
    "supported": "green",
    "partially_supported": "blue",
    "not_proven": "orange",
    "insufficient": "gray",
}

MEMO_FILES = {
    "spine_robotics": DOCS_DIR / "memos" / "spine_navigation_robotics.md",
    "vertebral_augmentation": DOCS_DIR / "memos" / "vertebral_augmentation.md",
    "tirzepatide_metabolic": DOCS_DIR / "memos" / "tirzepatide_metabolic.md",
}


def load_csv(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / name, encoding="utf-8")


def load_bench_cases() -> pd.DataFrame:
    rows = []
    path = DATA_DIR / "bench_cases.jsonl"
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return pd.DataFrame(rows)


def read_memo(product_id: str) -> str:
    path = MEMO_FILES.get(product_id)
    if not path or not path.exists():
        return "暂无 memo。"
    return path.read_text(encoding="utf-8")


def grade_badge(grade: str) -> str:
    return f"复核状态：{grade}"


def support_badge(status: str) -> str:
    return SUPPORT_LABELS.get(status, status)


def render_support_status(status: str) -> None:
    label = support_badge(status)
    st.badge(
        label,
        color=SUPPORT_BADGE_COLORS.get(status, "gray"),
        help=SUPPORT_HELP.get(status, "待人工复核。"),
    )


def render_css() -> None:
    return


def render_product_list(products: pd.DataFrame) -> None:
    st.subheader("产品/技术列表")
    display = products[
        [
            "name",
            "domain",
            "technology_type",
            "overall_evidence_grade",
            "investment_view",
            "risk_signal",
            "review_status",
        ]
    ].rename(
        columns={
            "name": "名称",
            "domain": "领域",
            "technology_type": "技术类型",
            "overall_evidence_grade": "证据等级",
            "investment_view": "投资判断",
            "risk_signal": "风险信号",
            "review_status": "复核状态",
        }
    )
    st.dataframe(display, width="stretch", hide_index=True)


def render_claim_comparison(claims: pd.DataFrame) -> None:
    st.subheader("厂家宣传 vs 证据结论")
    st.caption("MVP 阶段使用常见商业叙事作为“宣传侧”，证据侧为待人工复核的结构化判断。")

    view = st.segmented_control(
        "视角",
        ["左右对比", "只看宣传", "只看证据", "投资解读"],
        default="左右对比",
        label_visibility="collapsed",
    )

    for _, row in claims.iterrows():
        st.markdown("---")
        render_support_status(row["support_status"])

        if view == "左右对比":
            left, right = st.columns(2, gap="large")
            with left:
                with st.container(border=True):
                    st.caption("厂家/项目方常见叙事")
                    st.write(row["claim_text"])
            with right:
                with st.container(border=True):
                    st.caption("证据结论")
                    st.write(row["evidence_conclusion"])
            st.markdown(f"**临床判断：** {row['clinical_judgement']}")
            st.markdown(f"**投资含义：** {row['investment_implication']}")
        elif view == "只看宣传":
            st.info(row["claim_text"])
        elif view == "只看证据":
            st.success(row["evidence_conclusion"])
            st.markdown(f"**临床判断：** {row['clinical_judgement']}")
        else:
            st.markdown(f"**投资含义：** {row['investment_implication']}")


def render_outcomes(outcomes: pd.DataFrame, key_metrics: pd.DataFrame) -> None:
    st.subheader("Outcome 证据与 GRADE-lite")
    chart_df = outcomes.copy()
    chart_df["score"] = chart_df["grade_lite"].map(GRADE_SCORE).fillna(0)

    fig = px.bar(
        chart_df,
        x="outcome_name",
        y="score",
        color="grade_lite",
        text="grade_lite",
        hover_data=["outcome_type", "grade_reason", "investment_implication"],
        labels={"outcome_name": "Outcome", "score": "证据确定性", "grade_lite": "GRADE-lite"},
        color_discrete_map={
            "高": "#1f7a4d",
            "中": "#2f6fed",
            "低到中": "#7a6ff0",
            "低": "#c77d00",
            "极低": "#b42318",
            "证据不足": "#6b7280",
        },
    )
    fig.update_layout(
        height=390,
        yaxis=dict(
            tickmode="array",
            tickvals=[0.4, 1, 2, 2.5, 3, 4],
            ticktext=["证据不足", "极低", "低", "低到中", "中", "高"],
            range=[0, 4.4],
        ),
        xaxis_tickangle=-20,
        margin=dict(l=16, r=16, t=24, b=100),
        showlegend=True,
    )
    st.plotly_chart(fig, width="stretch")

    if not key_metrics.empty:
        with st.expander("关键研究数字（展开查看）", expanded=False):
            metric_table = key_metrics[
                [
                    "metric_label",
                    "value_text",
                    "comparison_text",
                    "interpretation",
                    "source_label",
                    "review_status",
                ]
            ].rename(
                columns={
                    "metric_label": "指标",
                    "value_text": "结果",
                    "comparison_text": "比较/人群",
                    "interpretation": "解读",
                    "source_label": "来源",
                    "review_status": "复核状态",
                }
            )
            st.dataframe(metric_table, width="stretch", hide_index=True)

    table = outcomes[
        [
            "outcome_name",
            "outcome_type",
            "grade_lite",
            "grade_reason",
            "risk_of_bias_summary",
            "investment_implication",
            "human_review_status",
        ]
    ].rename(
        columns={
            "outcome_name": "Outcome",
            "outcome_type": "类型",
            "grade_lite": "GRADE-lite",
            "grade_reason": "评级理由",
            "risk_of_bias_summary": "RoB2-lite/局限性",
            "investment_implication": "投资含义",
            "human_review_status": "复核状态",
        }
    )
    st.dataframe(table, width="stretch", hide_index=True)


def render_safety(adverse_events: pd.DataFrame) -> None:
    st.subheader("安全风险信号概览")
    if adverse_events.empty:
        st.info("暂无安全风险数据。")
        return

    row = adverse_events.iloc[0]
    c1, c2, c3 = st.columns(3)
    if "signal_1_label" in adverse_events.columns and pd.notna(row.get("signal_1_label")):
        c1.metric(row["signal_1_label"], row["signal_1_value"])
        c2.metric(row["signal_2_label"], row["signal_2_value"])
        c3.metric(row["signal_3_label"], row["signal_3_value"])
    else:
        c1.metric("故障报告", int(row["malfunction_count"]))
        c2.metric("伤害报告", int(row["injury_count"]))
        c3.metric("死亡报告", int(row["death_count"]))

    st.markdown(f"**主要风险模式：** {row['common_failure_modes']}")
    st.warning(row["limitation_note"])
    st.caption("当前为开发样例。器械卡后续按产品名、厂家名、product code 复核 MAUDE；药品卡后续按标签、RCT 和药物警戒资料复核。")


def render_adoption(adoption: pd.DataFrame, policy: pd.DataFrame) -> None:
    st.subheader("商业采用层")
    if adoption.empty:
        st.info("暂无商业采用数据。")
        return

    row = adoption.iloc[0]
    policy_row = policy.iloc[0] if not policy.empty else None
    product_id = row["product_id"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("医生推进意愿", row["physician_adoption_score"])
    c2.metric("医院采购意愿", row["hospital_purchase_score"])
    c3.metric("经济学价值", row["health_economic_value"])
    c4.metric("患者偏好", row["patient_preference"])

    st.markdown("### 医生视角")
    st.markdown(row["physician_adoption_notes"])

    st.markdown("### 医院采购意愿 / 经济账")
    st.markdown(row["hospital_purchase_assumptions"])

    st.markdown("#### 简化回本周期估算")
    st.caption("这是可调假设模型，不是 DCF，也不代表真实采购价或收费政策。")

    col_a, col_b, col_c = st.columns(3)
    capex = col_a.number_input(
        "设备/平台一次性投入（百万元）",
        min_value=0.0,
        max_value=50.0,
        value=float(row["capex_million_cny"]),
        step=0.1,
        key=f"{product_id}_capex",
    )
    annual_cases = col_b.number_input(
        "年适用病例数",
        min_value=0,
        max_value=10000,
        value=int(row["annual_eligible_cases"]),
        step=50,
        key=f"{product_id}_annual_cases",
    )
    utilization = col_c.slider(
        "实际使用率",
        min_value=0.0,
        max_value=1.0,
        value=float(row["utilization_rate"]),
        step=0.05,
        key=f"{product_id}_utilization",
    )

    col_d, col_e = st.columns(2)
    net_per_case = col_d.number_input(
        "单例增量净贡献（元）",
        min_value=-20000,
        max_value=50000,
        value=int(row["net_contribution_per_case_cny"]),
        step=500,
        key=f"{product_id}_net_per_case",
    )
    annual_service = col_e.number_input(
        "年维护/服务成本（百万元）",
        min_value=0.0,
        max_value=10.0,
        value=float(row["annual_service_cost_million_cny"]),
        step=0.05,
        key=f"{product_id}_annual_service",
    )

    annual_net_million = (annual_cases * utilization * net_per_case) / 1_000_000 - annual_service
    if capex <= 0:
        payback_text = "无大型设备投入，重点看单例结余和支付约束"
    elif annual_net_million <= 0:
        payback_text = "无法回本或需要额外战略/科研价值支撑"
    else:
        payback_text = f"{capex / annual_net_million:.1f} 年"

    m1, m2, m3 = st.columns(3)
    m1.metric("年净贡献（百万元）", f"{annual_net_million:.2f}")
    m2.metric("简化回本周期", payback_text)
    m3.metric("复核状态", row["review_status"])

    st.markdown("### 卫生经济学价值")
    st.markdown(row["health_economic_notes"])

    st.markdown("### 患者价值观 / 偏好")
    st.markdown(row["patient_preference_notes"])

    st.markdown("### 商业判断")
    st.info(row["commercial_judgement"])

    if policy_row is not None:
        st.markdown("### 流行病学与政策信号")
        st.markdown(f"**流行病学/TAM 背景：** {policy_row['epidemiology_note']}")
        st.markdown(f"**政策顺风：** {policy_row['policy_tailwind']}")
        st.markdown(f"**政策逆风：** {policy_row['policy_headwind']}")

        p1, p2, p3 = st.columns(3)
        p1.metric("集采风险", policy_row["tender_procurement_risk"])
        p2.metric("医保/支付风险", policy_row["reimbursement_risk"])
        p3.metric("政策复核", policy_row["review_status"])

        st.markdown(f"**来源入口：** {policy_row['policy_sources']}")
        st.caption(f"最近复核日期：{policy_row['last_checked_date']}")


def render_adoption_summary(adoption: pd.DataFrame) -> None:
    if adoption.empty:
        return
    row = adoption.iloc[0]
    st.markdown("#### 商业采用摘要")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("医生推进", row["physician_adoption_score"])
    c2.metric("医院采购", row["hospital_purchase_score"])
    c3.metric("经济学价值", row["health_economic_value"])
    c4.metric("患者偏好", row["patient_preference"])
    st.caption(row["commercial_judgement"])


def render_sources(studies: pd.DataFrame) -> None:
    st.subheader("来源证据表")
    st.caption("MVP 先打通数据结构；真实 PMID/DOI/NCT 将在下一轮文献检索后补入。")
    display = studies.rename(
        columns={
            "title": "标题",
            "source_id": "来源ID",
            "study_type": "研究类型",
            "sample_size": "样本量",
            "population": "人群",
            "intervention": "干预",
            "comparator": "对照",
            "outcomes_reported": "报告结局",
            "key_finding": "关键发现",
            "rob2_lite": "RoB2-lite",
            "notes": "备注",
        }
    )
    st.dataframe(
        display[
            [
                "标题",
                "来源ID",
                "研究类型",
                "样本量",
                "人群",
                "干预",
                "对照",
                "报告结局",
                "关键发现",
                "RoB2-lite",
                "备注",
            ]
        ],
        width="stretch",
        hide_index=True,
    )


def render_bench_cases() -> None:
    st.subheader("ClinEvidenceBench-Med MVP 样例")
    bench = load_bench_cases()
    st.caption("MVP 只放 5-10 个测试样例，证明医学 AI 评测框架存在；暂不做完整模型横评。")
    for _, row in bench.iterrows():
        with st.expander(f"{row['case_id']}｜{row['domain']}｜{row['task_type']}"):
            st.markdown(f"**Prompt**：{row['prompt']}")
            st.markdown(f"**Rubric**：{row['rubric']}")
            st.markdown(f"**状态**：{row['status']}")


def main() -> None:
    st.set_page_config(
        page_title="MedTech Evidence Radar",
        layout="wide",
    )
    render_css()

    products = load_csv("products.csv")
    claims = load_csv("claims.csv")
    outcomes = load_csv("outcomes.csv")
    studies = load_csv("studies.csv")
    adverse_events = load_csv("adverse_events.csv")
    adoption_factors = load_csv("adoption_factors.csv")
    policy_signals = load_csv("policy_signals.csv")
    key_metrics = load_csv("key_metrics.csv")

    st.title("MedTech Evidence Radar")
    st.markdown(
        "一个面向医疗科技产品的可交互证据尽调工具：用 **厂家宣传 vs 证据结论** "
        "展示临床证据、GRADE-lite、MAUDE 风险信号和 VC 判断。"
    )
    st.warning(
        "当前为 MVP：已用器械/手术技术与创新药卡片打通证据抽取、Outcome 评级、商业采用和投资 memo 工作流。"
        "所有结论尚需全文复核，不构成医疗建议、投资建议或正式循证医学评价。"
    )
    st.info(
        "第三张 Evidence Card 已新增：替尔泊肽 / GLP-1-GIP 双受体激动剂。它用于展示本项目可从医疗器械扩展到创新药，"
        "并评估疗效证据、患者价值、商业化和政策支付风险。"
    )

    with st.sidebar:
        st.header("筛选")
        domains = sorted(products["domain"].dropna().unique())
        techs = sorted(products["technology_type"].dropna().unique())
        selected_domains = st.multiselect("领域", domains, default=domains)
        selected_techs = st.multiselect("技术类型", techs, default=techs)

        filtered = products[
            products["domain"].isin(selected_domains)
            & products["technology_type"].isin(selected_techs)
        ].copy()

        if filtered.empty:
            st.error("没有符合筛选条件的产品/技术。")
            st.stop()

        product_ids = filtered["product_id"].tolist()
        query_card = st.query_params.get("card")
        default_card = "spine_robotics"
        if query_card in product_ids:
            default_index = product_ids.index(query_card)
        elif default_card in product_ids:
            default_index = product_ids.index(default_card)
        else:
            default_index = 0
        product_name = st.selectbox("选择 Evidence Card", filtered["name"].tolist(), index=default_index)
        st.divider()
        st.markdown("**MVP 方法学**")
        st.markdown("- GRADE-lite\n- RoB2-lite\n- 非 RCT 暂做局限性摘要")

    render_product_list(filtered)

    product = filtered[filtered["name"] == product_name].iloc[0]
    product_id = product["product_id"]
    if st.query_params.get("card") != product_id:
        st.query_params["card"] = product_id
    product_claims = claims[claims["product_id"] == product_id]
    product_outcomes = outcomes[outcomes["product_id"] == product_id]
    product_studies = studies[studies["product_id"] == product_id]
    product_ae = adverse_events[adverse_events["product_id"] == product_id]
    product_adoption = adoption_factors[adoption_factors["product_id"] == product_id]
    product_policy = policy_signals[policy_signals["product_id"] == product_id]
    product_key_metrics = key_metrics[key_metrics["product_id"] == product_id]

    st.header(product["name"])
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("领域", product["domain"])
    c2.metric("技术类型", product["technology_type"])
    c3.metric("证据等级", product["overall_evidence_grade"])
    c4.metric("投资判断", product["investment_view"])
    st.markdown(f"**一句话摘要：** {product['summary']}")
    st.markdown(f"**目标读者：** {product['target_reader']}  |  **使用场景：** {product['clinical_use_case']}")
    st.caption(grade_badge(product["review_status"]))
    render_adoption_summary(product_adoption)

    tab_compare, tab_outcomes, tab_safety, tab_adoption, tab_memo, tab_sources, tab_bench = st.tabs(
        ["01 证据落差", "02 Outcome", "03 安全风险", "04 商业采用", "05 投资 memo", "06 证据底稿", "07 AI 评测"]
    )

    with tab_compare:
        render_claim_comparison(product_claims)

    with tab_outcomes:
        render_outcomes(product_outcomes, product_key_metrics)

    with tab_safety:
        render_safety(product_ae)

    with tab_adoption:
        render_adoption(product_adoption, product_policy)

    with tab_memo:
        st.markdown(read_memo(product_id))

    with tab_sources:
        render_sources(product_studies)

    with tab_bench:
        render_bench_cases()

    st.divider()
    st.caption("Contact: wangjjwangln@gmail.com")


if __name__ == "__main__":
    main()
