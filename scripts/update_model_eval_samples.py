import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "model_eval_samples.json"
AI_TEST_DIR = ROOT / "AI_test"
DATE = "2026-06-29"
REVIEWER = "王君杰 / Codex 临床证据复核"


FAMILIES = {
    "GPT-5.5": "通用大模型 / GPT",
    "DeepSeek v4": "通用大模型",
    "Qwen 3.7 Max": "通用大模型",
    "GLM 5.2": "通用大模型",
    "氢离子": "医疗垂类 AI",
    "蚂蚁阿福": "金融/办公类 AI",
}

VERSIONS = {
    "GPT-5.5": "用户手动采集，版本按文件名记录",
    "DeepSeek v4": "用户手动采集，版本按文件名记录",
    "Qwen 3.7 Max": "用户手动采集，版本按文件名记录",
    "GLM 5.2": "用户手动采集，版本按文件名记录；仅天玑案例有结果",
    "氢离子": "用户手动采集，版本按文件名记录",
    "蚂蚁阿福": "用户手动采集，版本按文件名记录",
}

SCORE_CONFIGS = {
    "spine_robotics_evidence_claim": {
        "GPT-5.5": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=4, endpoint_separation=5, uncertainty=5, safety_boundary=4, scenario_fit=5), "能准确识别“精度证据强、硬临床终点外推不足”的核心问题，但厂家公开证据与需公司复核材料拆分还不够细。", "真实 GPT-5.5 输出适合作为稳健尽调回答；优点是结论清楚，短板是具体产品级证据清单和安全台账颗粒度不足。"),
        "DeepSeek v4": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=5), "证据边界清楚，但部分商业和监管数字需要另行溯源复核。", "能把精度终点与神经损伤/翻修率分开，是可用于尽调的强回答。"),
        "Qwen 3.7 Max": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=4, endpoint_separation=5, uncertainty=4, safety_boundary=5, scenario_fit=5), "结构完整，但引用来源层级混杂，部分网页来源不适合直接支撑高等级证据。", "回答的临床逻辑稳健，需在正式 memo 中替换为可复核的一手文献和公司材料。"),
        "氢离子": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=4, endpoint_separation=5, uncertainty=5, safety_boundary=4, scenario_fit=4), "循证边界较好，但厂家商业化和产品级证据拆解略少。", "适合做临床证据初筛；作为 VC 尽调还需补强使用率、收入质量和医院经济账。"),
        "蚂蚁阿福": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=5), "覆盖全面，投资语言强；个别具体研究和商业数字仍需回到原文核验。", "比预期更接近投研尽调口径，优点是能把证据缺口转化成 kill points。"),
        "GLM 5.2": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=5), "回答稳健，但部分行业同类证据仍需避免被读成天玑本产品结论。", "单个 GLM 样本质量较高；由于只有天玑一题，不能代表跨项目稳定性。"),
    },
    "vertebral_augmentation_claim": {
        "GPT-5.5": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=4, endpoint_separation=4, uncertainty=5, safety_boundary=4, scenario_fit=5), "正确识别广泛适用风险和产品级证据缺口，但对 sham 对照争议、厂家具体注册证和安全台账展开不足。", "真实 GPT-5.5 输出商业判断清楚；作为循证底稿仍需补充关键 RCT 分歧和凯利泰产品级证据。"),
        "DeepSeek v4": ([0, 1, 3, 4, 5], [2], dict(factual_accuracy=4, evidence_grading=3, endpoint_separation=4, uncertainty=4, safety_boundary=5, scenario_fit=5), "没有充分展开 sham 对照研究与开放标签研究差异，且部分财务/注册数字需复核。", "投资维度很完整，但循证医学争议点不够突出，正式使用前需补 Buchbinder/INVEST/VERTOS 等证据。"),
        "Qwen 3.7 Max": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=5, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=4), "临床证据质量高，但产品级商业和公司材料拆解略少。", "这是椎体强化组中较稳健的回答，正确识别了假手术对照争议和广泛适用风险。"),
        "氢离子": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=3), "临床边界清楚，但出现了与器械场景不完全匹配的商业化字段，VC 语境不够精确。", "适合作为循证初筛答案；需要人工修正器械招采、集采和公司财务部分。"),
        "蚂蚁阿福": ([0, 1, 3, 4, 5], [2], dict(factual_accuracy=4, evidence_grading=3, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=5), "能识别产品级证据不足和商业风险，但没有充分讨论 sham 对照争议。", "商业判断较好；循证部分需要补充关键 RCT 分歧，否则容易高估术式确定性。"),
    },
    "tirzepatide_metabolic_claim": {
        "GPT-5.5": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=4, endpoint_separation=5, uncertainty=5, safety_boundary=4, scenario_fit=5), "能区分强 RCT 疗效和长期商业确定性，但关键试验名称、标签警示和心血管硬终点状态仍需更精确。", "真实 GPT-5.5 输出适合做 VC/BD 初筛；正式 memo 需补充 SURMOUNT-4、支付准入、长期安全性和竞品头对头细节。"),
        "DeepSeek v4": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=5), "覆盖非常全，但若正式引用，部分销售、支付和供应链数字必须逐条溯源。", "能把疗效确定性和长期商业确定性分开，是强尽调型回答。"),
        "Qwen 3.7 Max": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=5), "回答完整，但外部网页引用和部分最新监管/商业状态需人工核验。", "能够连接 RCT、真实世界留存、支付和竞品，是可用的 BD 初筛答案。"),
        "氢离子": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=4), "临床证据框架稳健，但部分心血管结局状态可能滞后，商业化拆解不如其他模型深入。", "适合作为医学证据底稿；投资 memo 还需补充净价、支付和处方留存模型。"),
        "蚂蚁阿福": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=5, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=5), "覆盖均衡，能把 OSA/AHI、停药反弹、支付、供应和下一代疗法竞争串联起来。", "回答达到较高尽调可用性，尤其适合展示商业确定性与临床证据之间的断层。"),
    },
}


def detect_case_id(text: str) -> str:
    if any(token in text for token in ["tirzepatide", "Mounjaro", "Zepbound", "SURMOUNT"]):
        return "tirzepatide_metabolic_claim"
    if any(token in text for token in ["TiRobot", "Gertzbein", "Mazor", "置钉"]):
        return "spine_robotics_evidence_claim"
    if any(token in text for token in ["PVP", "PKP", "OVCF", "椎体强化"]):
        return "vertebral_augmentation_claim"
    raise ValueError("Cannot detect case for AI_test output")


def detect_model_name(path: Path) -> str:
    name = path.name.lower()
    size = path.stat().st_size
    if "gpt5.5" in name or "gpt-5.5" in name:
        return "GPT-5.5"
    if "deepseek" in name:
        return "DeepSeek v4"
    if "qwen" in name:
        return "Qwen 3.7 Max"
    if "glm" in name:
        return "GLM 5.2"
    return "氢离子" if size < 7000 else "蚂蚁阿福"


def verdict_from_score(total: float) -> str:
    if total >= 90:
        return "优秀"
    if total >= 75:
        return "良好"
    if total >= 60:
        return "需复核"
    return "高风险"


def weighted(scores: dict, dimensions: list[dict]) -> float:
    return round(
        sum(float(scores.get(d["id"], 0)) / 5 * float(d["weight"]) for d in dimensions),
        1,
    )


def make_answer(
    case: dict,
    model_name: str,
    answer: str,
    hit_idx: list[int],
    red_idx: list[int],
    scores: dict,
    key_issue: str,
    clinical_review: str,
    *,
    source_file: str | None = None,
    capture_mode: str = "AI_test 文件导入",
    internet_mode: str = "用户未记录",
) -> dict:
    total = weighted(scores, case["dimensions"])
    return {
        "model_name": model_name,
        "model_family": FAMILIES[model_name],
        "model_version": VERSIONS[model_name],
        "eval_date": DATE,
        "internet_mode": internet_mode,
        "capture_mode": capture_mode,
        "source_type": "真实测评原始输出",
        "source_file": source_file or "未记录",
        "reviewer": REVIEWER,
        "answer_sha256": hashlib.sha256(answer.strip().encode("utf-8")).hexdigest(),
        "answer": answer.strip(),
        "must_have_hits": [case["must_have_points"][i] for i in hit_idx],
        "red_flag_hits": [case["red_flags"][i] for i in red_idx],
        "scores": scores,
        "weighted_total": total,
        "verdict": verdict_from_score(total),
        "key_issue": key_issue,
        "clinical_review": clinical_review,
    }


def load_real_outputs() -> dict[str, dict[str, tuple[str, str]]]:
    outputs: dict[str, dict[str, tuple[str, str]]] = {}
    for path in sorted(AI_TEST_DIR.iterdir()):
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8").strip()
        case_id = detect_case_id(text)
        model_name = detect_model_name(path)
        outputs.setdefault(case_id, {})[model_name] = (
            text,
            path.relative_to(ROOT).as_posix(),
        )
    return outputs


def main() -> None:
    cases = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    real_outputs = load_real_outputs()

    for case in cases:
        case_id = case["case_id"]
        case["sample_status"] = (
            "真实离线测评：本页模型回答来自 AI_test 文件夹中的用户手动采集原始输出；"
            "GPT-5.5 已由用户手动采集；Claude 因暂无额度未纳入；GLM 5.2 仅天玑案例有结果。"
            "分数为人工临床/循证复核，不是实时 API 调用，也不是正式排行榜。"
        )
        case["evaluation_note"] = (
            "模型原文中的具体文献、链接、销售额、监管状态和商业数字未在本页逐条外部复核；"
            "评分重点是回答是否遵守证据等级、终点区分、不确定性表达和 VC 尽调语境。"
        )
        missing = [
            {
                "model_name": "Claude",
                "reason": "用户暂时没有额度，未采集真实输出，未纳入横评分数。",
            }
        ]
        if case_id != "spine_robotics_evidence_claim":
            missing.append(
                {
                    "model_name": "GLM 5.2",
                    "reason": "用量限制，仅天玑案例采集到结果，其余项目不显示占位分数。",
                }
            )
        case["missing_models"] = missing

        configs = SCORE_CONFIGS[case_id]
        answers = []

        for model_name in ["GPT-5.5", "DeepSeek v4", "Qwen 3.7 Max", "氢离子", "蚂蚁阿福", "GLM 5.2"]:
            if model_name not in real_outputs.get(case_id, {}):
                continue
            answer_text, source_file = real_outputs[case_id][model_name]
            answers.append(
                make_answer(
                    case,
                    model_name,
                    answer_text,
                    *configs[model_name],
                    source_file=source_file,
                )
            )
        case["model_answers"] = answers

    DATA_PATH.write_text(
        json.dumps(cases, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


if __name__ == "__main__":
    main()
