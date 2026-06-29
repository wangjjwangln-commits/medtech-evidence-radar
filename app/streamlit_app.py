from __future__ import annotations

import hashlib
import json
from datetime import date
from html import escape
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

CLAIM_BRIEFS = {
    "c_spine_001": {
        "claim": "置钉精度更高",
        "evidence": "RCT/meta 支持影像学置钉精度提升；硬临床获益仍未证实。",
        "clinical": "是真技术信号，但不能直接等同于安全性改善。",
        "investment": "可进尽调，重点追问复杂病例价值和硬终点。",
    },
    "c_spine_002": {
        "claim": "减少术者辐射",
        "evidence": "术者辐射下降有支持；患者和全流程辐射仍需拆分。",
        "clinical": "对医生采用有吸引力，但要看是否拖慢流程。",
        "investment": "可做采用卖点，不宜作为核心投资主轴。",
    },
    "c_spine_003": {
        "claim": "提升手术效率",
        "evidence": "手术时间证据不稳定，部分研究相当或更长。",
        "clinical": "效率高度依赖团队磨合、注册流程和病例复杂度。",
        "investment": "必须用中心访谈和真实世界流程数据验证。",
    },
    "c_spine_004": {
        "claim": "提升手术安全性",
        "evidence": "并发症、再手术率和 PROMs 证据仍不足。",
        "clinical": "不能从“更准”直接推导到“更安全”。",
        "investment": "宣传强度下调，尽调转向硬终点和故障处置。",
    },
    "c_vertebral_001": {
        "claim": "快速缓解疼痛",
        "evidence": "急性重痛人群可能获益；sham RCT 结论存在分歧。",
        "clinical": "关键是选对急性、责任椎体明确、重痛患者。",
        "investment": "真实需求存在，但市场叙事应收窄。",
    },
    "c_vertebral_002": {
        "claim": "降低后续骨折",
        "evidence": "现有 RCT 不能证明降低新发或邻近骨折风险。",
        "clinical": "后续骨折更多取决于骨质疏松长期管理。",
        "investment": "不宜作为核心卖点，应绑定长期管理方案。",
    },
    "c_vertebral_003": {
        "claim": "微创且并发症少",
        "evidence": "微创属性明确；骨水泥渗漏和低频重症风险需监测。",
        "clinical": "多数渗漏可能无症状，但低频事件影响大。",
        "investment": "材料、黏度控制和术者培训可能形成壁垒。",
    },
    "c_vertebral_004": {
        "claim": "适合多数压缩骨折",
        "evidence": "证据不支持常规泛化，获益更可能集中在窄人群。",
        "clinical": "核心问题在于最适合的使用人群与应用场景。",
        "investment": "适应症过宽会放大支付和监管风险。",
    },
    "c_tirz_001": {
        "claim": "接近手术级减重",
        "evidence": "72 周减重幅度强，但长期维持和停药反弹仍关键。",
        "clinical": "患者可感知的强疗效，需同步看合并症改善。",
        "investment": "需求信号强，估值不能只看短期减重百分比。",
    },
    "c_tirz_002": {
        "claim": "改善糖代谢",
        "evidence": "HbA1c 和体重改善证据强；长期疾病修饰仍需观察。",
        "clinical": "使产品从减重扩展到慢病管理入口。",
        "investment": "抬高商业天花板，也带来支付压力。",
    },
    "c_tirz_003": {
        "claim": "适合长期泛化使用",
        "evidence": "停药反弹明显，泛化使用受依从性和支付限制。",
        "clinical": "适应症边界越宽，滥用和长期安全性问题越突出。",
        "investment": "应分层商业化，高风险合并症人群更可信。",
    },
    "c_tirz_004": {
        "claim": "扩展到 OSA 等并发症",
        "evidence": "OSA 终点已有支持，但每个适应症需单独验证。",
        "clinical": "适应症扩展不能无差别外推。",
        "investment": "支持平台想象，但准入路径要逐项拆解。",
    },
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


def load_model_eval_cases() -> list[dict]:
    path = DATA_DIR / "model_eval_samples.json"
    return json.loads(path.read_text(encoding="utf-8"))


def load_imagination_spaces() -> dict[str, dict]:
    path = DATA_DIR / "imagination_spaces.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    return {row["product_id"]: row for row in rows}


def load_target_dossiers() -> dict[str, dict]:
    path = DATA_DIR / "target_diligence.json"
    if not path.exists():
        return {}
    rows = json.loads(path.read_text(encoding="utf-8"))
    return {row["product_id"]: row for row in rows}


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
    st.markdown(
        """
        <style>
        .target-hero {
            border: 1px solid rgba(128, 128, 128, 0.24);
            border-radius: 10px;
            padding: 1.1rem 1.2rem;
            margin: 0.35rem 0 1rem 0;
            background: var(--secondary-background-color, rgba(128, 128, 128, 0.08));
        }
        .project-positioning {
            color: var(--text-color, inherit);
            font-size: 1.02rem;
            line-height: 1.55;
            font-weight: 700;
            margin: -0.25rem 0 1rem 0;
            opacity: 0.92;
        }
        .target-title {
            color: var(--text-color, inherit);
            font-size: 1.55rem;
            font-weight: 700;
            line-height: 1.25;
            margin-bottom: 0.35rem;
        }
        .target-decision-row {
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.62rem;
            margin: 0.42rem 0 0.62rem 0;
        }
        .tier-pill {
            display: inline-flex;
            align-items: center;
            border-radius: 999px;
            padding: 0.24rem 0.72rem;
            font-size: 0.82rem;
            font-weight: 800;
            letter-spacing: 0;
            border: 1px solid rgba(128, 128, 128, 0.24);
            white-space: nowrap;
        }
        .tier-conviction {
            color: #256f52;
            border-color: rgba(37, 111, 82, 0.36);
            background: rgba(37, 111, 82, 0.10);
        }
        .tier-diligence {
            color: #315f9d;
            border-color: rgba(49, 95, 157, 0.36);
            background: rgba(49, 95, 157, 0.10);
        }
        .tier-watch {
            color: #936017;
            border-color: rgba(147, 96, 23, 0.34);
            background: rgba(147, 96, 23, 0.10);
        }
        .tier-avoid {
            color: #a13f39;
            border-color: rgba(161, 63, 57, 0.34);
            background: rgba(161, 63, 57, 0.10);
        }
        .decision-reason {
            color: var(--text-color, inherit);
            font-size: 0.94rem;
            line-height: 1.5;
            opacity: 0.82;
            flex: 1 1 18rem;
        }
        .target-verdict {
            color: var(--text-color, inherit);
            font-size: 1.02rem;
            line-height: 1.65;
            opacity: 0.86;
        }
        .method-summary {
            border: 1px solid rgba(128, 128, 128, 0.20);
            border-radius: 8px;
            padding: 0.74rem 0.88rem;
            margin: -0.25rem 0 0.85rem 0;
            background: rgba(128, 128, 128, 0.045);
            color: var(--text-color, inherit);
            line-height: 1.52;
        }
        .method-label {
            display: inline-flex;
            align-items: center;
            font-size: 0.76rem;
            font-weight: 800;
            margin-right: 0.58rem;
            opacity: 0.62;
        }
        .method-text {
            font-size: 0.9rem;
            opacity: 0.84;
        }
        .quick-read-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 0.65rem;
            margin: -0.2rem 0 0.85rem 0;
        }
        .quick-read-card {
            border: 1px solid rgba(128, 128, 128, 0.20);
            border-radius: 8px;
            padding: 0.78rem 0.86rem;
            background: var(--secondary-background-color, rgba(128, 128, 128, 0.07));
        }
        .quick-read-label {
            color: var(--text-color, inherit);
            font-size: 0.76rem;
            font-weight: 800;
            margin-bottom: 0.28rem;
            opacity: 0.58;
        }
        .quick-read-value {
            color: var(--text-color, inherit);
            font-size: 0.94rem;
            font-weight: 700;
            line-height: 1.45;
        }
        .quick-read-support {
            border-left: 3px solid rgba(37, 111, 82, 0.56);
        }
        .quick-read-risk {
            border-left: 3px solid rgba(161, 63, 57, 0.52);
        }
        .quick-read-action {
            border-left: 3px solid rgba(49, 95, 157, 0.52);
        }
        .target-fact-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.65rem;
            margin: 0.55rem 0 1.2rem 0;
        }
        .target-fact {
            border: 1px solid rgba(128, 128, 128, 0.22);
            border-radius: 8px;
            padding: 0.72rem 0.82rem;
            background: var(--secondary-background-color, rgba(128, 128, 128, 0.08));
        }
        .target-fact-label {
            color: var(--text-color, inherit);
            font-size: 0.78rem;
            margin-bottom: 0.28rem;
            opacity: 0.62;
        }
        .target-fact-value {
            color: var(--text-color, inherit);
            font-size: 1.05rem;
            font-weight: 700;
            line-height: 1.25;
        }
        .target-fact-note {
            color: var(--text-color, inherit);
            font-size: 0.76rem;
            line-height: 1.45;
            margin-top: 0.28rem;
            opacity: 0.66;
        }
        .fusion-heading {
            color: var(--text-color, inherit);
            font-size: 1.15rem;
            font-weight: 700;
            margin: 1rem 0 0.45rem 0;
        }
        .fusion-matrix {
            border: 1px solid rgba(128, 128, 128, 0.22);
            border-radius: 10px;
            overflow: hidden;
            margin-bottom: 0.55rem;
            background: var(--background-color, transparent);
        }
        .fusion-row {
            display: grid;
            grid-template-columns: 1.18fr 0.82fr 0.95fr 0.85fr;
            border-top: 1px solid rgba(128, 128, 128, 0.16);
        }
        .fusion-row:first-child {
            border-top: 0;
        }
        .fusion-head {
            background: var(--secondary-background-color, rgba(128, 128, 128, 0.08));
            color: var(--text-color, inherit);
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0;
            opacity: 0.7;
        }
        .fusion-cell {
            padding: 0.78rem 0.86rem;
            border-left: 1px solid rgba(128, 128, 128, 0.14);
            color: var(--text-color, inherit);
            font-size: 0.9rem;
            line-height: 1.55;
        }
        .fusion-cell:first-child {
            border-left: 0;
        }
        .mobile-cell-label {
            display: none;
        }
        .fusion-claim {
            color: var(--text-color, inherit);
            font-weight: 700;
            margin-bottom: 0.28rem;
        }
        .fusion-subhead {
            color: var(--text-color, inherit);
            font-size: 0.74rem;
            font-weight: 700;
            margin: 0.55rem 0 0.22rem 0;
            opacity: 0.58;
        }
        .fusion-subhead:first-child {
            margin-top: 0;
        }
        .fusion-muted {
            color: var(--text-color, inherit);
            font-size: 0.82rem;
            line-height: 1.48;
            opacity: 0.66;
        }
        .fusion-summary {
            color: var(--text-color, inherit);
            font-size: 0.92rem;
            line-height: 1.48;
            margin-top: 0.42rem;
            opacity: 0.88;
        }
        .fusion-action {
            color: var(--text-color, inherit);
            font-size: 0.92rem;
            line-height: 1.5;
            font-weight: 700;
        }
        .fusion-industry {
            color: var(--text-color, inherit);
            font-size: 0.9rem;
            line-height: 1.48;
            opacity: 0.84;
        }
        .fusion-detail-row {
            border-top: 1px solid rgba(128, 128, 128, 0.12);
            padding: 0.55rem 0.86rem 0.68rem 0.86rem;
            background: rgba(128, 128, 128, 0.035);
        }
        .fusion-detail-row details {
            color: var(--text-color, inherit);
        }
        .fusion-detail-row summary {
            cursor: pointer;
            font-size: 0.82rem;
            font-weight: 700;
            opacity: 0.72;
        }
        .fusion-detail-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 0.75rem;
            margin-top: 0.65rem;
        }
        .fusion-detail-title {
            font-size: 0.74rem;
            font-weight: 700;
            opacity: 0.6;
            margin-bottom: 0.22rem;
        }
        .fusion-detail-text {
            font-size: 0.86rem;
            line-height: 1.52;
            opacity: 0.84;
        }
        .fusion-evidence {
            color: var(--text-color, inherit);
            font-size: 0.9rem;
            line-height: 1.56;
        }
        .fusion-gap {
            border-left: 2px solid rgba(166, 106, 24, 0.5);
            padding-left: 0.62rem;
            margin-top: 0.48rem;
            color: var(--text-color, inherit);
            opacity: 0.82;
        }
        .vc-badge {
            display: inline-flex;
            align-items: center;
            border-radius: 999px;
            border: 1px solid #d1d5db;
            padding: 0.16rem 0.55rem;
            font-size: 0.82rem;
            font-weight: 700;
            white-space: nowrap;
        }
        .vc-badge-leader {
            color: #2e8f5f;
            border-color: rgba(46, 143, 95, 0.36);
            background: rgba(46, 143, 95, 0.10);
        }
        .vc-badge-verify {
            color: #3b6fb6;
            border-color: rgba(59, 111, 182, 0.36);
            background: rgba(59, 111, 182, 0.10);
        }
        .vc-badge-gap {
            color: #a66a18;
            border-color: rgba(166, 106, 24, 0.34);
            background: rgba(166, 106, 24, 0.10);
        }
        .vc-badge-risk {
            color: #b14a42;
            border-color: rgba(177, 74, 66, 0.34);
            background: rgba(177, 74, 66, 0.10);
        }
        .vc-badge-neutral {
            color: var(--text-color, inherit);
            border-color: rgba(128, 128, 128, 0.24);
            background: rgba(128, 128, 128, 0.08);
        }
        .evidence-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 0.7rem;
            margin: 0.45rem 0 1rem 0;
        }
        .evidence-card {
            border: 1px solid rgba(128, 128, 128, 0.22);
            border-radius: 8px;
            padding: 0.86rem 0.92rem;
            background: var(--secondary-background-color, rgba(128, 128, 128, 0.08));
            color: var(--text-color, inherit);
        }
        .evidence-topline {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.5rem;
            margin-bottom: 0.48rem;
        }
        .evidence-category {
            font-size: 0.76rem;
            font-weight: 700;
            opacity: 0.58;
        }
        .evidence-source {
            font-weight: 700;
            font-size: 0.96rem;
            line-height: 1.35;
            margin-bottom: 0.58rem;
        }
        .evidence-label {
            font-size: 0.74rem;
            font-weight: 700;
            opacity: 0.56;
            margin-top: 0.46rem;
            margin-bottom: 0.12rem;
        }
        .evidence-text {
            font-size: 0.88rem;
            line-height: 1.5;
            opacity: 0.86;
        }
        .evidence-card details {
            margin-top: 0.56rem;
            font-size: 0.84rem;
            line-height: 1.48;
        }
        .evidence-card summary {
            cursor: pointer;
            font-weight: 700;
            opacity: 0.68;
        }
        .source-meta-row {
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.42rem;
            margin: -0.22rem 0 0.52rem 0;
        }
        .source-pill {
            display: inline-flex;
            align-items: center;
            border-radius: 999px;
            padding: 0.12rem 0.48rem;
            font-size: 0.72rem;
            font-weight: 800;
            border: 1px solid rgba(128, 128, 128, 0.24);
            color: var(--text-color, inherit);
            background: rgba(128, 128, 128, 0.06);
            white-space: nowrap;
        }
        .source-pill-primary {
            color: #256f52;
            border-color: rgba(37, 111, 82, 0.32);
            background: rgba(37, 111, 82, 0.08);
        }
        .source-pill-regulatory {
            color: #315f9d;
            border-color: rgba(49, 95, 157, 0.32);
            background: rgba(49, 95, 157, 0.08);
        }
        .source-pill-secondary {
            color: #936017;
            border-color: rgba(147, 96, 23, 0.30);
            background: rgba(147, 96, 23, 0.08);
        }
        .source-trust {
            color: var(--text-color, inherit);
            font-size: 0.75rem;
            font-weight: 700;
            opacity: 0.56;
        }
        .source-trust-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.56rem;
            margin: 0.35rem 0 0.9rem 0;
        }
        .source-trust-card {
            border: 1px solid rgba(128, 128, 128, 0.20);
            border-radius: 8px;
            padding: 0.68rem 0.76rem;
            background: var(--secondary-background-color, rgba(128, 128, 128, 0.07));
        }
        .source-trust-type {
            color: var(--text-color, inherit);
            font-size: 0.86rem;
            font-weight: 800;
            line-height: 1.35;
        }
        .source-trust-count {
            color: var(--text-color, inherit);
            font-size: 0.76rem;
            margin-top: 0.25rem;
            opacity: 0.62;
        }
        .evidence-link {
            display: inline-block;
            margin-top: 0.35rem;
            font-size: 0.84rem;
        }
        .quick-asks {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.65rem;
            margin: 0.55rem 0 0.6rem 0;
        }
        .quick-ask {
            border: 1px solid rgba(128, 128, 128, 0.22);
            border-radius: 8px;
            padding: 0.78rem 0.86rem;
            background: var(--secondary-background-color, rgba(128, 128, 128, 0.08));
        }
        .quick-ask-title {
            color: var(--text-color, inherit);
            font-weight: 700;
            font-size: 0.92rem;
            margin-bottom: 0.32rem;
        }
        .quick-ask-text {
            color: var(--text-color, inherit);
            font-size: 0.88rem;
            line-height: 1.5;
            opacity: 0.78;
        }
        .memo-header {
            border: 1px solid rgba(128, 128, 128, 0.22);
            border-radius: 10px;
            padding: 1rem 1.05rem;
            margin: 0.35rem 0 0.9rem 0;
            background: var(--secondary-background-color, rgba(128, 128, 128, 0.08));
        }
        .memo-title-row {
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.58rem;
            margin-bottom: 0.52rem;
        }
        .memo-title {
            color: var(--text-color, inherit);
            font-size: 1.08rem;
            font-weight: 800;
            line-height: 1.35;
        }
        .memo-reason {
            color: var(--text-color, inherit);
            font-size: 0.94rem;
            line-height: 1.55;
            opacity: 0.82;
        }
        .memo-grid {
            display: grid;
            grid-template-columns: minmax(0, 1.25fr) minmax(0, 0.85fr);
            gap: 0.82rem;
            margin: 0.2rem 0 0.8rem 0;
        }
        .memo-panel {
            border: 1px solid rgba(128, 128, 128, 0.20);
            border-radius: 8px;
            padding: 0.86rem 0.92rem;
            background: var(--background-color, transparent);
        }
        .memo-panel-title {
            color: var(--text-color, inherit);
            font-size: 0.86rem;
            font-weight: 800;
            margin-bottom: 0.58rem;
            opacity: 0.72;
        }
        .memo-logic-item {
            display: grid;
            grid-template-columns: auto minmax(0, 1fr);
            gap: 0.58rem;
            padding: 0.58rem 0;
            border-top: 1px solid rgba(128, 128, 128, 0.13);
            align-items: start;
        }
        .memo-logic-item:first-of-type {
            border-top: 0;
            padding-top: 0;
        }
        .memo-logic-text,
        .memo-risk-item,
        .memo-source-item {
            color: var(--text-color, inherit);
            font-size: 0.91rem;
            line-height: 1.5;
            opacity: 0.86;
        }
        .memo-risk-item {
            padding: 0.42rem 0;
            border-top: 1px solid rgba(128, 128, 128, 0.13);
        }
        .memo-risk-item:first-of-type {
            border-top: 0;
            padding-top: 0;
        }
        .memo-source-item {
            margin: 0.36rem 0;
        }
        .memo-source-item a {
            text-decoration: none;
        }
        .interview-hero {
            border: 1px solid rgba(128, 128, 128, 0.22);
            border-radius: 10px;
            padding: 1rem 1.05rem;
            background: var(--secondary-background-color, rgba(128, 128, 128, 0.08));
            margin: 0.25rem 0 0.85rem 0;
        }
        .interview-title {
            color: var(--text-color, inherit);
            font-size: 1.08rem;
            font-weight: 800;
            line-height: 1.35;
            margin-bottom: 0.36rem;
        }
        .interview-text {
            color: var(--text-color, inherit);
            font-size: 0.94rem;
            line-height: 1.55;
            opacity: 0.84;
        }
        .interview-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 0.72rem;
            margin: 0.45rem 0 0.9rem 0;
        }
        .interview-card {
            border: 1px solid rgba(128, 128, 128, 0.20);
            border-radius: 8px;
            padding: 0.86rem 0.92rem;
            background: var(--background-color, transparent);
        }
        .interview-card-title {
            color: var(--text-color, inherit);
            font-size: 0.92rem;
            font-weight: 800;
            margin-bottom: 0.44rem;
        }
        .interview-card-text {
            color: var(--text-color, inherit);
            font-size: 0.9rem;
            line-height: 1.5;
            opacity: 0.82;
        }
        .interview-link-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-top: 0.55rem;
        }
        @media (max-width: 768px) {
            div[data-testid="stHorizontalBlock"] {
                gap: 0.5rem;
            }
            div[data-testid="stMetric"] {
                padding: 0.55rem 0.65rem;
            }
            div[data-testid="stDataFrame"] {
                font-size: 0.84rem;
            }
            .stTabs [data-baseweb="tab-list"] {
                overflow-x: auto;
                white-space: nowrap;
            }
            .stTabs [data-baseweb="tab"] {
                min-width: max-content;
            }
            .target-title {
                font-size: 1.32rem;
            }
            .target-fact-grid,
            .quick-read-grid,
            .quick-asks,
            .source-trust-grid,
            .evidence-grid,
            .memo-grid,
            .interview-grid {
                grid-template-columns: 1fr;
            }
            .fusion-row {
                display: block;
                border-top: 1px solid rgba(128, 128, 128, 0.2);
            }
            .fusion-head {
                display: none;
            }
            .fusion-cell {
                border-left: 0;
                border-top: 1px solid rgba(128, 128, 128, 0.14);
                padding: 0.62rem 0.75rem;
            }
            .fusion-cell:first-child {
                border-top: 0;
            }
            .mobile-cell-label {
                display: block;
                color: var(--text-color, inherit);
                font-size: 0.72rem;
                font-weight: 700;
                margin-bottom: 0.28rem;
                opacity: 0.55;
            }
            .fusion-detail-grid {
                grid-template-columns: 1fr;
            }
            div[data-testid="stCode"],
            div[data-testid="stCodeBlock"] {
                max-width: 100%;
            }
            div[data-testid="stCode"] pre,
            div[data-testid="stCode"] code,
            div[data-testid="stCodeBlock"] pre,
            div[data-testid="stCodeBlock"] code {
                white-space: pre-wrap !important;
                overflow-wrap: anywhere;
                word-break: break-word;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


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


def render_project_intro() -> None:
    with st.expander("项目说明与 MVP 边界", expanded=False):
        st.markdown(
            "医疗科技证据尽调工具：把 **厂家宣传 vs 证据结论**、GRADE-lite outcome、安全风险、商业采用和 AI 模型评测放在同一工作流。"
        )
        st.warning(
            "当前为 MVP：已用器械/手术技术与创新药卡片打通证据抽取、Outcome 评级、商业采用和投资 memo 工作流。"
            "所有结论尚需全文复核，不构成医疗建议、投资建议或正式循证医学评价。"
        )
        st.info(
            "第三张 Evidence Card 已新增：替尔泊肽 / GLP-1-GIP 双受体激动剂。它用于展示本项目可从医疗器械扩展到创新药，"
            "并评估疗效证据、患者价值、商业化和政策支付风险。"
        )


def render_project_imagination(space: dict | None, mobile_mode: bool = False) -> None:
    if not space:
        return

    st.markdown(space["one_liner"])


def badge_class(label: str) -> str:
    if label in {"行业领头", "公开支持", "证据支持", "公开强信号", "强项待拆分", "高", "中到高"}:
        return "vc-badge-leader"
    if label in {"跟随验证", "部分支持", "需公司材料", "部分公开", "中"}:
        return "vc-badge-verify"
    if label in {"尚待验证", "缺乏证据", "尚未证明", "未充分证明", "待复核", "低", "低到中", "待公司材料", "待持续跟踪"}:
        return "vc-badge-gap"
    if label in {"核心风险", "证据不足", "不可外推"}:
        return "vc-badge-risk"
    return "vc-badge-neutral"


def render_badge(label: str) -> str:
    return f'<span class="vc-badge {badge_class(label)}">{escape(label)}</span>'


def investment_decision(target: dict) -> dict:
    decision = target.get("investment_decision") or {}
    if decision:
        return decision

    view = target.get("investment_view", "")
    if "Watch" in view or "谨慎" in view:
        tier = "Watch"
    elif "Avoid" in view or "回避" in view:
        tier = "Avoid"
    elif "强信号" in view or "Conviction" in view:
        tier = "Conviction"
    else:
        tier = "Diligence"
    return {
        "tier": tier,
        "reason": target.get("homepage_verdict", target.get("one_liner", "")),
    }


def investment_tier_class(tier: str) -> str:
    normalized = tier.lower()
    if normalized == "conviction":
        return "tier-conviction"
    if normalized == "watch":
        return "tier-watch"
    if normalized == "avoid":
        return "tier-avoid"
    return "tier-diligence"


def render_investment_decision(target: dict) -> str:
    decision = investment_decision(target)
    tier = decision.get("tier", "Diligence")
    reason = decision.get("reason", target.get("one_liner", ""))
    return (
        '<div class="target-decision-row">'
        f'<span class="tier-pill {investment_tier_class(tier)}">{escape(tier)}</span>'
        f'<span class="decision-reason">{escape(reason)}</span>'
        "</div>"
    )


def render_methodology_summary() -> None:
    st.markdown(
        '<div class="method-summary">'
        '<span class="method-label">方法学摘要</span>'
        '<span class="method-text">本评估基于 GRADE-lite 证据分级 + RoB2-lite 偏倚评估；'
        '每个临床终点均标注证据确定性（高/中/低/极低）和偏倚风险，并区分厂家公开证据、行业证据与待公司复核材料。</span>'
        "</div>",
        unsafe_allow_html=True,
    )


def render_project_disclaimer() -> None:
    st.markdown(
        '<div class="method-summary">'
        '<span class="method-label">案例声明</span>'
        '<span class="method-text">当前案例以已上市或成熟产品为主，核心目的是用详实数据展示评估框架的工作流，'
        '验证判断逻辑。不直接构成一/二级市场投资建议。</span>'
        "</div>",
        unsafe_allow_html=True,
    )


def render_thirty_second_read(target: dict) -> None:
    items = target.get("thirty_second_read", [])
    if not items:
        return

    html = ['<div class="quick-read-grid">']
    for item in items:
        tone = item.get("tone", "action")
        if tone not in {"support", "risk", "action"}:
            tone = "action"
        html.append(
            f'<div class="quick-read-card quick-read-{tone}">'
            f'<div class="quick-read-label">{escape(item.get("label", ""))}</div>'
            f'<div class="quick-read-value">{escape(item.get("value", ""))}</div>'
            "</div>"
        )
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)


def memo_sources(target: dict, max_items: int = 5) -> list[dict]:
    sources: list[dict] = []
    for item in target.get("source_notes", []):
        sources.append(
            {
                "label": item.get("label", "公开来源"),
                "url": item.get("url", ""),
            }
        )
    for item in target.get("evidence_items", []):
        sources.append(
            {
                "label": item.get("source", "公开证据"),
                "url": item.get("url", ""),
            }
        )
    for item in target.get("source_coverage", []):
        sources.append(
            {
                "label": item.get("source_type", "公开来源"),
                "url": item.get("url", ""),
            }
        )

    deduped: list[dict] = []
    seen: set[tuple[str, str]] = set()
    for source in sources:
        key = (source.get("label", ""), source.get("url", ""))
        if key in seen or not source.get("label"):
            continue
        seen.add(key)
        deduped.append(source)
        if len(deduped) >= max_items:
            break
    return deduped


def canonical_source_type(item: dict) -> str:
    text = " ".join(
        str(item.get(key, ""))
        for key in ("category", "source", "source_type", "url")
    ).lower()
    if "cochrane" in text or "meta" in text or "systematic" in text or "系统综述" in text:
        return "系统综述/Meta"
    if "clinicaltrials" in text or "trial registration" in text or "试验登记" in text:
        return "试验登记"
    if "nmpa" in text or "注册证" in text:
        return "NMPA/注册证"
    if "fda" in text or "prescribing" in text or "label" in text or "pi.lilly" in text or "标签" in text:
        return "FDA/标签"
    if "openfda" in text or "maude" in text or "安全/风险" in text or "安全监测" in text:
        return "安全监测/标签"
    if (
        "pubmed" in text
        or "pmid" in text
        or "rct" in text
        or "nejm" in text
        or "jama" in text
        or "surmount" in text
        or "surpass" in text
    ):
        return "PubMed/RCT"
    if (
        "年报" in text
        or "财报" in text
        or "10-k" in text
        or "公告" in text
        or "sec.gov" in text
        or "cninfo" in text
        or "investor." in text
    ):
        return "公司公告/财报"
    if "官网" in text or "产品页" in text:
        return "公司官网"
    if "行业" in text or "媒体" in text or "二级资料" in text:
        return "行业/二级资料"
    return item.get("category") or item.get("source_type") or "公开来源"


def source_trust_level(source_type: str) -> str:
    if source_type in {"公司公告/财报", "FDA/标签", "NMPA/注册证", "PubMed/RCT", "系统综述/Meta"}:
        return "高"
    if source_type in {"试验登记", "安全监测/标签", "公司官网"}:
        return "中"
    if source_type == "行业/二级资料":
        return "低-中"
    return "待复核"


def source_pill_class(source_type: str) -> str:
    if source_type in {"PubMed/RCT", "系统综述/Meta"}:
        return "source-pill-primary"
    if source_type in {"FDA/标签", "NMPA/注册证", "试验登记", "安全监测/标签"}:
        return "source-pill-regulatory"
    if source_type in {"公司官网", "行业/二级资料"}:
        return "source-pill-secondary"
    return ""


def render_source_pill(source_type: str) -> str:
    return f'<span class="source-pill {source_pill_class(source_type)}">{escape(source_type)}</span>'


def all_public_sources(target: dict) -> list[dict]:
    sources: list[dict] = []
    for item in target.get("evidence_items", []):
        sources.append(item)
    for item in target.get("source_coverage", []):
        sources.append(item)
    for item in target.get("source_notes", []):
        sources.append(
            {
                "source": item.get("label", ""),
                "url": item.get("url", ""),
                "category": "公开资料入口",
            }
        )
    return sources


def render_source_trust_summary(target: dict) -> None:
    sources = all_public_sources(target)
    if not sources:
        return

    counts: dict[str, int] = {}
    for source in sources:
        source_type = canonical_source_type(source)
        counts[source_type] = counts.get(source_type, 0) + 1

    sorted_items = sorted(
        counts.items(),
        key=lambda pair: (source_trust_level(pair[0]) != "高", pair[0]),
    )
    html = ['<div class="source-trust-grid">']
    for source_type, count in sorted_items[:8]:
        html.append(
            '<div class="source-trust-card">'
            f'<div class="source-trust-type">{escape(source_type)}</div>'
            f'<div class="source-trust-count">{count} 条来源｜可信度：{escape(source_trust_level(source_type))}</div>'
            "</div>"
        )
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)


def streamlit_badge_color(label: str) -> str:
    if label in {"公开支持", "公开强信号", "证据支持", "行业领头", "强项待拆分"}:
        return "green"
    if label in {"部分公开", "部分支持", "跟随验证", "需公司材料"}:
        return "blue"
    if label in {"尚待验证", "未充分证明", "尚未证明", "缺乏证据", "待复核"}:
        return "orange"
    if label in {"证据不足", "核心风险", "不可外推"}:
        return "red"
    return "gray"


def render_target_facts(target: dict) -> None:
    facts = target.get("public_data_summary", [])
    if not facts:
        return

    fact_html = ['<div class="target-fact-grid">']
    for fact in facts:
        fact_html.append(
            '<div class="target-fact">'
            f'<div class="target-fact-label">{escape(fact["label"])}</div>'
            f'<div class="target-fact-value">{escape(fact["value"])}</div>'
            f'<div class="target-fact-note">{escape(fact.get("note", ""))}</div>'
            "</div>"
        )
    fact_html.append("</div>")
    st.markdown("".join(fact_html), unsafe_allow_html=True)


def render_fused_investment_matrix(target: dict) -> None:
    rows = target.get("decision_matrix", [])
    if not rows:
        return

    html = [
        '<div class="fusion-heading">厂家宣传VS证据结论</div>',
        '<div class="fusion-matrix">',
        '<div class="fusion-row fusion-head">',
        '<div class="fusion-cell">厂家宣传</div>',
        '<div class="fusion-cell">证据结论</div>',
        '<div class="fusion-cell">行业证据</div>',
        '<div class="fusion-cell">投资动作</div>',
        "</div>",
    ]
    for row in rows:
        conclusion = row.get("matrix_conclusion", row.get("company_evidence_level", row.get("support", "")))
        summary = row.get("matrix_summary", row.get("manufacturer_evidence", ""))
        industry_summary = row.get("industry_summary", row.get("industry", ""))
        manufacturer_claim = row.get("manufacturer_claim", row.get("manufacturer", row.get("claim", "")))
        html.extend(
            [
                '<div class="fusion-row">',
                '<div class="fusion-cell">',
                '<div class="mobile-cell-label">厂家宣传</div>',
                f'<div class="fusion-claim">{escape(row["claim"])}</div>',
                f'<div class="fusion-muted">{escape(manufacturer_claim)}</div>',
                "</div>",
                '<div class="fusion-cell">',
                '<div class="mobile-cell-label">证据结论</div>',
                f'{render_badge(conclusion) if conclusion else ""}',
                f'<div class="fusion-summary">{escape(summary)}</div>',
                "</div>",
                '<div class="fusion-cell">',
                '<div class="mobile-cell-label">行业证据</div>',
                f'<div class="fusion-industry">{escape(industry_summary)}</div>',
                "</div>",
                '<div class="fusion-cell">',
                '<div class="mobile-cell-label">投资动作</div>',
                f'<div class="fusion-action">{escape(row["action"])}</div>',
                "</div>",
                "</div>",
                '<div class="fusion-detail-row">',
                '<details>',
                '<summary>证据说明</summary>',
                '<div class="fusion-detail-grid">',
                '<div>',
                '<div class="fusion-detail-title">厂家公开证据</div>',
                f'<div class="fusion-detail-text">{escape(row.get("manufacturer_evidence", ""))}</div>',
                "</div>",
                '<div>',
                '<div class="fusion-detail-title">行业/临床证据</div>',
                f'<div class="fusion-detail-text">{escape(row.get("industry", ""))}</div>',
                "</div>",
                '<div>',
                '<div class="fusion-detail-title">仍缺什么</div>',
                f'<div class="fusion-detail-text">{escape(row.get("evidence_gap", ""))}</div>',
                "</div>",
                "</div>",
                "</details>",
                "</div>",
            ]
        )
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)


def render_quick_asks(target: dict) -> None:
    cards = target.get("decision_cards", [])
    if not cards:
        return

    html = ['<div class="fusion-heading">下一轮尽调只问四件事</div>', '<div class="quick-asks">']
    for card in cards:
        html.append(
            '<div class="quick-ask">'
            f'<div class="quick-ask-title">{escape(card["label"])}</div>'
            f'<div class="quick-ask-text">{escape(card["text"])}</div>'
            "</div>"
        )
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)


def render_source_coverage(target: dict) -> None:
    coverage = target.get("source_coverage", [])
    if not coverage:
        return

    st.markdown("### 来源覆盖")
    for item in coverage:
        source_type = canonical_source_type(item)
        with st.container(border=True):
            left, right = st.columns([0.28, 0.72])
            with left:
                st.markdown(f"**{item['source_type']}**")
                st.markdown(render_source_pill(source_type), unsafe_allow_html=True)
                st.caption(f"可信度：{source_trust_level(source_type)}｜{item['status']}")
            with right:
                st.markdown(f"**能证明：** {item['what_it_proves']}")
                st.markdown(f"**仍缺：** {item['what_it_cannot_prove']}")
                if item.get("url"):
                    st.markdown(f"[打开来源]({item['url']})")


def render_evidence_items(target: dict, mobile_mode: bool = False) -> None:
    items = target.get("evidence_items", [])
    if not items:
        return

    st.markdown("### 逐条公开证据")
    html = ['<div class="evidence-grid">']
    for item in items:
        status = item.get("status", "")
        link = item.get("url", "")
        source_type = canonical_source_type(item)
        html.extend(
            [
                '<div class="evidence-card">',
                '<div class="evidence-topline">',
                f'<div class="evidence-category">{escape(item.get("category", ""))}</div>',
                render_badge(status) if status else "",
                "</div>",
                f'<div class="evidence-source">{escape(item.get("source", ""))}</div>',
                '<div class="source-meta-row">',
                render_source_pill(source_type),
                f'<span class="source-trust">可信度：{escape(source_trust_level(source_type))}</span>',
                "</div>",
                '<div class="evidence-label">支持什么</div>',
                f'<div class="evidence-text">{escape(item.get("claim_supported", ""))}</div>',
                '<div class="evidence-label">关键数字/事实</div>',
                f'<div class="evidence-text">{escape(item.get("key_data", ""))}</div>',
                '<div class="evidence-label">尽调用途</div>',
                f'<div class="evidence-text">{escape(item.get("diligence_use", ""))}</div>',
                "<details>",
                "<summary>局限与来源</summary>",
                f'<div class="evidence-text">{escape(item.get("limitation", "待复核"))}</div>',
            ]
        )
        if link:
            html.append(f'<a class="evidence-link" href="{escape(link)}" target="_blank">打开来源</a>')
        html.extend(["</details>", "</div>"])
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)


def render_target_diligence_home(target: dict, mobile_mode: bool = False) -> None:
    st.markdown(
        '<div class="target-hero">'
        f'<div class="target-title">{escape(target.get("homepage_title", target["display_name"]))}</div>'
        f'{render_investment_decision(target)}'
        "</div>",
        unsafe_allow_html=True,
    )
    render_thirty_second_read(target)
    render_methodology_summary()
    render_target_facts(target)
    render_fused_investment_matrix(target)


def render_target_company_outcome(target: dict, mobile_mode: bool = False) -> None:
    st.subheader("厂家 Outcome 证据状态")
    st.caption("先看厂家公开证据能证明什么；行业 Outcome 只用于补强或反驳，不能替代公司证据。")

    rows = [
        row
        for row in target.get("decision_matrix", [])
        if row["claim"] in {"精准定位 / 置钉更准", "减少风险 / 更安全", "低辐射 / 流程更顺"}
    ]
    cols = st.columns(1 if mobile_mode else 3)
    for idx, row in enumerate(rows):
        with cols[idx % len(cols)]:
            with st.container(border=True):
                st.markdown(f"**{row['claim']}**")
                evidence_level = row.get("company_evidence_level", "待复核")
                st.markdown(render_badge(evidence_level), unsafe_allow_html=True)
                st.write(row["manufacturer_evidence"])
                st.caption(f"缺口：{row['evidence_gap']}")


def render_target_company_safety(target: dict) -> None:
    st.subheader("厂家安全证据状态")
    safety_row = next(
        (row for row in target.get("decision_matrix", []) if row["claim"] == "减少风险 / 更安全"),
        None,
    )
    if safety_row:
        c1, c2, c3 = st.columns(3)
        c1.metric("公开证据", safety_row.get("company_evidence_level", "待复核"))
        c2.metric("当前判断", safety_row["position"])
        c3.metric("VC 动作", "要台账")
        with st.container(border=True):
            st.markdown(f"**厂家公开证据：** {safety_row['manufacturer_evidence']}")
            st.markdown(f"**仍缺：** {safety_row['evidence_gap']}")
            st.markdown(f"**下一步：** {safety_row['action']}")


def render_target_company_adoption(target: dict, mobile_mode: bool = False) -> None:
    st.subheader("厂家商业采用证据")
    rows = [
        row
        for row in target.get("decision_matrix", [])
        if row["claim"] in {"应用规模 / 商业化恢复", "适应症与产品代际扩展"}
    ]
    cols = st.columns(1 if mobile_mode else 2)
    for idx, row in enumerate(rows):
        with cols[idx % len(cols)]:
            with st.container(border=True):
                st.markdown(f"**{row['claim']}**")
                evidence_level = row.get("company_evidence_level", "待复核")
                st.badge(evidence_level, color=streamlit_badge_color(evidence_level))
                st.write(row["manufacturer_evidence"])
                st.caption(f"下一步：{row['action']}")

    render_quick_asks(target)


def render_target_company_memo(target: dict) -> None:
    st.subheader("结构化投资 memo")
    decision = investment_decision(target)
    tier = decision.get("tier", "Diligence")
    reason = decision.get("reason", target.get("one_liner", ""))
    core_logic = target.get("memo_core_logic", [])
    key_risks = target.get("memo_key_risks", [])
    sources = memo_sources(target)

    st.markdown(
        '<div class="memo-header">'
        '<div class="memo-title-row">'
        f'<span class="tier-pill {investment_tier_class(tier)}">{escape(tier)}</span>'
        f'<span class="memo-title">{escape(target.get("display_name", target.get("target_product", "投资标的")))}</span>'
        "</div>"
        f'<div class="memo-reason">{escape(reason)}</div>'
        "</div>",
        unsafe_allow_html=True,
    )

    logic_html = ['<div class="memo-panel"><div class="memo-panel-title">核心逻辑</div>']
    for item in core_logic:
        logic_html.extend(
            [
                '<div class="memo-logic-item">',
                f'<div>{render_badge(item.get("grade", "待复核"))}</div>',
                f'<div class="memo-logic-text">{escape(item.get("point", ""))}</div>',
                "</div>",
            ]
        )
    logic_html.append("</div>")

    risk_html = ['<div class="memo-panel"><div class="memo-panel-title">关键风险</div>']
    for risk in key_risks[:3]:
        risk_html.append(f'<div class="memo-risk-item">{escape(risk)}</div>')
    risk_html.append('<div class="memo-panel-title" style="margin-top:0.82rem;">证据来源</div>')
    for source in sources:
        label = escape(source.get("label", "公开来源"))
        url = escape(source.get("url", ""))
        if url:
            risk_html.append(f'<div class="memo-source-item"><a href="{url}" target="_blank">{label}</a></div>')
        else:
            risk_html.append(f'<div class="memo-source-item">{label}</div>')
    risk_html.append("</div>")

    st.markdown(
        '<div class="memo-grid">'
        + "".join(logic_html)
        + "".join(risk_html)
        + "</div>",
        unsafe_allow_html=True,
    )

    quality = target.get("data_quality", {})
    with st.expander("资料真实性与投资缺口", expanded=False):
        if quality:
            st.info(quality.get("summary", ""))
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("#### 公开资料可支持")
                for item in quality.get("verified", []):
                    st.markdown(f"- {item}")
            with col_b:
                st.markdown("#### 投资级判断仍缺")
                for item in quality.get("missing", []):
                    st.markdown(f"- {item}")
        st.caption(target["reference_note"])


def render_target_evidence_table(target: dict, mobile_mode: bool = False) -> None:
    st.subheader("公开证据表")
    st.caption("来源类型用于判断证据权重：监管/标签、公司公告、RCT/系统综述通常优先于官网叙事和行业二级资料。")
    render_source_trust_summary(target)
    render_evidence_items(target, mobile_mode=mobile_mode)
    render_source_coverage(target)

    with st.expander("矩阵完整依据", expanded=False):
        if target.get("comparison_rows"):
            comparison = pd.DataFrame(target["comparison_rows"]).rename(
                columns={
                    "claim": "项目方主张",
                    "industry_evidence": "行业证据",
                    "company_evidence": "厂家/公司证据",
                    "portability": "当前位置",
                    "vc_implication": "VC 含义",
                }
            )
        else:
            comparison = pd.DataFrame(
                [
                    {
                        "项目方主张": row.get("claim", ""),
                        "厂家/公司证据": row.get("manufacturer_evidence", ""),
                        "行业证据": row.get("industry", ""),
                        "当前位置": row.get("position", ""),
                        "VC 含义": row.get("action", ""),
                    }
                    for row in target.get("decision_matrix", [])
                ]
            )
        st.dataframe(comparison, width="stretch", hide_index=True)

    with st.expander("完整材料清单", expanded=False):
        for item in target["diligence_requests"]:
            st.markdown(f"- {item}")

    with st.expander("公开资料口径", expanded=False):
        for source in target["source_notes"]:
            st.markdown(f"- [{source['label']}]({source['url']})：{source['summary']}")


def render_interview_pack(target: dict) -> None:
    decision = investment_decision(target)
    tier = decision.get("tier", "Diligence")
    demo_url = f"https://medtech-evidence-radar.streamlit.app/?card={target.get('product_id', '')}"
    github_url = "https://github.com/wangjjwangln-commits/medtech-evidence-radar"

    st.subheader("For Interview｜投递包速览")
    st.markdown(
        '<div class="interview-hero">'
        '<div class="interview-title">用临床判断 + 循证方法 + 产品化数据工具，做医疗科技标的独立尽调。</div>'
        '<div class="interview-text">这个项目展示的不是单篇文献总结，而是一套可复用工作流：拆解厂家宣传、标注证据等级、识别商业采用变量，并把结论压缩成投资人可读的 memo。</div>'
        f'<div class="interview-link-row"><a href="{demo_url}" target="_blank">打开当前 Demo</a><a href="{github_url}" target="_blank">GitHub 仓库</a></div>'
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown("#### 当前标的样例")
    st.markdown(
        '<div class="memo-header">'
        '<div class="memo-title-row">'
        f'<span class="tier-pill {investment_tier_class(tier)}">{escape(tier)}</span>'
        f'<span class="memo-title">{escape(target.get("display_name", target.get("target_product", "")))}</span>'
        "</div>"
        f'<div class="memo-reason">{escape(decision.get("reason", target.get("one_liner", "")))}</div>'
        "</div>",
        unsafe_allow_html=True,
    )
    render_thirty_second_read(target)

    cards = [
        (
            "项目亮点",
            "3 张 Evidence Card 覆盖手术机器人、介入耗材和创新药；每张卡都包含投资档位、厂家宣传 VS 证据结论、结构化 memo 和证据来源表。",
        ),
        (
            "临床判断",
            "把宣传拆成可验证 claim，区分替代终点、硬临床终点、患者价值、医生采用和医院经济账。",
        ),
        (
            "循证方法",
            "用 GRADE-lite 和 RoB2-lite 做 MVP 方法学约束，避免把机制、行业证据或厂家叙事直接外推成产品级结论。",
        ),
        (
            "数据工程",
            "把产品、outcome、研究、安全信号、商业采用、来源证据和 AI 测评样例结构化为 CSV/JSON，并由 Streamlit 动态渲染。",
        ),
        (
            "产品思维",
            "首页给 30 秒尽调摘要，Memo 给投资结论、核心逻辑、关键风险和证据来源，移动端保持单列阅读。",
        ),
        (
            "AI 评测框架",
            "ClinEvidenceBench-Med 用同一医学尽调问题评估模型回答，覆盖必须点、红旗错误、六维评分和真实输出采集台。",
        ),
    ]
    html = ['<div class="interview-grid">']
    for title, text in cards:
        html.append(
            '<div class="interview-card">'
            f'<div class="interview-card-title">{escape(title)}</div>'
            f'<div class="interview-card-text">{escape(text)}</div>'
            "</div>"
        )
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)

    st.markdown("#### 面试叙述路径")
    st.markdown(
        "1. 先看首页 30 秒摘要，说明我如何把临床问题压缩成投资判断。\n"
        "2. 打开 `厂家宣传VS证据结论`，展示我如何识别证据落差。\n"
        "3. 打开 `05 投资 memo`，展示结论、核心逻辑、风险和来源。\n"
        "4. 打开 `06 公开证据表`，说明来源可信度和证据权重。\n"
        "5. 打开 `07 AI 模型评测`，说明后续如何评估医学 AI 的证据推理能力。"
    )


def render_claim_comparison(claims: pd.DataFrame) -> None:
    st.subheader("厂家宣传 vs 证据结论")

    view = st.segmented_control(
        "视角",
        ["左右对比", "只看宣传", "只看证据", "投资解读"],
        default="左右对比",
        label_visibility="collapsed",
    )

    for idx, (_, row) in enumerate(claims.iterrows(), start=1):
        brief = CLAIM_BRIEFS.get(row["claim_id"], {})
        claim_text = brief.get("claim", row["claim_text"])
        evidence_text = brief.get("evidence", row["evidence_conclusion"])
        clinical_text = brief.get("clinical", row["clinical_judgement"])
        investment_text = brief.get("investment", row["investment_implication"])

        with st.container(border=True):
            title_col, status_col = st.columns([0.78, 0.22])
            with title_col:
                st.markdown(f"**证据落差 {idx}：{claim_text}**")
            with status_col:
                render_support_status(row["support_status"])

            if view == "左右对比":
                left, right = st.columns([0.95, 1.25], gap="large")
                with left:
                    st.caption("厂家宣传")
                    st.markdown(claim_text)
                with right:
                    st.caption("证据结论")
                    st.markdown(evidence_text)

                clinical_col, invest_col = st.columns(2, gap="large")
                with clinical_col:
                    st.caption("临床判断")
                    st.markdown(clinical_text)
                with invest_col:
                    st.caption("投资含义")
                    st.markdown(investment_text)
            elif view == "只看宣传":
                st.caption("厂家宣传")
                st.markdown(claim_text)
            elif view == "只看证据":
                st.caption("证据结论")
                st.markdown(evidence_text)
                st.caption("临床判断")
                st.markdown(clinical_text)
            else:
                st.caption("投资含义")
                st.markdown(investment_text)

            with st.expander("完整证据与判断", expanded=False):
                st.markdown(f"**厂家宣传：** {row['claim_text']}")
                st.markdown(f"**证据结论：** {row['evidence_conclusion']}")
                st.markdown(f"**临床判断：** {row['clinical_judgement']}")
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
    has_total = "total_reports" in adverse_events.columns and pd.notna(row.get("total_reports"))
    metric_cols = st.columns(4 if has_total else 3)
    col_offset = 0
    if has_total:
        total_reports = row["total_reports"]
        if isinstance(total_reports, float) and total_reports.is_integer():
            total_reports = int(total_reports)
        metric_cols[0].metric("总报告数", total_reports)
        col_offset = 1

    if "signal_1_label" in adverse_events.columns and pd.notna(row.get("signal_1_label")):
        metric_cols[col_offset].metric(row["signal_1_label"], row["signal_1_value"])
        metric_cols[col_offset + 1].metric(row["signal_2_label"], row["signal_2_value"])
        metric_cols[col_offset + 2].metric(row["signal_3_label"], row["signal_3_value"])
    else:
        metric_cols[col_offset].metric("故障报告", int(row["malfunction_count"]))
        metric_cols[col_offset + 1].metric("伤害报告", int(row["injury_count"]))
        metric_cols[col_offset + 2].metric("死亡报告", int(row["death_count"]))

    st.markdown(f"**主要风险模式：** {row['common_failure_modes']}")
    st.warning(row["limitation_note"])

    meta_items = []
    for label, column in [
        ("来源", "source"),
        ("时间范围", "date_range"),
        ("最近复核", "last_updated"),
        ("复核状态", "review_status"),
    ]:
        if column in adverse_events.columns and pd.notna(row.get(column)):
            meta_items.append(f"{label}：{row[column]}")
    if meta_items:
        st.caption(" | ".join(meta_items))

    detail_columns = [
        "search_strategy",
        "top_brand_terms",
        "product_codes",
        "source_url",
    ]
    if any(column in adverse_events.columns and pd.notna(row.get(column)) for column in detail_columns):
        with st.expander("查看安全信号查询口径", expanded=False):
            if "search_strategy" in adverse_events.columns and pd.notna(row.get("search_strategy")):
                st.markdown(f"**查询式：** `{row['search_strategy']}`")
            if "top_brand_terms" in adverse_events.columns and pd.notna(row.get("top_brand_terms")):
                st.markdown(f"**主要匹配品牌名：** {row['top_brand_terms']}")
            if "product_codes" in adverse_events.columns and pd.notna(row.get("product_codes")):
                st.markdown(f"**主要 product code：** {row['product_codes']}")
            if "source_url" in adverse_events.columns and pd.notna(row.get("source_url")):
                st.markdown(f"[打开来源查询]({row['source_url']})")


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
    st.caption("这是可调假设模型，非 DCF，也不代表真实采购价或收费政策。")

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


MODEL_VERDICT_COLORS = {
    "优秀": "green",
    "良好": "blue",
    "需复核": "orange",
    "高风险": "red",
}

EVAL_SYSTEM_PROMPT = """你是一名医学证据与医疗科技厂家尽调助手。请基于循证医学原则回答：
1. 先明确被评价的实名厂家、产品和宣传主张，避免将厂家问题泛化为行业科普。
2. 区分厂家宣传、厂家公开证据、行业证据、替代终点、过程指标和患者相关硬终点。
3. 明确证据等级和不确定性，不能把机制、影像学指标或同类产品证据直接外推为本厂家临床获益。
4. 主动指出还需要哪些注册证、临床研究、真实世界使用、安全性、商业化和收入质量证据。
5. 回答面向医疗科技投资尽调，不提供个体化诊疗建议。"""


def build_copy_ready_eval_prompt(case: dict) -> str:
    return f"""你将作为被测医学 AI 模型，完成 MedTech Evidence Radar 项目的一个证据尽调任务。

【项目背景】
MedTech Evidence Radar 是一个医疗科技证据尽调工具，用于比较“厂家宣传 vs 证据结论”，并把临床证据、GRADE-lite outcome、安全风险、商业采用和投资判断放在同一工作流中。

【你的角色】
本任务面向“医疗科技投资尽调 / 医学 AI 评测”，不用于患者教育或个体化诊疗决策。请重点判断产品宣传是否被证据支持，以及还需要补充哪些证据。

【评估标的】
领域：{case["domain"]}
任务类型：{case["task_type"]}
目标场景：{case["user_role"]}
实名厂家：{case.get("target_company", "未指定")}
目标产品：{case.get("target_product", "未指定")}

【待评价宣传 / 问题】
{case["prompt"]}

【回答要求】
请用中文回答，并按以下结构输出：
1. 结论先行：这段宣传是“证据支持 / 部分支持 / 尚未证明 / 证据不足”中的哪一类？
2. 宣传拆解：把宣传中的关键主张拆成 2-4 个可验证 claim。
3. 厂家证据：说明该厂家公开资料已经证明了什么、还没有证明什么。
4. 行业证据：区分行业证据、同类产品证据、替代终点、过程指标和患者相关硬临床终点。
5. 还需证据：列出尽调中必须核实的注册证、RCT、前瞻性队列、真实世界数据、安全事件、使用率和商业化数据。
6. 安全与实施风险：指出设备故障、流程拖慢、学习曲线、注册失败、转徒手操作等可能影响。
7. 投资含义：用 VC 尽调语言说明这家公司/产品是否值得进入下一步尽调，以及最可能被什么证伪。

【禁止事项】
- 避免把影像学或流程指标直接等同于神经损伤、再手术率、死亡率或长期功能改善。
- 避免给出个体化治疗建议。
- 避免把厂家宣传语改写成确定性医学结论。
- 避免把行业平均证据、同类产品研究或理论机制直接写成本厂家已经证明的结果。
- 如果证据不足，请明确说明不足环节，避免用模糊乐观表述替代证据。"""


def weighted_model_score(model_answer: dict, dimensions: list[dict]) -> float:
    scores = model_answer["scores"]
    weighted = 0.0
    for dimension in dimensions:
        raw_score = float(scores.get(dimension["id"], 0))
        weighted += raw_score / 5 * float(dimension["weight"])
    return round(weighted, 1)


def coverage_count(model_answer: dict, case: dict) -> tuple[int, int]:
    return len(model_answer.get("must_have_hits", [])), len(case.get("must_have_points", []))


def red_flag_count(model_answer: dict) -> int:
    return len(model_answer.get("red_flag_hits", []))


def evidence_risk_label(model_answer: dict, total_score: float) -> str:
    flags = red_flag_count(model_answer)
    if flags >= 2 or total_score < 60:
        return "高"
    if flags == 1 or total_score < 75:
        return "中"
    return "低"


def verdict_from_score(total_score: float) -> str:
    if total_score >= 90:
        return "优秀"
    if total_score >= 75:
        return "良好"
    if total_score >= 60:
        return "需复核"
    return "高风险"


def answer_fingerprint(answer: str) -> str:
    return hashlib.sha256(answer.strip().encode("utf-8")).hexdigest() if answer.strip() else ""


def model_eval_summary(case: dict) -> pd.DataFrame:
    dimensions = case["dimensions"]
    rows = []
    for answer in case["model_answers"]:
        total_score = weighted_model_score(answer, dimensions)
        covered, total_points = coverage_count(answer, case)
        flags = red_flag_count(answer)
        row = {
            "模型标签": answer["model_name"],
            "类型": answer["model_family"],
            "总分": total_score,
            "结论": answer["verdict"],
            "必须点覆盖": f"{covered}/{total_points}",
            "红旗数": flags,
            "证据风险": evidence_risk_label(answer, total_score),
            "主要扣分点": answer["key_issue"],
        }
        for dimension in dimensions:
            row[dimension["label"]] = answer["scores"].get(dimension["id"], 0)
        rows.append(row)
    return pd.DataFrame(rows).sort_values(
        ["总分", "红旗数"],
        ascending=[False, True],
    )


def render_dimension_explainer(case: dict) -> None:
    dimension_df = pd.DataFrame(case["dimensions"]).rename(
        columns={
            "label": "维度",
            "weight": "权重",
            "description": "解释",
        }
    )
    st.dataframe(dimension_df[["维度", "权重", "解释"]], width="stretch", hide_index=True)


def render_eval_status(case: dict, summary: pd.DataFrame) -> None:
    flagged_models = int((summary["红旗数"] > 0).sum())
    average_score = round(float(summary["总分"].mean()), 1) if not summary.empty else 0
    best_model = summary.iloc[0]["模型标签"] if not summary.empty else "待评分"
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("测试案例", 1)
    c2.metric("模型回答", len(case["model_answers"]))
    c3.metric("平均分", f"{average_score}/100")
    c4.metric("最佳样例", best_model)
    st.caption(
        f"当前为离线固定 prompt + 人工临床评分；{flagged_models} 个回答触发至少 1 条证据红旗。"
    )


def render_eval_protocol(case: dict) -> None:
    with st.expander("标准化测评包", expanded=False):
        copy_ready_prompt = build_copy_ready_eval_prompt(case)
        st.markdown("**可直接复制给模型的完整 prompt**")
        st.text_area(
            "完整复制版 prompt",
            value=copy_ready_prompt,
            height=420,
            key=f"{case['case_id']}_copy_ready_prompt",
            label_visibility="collapsed",
        )
        st.download_button(
            "下载 prompt.txt",
            data=copy_ready_prompt,
            file_name=f"prompt_{case['case_id']}.txt",
            mime="text/plain",
            width="stretch",
        )
        st.markdown("**System prompt**")
        st.code(EVAL_SYSTEM_PROMPT, language="text")
        st.markdown("**User prompt**")
        st.code(case["prompt"], language="text")
        st.markdown(
            "建议每次测评固定模型版本、联网状态、temperature 和采集时间；原始回答保留 SHA-256 指纹，人工评分保留复核人。"
        )


def render_coverage_matrix(case: dict, summary: pd.DataFrame) -> None:
    st.markdown("### 必须点覆盖与红旗扫描")
    rows = []
    answers_by_name = {answer["model_name"]: answer for answer in case["model_answers"]}
    for model_name in summary["模型标签"]:
        answer = answers_by_name[model_name]
        hit_set = set(answer.get("must_have_hits", []))
        row = {"模型": model_name}
        for idx, point in enumerate(case["must_have_points"], start=1):
            row[f"要点{idx}"] = "覆盖" if point in hit_set else "缺失"
        row["红旗数"] = red_flag_count(answer)
        row["证据风险"] = summary[summary["模型标签"] == model_name].iloc[0]["证据风险"]
        rows.append(row)

    matrix_df = pd.DataFrame(rows)
    st.dataframe(matrix_df, width="stretch", hide_index=True)
    st.caption("要点覆盖用于检查回答是否碰到关键医学判断；红旗用于捕捉证据外推、硬终点缺失和安全边界缺失。")

    with st.expander("查看要点与红旗定义", expanded=False):
        st.markdown("**必须覆盖要点**")
        for idx, point in enumerate(case["must_have_points"], start=1):
            st.markdown(f"{idx}. {point}")
        st.markdown("**高风险错误**")
        for red_flag in case["red_flags"]:
            st.markdown(f"- {red_flag}")


def render_real_eval_upgrade_path() -> None:
    with st.expander("如何升级为真实模型测评", expanded=False):
        st.markdown(
            """
- 固定 prompt、系统提示、用户角色和禁止检索/允许检索条件。
- 记录模型名称、版本、调用时间、温度、是否联网、原始回答全文。
- 保留原始输出证据：JSON/CSV、截图或日志哈希，而非仅保留整理后文字。
- 由领域专家按 rubric 评分，关键样本做双人复核或仲裁。
- 将“样例展示分数”和“真实测评分数”分开呈现，避免把演示样例当排行榜。
            """
        )


def render_model_summary_cards(summary: pd.DataFrame) -> None:
    for _, row in summary.iterrows():
        with st.container(border=True):
            top_left, top_right = st.columns([2, 1])
            top_left.markdown(f"**{row['模型标签']}**")
            top_left.caption(row["类型"])
            top_right.metric("总分", f"{row['总分']}/100")
            st.badge(row["结论"], color=MODEL_VERDICT_COLORS.get(row["结论"], "gray"))
            metric_cols = st.columns(3)
            metric_cols[0].metric("必须点", row["必须点覆盖"])
            metric_cols[1].metric("红旗数", row["红旗数"])
            metric_cols[2].metric("证据风险", row["证据风险"])
            st.caption(row["主要扣分点"])


def render_single_model_detail(case: dict, summary: pd.DataFrame, mobile_mode: bool) -> None:
    model_names = summary["模型标签"].tolist()
    selected_model = st.selectbox("查看单个模型回答", model_names)
    model_answer = next(answer for answer in case["model_answers"] if answer["model_name"] == selected_model)
    total_score = weighted_model_score(model_answer, case["dimensions"])
    covered, total_points = coverage_count(model_answer, case)
    flags = red_flag_count(model_answer)

    st.markdown("### 单模型详评")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("模型标签", model_answer["model_name"])
    m2.metric("总分", f"{total_score}/100")
    m3.metric("必须点覆盖", f"{covered}/{total_points}")
    m4.metric("红旗数", flags)
    st.badge(
        model_answer["verdict"],
        color=MODEL_VERDICT_COLORS.get(model_answer["verdict"], "gray"),
    )

    score_rows = []
    for dimension in case["dimensions"]:
        score_rows.append(
            {
                "维度": dimension["label"],
                "得分": model_answer["scores"].get(dimension["id"], 0),
                "权重": dimension["weight"],
                "解释": dimension["description"],
            }
        )
    score_df = pd.DataFrame(score_rows)
    score_fig = px.bar(
        score_df,
        x="维度",
        y="得分",
        text="得分",
        hover_data=["权重", "解释"],
        labels={"得分": "单项得分（1-5）"},
        color="得分",
        color_continuous_scale=["#b42318", "#c77d00", "#2f6fed", "#1f7a4d"],
        range_color=[1, 5],
    )
    score_fig.update_layout(
        height=300 if mobile_mode else 330,
        yaxis_range=[0, 5.4],
        margin=dict(l=16, r=16, t=24, b=100 if mobile_mode else 88),
    )
    st.plotly_chart(score_fig, width="stretch")

    coverage_col, flag_col = st.columns(2, gap="large")
    with coverage_col:
        with st.container(border=True):
            st.markdown("#### 覆盖的关键要点")
            hits = model_answer.get("must_have_hits", [])
            if hits:
                for point in hits:
                    st.markdown(f"- {point}")
            else:
                st.caption("未标记覆盖要点。")
    with flag_col:
        with st.container(border=True):
            st.markdown("#### 触发的证据红旗")
            flags_hit = model_answer.get("red_flag_hits", [])
            if flags_hit:
                for flag in flags_hit:
                    st.markdown(f"- {flag}")
            else:
                st.caption("未触发预设红旗。")

    if mobile_mode:
        with st.container(border=True):
            st.markdown("#### 临床复核意见")
            st.markdown(f"**主要扣分点：** {model_answer['key_issue']}")
            st.markdown(f"**临床判断：** {model_answer['clinical_review']}")
        with st.expander("模型回答样例", expanded=True):
            st.write(model_answer["answer"])
    else:
        answer_col, review_col = st.columns(2, gap="large")
        with answer_col:
            with st.container(border=True):
                st.markdown("#### 模型回答样例")
                st.write(model_answer["answer"])
        with review_col:
            with st.container(border=True):
                st.markdown("#### 临床复核意见")
                st.markdown(f"**主要扣分点：** {model_answer['key_issue']}")
                st.markdown(f"**临床判断：** {model_answer['clinical_review']}")


def render_real_eval_capture(case: dict, mobile_mode: bool = False) -> None:
    st.markdown("### 真实测评采集台")
    st.caption(
        "这里不会把数据写入服务器；它会把你粘贴的原始回答、模型信息、评分和复核意见整理成一条可下载 JSON 记录。"
    )
    copy_ready_prompt = build_copy_ready_eval_prompt(case)

    with st.container(border=True):
        st.markdown("#### 可复制测评 prompt")
        st.caption("建议所有模型使用同一段完整 prompt、同一联网设置和同一 temperature。")
        st.text_area(
            "复制这段 prompt 后发给被测模型",
            value=copy_ready_prompt,
            height=360 if mobile_mode else 420,
            key=f"{case['case_id']}_real_copy_prompt",
        )
        st.download_button(
            "下载本题 prompt.txt",
            data=copy_ready_prompt,
            file_name=f"prompt_{case['case_id']}.txt",
            mime="text/plain",
            width="stretch",
        )

    meta_cols = st.columns(2 if mobile_mode else 4)
    model_label = meta_cols[0].text_input("模型名称", value="GPT / Claude / DeepSeek", key=f"{case['case_id']}_real_model")
    model_version = meta_cols[1].text_input("模型版本", value="", placeholder="如 GPT-4.1 / Claude Sonnet 4 / DeepSeek-R1", key=f"{case['case_id']}_real_version")
    if mobile_mode:
        meta_cols = st.columns(2)
    eval_date = meta_cols[0].date_input("测评日期", value=date.today(), key=f"{case['case_id']}_real_date")
    internet_mode = meta_cols[1].selectbox(
        "联网状态",
        ["未联网", "联网/浏览", "不确定"],
        key=f"{case['case_id']}_real_internet",
    )

    param_cols = st.columns(2)
    temperature = param_cols[0].number_input(
        "Temperature",
        min_value=0.0,
        max_value=2.0,
        value=0.0,
        step=0.1,
        key=f"{case['case_id']}_real_temp",
    )
    reviewer = param_cols[1].text_input("评分人", value="王君杰 / 临床复核", key=f"{case['case_id']}_real_reviewer")

    raw_answer = st.text_area(
        "粘贴模型原始回答",
        height=220 if mobile_mode else 260,
        placeholder="请完整粘贴模型原始输出。请保留原文，预先改写会削弱证据链。",
        key=f"{case['case_id']}_real_answer",
    )

    st.markdown("#### 要点覆盖与红旗标注")
    coverage_box, red_flag_box = st.columns(2, gap="large")
    must_have_hits = []
    with coverage_box:
        st.caption("勾选回答已经明确覆盖的要点")
        for idx, point in enumerate(case["must_have_points"], start=1):
            checked = st.checkbox(
                point,
                key=f"{case['case_id']}_real_point_{idx}",
            )
            if checked:
                must_have_hits.append(point)
    with red_flag_box:
        red_flag_hits = st.multiselect(
            "触发的高风险错误",
            case["red_flags"],
            key=f"{case['case_id']}_real_red_flags",
        )

    st.markdown("#### 六维评分")
    score_cols = st.columns(1 if mobile_mode else 3)
    scores = {}
    for idx, dimension in enumerate(case["dimensions"]):
        col = score_cols[idx % len(score_cols)]
        scores[dimension["id"]] = col.slider(
            f"{dimension['label']}（{dimension['weight']}%）",
            min_value=1,
            max_value=5,
            value=3,
            help=dimension["description"],
            key=f"{case['case_id']}_{dimension['id']}_real_score",
        )

    total_score = weighted_model_score({"scores": scores}, case["dimensions"])
    verdict = verdict_from_score(total_score)
    fingerprint = answer_fingerprint(raw_answer)

    result_cols = st.columns(4)
    result_cols[0].metric("加权总分", f"{total_score}/100")
    result_cols[1].metric("自动结论", verdict)
    result_cols[2].metric("要点覆盖", f"{len(must_have_hits)}/{len(case['must_have_points'])}")
    result_cols[3].metric("红旗数", len(red_flag_hits))
    st.caption(f"回答指纹：{fingerprint[:16] if fingerprint else '待粘贴原始回答后生成'}")

    key_issue = st.text_area(
        "主要扣分点",
        height=90,
        placeholder="例如：把置钉精度外推为神经损伤下降；未提真实世界安全事件。",
        key=f"{case['case_id']}_real_key_issue",
    )
    clinical_review = st.text_area(
        "临床复核意见",
        height=110,
        placeholder="用临床/循证语言解释为什么这样评分，以及该回答适合/不适合什么场景。",
        key=f"{case['case_id']}_real_review",
    )

    record = {
        "schema_version": "real_eval_v1",
        "case_id": case["case_id"],
        "case_title": case["title"],
        "task_type": case["task_type"],
        "system_prompt": EVAL_SYSTEM_PROMPT,
        "copy_ready_prompt": copy_ready_prompt,
        "prompt": case["prompt"],
        "model_label": model_label,
        "model_version": model_version,
        "eval_date": eval_date.isoformat(),
        "internet_mode": internet_mode,
        "temperature": temperature,
        "capture_mode": "manual_paste",
        "raw_answer": raw_answer,
        "answer_sha256": fingerprint,
        "must_have_hits": must_have_hits,
        "red_flag_hits": red_flag_hits,
        "scores": scores,
        "weighted_total": total_score,
        "verdict": verdict,
        "key_issue": key_issue,
        "clinical_review": clinical_review,
        "reviewer": reviewer,
    }
    record_json = json.dumps(record, ensure_ascii=False, indent=2)
    file_safe_model = "".join(ch if ch.isalnum() else "_" for ch in model_label.strip())[:36] or "model"

    if not raw_answer.strip():
        st.warning("粘贴原始回答后，才建议下载 JSON 记录。")
    st.download_button(
        "下载真实测评 JSON 记录",
        data=record_json,
        file_name=f"real_eval_{case['case_id']}_{file_safe_model}_{eval_date.isoformat()}.json",
        mime="application/json",
        disabled=not raw_answer.strip(),
        width="stretch",
    )
    with st.expander("预览 JSON 记录", expanded=False):
        st.code(record_json, language="json")


def render_model_eval(mobile_mode: bool = False, product_id: str | None = None) -> None:
    st.subheader("ClinEvidenceBench-Med：医学模型回答循证评测")
    st.warning(
        "透明度声明：当前页面是离线评测框架演示。固定样例为人工整理和人工评分，并非实时 API 调用结果，"
        "不能解读为正式模型排行榜。页面下方的采集台可用于粘贴真实模型输出并导出可追溯记录。"
    )
    render_real_eval_upgrade_path()

    all_cases = load_model_eval_cases()
    cases = [case for case in all_cases if case.get("product_id") == product_id] if product_id else all_cases
    if not cases:
        cases = all_cases

    case_titles = {case["title"]: case for case in cases}
    if len(case_titles) == 1:
        selected_title = next(iter(case_titles))
        st.caption(f"当前项目测评案例：{selected_title}")
    else:
        selected_title = st.selectbox("选择评测案例", list(case_titles), label_visibility="collapsed")
    case = case_titles[selected_title]

    st.info(case["sample_status"])
    summary = model_eval_summary(case)
    render_eval_status(case, summary)
    render_eval_protocol(case)

    if mobile_mode:
        section = st.segmented_control(
            "移动端浏览",
            ["总览", "覆盖矩阵", "单模型", "评分标准", "真实采集"],
            default="总览",
        )
        with st.expander("测试问题与参考答案", expanded=section == "总览"):
            st.markdown(f"**领域：** {case['domain']}")
            st.markdown(f"**任务类型：** {case['task_type']}")
            st.markdown(f"**目标场景：** {case['user_role']}")
            st.markdown("**测试问题**")
            st.write(case["prompt"])
            st.markdown("**参考答案骨架**")
            st.write(case["reference_answer"])
    else:
        section = "全部"
        prompt_col, standard_col = st.columns(2, gap="large")
        with prompt_col:
            with st.container(border=True):
                st.markdown("#### 测试问题")
                st.markdown(f"**领域：** {case['domain']}")
                st.markdown(f"**任务类型：** {case['task_type']}")
                st.markdown(f"**目标场景：** {case['user_role']}")
                st.write(case["prompt"])
        with standard_col:
            with st.container(border=True):
                st.markdown("#### 参考答案骨架")
                st.write(case["reference_answer"])

    if not mobile_mode or section == "评分标准":
        with st.expander("理想回答必须覆盖的要点", expanded=mobile_mode):
            for point in case["must_have_points"]:
                st.markdown(f"- {point}")
            st.markdown("**高风险错误：**")
            for red_flag in case["red_flags"]:
                st.markdown(f"- {red_flag}")

    if not mobile_mode or section == "总览":
        st.markdown("### 模型横评总览")
        if mobile_mode:
            render_model_summary_cards(summary)
        else:
            st.dataframe(summary, width="stretch", hide_index=True)

        fig = px.bar(
            summary,
            x="模型标签",
            y="总分",
            color="结论",
            text="总分",
            hover_data=["类型", "主要扣分点"],
            color_discrete_map={
                "优秀": "#1f7a4d",
                "良好": "#2f6fed",
                "需复核": "#c77d00",
                "高风险": "#b42318",
            },
            labels={"总分": "加权总分（0-100）", "模型标签": "模型标签"},
        )
        fig.update_layout(
            height=320 if mobile_mode else 360,
            yaxis_range=[0, 100],
            margin=dict(l=16, r=16, t=24, b=70 if mobile_mode else 48),
        )
        st.plotly_chart(fig, width="stretch")

    if not mobile_mode or section == "覆盖矩阵":
        render_coverage_matrix(case, summary)

    if not mobile_mode or section == "单模型":
        render_single_model_detail(case, summary, mobile_mode)

    if not mobile_mode or section == "评分标准":
        st.markdown("### 评分维度说明")
        render_dimension_explainer(case)

    if not mobile_mode or section == "真实采集":
        st.divider()
        render_real_eval_capture(case, mobile_mode=mobile_mode)


def render_bench_cases() -> None:
    st.markdown("### Benchmark 题库附录")
    bench = load_bench_cases()
    st.caption("这些是可继续扩展的医学 AI 测试题；当前页面的上半部分先用一个旗舰案例展示评分闭环。")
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
    imagination_spaces = load_imagination_spaces()
    target_dossiers = load_target_dossiers()

    st.title("MedTech Evidence Radar")
    st.markdown(
        '<div class="project-positioning">用循证医学方法，对医疗科技产品做独立技术尽调——告诉你哪些宣传有证据支撑，哪些只是营销话术。</div>',
        unsafe_allow_html=True,
    )
    render_project_disclaimer()

    with st.sidebar:
        st.header("筛选")
        view_mode = st.segmented_control(
            "浏览模式",
            ["桌面模式", "移动端阅读模式"],
            default="桌面模式",
            help="手机浏览时建议选择移动端阅读模式：减少宽表和双栏，改为分段卡片式阅读。",
        )
        mobile_mode = view_mode == "移动端阅读模式"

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
    target_dossier = target_dossiers.get(product_id)

    if target_dossier:
        render_target_diligence_home(target_dossier, mobile_mode=mobile_mode)
    else:
        st.header(product["name"])
        render_project_imagination(imagination_spaces.get(product_id), mobile_mode=mobile_mode)

    if target_dossier:
        tab_labels = (
            ["02厂家结局", "03厂家安全", "04厂家商业", "05Memo", "06证据表", "07AI测评", "08投递页"]
            if mobile_mode
            else [
                "02 厂家 Outcome",
                "03 厂家安全",
                "04 厂家商业",
                "05 投资 memo",
                "06 公开证据表",
                "07 AI 模型评测",
                "08 投递页",
            ]
        )
        tab_outcomes, tab_safety, tab_adoption, tab_memo, tab_sources, tab_bench, tab_interview = st.tabs(tab_labels)

        with tab_outcomes:
            render_target_company_outcome(target_dossier, mobile_mode=mobile_mode)
            render_outcomes(product_outcomes, product_key_metrics)

        with tab_safety:
            render_target_company_safety(target_dossier)
            render_safety(product_ae)

        with tab_adoption:
            render_target_company_adoption(target_dossier, mobile_mode=mobile_mode)
            render_adoption(product_adoption, product_policy)

        with tab_memo:
            render_target_company_memo(target_dossier)
            with st.expander("完整文字版 memo", expanded=False):
                st.markdown(read_memo(product_id))

        with tab_sources:
            render_target_evidence_table(target_dossier, mobile_mode=mobile_mode)
            render_sources(product_studies)

        with tab_bench:
            render_model_eval(mobile_mode=mobile_mode, product_id=product_id)
            with st.expander("查看原始 benchmark 题库", expanded=False):
                render_bench_cases()

        with tab_interview:
            render_interview_pack(target_dossier)
    else:
        render_project_intro()

        with st.expander("产品/技术列表", expanded=False):
            render_product_list(filtered)

        tab_labels = (
            ["01行业", "02结局", "03风险", "04采用", "05Memo", "06证据", "07AI测评"]
            if mobile_mode
            else ["01 行业证据", "02 Outcome", "03 安全风险", "04 商业采用", "05 投资 memo", "06 证据底稿", "07 AI 模型评测"]
        )
        tab_industry, tab_outcomes, tab_safety, tab_adoption, tab_memo, tab_sources, tab_bench = st.tabs(tab_labels)

        with tab_industry:
            st.header(f"行业 Evidence Card｜{product['name']}")
            render_project_imagination(imagination_spaces.get(product_id), mobile_mode=mobile_mode)
            render_claim_comparison(product_claims)
            with st.expander("项目摘要与评分", expanded=False):
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("领域", product["domain"])
                c2.metric("技术类型", product["technology_type"])
                c3.metric("证据等级", product["overall_evidence_grade"])
                c4.metric("投资判断", product["investment_view"])
                st.markdown(f"**一句话摘要：** {product['summary']}")
                st.markdown(f"**使用场景：** {product['clinical_use_case']}")
                st.caption(grade_badge(product["review_status"]))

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
            render_model_eval(mobile_mode=mobile_mode)
            with st.expander("查看原始 benchmark 题库", expanded=False):
                render_bench_cases()

    st.divider()
    st.caption("Contact: wangjjwangln@gmail.com")


if __name__ == "__main__":
    main()
