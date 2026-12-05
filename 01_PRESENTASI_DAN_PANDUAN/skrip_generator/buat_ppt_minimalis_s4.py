"""Generator Presentasi Minimalis Proposal Tesis S2 — Topik S4.

Menghasilkan file `Presentasi_Minimalis_Tesis_S4.pptx` (16:9, 14 slide)
dengan desain minimalis modern yang fokus pada:
1. Latar Belakang
2. Rumusan Masalah & Tujuan
3. Perbandingan Arsitektur Baseline vs. Usulan (Makro & Mekanisme VG-SA-Gate)
4. State of the Art (SOTA) & Kesimpulan SOTA
5. Hasil Pra-Penelitian Nyata pada Dataset PothRGBD (Kuantitatif, Kualitatif + Heatmap Gerbang, & Stress Test)
6. Studi Ablasi Lengkap (10 Model): Lintas Generasi YOLO, Ablasi Komponen/Skala, & Random Depth-Dropout
"""

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Inches, Pt

# Palet warna minimalis (Warm Off-White + Charcoal + Burgundy & Terracotta Accent)
BG = RGBColor(0xFA, 0xFA, 0xF9)
SURFACE = RGBColor(0xFF, 0xFF, 0xFF)
SURFACE_ALT = RGBColor(0xF3, 0xF4, 0xF6)
INK = RGBColor(0x18, 0x18, 0x1B)
BODY = RGBColor(0x3F, 0x3F, 0x46)
MUTED = RGBColor(0x71, 0x71, 0x7A)
HAIRLINE = RGBColor(0xE4, 0xE4, 0xE7)
BORDER_MID = RGBColor(0xD4, 0xD4, 0xD8)

ACCENT = RGBColor(0x6B, 0x1D, 0x14)       # Deep Burgundy
ACCENT_WARM = RGBColor(0xC2, 0x41, 0x0C)  # Terracotta / Burnt Orange
ACCENT_SOFT = RGBColor(0xFD, 0xF2, 0xEE)  # Soft Tint
ACCENT_LINE = RGBColor(0xEA, 0xB8, 0xA6)

OK_BG = RGBColor(0xEC, 0xFD, 0xF5)
OK_FG = RGBColor(0x15, 0x80, 0x3D)
WARN_BG = RGBColor(0xFF, 0xF7, 0xED)
WARN_FG = RGBColor(0xC2, 0x41, 0x0C)
ERR_BG = RGBColor(0xFE, 0xF2, 0xF2)
ERR_FG = RGBColor(0xB9, 0x1C, 0x1C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT_MAIN = "Segoe UI"
FONT_MATH = "Cambria Math"
TOTAL_SLIDES = 14


def set_bg(slide, color=BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def disable_shadow(shp):
    shp.shadow.inherit = False
    spPr = shp._element.spPr
    existing = spPr.find(qn("a:effectLst"))
    if existing is not None:
        spPr.remove(existing)
    spPr.append(parse_xml(f'<a:effectLst {nsdecls("a")}/>'))


def add_rect(slide, left, top, width, height, fill_color=SURFACE,
             line_color=None, line_width=0.75, radius=0.04, rounded=True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(
        shape_type, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    if rounded:
        shp.adjustments[0] = radius
    if fill_color is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill_color
    else:
        shp.fill.background()
    if line_color is not None:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(line_width)
    else:
        shp.line.fill.background()
    disable_shadow(shp)
    return shp


def add_text(slide, left, top, width, height, text="", font_size=13,
             bold=False, italic=False, color=BODY, align=PP_ALIGN.LEFT,
             font_name=FONT_MAIN, line_spacing=1.2, valign=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    if text:
        r = p.add_run()
        r.text = text
        r.font.name = font_name
        r.font.size = Pt(font_size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tf


def add_rich_para(tf, segments, first=False, align=PP_ALIGN.LEFT,
                  line_spacing=1.2, space_before=0, space_after=0):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.line_spacing = line_spacing
    if space_before:
        p.space_before = Pt(space_before)
    if space_after:
        p.space_after = Pt(space_after)
    for seg in segments:
        txt = seg[0]
        opts = seg[1] if len(seg) > 1 else {}
        r = p.add_run()
        r.text = txt
        r.font.name = opts.get("font", FONT_MAIN)
        r.font.size = Pt(opts.get("size", 12.5))
        r.font.bold = opts.get("bold", False)
        r.font.italic = opts.get("italic", False)
        r.font.color.rgb = opts.get("color", BODY)
    return p


def add_header_footer(slide, slide_num, kicker, title, subtitle=None):
    set_bg(slide, BG)
    # Top accent bar (thin, minimalist)
    add_rect(slide, 0.65, 0.42, 0.42, 0.055, ACCENT_WARM, None, 0, rounded=False)
    add_text(slide, 1.18, 0.34, 6.0, 0.24, kicker,
             font_size=10, bold=True, color=ACCENT_WARM)

    add_text(slide, 0.65, 0.62, 12.0, 0.45, title,
             font_size=23, bold=True, color=INK)
    if subtitle:
        add_text(slide, 0.65, 1.07, 12.0, 0.28, subtitle,
                 font_size=12, color=MUTED)
        rule_y = 1.40
    else:
        rule_y = 1.14

    add_rect(slide, 0.65, rule_y, 12.03, 0.015, HAIRLINE, None, 0, rounded=False)

    # Minimal footer
    add_rect(slide, 0.65, 6.98, 12.03, 0.012, HAIRLINE, None, 0, rounded=False)
    add_text(slide, 0.65, 7.05, 8.5, 0.28,
             "Usulan Penelitian Tesis S2 Informatika  •  YOLO26-seg + VG-SA-Gate",
             font_size=9.5, color=MUTED)
    add_text(slide, 11.2, 7.05, 1.48, 0.28,
             f"{slide_num} / {TOTAL_SLIDES}",
             font_size=9.5, bold=True, color=MUTED, align=PP_ALIGN.RIGHT)


def set_cell_border(cell, color_hex="E4E4E7", width_emu="9525"):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        existing = tcPr.find(qn(tag))
        if existing is not None:
            tcPr.remove(existing)
        ln = parse_xml(
            f'<{tag} {nsdecls("a")} w="{width_emu}" cap="flat" cmpd="sng" algn="ctr">'
            f'<a:solidFill><a:srgbClr val="{color_hex}"/></a:solidFill>'
            f"</{tag}>"
        )
        tcPr.append(ln)


def style_cell(cell, segments, fill_color=SURFACE, align=PP_ALIGN.LEFT,
               valign=MSO_ANCHOR.MIDDLE, pad_lr=0.10, pad_tb=0.07,
               border_hex="E4E4E7", line_spacing=1.18):
    cell.fill.solid()
    cell.fill.fore_color.rgb = fill_color
    cell.vertical_anchor = valign
    cell.margin_left = Inches(pad_lr)
    cell.margin_right = Inches(pad_lr)
    cell.margin_top = Inches(pad_tb)
    cell.margin_bottom = Inches(pad_tb)
    set_cell_border(cell, color_hex=border_hex)

    tf = cell.text_frame
    tf.word_wrap = True
    if isinstance(segments, str):
        segments = [[(segments, {})]]
    for idx, line_segs in enumerate(segments):
        add_rich_para(tf, line_segs, first=(idx == 0), align=align,
                      line_spacing=line_spacing, space_before=2 if idx > 0 else 0)


def add_pill(slide, left, top, width, height, text, bg_color, fg_color,
             font_size=10.5, bold=True, border_color=None):
    shp = add_rect(slide, left, top, width, height, bg_color, border_color,
                   0.8 if border_color else 0, radius=0.35, rounded=True)
    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT_MAIN
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = fg_color
    return shp


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: COVER MINIMALIS
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, BG)

    # Garis aksen tipis di kiri
    add_rect(s1, 0.85, 1.35, 0.08, 4.75, ACCENT, None, 0, rounded=False)

    add_text(s1, 1.25, 1.35, 10.8, 0.35,
             "USULAN PENELITIAN TESIS S2  •  MAGISTER TEKNIK INFORMATIKA",
             font_size=11.5, bold=True, color=ACCENT_WARM)

    add_text(
        s1, 1.25, 1.85, 10.9, 2.05,
        "Penambahan Separation-and-Aggregation Gate pada YOLO26-seg untuk "
        "Segmentasi Lubang Jalan RGB-D pada Kondisi Bayangan dan Permukaan Basah",
        font_size=28, bold=True, color=INK, line_spacing=1.22
    )

    add_text(
        s1, 1.25, 3.98, 10.6, 0.72,
        "Adding a Separation-and-Aggregation Gate to YOLO26-seg for RGB-D Pothole "
        "Segmentation under Shadow and Wet-Surface Conditions",
        font_size=14.5, italic=True, color=MUTED, line_spacing=1.25
    )

    # Tiga pilar utama sebagai pill minimalis
    pillars = [
        ("Baseline: Ultralytics YOLO26-seg (NMS-Free)", SURFACE, INK, BORDER_MID),
        ("Modifikasi: VG-SA-Gate pada P3–P5", ACCENT_SOFT, ACCENT, ACCENT_LINE),
        ("Fokus Uji: Bayangan Tajam & Permukaan Basah", SURFACE, INK, BORDER_MID),
    ]
    px = 1.25
    for label, pbg, pfg, pbd in pillars:
        pw = 3.55 if "Baseline" in label else (3.15 if "VG-SA-Gate" in label else 3.85)
        add_pill(s1, px, 4.92, pw, 0.42, label, pbg, pfg, font_size=10.8, border_color=pbd)
        px += pw + 0.18

    add_rect(s1, 1.25, 5.72, 11.20, 0.015, HAIRLINE, None, 0, rounded=False)

    tf_meta = add_text(s1, 1.25, 5.88, 11.40, 0.48)
    add_rich_para(tf_meta, [
        ("Universitas Hasanuddin  •  Lab AI & AIMP Research Group", {"size": 11.5, "bold": True, "color": INK}),
        ("   |   Rujukan Inti: Davoh et al. (2026), Rossi et al. (Sensors 2025), Chen et al. (ECCV 2020)",
         {"size": 10.5, "color": MUTED}),
    ], first=True)

    add_text(s1, 11.2, 7.05, 1.48, 0.28, f"1 / {TOTAL_SLIDES}",
             font_size=9.5, bold=True, color=MUTED, align=PP_ALIGN.RIGHT)

    # =========================================================================
    # SLIDE 2: LATAR BELAKANG
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header_footer(
        s2, 2,
        "01  LATAR BELAKANG",
        "Mengapa RGB Saja Gagal & Mengapa Fusi RGB-D Naif Juga Gagal?",
        "Tantangan kondisi jalan tropis menuntut fusi multimodal yang sadar keandalan piksel kedalaman"
    )

    # Kolom kiri: 3 blok masalah berurutan
    bg_items = [
        ("01", "Ambiguitas Visual RGB pada Bayangan & Air",
         "Bayangan tajam pohon/bangunan meniru lubang (false positive) dan menurunkan recall batas lubang (Alghamdi & Qasim, Sensors 2026). Pada aspal basah, pantulan spekular menutup tekstur lubang."),
        ("02", "Derau Sensor Stereo Luar Ruang pada Permukaan Basah",
         "Rossi et al. (Sensors 2025) membuktikan galat kedalaman stereo RealSense di luar ruang membesar menurut pencahayaan, jarak, dan sudut; di genangan air muncul piksel kosong (zero-depth) & flying pixels."),
        ("03", "Kegagalan Fusi Naif & Celah di YOLO26-seg",
         "Davoh et al. (2026) melaporkan fusi early/late RGB-D sederhana pada YOLOv8n-seg tidak mengungguli RGB-only di PothRGBD. Tanpa penyaringan keandalan, derau depth justru merusak fitur RGB."),
    ]
    for idx, (num, head, desc) in enumerate(bg_items):
        y = 1.68 + idx * 1.66
        add_rect(s2, 0.65, y, 6.25, 1.46, SURFACE, HAIRLINE, 0.8, radius=0.05)
        add_pill(s2, 0.85, y + 0.20, 0.44, 0.34, num, ACCENT, WHITE, font_size=10.5)
        tf_b = add_text(s2, 1.42, y + 0.16, 5.30, 1.18)
        add_rich_para(tf_b, [(head, {"size": 13.5, "bold": True, "color": INK})], first=True)
        add_rich_para(tf_b, [(desc, {"size": 11.2, "color": BODY})], space_before=4, line_spacing=1.22)

    # Kolom kanan: Matriks 2x2 Keandalan Sinyal + Takeaway
    add_rect(s2, 7.20, 1.68, 5.48, 3.65, SURFACE, HAIRLINE, 0.8, radius=0.04)
    add_text(s2, 7.42, 1.84, 5.04, 0.32,
             "Komplementaritas RGB vs. Depth pada 4 Kondisi Jalan",
             font_size=13, bold=True, color=INK, align=PP_ALIGN.CENTER)

    quads = [
        (7.42, 2.28, "1. Kering - Terang", "RGB: Andal", "Depth: Andal", OK_BG, OK_FG, OK_BG, OK_FG, HAIRLINE),
        (10.02, 2.28, "2. Bayangan Tajam", "RGB: Bias Gelap", "Depth: Andal ✓", ERR_BG, ERR_FG, OK_BG, OK_FG, ACCENT_LINE),
        (7.42, 3.74, "3. Basah / Genangan", "RGB: Silau Air", "Depth: Zero-Depth ✗", WARN_BG, WARN_FG, ERR_BG, ERR_FG, ACCENT_LINE),
        (10.02, 3.74, "4. Bayangan + Basah", "RGB: Lemah", "Depth: Parsial", ERR_BG, ERR_FG, WARN_BG, WARN_FG, ACCENT_LINE),
    ]
    for qx, qy, qtitle, qrgb, qdep, rbg, rfg, dbg, dfg, bcol in quads:
        add_rect(s2, qx, qy, 2.44, 1.32, BG, bcol, 0.9, radius=0.06)
        add_text(s2, qx + 0.10, qy + 0.10, 2.24, 0.28, qtitle,
                 font_size=11, bold=True, color=INK, align=PP_ALIGN.CENTER)
        add_pill(s2, qx + 0.16, qy + 0.46, 2.12, 0.32, qrgb, rbg, rfg, font_size=10)
        add_pill(s2, qx + 0.16, qy + 0.86, 2.12, 0.32, qdep, dbg, dfg, font_size=10)

    # Kotak kesimpulan solusi di kanan bawah
    add_rect(s2, 7.20, 5.52, 5.48, 1.14, ACCENT, None, 0, radius=0.05)
    tf_sol = add_text(s2, 7.45, 5.64, 4.98, 0.92, valign=MSO_ANCHOR.MIDDLE)
    add_rich_para(tf_sol, [("ARAH SOLUSI USULAN", {"size": 10.5, "bold": True, "color": ACCENT_LINE})], first=True)
    add_rich_para(tf_sol, [
        ("Menyisipkan ", {"size": 12, "color": WHITE}),
        ("Validity-Guided SA-Gate (VG-SA-Gate)", {"size": 12, "bold": True, "color": WHITE}),
        (" pada skala fitur ", {"size": 12, "color": WHITE}),
        ("P3–P5", {"size": 12, "bold": True, "color": WHITE}),
        (" di ", {"size": 12, "color": WHITE}),
        ("YOLO26-seg", {"size": 12, "bold": True, "color": WHITE}),
        (" untuk membobot keandalan RGB vs. Depth per lokasi spasial.", {"size": 12, "color": WHITE}),
    ], space_before=3, line_spacing=1.22)

    # =========================================================================
    # SLIDE 3: RUMUSAN MASALAH & TUJUAN PENELITIAN
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header_footer(
        s3, 3,
        "02  RUMUSAN MASALAH & TUJUAN",
        "Pertanyaan Penelitian & Tujuan Terukur",
        "Empat poros pengujian: perbandingan RGB-only, strategi fusi, ablasi komponen, dan efisiensi edge"
    )

    add_text(s3, 0.65, 1.58, 5.75, 0.34, "RUMUSAN MASALAH",
             font_size=13.5, bold=True, color=ACCENT)
    add_text(s3, 6.90, 1.58, 5.75, 0.34, "TUJUAN PENELITIAN",
             font_size=13.5, bold=True, color=ACCENT_WARM)

    rqs = [
        ("01", "vs. Baseline RGB-Only Lintas Generasi",
         "Sejauh mana YOLO26-seg dual-branch + VG-SA-Gate meningkatkan Recall, IoU, Dice, mAP50-95, dan Boundary F1/IoU dibanding YOLO26/11/v8-seg RGB-only pada subset kering, berbayang, dan basah?"),
        ("02", "vs. Strategi Fusi RGB-D Lain",
         "Bagaimana kinerja gerbang usulan dibanding early fusion 4-kanal, late fusion (Add/Concat), dan cross-attention pada YOLO26-seg yang sama?"),
        ("03", "Ablasi Komponen & Skala Neck",
         "Bagaimana kontribusi tahap separasi, agregasi, masker validitas kedalaman, bobot channel-only vs. channel-spasial, dan posisi penyisipan (1 skala vs. P3–P5)?"),
        ("04", "Biaya Komputasi & Kelayakan Edge",
         "Berapa tambahan parameter, beban komputasi (GFLOPs), efisiensi (IoU per juta parameter), serta kecepatan (FPS) pada GPU dan perangkat edge (Jetson Orin)?"),
    ]

    tujuans = [
        ("01", "Rancang Bangun & Uji Terstratifikasi",
         "Merancang YOLO26-seg dual-branch dengan VG-SA-Gate dan mengevaluasinya terhadap YOLO26/11/v8-seg RGB-only per strata kondisi (didahului studi pilot permukaan basah)."),
        ("02", "Komparasi Fusi Bebas Kebocoran",
         "Membandingkan VG-SA-Gate terhadap early fusion, late fusion, dan cross-attention memakai road-disjoint split (70/15/15%) dan uji statistik berpasangan."),
        ("03", "Validasi Ablasi & Stress Test",
         "Mengukur penurunan/kenaikan kinerja pada setiap ablasi komponen gerbang serta uji ketahanan depth-dropout / noise saat inferensi."),
        ("04", "Profil Efisiensi Waktu-Nyata",
         "Mengukur parameter, GFLOPs, efisiensi (IoU per juta parameter), dan kecepatan inferensi (FPS) pada GPU & edge dibanding metode cross-attention."),
    ]

    for idx in range(4):
        y = 2.02 + idx * 1.21
        # Kartu Rumusan Masalah (kiri)
        rq_code, rq_ttl, rq_body = rqs[idx]
        add_rect(s3, 0.65, y, 5.78, 1.07, SURFACE, HAIRLINE, 0.8, radius=0.05)
        add_pill(s3, 0.82, y + 0.16, 0.46, 0.30, rq_code, ACCENT, WHITE, font_size=10)
        tf_rq = add_text(s3, 1.40, y + 0.12, 4.90, 0.88)
        add_rich_para(tf_rq, [(rq_ttl, {"size": 12, "bold": True, "color": INK})], first=True)
        add_rich_para(tf_rq, [(rq_body, {"size": 10.3, "color": BODY})], space_before=2, line_spacing=1.16)

        # Kartu Tujuan (kanan)
        t_code, t_ttl, t_body = tujuans[idx]
        add_rect(s3, 6.90, y, 5.78, 1.07, SURFACE, HAIRLINE, 0.8, radius=0.05)
        add_pill(s3, 7.07, y + 0.16, 0.46, 0.30, t_code, ACCENT_WARM, WHITE, font_size=10)
        tf_t = add_text(s3, 7.65, y + 0.12, 4.90, 0.88)
        add_rich_para(tf_t, [(t_ttl, {"size": 12, "bold": True, "color": INK})], first=True)
        add_rich_para(tf_t, [(t_body, {"size": 10.3, "color": BODY})], space_before=2, line_spacing=1.16)

    # =========================================================================
    # SLIDE 4: PERBANDINGAN ARSITEKTUR (1/2) — MAKRO
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header_footer(
        s4, 4,
        "03  PERBANDINGAN ARSITEKTUR (1/2)",
        "Arsitektur Baseline Konvensional vs. Model Usulan",
        "Mengubah fusi awal yang rentan derau menjadi arsitektur dual-branch asimetris dengan gerbang pada P3–P5"
    )

    # Panel A: Baseline
    add_rect(s4, 0.65, 1.62, 12.03, 1.98, SURFACE, BORDER_MID, 1.0, radius=0.04)
    add_pill(s4, 0.85, 1.78, 2.30, 0.30, "ARSITEKTUR BASELINE", SURFACE_ALT, INK, font_size=10, border_color=BORDER_MID)
    add_text(s4, 3.27, 1.79, 8.8, 0.30,
             "RGB-Only & Early Fusion 4-Kanal (Input RGB + Depth digabung di Stem Awal)",
             font_size=12.5, bold=True, color=INK)

    base_nodes = [
        ("Input 4-Kanal", "RGB (3-ch) + Depth (1-ch)\ndigabung langsung", SURFACE_ALT, BORDER_MID, INK),
        ("Stem 4-Ch Modifikasi", "Mengubah bobot pra-latih\nRGB pada layer awal", ERR_BG, ACCENT_LINE, ERR_FG),
        ("Backbone Tunggal", "Fitur RGB & derau depth\ntercampur sejak awal", SURFACE_ALT, BORDER_MID, INK),
        ("Tanpa Masker Valid", "Zero-depth di genangan air\ndianggap sinyal valid", ERR_BG, ACCENT_LINE, ERR_FG),
        ("PANet & Head YOLO26", "Mask rentan false positive\nbayangan & silau air", SURFACE_ALT, BORDER_MID, INK),
    ]
    for i, (nt, nd, nbg, nbd, nfg) in enumerate(base_nodes):
        bx = 0.85 + i * 2.38
        bw = 2.08
        add_rect(s4, bx, 2.22, bw, 1.18, nbg, nbd, 1.0, radius=0.06)
        tf_n = add_text(s4, bx + 0.08, 2.32, bw - 0.16, 1.0, valign=MSO_ANCHOR.MIDDLE)
        add_rich_para(tf_n, [(nt, {"size": 11.5, "bold": True, "color": nfg})], first=True, align=PP_ALIGN.CENTER)
        add_rich_para(tf_n, [(nd, {"size": 9.8, "color": BODY})], space_before=3, align=PP_ALIGN.CENTER, line_spacing=1.15)
        if i < 4:
            add_text(s4, bx + bw, 2.58, 0.30, 0.40, "→", font_size=16, bold=True, color=MUTED, align=PP_ALIGN.CENTER)

    # Panel B: Model Usulan
    add_rect(s4, 0.65, 3.78, 12.03, 2.48, SURFACE, ACCENT_WARM, 1.4, radius=0.04)
    add_pill(s4, 0.85, 3.94, 2.30, 0.30, "ARSITEKTUR USULAN", ACCENT, WHITE, font_size=10)
    add_text(s4, 3.27, 3.95, 9.2, 0.30,
             "YOLO26-seg Dual-Branch Asimetris + Validity-Guided SA-Gate (P3, P4, P5)",
             font_size=12.5, bold=True, color=ACCENT)

    # Dua cabang input di kiri (RGB & Depth+Validity Mask)
    add_rect(s4, 0.85, 4.38, 2.15, 0.78, SURFACE_ALT, BORDER_MID, 0.9, radius=0.06)
    tf_r = add_text(s4, 0.92, 4.44, 2.01, 0.66, valign=MSO_ANCHOR.MIDDLE)
    add_rich_para(tf_r, [("Cabang RGB (3-ch)", {"size": 11, "bold": True, "color": INK})], first=True, align=PP_ALIGN.CENTER)
    add_rich_para(tf_r, [("Backbone YOLO26 utuh", {"size": 9.5, "color": BODY})], space_before=2, align=PP_ALIGN.CENTER)

    add_rect(s4, 0.85, 5.28, 2.15, 0.78, ACCENT_SOFT, ACCENT_LINE, 0.9, radius=0.06)
    tf_d = add_text(s4, 0.92, 5.34, 2.01, 0.66, valign=MSO_ANCHOR.MIDDLE)
    add_rich_para(tf_d, [("Depth + Validity Mask", {"size": 10.8, "bold": True, "color": ACCENT})], first=True, align=PP_ALIGN.CENTER)
    add_rich_para(tf_d, [("Encoder ringan D435i", {"size": 9.5, "color": BODY})], space_before=2, align=PP_ALIGN.CENTER)

    add_text(s4, 3.03, 4.55, 0.30, 0.40, "→", font_size=16, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
    add_text(s4, 3.03, 5.45, 0.30, 0.40, "→", font_size=16, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)

    # Fitur P3-P5
    add_rect(s4, 3.36, 4.38, 2.10, 1.68, SURFACE_ALT, BORDER_MID, 0.9, radius=0.06)
    tf_p = add_text(s4, 3.44, 4.48, 1.94, 1.48, valign=MSO_ANCHOR.MIDDLE)
    add_rich_para(tf_p, [("Fitur Multi-Skala", {"size": 11.5, "bold": True, "color": INK})], first=True, align=PP_ALIGN.CENTER)
    add_rich_para(tf_p, [("P3 (stride 8)\nP4 (stride 16)\nP5 (stride 32)\n+ Masker Valid per skala",
                         {"size": 9.8, "color": BODY})], space_before=4, align=PP_ALIGN.CENTER, line_spacing=1.2)

    add_text(s4, 5.49, 5.02, 0.30, 0.40, "→", font_size=17, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)

    # Kotak VG-SA-Gate
    add_rect(s4, 5.82, 4.38, 2.55, 1.68, ACCENT, None, 0, radius=0.06)
    tf_g = add_text(s4, 5.92, 4.46, 2.35, 1.52, valign=MSO_ANCHOR.MIDDLE)
    add_rich_para(tf_g, [("VG-SA-Gate (P3–P5)", {"size": 12, "bold": True, "color": WHITE})], first=True, align=PP_ALIGN.CENTER)
    add_rich_para(tf_g, [("1. Pre-Masking Validitas\n2. Separation (Channel)\n3. Aggregation (Spasial)\n+ Jalur Residual RGB",
                         {"size": 9.8, "color": WHITE})], space_before=5, align=PP_ALIGN.CENTER, line_spacing=1.22)

    add_text(s4, 8.40, 5.02, 0.30, 0.40, "→", font_size=17, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)

    # PANet Neck
    add_rect(s4, 8.73, 4.38, 1.75, 1.68, SURFACE_ALT, BORDER_MID, 0.9, radius=0.06)
    tf_nk = add_text(s4, 8.81, 4.48, 1.59, 1.48, valign=MSO_ANCHOR.MIDDLE)
    add_rich_para(tf_nk, [("Neck PANet", {"size": 11.5, "bold": True, "color": INK})], first=True, align=PP_ALIGN.CENTER)
    add_rich_para(tf_nk, [("Fitur terfusi\ndigabung lintas\nskala P3–P5", {"size": 9.8, "color": BODY})],
                  space_before=4, align=PP_ALIGN.CENTER, line_spacing=1.2)

    add_text(s4, 10.51, 5.02, 0.30, 0.40, "→", font_size=17, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)

    # Head YOLO26-seg
    add_rect(s4, 10.84, 4.38, 1.64, 1.68, ACCENT_WARM, None, 0, radius=0.06)
    tf_hd = add_text(s4, 10.90, 4.48, 1.52, 1.48, valign=MSO_ANCHOR.MIDDLE)
    add_rich_para(tf_hd, [("Head YOLO26", {"size": 11.5, "bold": True, "color": WHITE})], first=True, align=PP_ALIGN.CENTER)
    add_rich_para(tf_hd, [("NMS-Free\nDFL-Free\nProto + Mask\nPresisi", {"size": 9.8, "color": WHITE})],
                  space_before=4, align=PP_ALIGN.CENTER, line_spacing=1.2)

    # Strip keunggulan arsitektural di bawah
    diffs = [
        "1. Bobot pretrained RGB tetap utuh (tidak rusak di input 4-ch)",
        "2. Fusi di P3–P5 jauh lebih ringan daripada Cross-Attention / ViT",
        "3. Validity Mask memblokir derau air secara eksplisit sebelum agregasi",
    ]
    for i, dtxt in enumerate(diffs):
        dx = 0.65 + i * 4.08
        add_rect(s4, dx, 6.40, 3.88, 0.44, ACCENT_SOFT, ACCENT_LINE, 0.8, radius=0.12)
        add_text(s4, dx + 0.12, 6.42, 3.64, 0.40, dtxt,
                 font_size=10, bold=True, color=ACCENT, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # =========================================================================
    # SLIDE 5: PERBANDINGAN ARSITEKTUR (2/2) — MEKANISME VG-SA-GATE
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header_footer(
        s5, 5,
        "03  PERBANDINGAN ARSITEKTUR (2/2)",
        "Mekanisme Internal VG-SA-Gate pada Level P3, P4, dan P5",
        "Adaptasi SA-Gate (Chen et al., ECCV 2020) dengan panduan Depth Validity Mask dari sensor RealSense D435i"
    )

    steps = [
        ("1. VALIDITY MASK & PRE-MASKING",
         "M_valid(x, y) = I(d_min ≤ D_raw(x, y) ≤ d_max) · exp(-λ · σ_loc(x, y))\n"
         "F̂_D^(l) = F_D^(l) ⊙ M^(l),    l ∈ {P3, P4, P5}",
         "• I(·) mematikan piksel kosong (D_raw = 0) pada genangan air.\n"
         "• exp(-λ·σ_loc) meredam tepi bervarians tinggi (flying pixels).\n"
         "• Dilakukan sebelum GAP agar derau depth tak merusak statistik kanal.",
         SURFACE, BORDER_MID, INK),
        ("2. FEATURE SEPARATION (KANAL SILANG)",
         "g_R, g_D = σ(MLP(GAP([F_R, F̂_D])))\n"
         "F'_R = F_R + g_D ⊙ F̂_D,    F'_D = F̂_D + g_R ⊙ F_R",
         "• GAP meringkas konteks global kanal RGB dan Depth tervalidasi.\n"
         "• Gerbang g_R & g_D saling merekalibrasi antar-modalitas.\n"
         "• Penambahan residual menjaga fitur asli agar tidak terhapus.",
         SURFACE, BORDER_MID, INK),
        ("3. SPATIAL AGGREGATION + RESIDUAL",
         "[A_R, A_D] = Softmax(Conv1×1([F'_R, F'_D, M^(l)]))\n"
         "F_fused^(l) = F_R + (A_R ⊙ F'_R + A_D ⊙ F'_D)",
         "• Softmax spasial menimbang kontribusi RGB (A_R) vs. Depth (A_D) di setiap piksel.\n"
         "• M^(l) ikut memandu konvolusi 1×1 pembentuk peta bobot.\n"
         "• Jalur residual + F_R menjaga gradien cabang utama RGB tetap stabil.",
         ACCENT_SOFT, ACCENT_WARM, ACCENT),
    ]

    for i, (stitle, seq, sdesc, sbg, sbd, stcol) in enumerate(steps):
        sx = 0.65 + i * 4.08
        add_rect(s5, sx, 1.62, 3.88, 3.72, sbg, sbd, 1.1 if i == 2 else 0.85, radius=0.05)
        add_text(s5, sx + 0.16, 1.76, 3.56, 0.30, stitle, font_size=9.8, bold=True, color=stcol)

        # Kotak rumus
        add_rect(s5, sx + 0.16, 2.14, 3.56, 1.24, SURFACE, BORDER_MID, 0.75, radius=0.04)
        add_text(s5, sx + 0.22, 2.20, 3.44, 1.12, seq,
                 font_size=11.2, bold=True, color=INK, font_name=FONT_MATH,
                 align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.35)

        add_text(s5, sx + 0.16, 3.52, 3.56, 1.70, sdesc,
                 font_size=10.5, color=BODY, line_spacing=1.24)

    # Dua kartu perilaku adaptif di bagian bawah
    add_rect(s5, 0.65, 5.54, 5.88, 1.22, SURFACE, OK_FG, 1.0, radius=0.05)
    add_pill(s5, 0.85, 5.70, 1.85, 0.28, "BAYANGAN KERING", OK_BG, OK_FG, font_size=9.5)
    tf_a1 = add_text(s5, 0.85, 6.04, 5.48, 0.64)
    add_rich_para(tf_a1, [
        ("M_valid ≈ 1  →  bobot ", {"size": 11, "bold": True, "color": INK}),
        ("A_D menguat", {"size": 11, "bold": True, "color": OK_FG}),
        (": bukti cekungan 3D dari Depth menambal bias gelap RGB sehingga recall lubang meningkat.",
         {"size": 10.8, "color": BODY}),
    ], first=True, line_spacing=1.2)

    add_rect(s5, 6.80, 5.54, 5.88, 1.22, SURFACE, ACCENT_WARM, 1.0, radius=0.05)
    add_pill(s5, 7.00, 5.70, 2.15, 0.28, "BASAH / GENANGAN AIR", WARN_BG, WARN_FG, font_size=9.5)
    tf_a2 = add_text(s5, 7.00, 6.04, 5.48, 0.64)
    add_rich_para(tf_a2, [
        ("M_valid → 0  →  bobot ", {"size": 11, "bold": True, "color": INK}),
        ("A_R → 1, A_D → 0", {"size": 11, "bold": True, "color": ACCENT_WARM}),
        (": piksel zero-depth diblokir sebelum GAP & agregasi sehingga fitur RGB tetap bersih.",
         {"size": 10.8, "color": BODY}),
    ], first=True, line_spacing=1.2)

    # =========================================================================
    # SLIDE 6: SOTA (1/2) — LUBANG JALAN & SENSOR RGB-D
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header_footer(
        s6, 6,
        "04  STATE OF THE ART (1/2)",
        "SOTA Segmentasi Lubang Jalan & Karakteristik Sensor RGB-D",
        "Posisi riset terhadap rujukan inti penelitian dan publikasi terverifikasi (Scopus Q1/Q2)"
    )

    t6 = s6.shapes.add_table(5, 5, Inches(0.65), Inches(1.60), Inches(12.03), Inches(5.12)).table
    widths6 = [2.85, 2.10, 2.35, 2.38, 2.35]
    for i, w in enumerate(widths6):
        t6.columns[i].width = Inches(w)

    headers6 = ["Peneliti, Tahun & Venue", "Data Uji Utama", "Pendekatan / Metode", "Temuan Kunci", "Celah terhadap Penelitian"]
    for c, h in enumerate(headers6):
        style_cell(t6.cell(0, c), [[(h, {"size": 10.8, "bold": True, "color": WHITE})]],
                   fill_color=ACCENT, align=PP_ALIGN.CENTER, border_hex="6B1D14")

    rows6 = [
        (True, [
            [[("Davoh et al. (2026)", {"size": 10.5, "bold": True, "color": ACCENT})],
             [("Zenodo Preprint (Rujukan Baseline)", {"size": 9.8, "italic": True, "color": BODY})],
             [("DOI: 10.5281/zenodo.23202452", {"size": 9.0, "color": MUTED})]],
            [[("PothRGBD (1.000 pasang RGB + Depth D415).", {"size": 10})]],
            [[("YOLOv8n-seg RGB-only vs. Early & Late Fusion RGB-D.", {"size": 10})]],
            [[("Fusi RGB-D sederhana tidak mengungguli RGB-only secara agregat.", {"size": 10, "bold": True, "color": INK})]],
            [[("Masih pada pendahulu YOLOv8n-seg tanpa gating derau (wajib direplikasi di studi pilot).", {"size": 9.8})]],
        ]),
        (False, [
            [[("Rossi et al. (2025)", {"size": 10.5, "bold": True, "color": INK})],
             [("Sensors (Scopus Q1/Q2)", {"size": 9.8, "italic": True, "color": BODY})],
             [("DOI: 10.3390/s25247495", {"size": 9.0, "color": MUTED})]],
            [[("Pengujian luar ruang kamera stereo RGB-D RealSense.", {"size": 10})]],
            [[("Karakterisasi & pemodelan galat depth berbasis geometri & cahaya.", {"size": 10})]],
            [[("Galat kedalaman luar ruang membesar menurut cahaya, jarak, & sudut.", {"size": 10})]],
            [[("Landasan fisik perlunya Depth Validity Mask; belum mengusulkan segmenter lubang jalan.", {"size": 9.8})]],
        ]),
        (False, [
            [[("Fan et al. (2021) & Shahin et al. (2026)", {"size": 10.5, "bold": True, "color": INK})],
             [("IEEE TIP (Q1) & BDCC", {"size": 9.8, "italic": True, "color": BODY})],
             [("10.1109/TIP.2021.3112316", {"size": 9.0, "color": MUTED})]],
            [[("Pothole-600 (stereo ZED) & 619 video jalan Kalsel, Indonesia.", {"size": 10})]],
            [[("Graph Attention (disparitas) & benchmark per-frame YOLOv8-seg.", {"size": 10})]],
            [[("Disparitas membedakan bayangan; YOLOv8-seg unggul di IoU/MParams.", {"size": 10})]],
            [[("Fokus semantik (bukan YOLO26-seg) & benchmark Indonesia masih RGB tanpa strata basah.", {"size": 9.8})]],
        ]),
        (False, [
            [[("Alghamdi & Qasim (2026); Zhong et al. (2025); Hu & Assaad (2026)", {"size": 10.2, "bold": True, "color": INK})],
             [("Sensors; Sci. Rep. (Q1); AutCon (Q1)", {"size": 9.5, "italic": True, "color": BODY})]],
            [[("Dataset lubang RGB, point cloud 3D, & robot RGB-D.", {"size": 10})]],
            [[("PotholeBAF-Net (RGB), YOLOv8 + point cloud, & atensi kanal edge.", {"size": 10})]],
            [[("Kegagalan RGB didominasi turunnya recall di bayangan; 3D menekan FP datar.", {"size": 10})]],
            [[("Integrasi 3D masih pasca-deteksi atau memakai atensi umum tanpa validity gating air.", {"size": 9.8})]],
        ]),
    ]

    for r_idx, (hl, cols) in enumerate(rows6, start=1):
        bgc = ACCENT_SOFT if hl else SURFACE
        for c_idx, segs in enumerate(cols):
            style_cell(t6.cell(r_idx, c_idx), segs, fill_color=bgc, pad_tb=0.06)

    # =========================================================================
    # SLIDE 7: SOTA (2/2) — FUSI MULTIMODAL TAHAN DERAU
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header_footer(
        s7, 7,
        "04  STATE OF THE ART (2/2)",
        "SOTA Fusi Multimodal Tahan Derau vs. Posisi Usulan Tesis",
        "Perbandingan strategi rektifikasi fitur lintas modal (ECCV, IEEE T-ITS, IEEE SPL, WACV, EAAI)"
    )

    t7 = s7.shapes.add_table(6, 5, Inches(0.65), Inches(1.58), Inches(12.03), Inches(5.16)).table
    widths7 = [2.75, 2.05, 2.35, 2.40, 2.48]
    for i, w in enumerate(widths7):
        t7.columns[i].width = Inches(w)

    headers7 = ["Model, Penulis & Venue", "Domain & Tugas", "Mekanisme Fusi", "Penanganan Derau", "Celah & Posisi Usulan"]
    for c, h in enumerate(headers7):
        style_cell(t7.cell(0, c), [[(h, {"size": 10.6, "bold": True, "color": WHITE})]],
                   fill_color=ACCENT, align=PP_ALIGN.CENTER, border_hex="6B1D14")

    rows7 = [
        (False, [
            [[("Chen et al. (2020) — SA-Gate", {"size": 10.2, "bold": True, "color": INK})],
             [("ECCV 2020 (CORE A*)", {"size": 9.5, "italic": True, "color": BODY})],
             [("10.1007/978-3-030-58621-8_33", {"size": 8.8, "color": MUTED})]],
            [[("Segmentasi semantik indoor (NYUDv2, SUN-RGBD).", {"size": 9.8})]],
            [[("Feature Separation + Spatial Aggregation.", {"size": 9.8})]],
            [[("Gerbang kanal & spasial menyaring derau kedalaman secara implisit.", {"size": 9.8})]],
            [[("Untuk ResNet/DeepLab indoor; belum diadaptasi ke YOLO26-seg (P3–P5) & tanpa masker validitas luar ruang.", {"size": 9.6})]],
        ]),
        (False, [
            [[("Zhang et al. (2023) — CMX", {"size": 10.2, "bold": True, "color": INK})],
             [("IEEE T-ITS (Q1)", {"size": 9.5, "italic": True, "color": BODY})],
             [("10.1109/TITS.2023.3300537", {"size": 8.8, "color": MUTED})]],
            [[("Segmentasi semantik multimodal RGB-X.", {"size": 9.8})]],
            [[("Cross-Modal Rectification + Cross-Attention Transformer.", {"size": 9.8})]],
            [[("Rektifikasi channel & spasial sebelum fusi menekan bias derau.", {"size": 9.8})]],
            [[("Berbasis dual-Transformer yang berat untuk real-time/edge & tanpa masker D435i.", {"size": 9.6})]],
        ]),
        (False, [
            [[("Hu et al. (2025) IEMFormer & Fu et al. (2025) CAFNet", {"size": 10.0, "bold": True, "color": INK})],
             [("IEEE SPL (Q1) & IEEE Access", {"size": 9.5, "italic": True, "color": BODY})]],
            [[("Segmentasi semantik RGB-D indoor & RGB-T siang/malam.", {"size": 9.8})]],
            [[("Cross-Modal Gated Filtering & Adaptive Weighting.", {"size": 9.8})]],
            [[("Pembobotan adaptif channel-spasial menekan derau & hemat FLOPs.", {"size": 9.8})]],
            [[("Domain indoor/termal; belum diterapkan pada instance YOLO26-seg maupun jalan basah.", {"size": 9.6})]],
        ]),
        (False, [
            [[("Deregnaucourt et al. (2025) ECoLaF & Qashqai et al. (2026) CSFNet", {"size": 9.8, "bold": True, "color": INK})],
             [("WACV 2025 & EAAI (Q1)", {"size": 9.5, "italic": True, "color": BODY})]],
            [[("Adegan berkendara multimodal (DeLiVER, Cityscapes).", {"size": 9.8})]],
            [[("Fusi bukti Dempster-Shafer & kemiripan kosinus cepat.", {"size": 9.8})]],
            [[("Menangani kegagalan sensor & menjaga FPS real-time.", {"size": 9.8})]],
            [[("ECoLaF bekerja di level keluaran (late), bukan gerbang multi-skala di neck detektor.", {"size": 9.6})]],
        ]),
        (True, [
            [[("★ Model Usulan Tesis (2026)", {"size": 10.5, "bold": True, "color": ACCENT})],
             [("YOLO26-seg + VG-SA-Gate", {"size": 10.2, "bold": True, "color": ACCENT_WARM})]],
            [[("Instance segmentation lubang jalan RGB-D (bayangan & basah).", {"size": 9.8, "bold": True, "color": INK})]],
            [[("Dual-branch asimetris + SA-Gate pada neck P3–P5.", {"size": 9.8})]],
            [[("Eksplisit: Depth Validity Mask (D435i) + SA-Gate redam zero-depth.", {"size": 9.8, "bold": True, "color": INK})]],
            [[("Menyatukan inferensi NMS-free YOLO26-seg dengan fusi adaptif ringan tahan bayangan & air.", {"size": 9.6, "bold": True, "color": ACCENT})]],
        ]),
    ]

    for r_idx, (hl, cols) in enumerate(rows7, start=1):
        bgc = ACCENT_SOFT if hl else SURFACE
        for c_idx, segs in enumerate(cols):
            style_cell(t7.cell(r_idx, c_idx), segs, fill_color=bgc, pad_tb=0.05)

    # =========================================================================
    # SLIDE 8: KESIMPULAN SOTA & POSISI KEBARUAN
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header_footer(
        s8, 8,
        "05  KESIMPULAN SOTA",
        "Sintesis Literatur & Posisi Kebaruan Penelitian",
        "Tiga temuan konsensus dari kajian SOTA yang mendasari kontribusi algoritmik tesis ini"
    )

    synth_cards = [
        ("SINTESIS 1  •  DOMAIN LUBANG JALAN",
         "RGB Gagal di Bayangan, Fusi YOLO Masih Naif",
         "Model RGB murni mengalami penurunan tajam pada recall saat bayangan & tepi kabur (Sensors 2026). Sementara studi RGB-D di YOLO saat ini baru memakai fusi sederhana (Davoh et al., 2026), pasca-deteksi (Sci. Rep. 2025), atau atensi umum tanpa gating permukaan basah (AutCon 2026)."),
        ("SINTESIS 2  •  FISIKA SENSOR STEREO",
         "Derau Depth Harus Disaring Secara Eksplisit",
         "Karakterisasi RealSense luar ruang (Rossi et al., Sensors 2025) dan benchmark kegagalan sensor (CVPRW 2025 Best Paper) membuktikan bahwa piksel kedalaman yang hilang atau rusak di luar ruang akan mencemari cabang RGB bila digabung tanpa mekanisme proteksi."),
        ("SINTESIS 3  •  ARSITEKTUR FUSI",
         "SA-Gate Efektif & Lebih Ringan dari Transformer",
         "SA-Gate (Chen et al., ECCV 2020) dan gerbang channel-spasial terbaru (IEMFormer, CAFNet) efektif menekan derau depth secara adaptif, sedangkan fusi berbasis Vision Transformer ganda (CMX) terlalu berat untuk target inspeksi jalan real-time / edge."),
    ]

    for i, (kck, ttl, body) in enumerate(synth_cards):
        cx = 0.65 + i * 4.08
        add_rect(s8, cx, 1.66, 3.88, 3.12, SURFACE, HAIRLINE, 0.85, radius=0.05)
        add_rect(s8, cx + 0.18, 1.84, 0.56, 0.055, ACCENT_WARM if i == 1 else ACCENT, None, 0, rounded=False)
        add_text(s8, cx + 0.18, 1.98, 3.52, 0.28, kck, font_size=9.5, bold=True, color=ACCENT_WARM)
        add_text(s8, cx + 0.18, 2.28, 3.52, 0.56, ttl, font_size=13.5, bold=True, color=INK, line_spacing=1.15)
        add_text(s8, cx + 0.18, 2.90, 3.52, 1.74, body, font_size=10.8, color=BODY, line_spacing=1.25)

    # Kotak Kesimpulan Akhir (Research Gap & Kontribusi)
    add_rect(s8, 0.65, 5.02, 12.03, 1.72, ACCENT, None, 0, radius=0.05)
    tf_con = add_text(s8, 0.92, 5.16, 11.49, 1.44, valign=MSO_ANCHOR.MIDDLE)
    add_rich_para(tf_con, [
        ("KESIMPULAN AKHIR SOTA — CELAH KEBARUAN PENELITIAN", {"size": 11, "bold": True, "color": ACCENT_LINE})
    ], first=True)
    add_rich_para(tf_con, [
        ("Belum ada studi yang mengintegrasikan ", {"size": 13.5, "color": WHITE}),
        ("Separation-and-Aggregation Gate (SA-Gate)", {"size": 13.5, "bold": True, "color": WHITE}),
        (" berbantuan ", {"size": 13.5, "color": WHITE}),
        ("Depth Validity Mask (D435i)", {"size": 13.5, "bold": True, "color": WHITE}),
        (" pada level fitur ", {"size": 13.5, "color": WHITE}),
        ("P3–P5", {"size": 13.5, "bold": True, "color": WHITE}),
        (" arsitektur ", {"size": 13.5, "color": WHITE}),
        ("YOLO26-seg", {"size": 13.5, "bold": True, "color": WHITE}),
        (" (dual-branch asimetris, NMS-free) untuk mengatasi kegagalan segmentasi lubang jalan pada kondisi ",
         {"size": 13.5, "color": WHITE}),
        ("bayangan tajam dan permukaan basah secara terstratifikasi.", {"size": 13.5, "bold": True, "color": WHITE}),
    ], space_before=6, line_spacing=1.26)

    out_path = Path(__file__).resolve().parents[1] / "Presentasi_Minimalis_Tesis_S4.pptx"

    # =========================================================================
    # SLIDE 9: PRA-PENELITIAN (1/3) — HASIL KUANTITATIF POTHRGBD
    # =========================================================================
    fig_dir = Path(__file__).resolve().parents[2] / "02_HASIL_PENELITIAN_FINAL" / "figures"
    fig1 = fig_dir / "pilot_fig1_metrics.png"
    fig2 = fig_dir / "pilot_fig2_stress_test.png"
    fig3 = fig_dir / "pilot_fig3_qualitative.png"

    s9 = prs.slides.add_slide(blank)
    add_header_footer(
        s9, 9,
        "06  HASIL PRA-PENELITIAN (1/3)",
        "Uji Pilot pada PothRGBD: Perbandingan Kuantitatif (n = 147 Test)",
        "Pelatihan 30 epoch terkendali pada RTX 2060 SUPER (684 latih / 146 val / 147 uji, split blok waktu)"
    )

    add_rect(s9, 0.65, 1.56, 12.03, 4.18, SURFACE, HAIRLINE, 0.8, radius=0.04)
    if fig1.exists():
        # aspect 2.589 -> height 3.96 in gives width 10.25 in (centered cleanly)
        s9.shapes.add_picture(str(fig1), Inches(1.54), Inches(1.66), height=Inches(3.96))

    kpis_s9 = [
        ("REPLIKASI TEMUAN LITERATUR", "Early Fusion < RGB-Only",
         "Early Fusion (80.8% IoU; 63.1% mAP50-95) turun di bawah RGB-Only (81.4%; 64.2%), membenarkan Davoh et al. (2026).",
         SURFACE, BORDER_MID, ACCENT_WARM),
        ("KEUNGGULAN MODEL USULAN", "IoU 81.7% | mAP50-95 64.7%",
         "VG-SA-Gate unggul tertinggi pada Mask mAP50-95 (64.7%), IoU (81.7%), Dice (89.3%), & Pixel Recall (91.2%).",
         ACCENT_SOFT, ACCENT_WARM, ACCENT),
        ("EFISIENSI WAKTU-NYATA", "22.5 FPS (+0.62M Params)",
         "Model usulan hanya menambah ~0.62M parameter (3.70M vs 3.08M) pada evaluasi GPU PyTorch (sebelum ekspor TensorRT).",
         SURFACE, BORDER_MID, INK),
        ("TEMUAN CELAH DATA PUBLIK", "Alasan Data Primer D435i",
         "PothRGBD diambil jarak dekat (~0.8 m) dengan n=8 bayangan uji, memotivasi akuisisi Makassar 4 strata.",
         SURFACE, BORDER_MID, INK),
    ]
    for i, (kt, kv, kd, kbg, kbd, kcol) in enumerate(kpis_s9):
        kx = 0.65 + i * 3.06
        add_rect(s9, kx, 5.86, 2.86, 1.00, kbg, kbd, 0.9, radius=0.05)
        add_text(s9, kx + 0.12, 5.92, 2.62, 0.20, kt, font_size=8.2, bold=True, color=kcol)
        add_text(s9, kx + 0.12, 6.11, 2.62, 0.24, kv, font_size=10.5, bold=True, color=INK)
        add_text(s9, kx + 0.12, 6.36, 2.62, 0.46, kd, font_size=8.6, color=BODY, line_spacing=1.12)

    # =========================================================================
    # SLIDE 10: PRA-PENELITIAN (2/3) — BUKTI KUALITATIF & HEATMAP GERBANG
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header_footer(
        s10, 10,
        "06  HASIL PRA-PENELITIAN (2/3)",
        "Bukti Kualitatif Segmentasi & Aktivasi Spasial Gerbang A_D (P3)",
        "Visualisasi perilaku adaptif VG-SA-Gate pada bayangan, zero-depth tinggi (55.4%), dan genangan"
    )

    add_rect(s10, 0.65, 1.54, 12.03, 3.92, SURFACE, HAIRLINE, 0.8, radius=0.04)
    if fig3.exists():
        # aspect 2.337 -> height 3.74 in gives width 8.74 in (centered cleanly)
        s10.shapes.add_picture(str(fig3), Inches(2.30), Inches(1.63), height=Inches(3.74))

    obs_s10 = [
        ("BARIS 1 — BAYANGAN TAJAM (20250305_121509)",
         "Semua model mendeteksi lubang utama, tetapi batas poligon bervegetasi masih menantang; rata-rata bobot depth A_D = 0.19 menjaga kontribusi RGB tetap dominan di area bertekstur.",
         SURFACE, BORDER_MID, INK),
        ("BARIS 2 — ZERO-DEPTH 55.4% (20250305_111604)",
         "Pada genangan air dengan >55% piksel kedalaman kosong, peta atensi A_D turun drastis menjadi 0.05 (area hitam pada kolom kanan) sehingga derau sensor diblokir sebelum fusi.",
         ACCENT_SOFT, ACCENT_WARM, ACCENT),
        ("BARIS 3 — GENANGAN LOKAL (20250227_174815)",
         "VG-SA-Gate menaikkan bobot A_D tepat di tepi cekungan valid sekaligus mematikan bercak zero-depth di tengah air, menghasilkan IoU 81.9% (+8.0% atas RGB-Only 73.9% & Early Fusion 74.0%).",
         SURFACE, BORDER_MID, INK),
    ]
    for i, (ot, ob, obg, obd, ocol) in enumerate(obs_s10):
        ox = 0.65 + i * 4.08
        add_rect(s10, ox, 5.58, 3.88, 1.28, obg, obd, 0.9, radius=0.05)
        add_text(s10, ox + 0.14, 5.66, 3.60, 0.24, ot, font_size=8.8, bold=True, color=ocol)
        add_text(s10, ox + 0.14, 5.91, 3.60, 0.88, ob, font_size=9.5, color=BODY, line_spacing=1.15)

    # =========================================================================
    # SLIDE 11: PRA-PENELITIAN (3/3) — WET-SURFACE STRESS TEST & STATISTIK
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_header_footer(
        s11, 11,
        "06  HASIL PRA-PENELITIAN (3/3)",
        "Uji Ketahanan Permukaan Basah (Zero-Depth + Flying Pixels)",
        "Simulasi derau stereo air 0% → 90% pada test set PothRGBD (n = 147) & uji signifikansi Wilcoxon berpasangan"
    )

    add_rect(s11, 0.65, 1.56, 12.03, 4.18, SURFACE, HAIRLINE, 0.8, radius=0.04)
    if fig2.exists():
        # aspect 2.484 -> height 3.96 in gives width 9.84 in (centered cleanly)
        s11.shapes.add_picture(str(fig2), Inches(1.75), Inches(1.66), height=Inches(3.96))

    notes_s11 = [
        ("EARLY FUSION TERKONTAMINASI DERAU",
         "Saat derau zero-depth + flying pixels mencapai 60%, IoU Early Fusion turun ke 76.9% (-3.9%) dan Recall ke 84.2% (-5.5%).",
         SURFACE, BORDER_MID, ACCENT_WARM),
        ("VG-SA-GATE UNGGUL SIGNIFIKAN (WILCOXON p < 0.001)",
         "Model usulan bertahan di 80.1%–81.7% IoU & 88.3%–91.2% Recall; unggul signifikan atas Early Fusion di 30%–90% (pada 60%: IoU p = 7.3e-6, Recall p = 1.3e-9).",
         ACCENT_SOFT, ACCENT_WARM, ACCENT),
        ("IMPLIKASI KE PENELITIAN TESIS PENUH",
         "Validasi awal mengonfirmasi efektivitas Masker Validitas & SA-Gate; langkah berikutnya ialah akuisisi data primer Makassar (D435i) 4 strata & ablasi penuh.",
         SURFACE, BORDER_MID, INK),
    ]
    for i, (nt, nb, nbg, nbd, ncol) in enumerate(notes_s11):
        nx = 0.65 + i * 4.08
        add_rect(s11, nx, 5.86, 3.88, 1.00, nbg, nbd, 0.9, radius=0.05)
        add_text(s11, nx + 0.14, 5.93, 3.60, 0.24, nt, font_size=8.8, bold=True, color=ncol)
        add_text(s11, nx + 0.14, 6.18, 3.60, 0.64, nb, font_size=9.0, color=BODY, line_spacing=1.15)

    # =========================================================================
    # SLIDE 12: STUDI ABLASI (1/3) — PEMBANDING LINTAS GENERASI YOLO (RQ1 & RQ4)
    # =========================================================================
    ab_fig1 = fig_dir / "ablation_fig1_yolo_comparison.png"
    ab_fig2 = fig_dir / "ablation_fig2_component_ablation.png"
    ab_fig3 = fig_dir / "ablation_fig3_depth_dropout_stress.png"

    s12 = prs.slides.add_slide(blank)
    add_header_footer(
        s12, 12,
        "07  STUDI ABLASI & PEMBANDING (1/3)",
        "Pembanding Lintas Generasi YOLO & Profil Efisiensi (RQ1 & RQ4)",
        "Evaluasi seragam 30 epoch pada PothRGBD test set (n = 147, RTX 2060 SUPER, batch = 1)"
    )

    add_rect(s12, 0.65, 1.56, 12.03, 4.16, SURFACE, HAIRLINE, 0.8, radius=0.04)
    if ab_fig1.exists():
        # aspect 2.689 -> height 3.90 in gives width 10.49 in (centered at 1.42 in)
        s12.shapes.add_picture(str(ab_fig1), Inches(1.42), Inches(1.68), height=Inches(3.90))

    cards_s12 = [
        ("VALIDASI FONDASI YOLO26-SEG (RQ1)",
         "YOLO26n-seg (64.2% mAP50-95; 81.4% IoU; 90.7% Recall) unggul tegas atas YOLOv8n-seg (60.2%; 80.1%; 87.9%) dan YOLO11n-seg (60.6%; 78.7%; 88.8%).",
         SURFACE, BORDER_MID, INK),
        ("KEUNGGULAN MODEL USULAN (M4)",
         "Menambahkan VG-SA-Gate menaikkan skor tertinggi di seluruh pembanding YOLO: Mask mAP50-95 64.7%, Pixel IoU 81.7%, dan Pixel Recall 91.2%.",
         ACCENT_SOFT, ACCENT_WARM, ACCENT),
        ("EFISIENSI KOMPUTASI & REAL-TIME (RQ4)",
         "Hanya menambah +0.62M parameter (3.70M vs 3.08M) dengan kecepatan 24.5–25.6 FPS di PyTorch murni (siap akselerasi TensorRT FP16 di edge).",
         SURFACE, BORDER_MID, INK),
    ]
    for i, (ct, cb, cbg, cbd, ccol) in enumerate(cards_s12):
        cx = 0.65 + i * 4.08
        add_rect(s12, cx, 5.84, 3.88, 1.02, cbg, cbd, 0.9, radius=0.05)
        add_text(s12, cx + 0.14, 5.91, 3.60, 0.22, ct, font_size=8.6, bold=True, color=ccol)
        add_text(s12, cx + 0.14, 6.15, 3.60, 0.66, cb, font_size=9.0, color=BODY, line_spacing=1.15)

    # =========================================================================
    # SLIDE 13: STUDI ABLASI (2/3) — ABLASI KOMPONEN & SKALA NECK (RQ2 & RQ3)
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    add_header_footer(
        s13, 13,
        "07  STUDI ABLASI & PEMBANDING (2/3)",
        "Studi Ablasi Strategi Fusi, Komponen Gerbang, & Skala Neck (RQ2–RQ3)",
        "Perbandingan 8 konfigurasi YOLO26n-seg pada test set bersih (0%) vs. korupsi permukaan basah (60%)"
    )

    add_rect(s13, 0.65, 1.56, 12.03, 4.16, SURFACE, HAIRLINE, 0.8, radius=0.04)
    if ab_fig2.exists():
        # aspect 2.630 -> height 3.92 in gives width 10.31 in (centered at 1.51 in)
        s13.shapes.add_picture(str(ab_fig2), Inches(1.51), Inches(1.67), height=Inches(3.92))

    cards_s13 = [
        ("KONTRIBUSI KOMPONEN VG-SA-GATE (RQ3)",
         "Menghapus Separation (M3b: -1.7% mAP50-95; -1.3% IoU), M_valid (M3a: -1.2% mAP50-95), atau hanya 1 skala P3 (M3c: -2.3% mAP50-95) semuanya menurunkan puncak M4.",
         ACCENT_SOFT, ACCENT_WARM, ACCENT),
        ("FUSI NAIF & LATE FUSION (RQ2)",
         "Early Fusion (M1) anjlok ke 76.9% IoU saat 60% basah; Late Fusion (M2: 62.8% mAP50-95, 3.80M params) kalah -1.9% mAP50-95 dari M4 meski parameternya lebih besar.",
         SURFACE, BORDER_MID, ACCENT_WARM),
        ("PERAN ARSITEKTUR DUAL-BRANCH + GROUPNORM",
         "Desain dual-branch berbasis GroupNorm + residual menjaga stabilitas cabang RGB pada M2–M4, sementara M4 penuh meraih kualitas mask bersih terbaik (81.7% IoU).",
         SURFACE, BORDER_MID, INK),
    ]
    for i, (ct, cb, cbg, cbd, ccol) in enumerate(cards_s13):
        cx = 0.65 + i * 4.08
        add_rect(s13, cx, 5.84, 3.88, 1.02, cbg, cbd, 0.9, radius=0.05)
        add_text(s13, cx + 0.14, 5.91, 3.60, 0.22, ct, font_size=8.6, bold=True, color=ccol)
        add_text(s13, cx + 0.14, 6.15, 3.60, 0.66, cb, font_size=9.0, color=BODY, line_spacing=1.15)

    # =========================================================================
    # SLIDE 14: STUDI ABLASI (3/3) — EFEK AUGMENTASI RANDOM DEPTH-DROPOUT
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    add_header_footer(
        s14, 14,
        "07  STUDI ABLASI & PEMBANDING (3/3)",
        "Efek Augmentasi Random Depth-Dropout pada Korupsi Basah",
        "Pelatihan M4_dd dengan 15% full zero-depth + 20% patch genangan & flying-pixels spikes (p = 0.35)"
    )

    add_rect(s14, 0.65, 1.56, 12.03, 4.16, SURFACE, HAIRLINE, 0.8, radius=0.04)
    if ab_fig3.exists():
        # aspect 2.481 -> height 3.94 in gives width 9.78 in (centered at 1.78 in)
        s14.shapes.add_picture(str(ab_fig3), Inches(1.78), Inches(1.66), height=Inches(3.94))

    cards_s14 = [
        ("0% DEGRADASI HINGGA 90% KORUPSI BASAH",
         "Kurva M4_dd benar-benar datar (IoU 80.6% -> 80.7%; Recall 90.0% -> 90.3%); pada 90% basah unggul signifikan atas M4 (Recall p = 0.013) dan M1 (p = 1.4e-13).",
         ACCENT_SOFT, ACCENT_WARM, ACCENT),
        ("TERTINGGI PADA SUBSET BAYANGAN (n = 8)",
         "Regularisasi depth-dropout mendorong M4_dd meraih skor tertinggi di seluruh 10 model pada subset bayangan: IoU 85.3%, Dice 91.9%, dan Recall 93.6%.",
         SURFACE, BORDER_MID, OK_FG),
        ("TEMUAN TUNING UNTUK TESIS PENUH",
         "p = 0.35 pada 30 epoch sedikit menurunkan puncak bersih (63.0% vs 64.7% mAP50-95); tesis penuh (100+ epoch) memakai progressive depth-dropout ringan (p = 0.15–0.20).",
         SURFACE, BORDER_MID, INK),
    ]
    for i, (ct, cb, cbg, cbd, ccol) in enumerate(cards_s14):
        cx = 0.65 + i * 4.08
        add_rect(s14, cx, 5.84, 3.88, 1.02, cbg, cbd, 0.9, radius=0.05)
        add_text(s14, cx + 0.14, 5.91, 3.60, 0.22, ct, font_size=8.6, bold=True, color=ccol)
        add_text(s14, cx + 0.14, 6.15, 3.60, 0.66, cb, font_size=9.0, color=BODY, line_spacing=1.15)

    prs.save(out_path)
    print(f"OK: {out_path}")


if __name__ == "__main__":
    build_deck()
