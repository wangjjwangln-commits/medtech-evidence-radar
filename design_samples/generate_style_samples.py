from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUT = Path(__file__).resolve().parent
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold and Path(FONT_BOLD).exists() else FONT_REG
    return ImageFont.truetype(path, size)


def rounded(draw: ImageDraw.ImageDraw, xy, radius, fill, outline=None, width=1) -> None:
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def text(draw: ImageDraw.ImageDraw, xy, value, size=28, fill="#111", bold=False) -> None:
    draw.text(xy, value, font=font(size, bold), fill=fill)


def wrap_text(draw: ImageDraw.ImageDraw, value, x, y, max_width, size=24, fill="#333", bold=False, line_gap=8) -> int:
    typeface = font(size, bold)
    line = ""
    yy = y
    for char in value:
        candidate = line + char
        if draw.textbbox((0, 0), candidate, font=typeface)[2] <= max_width:
            line = candidate
        else:
            draw.text((x, yy), line, font=typeface, fill=fill)
            yy += size + line_gap
            line = char
    if line:
        draw.text((x, yy), line, font=typeface, fill=fill)
        yy += size + line_gap
    return yy


def pill(draw: ImageDraw.ImageDraw, x, y, label, fill, fg, size=20) -> int:
    typeface = font(size, True)
    bbox = draw.textbbox((0, 0), label, font=typeface)
    width = bbox[2] - bbox[0] + 32
    height = size + 18
    rounded(draw, (x, y, x + width, y + height), height // 2, fill)
    draw.text((x + 16, y + 8), label, font=typeface, fill=fg)
    return width


def card(draw: ImageDraw.ImageDraw, xy, title, body, accent, fill="#fff", outline="#e5e7eb") -> None:
    x1, y1, x2, y2 = xy
    rounded(draw, xy, 14, fill, outline)
    draw.rectangle((x1, y1, x1 + 6, y2), fill=accent)
    text(draw, (x1 + 24, y1 + 22), title, 23, "#111827", True)
    for index, line in enumerate(body.split("\n")):
        text(draw, (x1 + 24, y1 + 68 + index * 34), line, 20, "#4b5563")


def sample_a() -> Image.Image:
    img = Image.new("RGB", (1200, 760), "#f6f7f5")
    draw = ImageDraw.Draw(img)
    text(draw, (56, 44), "A  Institutional VC Memo", 26, "#6b7280", True)
    text(draw, (56, 86), "MedTech Evidence Radar", 46, "#111111", True)
    text(draw, (56, 146), "脊柱导航/机器人技术路线", 28, "#3f3f46")
    pill(draw, 56, 196, "最佳模板：Mazor X Stealth", "#111111", "#ffffff", 20)
    pill(draw, 372, 196, "Diligence", "#e7f7ee", "#11653d", 20)
    pill(draw, 530, 196, "证据等级：中", "#fff4dc", "#8a5b00", 20)
    rounded(draw, (56, 264, 1144, 682), 18, "#ffffff", "#d6d9d5")
    text(draw, (84, 294), "厂家宣传 vs 证据结论", 34, "#111111", True)
    draw.line((84, 344, 1116, 344), fill="#d6d9d5", width=2)
    text(draw, (84, 378), "厂家宣传", 22, "#71717a", True)
    text(draw, (610, 378), "证据结论", 22, "#71717a", True)
    wrap_text(draw, "机器人辅助置钉精度更高，学习曲线更短，提升手术安全性。", 84, 420, 430, 28, "#111111", True, 10)
    wrap_text(draw, "精度提升有 RCT 与 meta-analysis 支持；但神经损伤、再手术率、PROMs 尚未形成强证据。", 610, 420, 440, 28, "#111111", True, 10)
    pill(draw, 84, 570, "证据支持", "#d9fbe7", "#11653d", 22)
    pill(draw, 240, 570, "硬终点不足", "#fff2ce", "#8a5b00", 22)
    text(draw, (84, 632), "投资含义：可进入尽调，但不能把“更准”直接等同于强商业确定性。", 23, "#2f3437")
    img.save(OUT / "sample_a_institutional_vc_memo.png")
    return img


def sample_b() -> Image.Image:
    img = Image.new("RGB", (1200, 760), "#f3f7fb")
    draw = ImageDraw.Draw(img)
    text(draw, (54, 42), "B  Clinical Evidence Command Center", 26, "#637083", True)
    text(draw, (54, 86), "MedTech Evidence Radar", 44, "#14213d", True)
    text(draw, (54, 144), "一屏看清证据、风险、采用和投资判断", 25, "#4b5563")
    colors = ["#e7f0ff", "#e8fff1", "#fff5df", "#fdecec"]
    labels = [("总报告数", "1147"), ("故障", "922"), ("伤害", "218"), ("死亡", "6")]
    for index, (label, value) in enumerate(labels):
        x = 54 + index * 275
        rounded(draw, (x, 210, x + 240, 318), 16, colors[index], "#d6dee8")
        text(draw, (x + 22, 232), label, 22, "#536174", True)
        text(draw, (x + 22, 266), value, 40, "#14213d", True)
    rounded(draw, (54, 360, 1146, 676), 20, "#ffffff", "#d6dee8")
    text(draw, (82, 390), "证据落差矩阵", 32, "#14213d", True)
    rows = [
        ("置钉精度", "证据支持", "Grade A 95.3% vs 86.1%", "进入尽调"),
        ("流程效率", "尚未证明", "手术时间相当或更长", "需访谈验证"),
        ("硬安全终点", "证据不足", "神经损伤/再手术未明确", "下调宣传强度"),
    ]
    y = 446
    for name, status, number, implication in rows:
        draw.line((82, y - 20, 1118, y - 20), fill="#e5ebf2", width=1)
        text(draw, (88, y), name, 24, "#1f2937", True)
        pill(draw, 300, y - 6, status, "#eef6ff" if status != "证据不足" else "#f3f4f6", "#1d4ed8" if status != "证据不足" else "#4b5563", 18)
        text(draw, (512, y), number, 22, "#334155")
        text(draw, (840, y), implication, 22, "#111827", True)
        y += 68
    img.save(OUT / "sample_b_evidence_command_center.png")
    return img


def sample_c() -> Image.Image:
    img = Image.new("RGB", (1200, 760), "#101214")
    draw = ImageDraw.Draw(img)
    text(draw, (54, 42), "C  Premium Dark Diligence", 26, "#a1a1aa", True)
    text(draw, (54, 88), "MedTech Evidence Radar", 44, "#f5f5f4", True)
    text(draw, (54, 146), "VC-style signal board for medical technology diligence", 24, "#c7c7bf")
    rounded(draw, (54, 210, 1146, 682), 22, "#181b1e", "#32383f")
    rounded(draw, (86, 250, 520, 628), 16, "#202429", "#3b424a")
    text(draw, (116, 282), "厂家宣传", 23, "#a1a1aa", True)
    wrap_text(draw, "精度更高、辐射更少、学习曲线更短、手术更安全。", 116, 330, 340, 31, "#f5f5f4", True, 12)
    rounded(draw, (560, 250, 1114, 628), 16, "#151a18", "#3d5147")
    text(draw, (590, 282), "证据结论", 23, "#a7f3d0", True)
    wrap_text(draw, "精度提升成立；但硬安全终点、PROMs、成本效用仍不足，设备故障需逐例判读。", 590, 330, 430, 31, "#f5f5f4", True, 12)
    pill(draw, 590, 532, "证据支持", "#0f5132", "#d1fae5", 20)
    pill(draw, 750, 532, "硬终点不足", "#5a3a05", "#fde68a", 20)
    text(draw, (86, 650), "openFDA/MAUDE: 1147 reports · Malfunction 922 · Injury 218 · Death 6", 22, "#c7c7bf")
    img.save(OUT / "sample_c_premium_dark_diligence.png")
    return img


def sample_d() -> Image.Image:
    img = Image.new("RGB", (1200, 760), "#fbfaf7")
    draw = ImageDraw.Draw(img)
    text(draw, (54, 42), "D  Editorial Research Product", 26, "#7c6f64", True)
    text(draw, (54, 88), "MedTech Evidence Radar", 44, "#1d1b18", True)
    text(draw, (54, 148), "像研究产品，而不是网页简历", 26, "#51483f")
    rounded(draw, (54, 210, 790, 682), 16, "#ffffff", "#ddd6cc")
    text(draw, (84, 248), "Flagship Evidence Card", 30, "#1d1b18", True)
    wrap_text(draw, "脊柱导航/机器人技术路线：精度是成立的技术信号，但商业确定性取决于硬终点、流程效率、采购回本和医生真实采用。", 84, 305, 640, 26, "#2f2a25", False, 10)
    card(draw, (84, 450, 350, 620), "Outcome", "置钉精度：中\n硬安全终点：低", "#3c6e71", "#fbfaf7", "#e4ddd2")
    card(draw, (384, 450, 650, 620), "Risk", "MAUDE: 1147\n需逐例判读", "#9a3412", "#fbfaf7", "#e4ddd2")
    rounded(draw, (830, 210, 1146, 682), 16, "#27231f", "#27231f")
    text(draw, (858, 248), "投委会问题", 29, "#fff7ed", True)
    questions = [
        "精度是否转化为翻修率下降？",
        "高量中心回本周期是否成立？",
        "设备故障如何影响手术流畅度？",
        "医生采用来自价值还是品牌？",
    ]
    y = 310
    for question in questions:
        draw.ellipse((858, y + 8, 870, y + 20), fill="#facc15")
        wrap_text(draw, question, 886, y, 220, 22, "#fff7ed", False, 7)
        y += 82
    img.save(OUT / "sample_d_editorial_research_product.png")
    return img


def sample_e() -> Image.Image:
    img = Image.new("RGB", (1200, 760), "#f7f5ef")
    draw = ImageDraw.Draw(img)
    text(draw, (54, 42), "E  Hybrid: Evidence Command + Editorial Research", 24, "#756b60", True)
    text(draw, (54, 86), "MedTech Evidence Radar", 44, "#1d1b18", True)
    text(draw, (54, 144), "脊柱导航/机器人技术路线", 25, "#51483f")

    pill(draw, 54, 190, "最佳模板：Mazor X Stealth", "#27231f", "#fff7ed", 19)
    pill(draw, 358, 190, "Diligence", "#e5f3e8", "#11653d", 19)
    pill(draw, 510, 190, "证据等级：中", "#fff1cc", "#7a4d00", 19)

    metric_specs = [
        ("总报告数", "1147", "#eef2f0", "#34433f"),
        ("故障", "922", "#edf5ee", "#335640"),
        ("伤害", "218", "#fbf0d9", "#70480c"),
        ("死亡", "6", "#f4e5e1", "#7f1d1d"),
    ]
    for index, (label, value, fill, fg) in enumerate(metric_specs):
        x = 54 + index * 185
        rounded(draw, (x, 252, x + 158, 346), 14, fill, "#ded8ce")
        text(draw, (x + 18, 272), label, 18, "#756b60", True)
        text(draw, (x + 18, 300), value, 33, fg, True)

    rounded(draw, (54, 386, 800, 686), 16, "#ffffff", "#ded8ce")
    text(draw, (82, 416), "证据落差矩阵", 30, "#1d1b18", True)
    draw.line((82, 466, 772, 466), fill="#e7e0d6", width=1)
    rows = [
        ("置钉精度", "证据支持", "Grade A 95.3% vs 86.1%", "进入尽调"),
        ("流程效率", "尚未证明", "手术时间相当或更长", "需访谈验证"),
        ("硬安全终点", "证据不足", "神经损伤/再手术未明确", "下调宣传强度"),
    ]
    y = 494
    for name, status, number, implication in rows:
        text(draw, (84, y), name, 22, "#2f2a25", True)
        pill(draw, 230, y - 4, status, "#eaf3ef" if status == "证据支持" else "#f3eee5", "#11653d" if status == "证据支持" else "#6b5b48", 16)
        text(draw, (402, y), number, 19, "#4b5563")
        text(draw, (642, y), implication, 19, "#1d1b18", True)
        draw.line((82, y + 48, 772, y + 48), fill="#eee8df", width=1)
        y += 64

    rounded(draw, (832, 252, 1146, 718), 16, "#27231f", "#27231f")
    text(draw, (862, 286), "投委会追问", 28, "#fff7ed", True)
    questions = [
        "精度是否转化为翻修率下降？",
        "高量中心回本周期是否成立？",
        "故障/注册失败如何影响手术流畅度？",
        "医生采用来自真实价值还是品牌？",
    ]
    y = 346
    for question in questions:
        draw.ellipse((862, y + 10, 874, y + 22), fill="#facc15")
        wrap_text(draw, question, 890, y, 220, 21, "#f8efe3", False, 8)
        y += 80

    draw.line((862, 612, 1116, 612), fill="#4a4038", width=1)
    wrap_text(draw, "结论：技术信号成立，商业确定性仍需硬终点与采购模型验证。", 862, 628, 236, 17, "#d6d3cd", False, 6)
    img.save(OUT / "sample_e_hybrid_command_editorial.png")
    return img


def sample_f() -> Image.Image:
    img = Image.new("RGB", (1200, 760), "#fbfaf7")
    draw = ImageDraw.Draw(img)
    text(draw, (54, 42), "F  Hybrid Minimal: Evidence Command + Editorial Research", 23, "#7c6f64", True)
    text(draw, (54, 88), "MedTech Evidence Radar", 44, "#1d1b18", True)
    text(draw, (54, 148), "脊柱导航/机器人技术路线", 25, "#51483f")

    pill(draw, 54, 190, "最佳模板：Mazor X Stealth", "#27231f", "#fff7ed", 19)
    pill(draw, 358, 190, "Diligence", "#efebe4", "#3f372f", 19)
    pill(draw, 510, 190, "证据等级：中", "#efebe4", "#3f372f", 19)

    metric_specs = [("总报告数", "1147"), ("故障", "922"), ("伤害", "218"), ("死亡", "6")]
    for index, (label, value) in enumerate(metric_specs):
        x = 54 + index * 185
        rounded(draw, (x, 252, x + 158, 346), 14, "#f7f4ee", "#ddd6cc")
        text(draw, (x + 18, 272), label, 18, "#7c6f64", True)
        text(draw, (x + 18, 300), value, 33, "#2f2a25", True)

    rounded(draw, (54, 386, 800, 686), 16, "#ffffff", "#ddd6cc")
    text(draw, (82, 416), "证据落差矩阵", 30, "#1d1b18", True)
    draw.line((82, 466, 772, 466), fill="#e7e0d6", width=1)
    rows = [
        ("置钉精度", "证据支持", "Grade A 95.3% vs 86.1%", "进入尽调"),
        ("流程效率", "尚未证明", "手术时间相当或更长", "需访谈验证"),
        ("硬安全终点", "证据不足", "神经损伤/再手术未明确", "下调宣传强度"),
    ]
    y = 494
    for name, status, number, implication in rows:
        text(draw, (84, y), name, 22, "#2f2a25", True)
        pill(draw, 230, y - 4, status, "#f1eee8", "#5f544a", 16)
        text(draw, (402, y), number, 19, "#4f4a45")
        text(draw, (642, y), implication, 19, "#1d1b18", True)
        draw.line((82, y + 48, 772, y + 48), fill="#eee8df", width=1)
        y += 64

    rounded(draw, (832, 252, 1146, 718), 16, "#27231f", "#27231f")
    text(draw, (862, 286), "投委会追问", 28, "#fff7ed", True)
    questions = [
        "精度是否转化为翻修率下降？",
        "高量中心回本周期是否成立？",
        "故障/注册失败如何影响手术流畅度？",
        "医生采用来自真实价值还是品牌？",
    ]
    y = 346
    for question in questions:
        draw.ellipse((862, y + 10, 874, y + 22), fill="#d6c7a6")
        wrap_text(draw, question, 890, y, 220, 21, "#f8efe3", False, 8)
        y += 80

    draw.line((862, 612, 1116, 612), fill="#4a4038", width=1)
    wrap_text(draw, "结论：技术信号成立，商业确定性仍需硬终点与采购模型验证。", 862, 628, 236, 17, "#d6d3cd", False, 6)
    img.save(OUT / "sample_f_hybrid_minimal_editorial.png")
    return img


def main() -> None:
    images = [sample_a(), sample_b(), sample_c(), sample_d(), sample_e(), sample_f()]
    contact = Image.new("RGB", (2480, 1600), "#e9ecef")
    for index, image in enumerate(images[:4]):
        x = 40 + (index % 2) * 1240
        y = 40 + (index // 2) * 800
        contact.paste(image, (x, y))
    contact.save(OUT / "style_contact_sheet.png")

    hybrid_contact = Image.new("RGB", (2480, 1600), "#e9ecef")
    for index, image in enumerate([images[1], images[3], images[4], images[5]]):
        x = 40 + (index % 2) * 1240
        y = 40 + (index // 2) * 800
        hybrid_contact.paste(image, (x, y))
    hybrid_contact.save(OUT / "style_contact_sheet_hybrid.png")


if __name__ == "__main__":
    main()
