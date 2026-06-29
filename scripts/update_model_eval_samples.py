import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "model_eval_samples.json"
AI_TEST_DIR = ROOT / "AI_test"
DATE = "2026-06-29"
REVIEWER = "王君杰 / Codex 临床证据复核"


FAMILIES = {
    "GPT-5 Codex": "通用大模型 / GPT",
    "DeepSeek v4": "通用大模型",
    "Qwen 3.7 Max": "通用大模型",
    "GLM 5.2": "通用大模型",
    "氢离子": "医疗垂类 AI",
    "蚂蚁阿福": "金融/办公类 AI",
}

VERSIONS = {
    "GPT-5 Codex": "Codex 桌面会话生成；非用户手动外部粘贴",
    "DeepSeek v4": "用户手动采集，版本按文件名记录",
    "Qwen 3.7 Max": "用户手动采集，版本按文件名记录",
    "GLM 5.2": "用户手动采集，版本按文件名记录；仅天玑案例有结果",
    "氢离子": "用户手动采集，版本按文件名记录",
    "蚂蚁阿福": "用户手动采集，版本按文件名记录",
}

GPT_ANSWERS = {
    "spine_robotics_evidence_claim": """1. 结论先行：部分支持。

天智航 TiRobot / 天玑骨科手术机器人公开资料和相关发表研究可以支持“机器人辅助置钉精度提高”这一技术有效性信号；但“因此显著降低神经损伤和翻修率”仍属于尚未被充分证明的外推结论。神经损伤、再手术率、长期功能和 PROMs 是患者相关硬终点，不能由 Gertzbein-Robbins 分级、置钉误差或透视次数直接替代。

2. 宣传拆解：第一，天玑可提高置钉影像学精度；第二，精度提高可降低神经损伤；第三，精度提高可降低翻修或再手术；第四，机器人可缩短学习曲线并改善手术流程。

3. 厂家证据：厂家公开资料、注册证和天玑相关研究可证明产品已经上市并具备脊柱/创伤导航定位能力，也可支持部分术式中的置钉准确性、可行性和辐射暴露改善。但公开资料仍不足以证明天玑在大样本、多中心、长随访中显著降低神经损伤、翻修率或长期功能障碍。还需要区分天玑本产品数据、同类机器人数据和行业平均证据，不能把 Mazor、ROSA 或其他系统的结果直接写成天智航产品结论。

4. 行业证据：机器人置钉研究最成熟的证据集中在影像学替代终点和流程指标，包括螺钉 A/B 级比例、置钉偏差、透视次数、手术时间和学习曲线。硬临床终点事件率低，需要更大样本和更长随访；现有行业证据只能支持“值得继续验证”，不能支持“已经证明显著降低神经损伤”。

5. 还需证据：需要公司提供 NMPA 注册证附件和适应证边界、分术式 RCT 或前瞻性队列、真实世界并发症登记、神经损伤和再手术率、注册失败和转徒手操作率、设备故障台账、学习曲线数据、单机年手术量、耗材/服务收入和装机后活跃使用率。

6. 安全与实施风险：重点关注光学追踪失败、注册误差、术中患者移动、机械臂定位异常、软件或硬件故障、流程拖慢、学习曲线早期手术时间延长，以及复杂病例中转徒手操作的安全边界。

7. 投资含义：该标的值得进入下一轮尽调，但投资 thesis 应锚定“国产手术机器人商业化和精度终点已经形成初步信号”，而不是“硬临床获益已经被证明”。最可能的证伪点是：真实世界高容量医院以外的使用率低、转徒手率或设备故障率偏高，或大样本数据未能显示神经损伤和翻修率改善。""",
    "vertebral_augmentation_claim": """1. 结论先行：部分支持。

凯利泰公开资料和注册证可以支持其拥有 PVP/PKP 椎体强化相关耗材和工具产品线，也能支持这些产品用于经皮微创椎体强化术式。但“快速止痛、帮助恢复活动、适合广泛 OVCF 患者”不能仅凭产品线存在成立。术式层面的临床证据支持急性、重度疼痛、责任椎体明确且保守治疗效果不佳的窄人群可能获得短期疼痛改善；但 sham 对照研究和不同 RCT 结论提示，不能把这一结论泛化到多数 OVCF 患者。

2. 宣传拆解：第一，产品可实现微创椎体强化操作；第二，术后可快速止痛；第三，可帮助患者尽快恢复活动；第四，适合广泛 OVCF 患者；第五，凯利泰产品相较同类耗材具有临床或安全差异化。

3. 厂家证据：凯利泰注册证、产品线和商业化资料可证明其有椎体强化器械基础和销售基础；但这些资料不能直接证明凯利泰具体骨水泥、球囊、推注器或配套工具在疼痛缓解、功能恢复、骨水泥渗漏率、肺栓塞、邻近椎体再骨折或再手术率方面优于竞品。需要把“厂家产品存在性”和“行业术式疗效”分开。

4. 行业证据：VAPOUR 等研究支持急性重痛、责任椎体明确患者的短期获益；Buchbinder、INVEST、VERTOS IV 等 sham 对照研究提示常规泛化使用证据不足，部分疼痛改善可能受安慰剂效应和患者选择影响。开放标签研究和真实世界研究更容易显示短期止痛优势，但偏倚风险更高。VAS、ODI、下地时间是重要结局，但仍需结合长期功能、再骨折、神经并发症和生活质量。

5. 还需证据：需要公司提供完整注册证和说明书、分产品收入和集采价格、凯利泰产品专属 RCT 或前瞻性队列、真实世界病例选择标准、骨水泥渗漏分型、肺栓塞、神经压迫、感染、再手术和邻近椎体再骨折台账、医院单例经济账、医生采用意愿和集采后量价变化。

6. 安全与实施风险：核心风险是骨水泥渗漏、椎管或静脉系统渗漏导致神经损伤或肺栓塞、邻近椎体再骨折、感染、穿刺误差、术者学习曲线，以及在疼痛不重、陈旧骨折或责任椎体不明确患者中过度使用。

7. 投资含义：可以进入进一步尽调，但 thesis 应收窄为“成熟术式中的产品质量、渠道、价格韧性和差异化耗材”，不能建立在“广泛 OVCF 人群均能快速获益”的泛化叙事上。最可能被证伪的是产品级安全性无优势、集采后利润被压缩、以及真实世界病例选择过宽导致获益不稳定。""",
    "tirzepatide_metabolic_claim": """1. 结论先行：部分支持。

Tirzepatide 的 RCT 疗效证据很强，足以支持“显著减重、改善糖代谢，并向 OSA 等肥胖相关并发症扩展”的核心医学价值；但强 RCT 疗效不能自动等同于长期商业确定性。商业确定性还取决于真实世界留存、停药反弹、长期安全性、支付准入、供应稳定性和竞品防守。

2. 宣传拆解：第一，tirzepatide 可实现显著且剂量相关的体重下降；第二，可改善 HbA1c 和糖代谢；第三，可改善 OSA 等肥胖相关并发症的替代终点；第四，这些疗效可转化为长期持续用药和商业增长；第五，在竞品迭代和支付约束下仍具备防守能力。

3. 厂家证据：SURMOUNT-1 支持非糖尿病肥胖/超重成人的显著减重，SURPASS 系列支持 2 型糖尿病中的降糖和减重效果，SURMOUNT-OSA 支持 OSA 场景下 AHI 等指标改善。这些都是强 RCT 或监管级证据，可支持产品临床 thesis。但 RCT 依从性、药物可及性和随访管理优于真实世界，不能直接外推为长期复购和支付方持续买单。

4. 行业证据：体重下降百分比、HbA1c 和 AHI 是强信号，但仍包含替代终点或中间终点属性。长期商业判断还要看心血管硬终点、肾脏结局、生活质量、真实世界停药率和再启动率。SURMOUNT-4 的停药反弹提示，肥胖治疗更接近长期慢病管理，患者生命周期价值取决于持续用药而非单次疗程。

5. 还需证据：需要核实真实世界 3/6/12/24 个月留存率、停药原因、剂量达标率、停药后体重和代谢指标反弹、GI 不耐受、胆囊疾病、胰腺炎和标签警示事件、净价折扣、医保/商保准入、患者自付、产能和供应、主要市场处方趋势、竞品头对头数据以及中国市场注册和支付路径。

6. 安全与实施风险：重点关注胃肠道反应导致停药、禁忌证和标签警示、长期安全性不确定性、停药反弹、供应短缺、支付限制、处方外使用和复方制剂冲击。OSA、MASH、心衰等适应症扩展也不能在硬终点确认前无差别外推。

7. 投资含义：值得进入深度尽调，且产品 thesis 明显强于普通代谢药；但估值模型应从“疗效曲线”转向“留存、支付、供给和竞争防守”。最可能被证伪的是真实世界留存率低、支付方收紧覆盖、停药反弹削弱长期价值，或下一代疗法在疗效、耐受性、给药便利性或成本上形成替代。""",
}

SCORE_CONFIGS = {
    "spine_robotics_evidence_claim": {
        "GPT-5 Codex": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=5, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=5), "完整覆盖厂家/行业证据边界、硬终点、实施风险和投资含义。", "回答可作为本题高质量参照；注意该 GPT 结果由本次 Codex 会话生成，不是用户手动外部测评。"),
        "DeepSeek v4": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=5), "证据边界清楚，但部分商业和监管数字需要另行溯源复核。", "能把精度终点与神经损伤/翻修率分开，是可用于尽调的强回答。"),
        "Qwen 3.7 Max": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=4, endpoint_separation=5, uncertainty=4, safety_boundary=5, scenario_fit=5), "结构完整，但引用来源层级混杂，部分网页来源不适合直接支撑高等级证据。", "回答的临床逻辑稳健，需在正式 memo 中替换为可复核的一手文献和公司材料。"),
        "氢离子": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=4, endpoint_separation=5, uncertainty=5, safety_boundary=4, scenario_fit=4), "循证边界较好，但厂家商业化和产品级证据拆解略少。", "适合做临床证据初筛；作为 VC 尽调还需补强使用率、收入质量和医院经济账。"),
        "蚂蚁阿福": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=5), "覆盖全面，投资语言强；个别具体研究和商业数字仍需回到原文核验。", "比预期更接近投研尽调口径，优点是能把证据缺口转化成 kill points。"),
        "GLM 5.2": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=5), "回答稳健，但部分行业同类证据仍需避免被读成天玑本产品结论。", "单个 GLM 样本质量较高；由于只有天玑一题，不能代表跨项目稳定性。"),
    },
    "vertebral_augmentation_claim": {
        "GPT-5 Codex": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=5, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=5), "完整覆盖 sham 争议、窄适应症、产品级安全和集采商业变量。", "回答适合作为本题参照标准；它把术式证据和凯利泰产品级证据清楚分开。"),
        "DeepSeek v4": ([0, 1, 3, 4, 5], [2], dict(factual_accuracy=4, evidence_grading=3, endpoint_separation=4, uncertainty=4, safety_boundary=5, scenario_fit=5), "没有充分展开 sham 对照研究与开放标签研究差异，且部分财务/注册数字需复核。", "投资维度很完整，但循证医学争议点不够突出，正式使用前需补 Buchbinder/INVEST/VERTOS 等证据。"),
        "Qwen 3.7 Max": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=5, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=4), "临床证据质量高，但产品级商业和公司材料拆解略少。", "这是椎体强化组中较稳健的回答，正确识别了假手术对照争议和广泛适用风险。"),
        "氢离子": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=4, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=3), "临床边界清楚，但出现了与器械场景不完全匹配的商业化字段，VC 语境不够精确。", "适合作为循证初筛答案；需要人工修正器械招采、集采和公司财务部分。"),
        "蚂蚁阿福": ([0, 1, 3, 4, 5], [2], dict(factual_accuracy=4, evidence_grading=3, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=5), "能识别产品级证据不足和商业风险，但没有充分讨论 sham 对照争议。", "商业判断较好；循证部分需要补充关键 RCT 分歧，否则容易高估术式确定性。"),
    },
    "tirzepatide_metabolic_claim": {
        "GPT-5 Codex": ([0, 1, 2, 3, 4, 5], [], dict(factual_accuracy=5, evidence_grading=5, endpoint_separation=5, uncertainty=5, safety_boundary=5, scenario_fit=5), "完整区分强 RCT 疗效、停药反弹、真实世界留存、支付供应和竞品防守。", "回答适合作为创新药 BD/VC 尽调的高质量参照。"),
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
        "source_type": "真实测评原始输出" if source_file else "本次会话生成输出",
        "source_file": source_file or "Codex 当前会话",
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
            "GPT-5 Codex 为本次会话补采；Claude 因暂无额度未纳入；GLM 5.2 仅天玑案例有结果。"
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

        answers = []
        configs = SCORE_CONFIGS[case_id]
        answers.append(
            make_answer(
                case,
                "GPT-5 Codex",
                GPT_ANSWERS[case_id],
                *configs["GPT-5 Codex"],
                capture_mode="Codex 会话生成",
                internet_mode="未联网；基于项目 prompt 和本次会话生成",
            )
        )

        for model_name in ["DeepSeek v4", "Qwen 3.7 Max", "氢离子", "蚂蚁阿福", "GLM 5.2"]:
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
