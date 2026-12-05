# -*- coding: utf-8 -*-
"""
Generator Ringkasan Proposal Tesis S2 (Format Word .docx, Tepat 5 Halaman A4)
Topik S4: Penambahan Separation-and-Aggregation Gate pada YOLO26-seg
          untuk Segmentasi Lubang Jalan RGB-D pada Kondisi Bayangan dan Permukaan Basah

Isi, tata letak, tipografi (Arial), tabel booktabs, persamaan, Gambar 1, dan
Daftar Pustaka disinkronkan 100% dengan Ringkasan_Proposal_Tesis_S4.pdf
sehingga mudah diedit langsung di Microsoft Word.
"""

from pathlib import Path
import re
import docx
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

ROOT = Path(__file__).resolve().parents[2]
OUT_DOCX = ROOT / "01_PRESENTASI_DAN_PANDUAN" / "Ringkasan_Proposal_Tesis_S4.docx"
FIG_ARCH = ROOT / "02_HASIL_PENELITIAN_FINAL" / "figures" / "gambar1_arsitektur_s4.png"

DARK = RGBColor(0x11, 0x11, 0x11)
NOTE_DARK = RGBColor(0x22, 0x22, 0x22)
MATH_GLYPHS = set("−≤≥·λσ∈⊙→𝕀×")


def set_cell_margins(cell, top=36, bottom=36, left=55, right=55):
    """Set padding sel tabel dalam satuan twips (1 pt = 20 twips)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    """Atur garis tepi sel. Format tuple: (val, sz_eighths_pt, color_hex)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn("w:tcBorders"))
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.append(tcBorders)
    for side, spec in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        existing = tcBorders.find(qn(f"w:{side}"))
        if existing is not None:
            tcBorders.remove(existing)
        el = OxmlElement(f"w:{side}")
        if spec is None:
            el.set(qn("w:val"), "nil")
        else:
            val, sz, col = spec
            el.set(qn("w:val"), val)
            el.set(qn("w:sz"), str(sz))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), col)
        tcBorders.append(el)


def clear_table_borders(table):
    tblPr = table._tbl.tblPr
    tblBorders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '</w:tblBorders>'
    )
    existing = tblPr.find(qn("w:tblBorders"))
    if existing is not None:
        tblPr.remove(existing)
    tblPr.append(tblBorders)


def set_table_fixed_layout(table, col_widths_cm):
    tblPr = table._tbl.tblPr
    tblLayout = parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>')
    existing = tblPr.find(qn("w:tblLayout"))
    if existing is not None:
        tblPr.remove(existing)
    tblPr.append(tblLayout)

    total_twips = int(round(sum(col_widths_cm) / 2.54 * 1440))
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is not None:
        tblPr.remove(tblW)
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(total_twips))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)

    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        for idx, w_cm in enumerate(col_widths_cm):
            cell = row.cells[idx]
            cell.width = Cm(w_cm)
            tcPr = cell._tc.get_or_add_tcPr()
            tcW = tcPr.find(qn("w:tcW"))
            if tcW is not None:
                tcPr.remove(tcW)
            tcW = OxmlElement("w:tcW")
            tcW.set(qn("w:w"), str(int(round(w_cm / 2.54 * 1440))))
            tcW.set(qn("w:type"), "dxa")
            tcPr.append(tcW)


def add_page_number_field(paragraph):
    run = paragraph.add_run()
    run.font.name = "Arial"
    run.font.size = Pt(10)
    run.font.color.rgb = DARK

    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def add_bottom_border_to_paragraph(paragraph, color="333333", sz="6"):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="4" w:color="{color}"/>'
        '</w:pBdr>'
    )
    pPr.append(pBdr)


TOKEN_RE = re.compile(r"(</?(?:b|i|sub|sup|br/?)>)", re.IGNORECASE)


def add_rich_text(paragraph, markup, font_size=9.6, base_bold=False, base_italic=False, color=DARK):
    """Parse tag sederhana <b>, <i>, <sub>, <sup>, <br/> menjadi Word runs asli."""
    bold = base_bold
    italic = base_italic
    sub = False
    sup = False

    for token in TOKEN_RE.split(markup):
        if not token:
            continue
        low = token.lower()
        if low == "<b>":
            bold = True
        elif low == "</b>":
            bold = base_bold
        elif low == "<i>":
            italic = True
        elif low == "</i>":
            italic = base_italic
        elif low == "<sub>":
            sub = True
        elif low == "</sub>":
            sub = False
        elif low == "<sup>":
            sup = True
        elif low == "</sup>":
            sup = False
        elif low in ("<br>", "<br/>"):
            paragraph.add_run().add_break()
        else:
            # Pisahkan simbol matematika khusus (mis. 𝕀, ⊙) agar pakai Cambria Math bila perlu
            buf = ""
            buf_math = False
            for ch in token:
                is_m = ch in ("𝕀", "⊙")
                if buf and is_m != buf_math:
                    _emit_run(paragraph, buf, font_size, bold, italic, sub, sup, color, buf_math)
                    buf = ch
                    buf_math = is_m
                else:
                    if not buf:
                        buf_math = is_m
                    buf += ch
            if buf:
                _emit_run(paragraph, buf, font_size, bold, italic, sub, sup, color, buf_math)


def _emit_run(paragraph, text, font_size, bold, italic, sub, sup, color, is_math=False):
    run = paragraph.add_run(text)
    font_name = "Cambria Math" if is_math else "Arial"
    run.font.name = font_name
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)
    rFonts.set(qn("w:cs"), font_name)
    run.font.size = Pt(font_size)
    run.bold = bold
    run.italic = italic
    run.font.subscript = sub
    run.font.superscript = sup
    run.font.color.rgb = color


def add_styled_paragraph(
    doc,
    markup,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    font_size=9.6,
    line_spacing_pt=13.0,
    space_before=0,
    space_after=3.8,
    first_line_cm=0.0,
    left_indent_cm=0.0,
    base_bold=False,
    base_italic=False,
    color=DARK,
    keep_with_next=False,
):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = Pt(line_spacing_pt)
    if left_indent_cm:
        pf.left_indent = Cm(left_indent_cm)
    if first_line_cm:
        pf.first_line_indent = Cm(first_line_cm)
    pf.keep_with_next = keep_with_next
    add_rich_text(p, markup, font_size=font_size, base_bold=base_bold, base_italic=base_italic, color=color)
    return p


def add_booktabs_table(doc, rows, col_widths_cm, col_aligns, font_size=7.7):
    table = doc.add_table(rows=len(rows), cols=len(col_widths_cm))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    clear_table_borders(table)
    set_table_fixed_layout(table, col_widths_cm)

    num_rows = len(rows)
    for r_idx, row_vals in enumerate(rows):
        row = table.rows[r_idx]
        if r_idx == 0:
            trPr = row._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:tblHeader"))
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=34, bottom=34, left=48, right=48)

            top_b = ("single", 10, "111111") if r_idx == 0 else None
            bot_b = None
            if r_idx == 0:
                bot_b = ("single", 6, "111111")
            elif r_idx == num_rows - 1:
                bot_b = ("single", 10, "111111")
            set_cell_borders(cell, top=top_b, bottom=bot_b)

            p = cell.paragraphs[0]
            p.alignment = col_aligns[c_idx]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = Pt(9.2)
            add_rich_text(
                p,
                val,
                font_size=font_size,
                base_bold=(r_idx == 0),
                color=DARK,
            )
    return table


def add_equation_row(doc, eq_markup, eq_num_str, total_w_cm=16.1):
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    clear_table_borders(table)
    set_table_fixed_layout(table, [total_w_cm - 1.1, 1.1])

    c0, c1 = table.rows[0].cells[0], table.rows[0].cells[1]
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    set_cell_margins(c0, top=22, bottom=22, left=20, right=20)
    set_cell_margins(c1, top=22, bottom=22, left=10, right=10)

    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_before = Pt(1.5)
    p0.paragraph_format.space_after = Pt(1.5)
    p0.paragraph_format.line_spacing = Pt(11.8)
    add_rich_text(p0, eq_markup, font_size=9.2, color=DARK)

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.space_before = Pt(1.5)
    p1.paragraph_format.space_after = Pt(1.5)
    p1.paragraph_format.line_spacing = Pt(11.8)
    add_rich_text(p1, eq_num_str, font_size=9.2, color=DARK)
    return table


def build_docx():
    doc = Document()

    # Setup halaman A4 + margin identik dengan PDF
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(2.45)
    section.right_margin = Cm(2.45)
    section.top_margin = Cm(2.10)
    section.bottom_margin = Cm(1.90)
    section.header_distance = Cm(1.10)
    section.footer_distance = Cm(1.10)
    section.different_first_page_header_footer = True

    # Nomor halaman kanan-atas mulai halaman 2
    hdr = section.header
    hp = hdr.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hp.paragraph_format.space_before = Pt(0)
    hp.paragraph_format.space_after = Pt(0)
    add_page_number_field(hp)

    # Normal style default Arial
    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(9.6)
    normal.font.color.rgb = DARK

    # =========================================================================
    # HALAMAN 1: JUDUL + BAB I (1.1 + TABEL 1)
    # =========================================================================
    add_styled_paragraph(
        doc,
        "PENAMBAHAN SEPARATION-AND-AGGREGATION GATE PADA YOLO26-SEG<br/>"
        "UNTUK SEGMENTASI LUBANG JALAN RGB-D PADA KONDISI<br/>"
        "BAYANGAN DAN PERMUKAAN BASAH",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        font_size=11.6,
        line_spacing_pt=14.4,
        space_before=0,
        space_after=3.5,
        base_bold=True,
    )
    add_styled_paragraph(
        doc,
        "Adding a Separation-and-Aggregation Gate to YOLO26-seg for RGB-D Pothole<br/>"
        "Segmentation under Shadow and Wet-Surface Conditions",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        font_size=9.8,
        line_spacing_pt=12.4,
        space_before=0,
        space_after=4.5,
        base_italic=True,
    )
    p_auth = add_styled_paragraph(
        doc,
        "<b>Hijir Ismail</b> (D082261003)  |  Magister Teknik Informatika, Fakultas Teknik, Universitas Hasanuddin, 2026",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        font_size=9.2,
        line_spacing_pt=11.8,
        space_before=0,
        space_after=6.5,
    )
    add_bottom_border_to_paragraph(p_auth, color="333333", sz="6")

    add_styled_paragraph(
        doc,
        "BAB I<br/>PENDAHULUAN",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        font_size=11.0,
        line_spacing_pt=13.4,
        space_before=3.0,
        space_after=4.5,
        base_bold=True,
        keep_with_next=True,
    )
    add_styled_paragraph(
        doc,
        "1.1 Latar Belakang dan Kesenjangan Penelitian",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        font_size=10.1,
        line_spacing_pt=12.8,
        space_before=4.5,
        space_after=2.8,
        base_bold=True,
        keep_with_next=True,
    )
    add_styled_paragraph(
        doc,
        "Kerusakan permukaan jalan berupa lubang jalan (<i>pothole</i>) mengancam keselamatan pengendara "
        "dan meningkatkan biaya pemeliharaan infrastruktur, terutama di kota beriklim tropis seperti Makassar "
        "yang kerap menghadapi kombinasi bayangan tajam dan genangan air hujan. Dalam pemantauan otomatis "
        "berbasis kamera, keluarga YOLO terbukti memberikan rasio akurasi terhadap parameter terbaik "
        "(Shahin et al., 2026), dan generasi terbaru Ultralytics <b>YOLO26-seg</b> (Ultralytics, 2026) "
        "memperkuat fondasi ini lewat inferensi <i>end-to-end</i> bebas <i>Non-Maximum Suppression</i> (NMS-free), "
        "penghapusan DFL, <i>ProgLoss</i>, STAL, dan pengoptimal MuSGD. Meski demikian, model RGB murni "
        "tetap rentan mengalami penurunan <i>recall</i> dan <i>false positive</i> ketika batas lubang "
        "tertutup bayangan tajam atau pantulan spekular permukaan basah (Alghamdi dan Qasim, 2026).",
        first_line_cm=0.72,
    )
    add_styled_paragraph(
        doc,
        "Integrasi peta kedalaman (<i>depth</i>) dari kamera stereo RGB-D seperti Intel RealSense "
        "secara teoretis menyediakan bukti cekungan 3D yang kebal bayangan (Fan et al., 2021). Namun, "
        "penelitian terbaru menunjukkan tiga kelemahan mendasar pada strategi fusi yang ada: "
        "(1) Davoh dan Sekyerehene (2026) membuktikan bahwa <i>early fusion</i> dan <i>late fusion</i> RGB-D "
        "sederhana pada YOLOv8n-seg di dataset PothRGBD belum mengungguli RGB-only (selisih "
        "−1,36 poin persentase Mask mAP50-95); (2) Rossi et al. (2025) membuktikan galat kedalaman "
        "stereo RealSense luar ruang membesar menurut cahaya, jarak, dan sudut, sehingga pantulan genangan air "
        "memicu piksel kosong (<i>zero-depth</i>) dan <i>flying pixels</i> yang mencemari fitur RGB bila digabung "
        "tanpa penyaringan (Liao et al., 2025); serta (3) integrasi 3D terkini masih bersifat pasca-deteksi "
        "(Zhong et al., 2025), memakai atensi umum tanpa gerbang validitas air (Hu dan Assaad, 2026), "
        "atau berbasis <i>Vision Transformer</i> berat (Zhang et al., 2023) (Tabel 1).",
        first_line_cm=0.72,
    )

    add_styled_paragraph(
        doc,
        "<b>Tabel 1.</b> Ringkasan peta penelitian terdahulu dan posisi kebaruan arsitektur usulan",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        font_size=9.0,
        line_spacing_pt=11.4,
        space_before=3.5,
        space_after=2.5,
        keep_with_next=True,
    )

    t1_rows = [
        ["Peneliti (Tahun)", "Domain & Model", "Mekanisme Fusi", "Proteksi Derau Air", "Celah Utama"],
        ["Chen et al. (2020)", "Semantik <i>indoor</i> (ResNet)", "SA-Gate (<i>Sep + Agg</i>)",
         "Implisit (tanpa <i>M</i><sub>valid</sub>)", "Bukan YOLO26-seg / jalan basah"],
        ["Zhang et al. (2023)", "Semantik RGB-X (CMX)", "Rektifikasi + <i>Cross-Attn</i>",
         "Rektifikasi fitur silang", "Dual-ViT berat untuk <i>edge</i>"],
        ["Zhong et al. (2025)", "Lubang jalan (YOLOv8+3D)", "Pasca-deteksi <i>point cloud</i>",
         "Ambang elevasi akhir", "Bukan fusi fitur <i>end-to-end</i>"],
        ["Hu & Assaad (2026)", "Lubang jalan <i>edge</i> RGB-D", "Atensi multi-skala EMA",
         "Umum (tanpa masker air)", "Tanpa <i>validity gating</i> <i>zero-depth</i>"],
        ["Davoh & Sekyerehene (2026)", "Lubang (YOLOv8n-seg)", "<i>Early</i> & <i>late fusion</i>",
         "Tidak ada", "Kalah dari RGB-only; tanpa <i>gate</i>"],
        ["<b>Usulan Tesis (M4/M4_dd)</b>", "<b>Instance YOLO26-seg RGB-D</b>",
         "<b>Dual-Branch + VG-SA-Gate (P3–P5)</b>", "<b>Eksplisit <i>M</i><sub>valid</sub> + <i>DepthDrop</i></b>",
         "<b>Menutup celah bayangan & basah</b>"],
    ]
    add_booktabs_table(
        doc,
        t1_rows,
        [3.15, 3.25, 3.35, 3.15, 3.20],
        [WD_ALIGN_PARAGRAPH.LEFT] * 5,
        font_size=7.7,
    )
    add_styled_paragraph(
        doc,
        "Catatan: Posisi kebaruan penelitian terletak pada adaptasi SA-Gate (Chen et al., 2020) berpandu "
        "Depth Validity Mask fisik (D415/D435i) pada level fitur P3–P5 arsitektur NMS-free YOLO26-seg "
        "disertai regularisasi Random Depth-Dropout.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        font_size=8.0,
        line_spacing_pt=10.2,
        space_before=2.8,
        space_after=4.0,
        base_italic=True,
        color=NOTE_DARK,
    )
    add_styled_paragraph(
        doc,
        "Menjawab celah tersebut, penelitian ini mengusulkan arsitektur <i>dual-branch</i> asimetris "
        "<b>YOLO26-seg + Validity-Guided Separation-and-Aggregation Gate (VG-SA-Gate)</b> pada skala "
        "P3–P5 dengan <i>backbone</i> RGB pra-latih tetap utuh dan cabang kedalaman ringan berbasis "
        "<i>GroupNorm</i>. Efektivitas setiap komponen diuji melalui studi ablasi terkontrol 10 model pada "
        "tahap pra-penelitian (PothRGBD) sebagai pijakan menuju akuisisi data primer Makassar empat strata.",
        first_line_cm=0.72,
    )

    # =========================================================================
    # HALAMAN 2: 1.2 RUMUSAN & TUJUAN + 1.3 HIPOTESIS
    # =========================================================================
    doc.add_page_break()
    add_styled_paragraph(
        doc,
        "1.2 Rumusan Masalah dan Tujuan Penelitian",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        font_size=10.1,
        line_spacing_pt=12.8,
        space_before=0,
        space_after=3.0,
        base_bold=True,
        keep_with_next=True,
    )
    add_styled_paragraph(
        doc,
        "Rumusan masalah tesis ini adalah bagaimana merancang mekanisme fusi RGB-D bergerbang adaptif "
        "pada arsitektur YOLO26-seg (P3–P5) yang memanfaatkan geometri kedalaman pada kondisi bayangan tajam "
        "sekaligus memblokir derau <i>zero-depth</i> dan <i>flying pixels</i> pada permukaan basah, "
        "tanpa mengorbankan efisiensi waktu-nyata. Secara rinci, penelitian menjawab empat pertanyaan utama: "
        "(1) sejauh mana model usulan meningkatkan kinerja segmentasi dibandingkan <i>baseline</i> RGB-only "
        "lintas generasi (YOLOv8-seg, YOLO11-seg, YOLO26-seg); (2) bagaimana keunggulannya dibandingkan "
        "strategi fusi lain (<i>early fusion</i> 4-kanal, <i>late fusion</i>, dan <i>cross-attention</i>); "
        "(3) berapa kontribusi masing-masing komponen gerbang (<i>Separation</i>, <i>M</i><sub>valid</sub>, "
        "skala P3–P5, dan augmentasi <i>Random Depth-Dropout</i>); serta (4) berapa tambahan parameter "
        "dan kecepatan inferensi (FPS) pada GPU maupun perangkat <i>edge</i>.",
        first_line_cm=0.72,
    )
    add_styled_paragraph(
        doc,
        "Tujuan penelitian ini adalah: (1) merancang dan mengimplementasikan YOLO26-seg <i>dual-branch</i> "
        "berbantuan VG-SA-Gate serta membandingkannya terhadap <i>baseline</i> RGB-only lintas generasi "
        "menggunakan metrik Mask mAP50-95, Pixel IoU, Dice, Recall, dan Boundary F1; (2) membuktikan "
        "keunggulan fusi adaptif terhadap <i>early/late fusion</i> dan <i>cross-attention</i> pada protokol "
        "pembagian data bebas kebocoran; (3) mengisolasi peran tiap komponen gerbang dan augmentasi "
        "<i>Random Depth-Dropout</i> melalui studi ablasi serta <i>wet-surface stress test</i> berpasangan; "
        "dan (4) memvalidasi profil efisiensi komputasi (Parameter, IoU/MParams, FPS) untuk kelayakan "
        "inspeksi jalan mendekati waktu-nyata.",
        first_line_cm=0.72,
    )

    add_styled_paragraph(
        doc,
        "1.3 Hipotesis Penelitian",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        font_size=10.1,
        line_spacing_pt=12.8,
        space_before=7.0,
        space_after=3.0,
        base_bold=True,
        keep_with_next=True,
    )
    add_styled_paragraph(
        doc,
        "Berdasarkan landasan teoretis dan rancangan studi ablasi terkontrol 10 model (B1, B2, M0–M4, "
        "serta M4_dd), ditetapkan empat hipotesis penelitian:",
        first_line_cm=0.72,
        space_after=4.5,
    )
    hyps = [
        "<b>H1 (Keunggulan atas Baseline RGB-Only & Fusi Naif — M4 vs. B1, B2, M0, M1, M2):</b> "
        "Penambahan cabang kedalaman ringan dan VG-SA-Gate pada P3–P5 YOLO26-seg menghasilkan kualitas "
        "segmentasi mask ketat (Mask mAP50-95, Pixel IoU, Dice, dan Pixel Recall) lebih tinggi "
        "dibandingkan pendahulu RGB-only (YOLOv8n-seg, YOLO11n-seg), YOLO26n-seg RGB-only, maupun "
        "fusi naif (<i>early fusion</i> 4-kanal dan <i>late fusion</i>).",

        "<b>H2 (Kontribusi Komponen & Multi-Skala — M4 vs. M3a, M3b, M3c):</b> "
        "Menghapus <i>Depth Validity Mask</i> (M3a), tahap <i>Feature Separation</i> (M3b), atau "
        "membatasi fusi hanya pada satu skala P3 (M3c) akan menurunkan kualitas mask secara konsisten "
        "dibandingkan konfigurasi penuh VG-SA-Gate pada P3–P5 (M4).",

        "<b>H3 (Ketahanan Permukaan Basah & Efek Random Depth-Dropout — M4 / M4_dd vs. M1):</b> "
        "Pada simulasi kerusakan kedalaman permukaan basah (<i>zero-depth</i> + <i>flying pixels</i> "
        "hingga 90%), VG-SA-Gate menekan penurunan IoU dan Recall secara signifikan (<i>Wilcoxon "
        "signed-rank</i>) dibandingkan <i>early fusion</i> M1, dan pelatihan dengan augmentasi "
        "<i>Random Depth-Dropout</i> (M4_dd) menghilangkan degradasi kinerja saat kedalaman hilang parah.",

        "<b>H4 (Efisiensi Waktu-Nyata — RQ4):</b> Arsitektur <i>dual-branch</i> asimetris dengan "
        "VG-SA-Gate hanya menambah beban parameter minimal (<1 juta parameter) sehingga mempertahankan "
        "kecepatan inferensi mendekati waktu-nyata pada GPU maupun perangkat <i>edge</i> dibandingkan "
        "fusi berbasis <i>Cross-Attention Transformer</i>.",
    ]
    for h in hyps:
        add_styled_paragraph(
            doc,
            h,
            left_indent_cm=0.80,
            first_line_cm=-0.80,
            space_after=5.2,
            line_spacing_pt=13.2,
        )

    # =========================================================================
    # HALAMAN 3: BAB II METODE PENELITIAN (2.1, 2.2, PERSAMAAN, GAMBAR 1)
    # =========================================================================
    doc.add_page_break()
    add_styled_paragraph(
        doc,
        "BAB II<br/>METODE PENELITIAN",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        font_size=11.0,
        line_spacing_pt=13.4,
        space_before=0,
        space_after=4.5,
        base_bold=True,
        keep_with_next=True,
    )
    add_styled_paragraph(
        doc,
        "2.1 Akuisisi Data dan Protokol Validasi Bebas Kebocoran",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        font_size=10.1,
        line_spacing_pt=12.8,
        space_before=4.0,
        space_after=2.5,
        base_bold=True,
        keep_with_next=True,
    )
    add_styled_paragraph(
        doc,
        "Penelitian dirancang dalam dua tahap evaluasi. <b>Tahap pra-penelitian</b> (telah selesai "
        "dijalankan) menggunakan dataset publik <b>PothRGBD</b> (Yurdakul dan Taşdemir, 2025) yang "
        "diakuisisi dengan kamera Intel RealSense D415 (977 pasangan valid RGB dan <i>raw depth</i> "
        "16-bit <i>uint16</i> milimeter beranotasi poligon). Untuk mencegah kebocoran antar-frame yang "
        "berdekatan secara spasial/waktu, pembagian data dilakukan secara <b>blok kronologis terpisah "
        "(70%/15%/15%)</b>: 684 latih, 146 validasi, dan 147 uji (mencakup 8 kandidat bayangan/gelap "
        "dan 35 citra dengan proporsi <i>zero-depth</i> ≥12%).",
        first_line_cm=0.72,
    )
    add_styled_paragraph(
        doc,
        "<b>Tahap tesis utama</b> (rencana lanjutan) memadukan benchmark publik Scopus Q1 "
        "<b>Pothole-600</b> (Fan et al., 2021) dan <b>dataset primer lokal Makassar</b> (target "
        "600–1.000 pasang <i>aligned</i> RGB + <i>raw depth uint16</i> kamera Intel RealSense D435i) "
        "yang distratifikasi merata ke empat kondisi: (1) kering-terang, (2) bayangan tajam (+ <i>hard "
        "negative</i>), (3) permukaan basah/genangan, dan (4) kombinasi bayangan + basah, menggunakan "
        "<i>road-disjoint split</i> antar ruas jalan berbeda, multi-<i>seed</i> (≥3 <i>seed</i>), "
        "serta pengujian akselerasi TensorRT FP16 pada Jetson Orin.",
        first_line_cm=0.72,
    )

    add_styled_paragraph(
        doc,
        "2.2 Arsitektur Usulan dan Rancangan Studi Ablasi",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        font_size=10.1,
        line_spacing_pt=12.8,
        space_before=5.0,
        space_after=2.5,
        base_bold=True,
        keep_with_next=True,
    )
    add_styled_paragraph(
        doc,
        "Arsitektur usulan (<b>M4</b>) mempertahankan <i>backbone</i> RGB 3-kanal pra-latih YOLO26n-seg "
        "secara utuh dan menambahkan cabang <i>DepthEncoder</i> asimetris ringan berbasis <i>GroupNorm</i> "
        "(kebal pergeseran statistik <i>BatchNorm</i> saat <i>zero-depth</i>). Dari peta kedalaman "
        "mentah <i>D</i><sub>raw</sub>, diekstraksi <i>Depth Validity Mask</i> <i>M</i><sub>valid</sub> "
        "yang mematikan piksel kosong dan meredam varians tepi liar (σ<sub>loc</sub>) "
        "sebelum di-<i>downsample</i> ke skala <i>l</i> ∈ {P3, P4, P5}:",
        first_line_cm=0.72,
        space_after=2.0,
    )

    add_equation_row(
        doc,
        "<i>M</i><sub>valid</sub>(<i>x, y</i>) = 𝕀(<i>d</i><sub>min</sub> ≤ <i>D</i><sub>raw</sub>(<i>x, y</i>) "
        "≤ <i>d</i><sub>max</sub>) · exp(−λ · σ<sub>loc</sub>(<i>x, y</i>))",
        "(1)",
    )

    add_styled_paragraph(
        doc,
        "Pada setiap skala P3 (indeks 4), P4 (indeks 6), dan P5 (indeks 10) tepat sebelum <i>neck</i> "
        "PANet, modul <b>VG-SA-Gate</b> menerapkan: (1) <i>pre-masking</i> <i>F̂</i><sub><i>D</i></sub> "
        "= <i>F</i><sub><i>D</i></sub> ⊙ <i>M</i><sup>(<i>l</i>)</sup> sebelum GAP; "
        "(2) <i>Feature Separation</i> dua arah (<i>F'</i><sub><i>R</i></sub> = <i>F</i><sub><i>R</i></sub> "
        "+ <i>g</i><sub><i>D</i></sub> ⊙ <i>F̂</i><sub><i>D</i></sub>; "
        "<i>F'</i><sub><i>D</i></sub> = <i>F̂</i><sub><i>D</i></sub> + <i>g</i><sub><i>R</i></sub> "
        "⊙ <i>F</i><sub><i>R</i></sub>); dan (3) <i>Validity-Guided Spatial Aggregation</i> "
        "dengan bias log-validitas log(<i>M</i><sup>(<i>l</i>)</sup>) pada Softmax [<i>A</i><sub><i>R</i></sub>, "
        "<i>A</i><sub><i>D</i></sub>] serta pelestari skala residual ke RGB:",
        first_line_cm=0.0,
        space_before=2.0,
        space_after=2.0,
    )

    add_equation_row(
        doc,
        "<i>F</i><sub>fused</sub><sup>(<i>l</i>)</sup> = 0,5 · (<i>F</i><sub><i>R</i></sub><sup>(<i>l</i>)</sup> "
        "+ <i>A</i><sub><i>R</i></sub><sup>(<i>l</i>)</sup> ⊙ <i>F'</i><sub><i>R</i></sub><sup>(<i>l</i>)</sup> "
        "+ <i>A</i><sub><i>D</i></sub><sup>(<i>l</i>)</sup> ⊙ <i>F'</i><sub><i>D</i></sub><sup>(<i>l</i>)</sup>)",
        "(2)",
    )

    add_styled_paragraph(
        doc,
        "Saat permukaan basah merusak kedalaman (<i>M</i> → 0), log(<i>M</i>) menekan "
        "<i>A</i><sub><i>D</i></sub> → 0 dan <i>A</i><sub><i>R</i></sub> → 1 sehingga Persamaan (2) "
        "kembali persis ke fitur RGB murni <i>F</i><sub><i>R</i></sub> (Gambar 1). Pada varian <b>M4_dd</b>, "
        "ditambahkan augmentasi <i>Random Depth-Dropout</i> (<i>p</i> = 0,35 saat pelatihan: 15% "
        "<i>full zero-depth</i> + 20% <i>patch</i> genangan & <i>flying-pixels spikes</i>). Seluruh 10 model "
        "(B1, B2, M0, M1, M2, M3a–M3c, M4, M4_dd) dilatih seragam (30 epoch, <i>imgsz</i> = 640, "
        "<i>rect</i> = True, <i>seed</i> = 42, RTX 2060 SUPER).",
        first_line_cm=0.0,
        space_before=2.0,
        space_after=3.5,
    )

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(1.0)
    p_img.paragraph_format.space_after = Pt(2.0)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(FIG_ARCH), width=Cm(15.6))

    add_styled_paragraph(
        doc,
        "<b>Gambar 1.</b> Perbandingan arsitektur <i>baseline Early Fusion</i> (M1) dan model usulan VG-SA-Gate (M4/M4_dd)",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        font_size=9.0,
        line_spacing_pt=11.4,
        space_before=1.0,
        space_after=0,
    )

    # =========================================================================
    # HALAMAN 4: 2.3 EVALUASI & RINGKASAN HASIL EKSPERIMEN (TABEL 2 & TABEL 3)
    # =========================================================================
    doc.add_page_break()
    add_styled_paragraph(
        doc,
        "2.3 Evaluasi dan Ringkasan Hasil Eksperimen Pra-Penelitian",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        font_size=10.1,
        line_spacing_pt=12.8,
        space_before=0,
        space_after=2.8,
        base_bold=True,
        keep_with_next=True,
    )
    add_styled_paragraph(
        doc,
        "Evaluasi mencakup metrik segmentasi instans resmi Ultralytics (Mask mAP50, Mask mAP50-95), "
        "metrik piksel dan batas (Pixel IoU, Dice, Pixel Recall, Boundary F1), efisiensi komputasi "
        "(Parameter, IoU/MParams, FPS <i>batch</i> = 1 pada RTX 2060 SUPER), serta uji ketahanan "
        "<i>Wet-Surface Stress Test</i> (korupsi <i>zero-depth</i> + <i>flying pixels</i> 0%, 30%, 60%, 90%) "
        "dengan uji signifikansi berpasangan <i>Wilcoxon signed-rank</i>. Hasil empiris 10 model pada "
        "<i>test set</i> PothRGBD (<i>n</i> = 147) dirangkum pada Tabel 2 dan Tabel 3.",
        first_line_cm=0.72,
    )

    add_styled_paragraph(
        doc,
        "<b>Tabel 2.</b> Perbandingan kinerja lintas generasi YOLO dan strategi fusi RGB-D (PothRGBD <i>test</i>, <i>n</i> = 147)",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        font_size=9.0,
        line_spacing_pt=11.4,
        space_before=3.5,
        space_after=2.5,
        keep_with_next=True,
    )
    t2_rows = [
        ["Model", "mAP50 (%)", "mAP50-95 (%)", "IoU (%)", "Dice (%)", "Recall (%)", "Shadow IoU", "Params (M)", "FPS"],
        ["B1 (YOLOv8n-seg RGB)", "93,8", "60,2", "80,1", "88,2", "87,9", "77,3", "3,39", "61,3"],
        ["B2 (YOLO11n-seg RGB)", "93,4", "60,6", "78,7", "86,7", "88,8", "81,8", "2,86", "50,3"],
        ["M0 (YOLO26n-seg RGB)", "<b>96,7</b>", "64,2", "81,4", "89,0", "90,7", "84,2", "3,08", "36,5"],
        ["M1 (Early Fusion 4-ch)", "95,3", "63,1", "80,8", "88,5", "89,7", "84,3", "3,08", "34,1"],
        ["M2 (Late Fusion P3–P5)", "96,0", "62,8", "81,0", "88,9", "89,7", "85,0", "3,80", "33,2"],
        ["<b>M4 (VG-SA-Gate P3–P5)</b>", "94,6", "<b>64,7</b>", "<b>81,7</b>", "<b>89,3</b>", "<b>91,2</b>", "83,0", "3,70", "24,5"],
        ["<b>M4_dd (+ DepthDrop)</b>", "94,9", "63,0", "80,6", "88,3", "90,0", "<b>85,3</b>", "3,70", "25,6"],
    ]
    add_booktabs_table(
        doc,
        t2_rows,
        [3.75, 1.45, 1.85, 1.35, 1.35, 1.45, 1.65, 1.75, 1.50],
        [WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 8,
        font_size=7.6,
    )
    add_styled_paragraph(
        doc,
        "Keterangan: Seluruh model dilatih 30 epoch pada RTX 2060 SUPER (684/146/147). Rasio IoU/MParams: "
        "M0 = 26,42; M4 = 22,09; M2 = 21,34. Secara kualitatif, bobot gerbang depth A_D pada P3 turun ke "
        "0,05 pada citra 55,4% zero-depth dan menaikkan IoU genangan lokal hingga 81,9% (+8,0 poin atas M0 & M1).",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        font_size=8.0,
        line_spacing_pt=10.0,
        space_before=2.5,
        space_after=4.0,
        base_italic=True,
        color=NOTE_DARK,
    )

    add_styled_paragraph(
        doc,
        "<b>Tabel 3.</b> Hasil studi ablasi komponen gerbang & ketahanan korupsi permukaan basah (<i>test</i> <i>n</i> = 147)",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        font_size=9.0,
        line_spacing_pt=11.4,
        space_before=3.0,
        space_after=2.5,
        keep_with_next=True,
    )
    t3_rows = [
        ["Varian Model / Ablasi", "mAP50-95", "IoU 0%", "IoU 60%", "IoU 90%", "Rec 60%", "Rec 90%", "Wilcoxon 90% (M4_dd >)"],
        ["M1 (Early Fusion 4-ch)", "63,1", "80,8", "76,9", "78,4", "84,2", "85,2", "IoU p=2,7e-5; Rec p=1,4e-13"],
        ["M3a (SA-Gate Tanpa M_valid)", "63,5", "81,3", "81,2", "81,2", "90,7", "90,6", "IoU p=0,203; Rec p=0,394"],
        ["M3b (VG-SA Tanpa Separation)", "63,0", "80,4", "79,9", "79,9", "88,3", "88,2", "IoU p=0,039; Rec p=0,0007"],
        ["M3c (VG-SA 1 Skala P3 Saja)", "62,4", "80,8", "80,7", "80,7", "90,6", "90,6", "IoU p=0,123; Rec p=0,134"],
        ["<b>M4 (VG-SA-Gate P3–P5)</b>", "<b>64,7</b>", "<b>81,7</b>", "80,1", "80,1", "88,5", "88,3", "Rec p=0,0129 (vs M4_dd)"],
        ["<b>M4_dd (VG-SA + DepthDrop)</b>", "63,0", "80,6", "80,7", "80,7", "90,3", "90,3", "<b>0% Degradasi (Acuan)</b>"],
    ]
    add_booktabs_table(
        doc,
        t3_rows,
        [3.95, 1.70, 1.30, 1.35, 1.35, 1.40, 1.40, 3.65],
        [WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 7,
        font_size=7.6,
    )
    add_styled_paragraph(
        doc,
        "Catatan: Pada uji pilot M4 vs. M1 di korupsi 60%, M4 unggul signifikan (Wilcoxon IoU "
        "p = 7,32×10<sup>-6</sup>; Recall p = 1,26×10<sup>-9</sup>). Referensi RGB-only M0 konstan di 81,4% IoU / 90,7% Recall.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        font_size=8.0,
        line_spacing_pt=10.0,
        space_before=2.5,
        space_after=4.5,
        base_italic=True,
        color=NOTE_DARK,
    )

    add_styled_paragraph(
        doc,
        "Hasil Tabel 2 dan Tabel 3 mengonfirmasi keempat hipotesis secara empiris. "
        "<b>Pertama (H1)</b>, YOLO26n-seg (M0) melampaui YOLOv8n-seg (+4,0 poin mAP50-95) dan YOLO11n-seg "
        "(+3,6 poin), sedangkan <i>early fusion</i> M1 turun di bawah RGB-only (−1,1 poin), "
        "mengonfirmasi Davoh dan Sekyerehene (2026); sebaliknya <b>M4</b> meraih skor tertinggi pada "
        "mAP50-95 (64,7%), IoU (81,7%), Dice (89,3%), dan Recall (91,2%). <b>Kedua (H2)</b>, ablasi "
        "membuktikan tiap komponen krusial: menghapus <i>M</i><sub>valid</sub> (M3a: −1,2 poin), "
        "<i>Separation</i> (M3b: −1,7 poin), atau skala P3 saja (M3c: −2,3 poin) "
        "semuanya menurunkan mAP50-95 di bawah M4. <b>Ketiga (H3)</b>, M1 anjlok ke 76,9% IoU dan 84,2% Recall "
        "saat 60% basah, sedangkan <b>M4_dd</b> menjaga kurva datar <b>0% degradasi</b> hingga 90% korupsi "
        "(IoU 80,6% → 80,7%; Recall 90,0% → 90,3%, signifikan atas M4 dan M1) serta "
        "meraih <b>IoU bayangan tertinggi (85,3%)</b>. <b>Keempat (H4)</b>, tambahan M4 hanya +0,62M parameter "
        "(24,5–25,6 FPS PyTorch). Karena <i>p</i> = 0,35 pada 30 epoch sedikit menurunkan puncak bersih M4_dd "
        "(63,0% vs. 64,7%), tahap tesis penuh (100+ epoch pada data primer Makassar 4 strata) menerapkan "
        "<i>progressive depth-dropout</i> ringan (<i>p</i> = 0,15–0,20) untuk menyatukan puncak M4 dan ketahanan M4_dd.",
        first_line_cm=0.72,
    )

    # =========================================================================
    # HALAMAN 5: DAFTAR PUSTAKA
    # =========================================================================
    doc.add_page_break()
    add_styled_paragraph(
        doc,
        "DAFTAR PUSTAKA",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        font_size=11.0,
        line_spacing_pt=13.4,
        space_before=0,
        space_after=6.0,
        base_bold=True,
        keep_with_next=True,
    )

    refs = [
        "Alghamdi, M. M., dan Qasim, Y., 2026. PotholeBAF-Net: Boundary-aware fusion network with "
        "low-rank transformer bridge for zero-shot cross-dataset pothole segmentation. <i>Sensors</i> "
        "26(15), 4796. https://doi.org/10.3390/s26154796",

        "Chen, X., Lin, K.-Y., Wang, J., Wu, W., Qian, C., Li, H., dan Zeng, G., 2020. Bi-directional "
        "cross-modality feature propagation with separation-and-aggregation gate for RGB-D semantic "
        "segmentation. <i>European Conference on Computer Vision (ECCV 2020)</i>, LNCS, 561–577. "
        "https://doi.org/10.1007/978-3-030-58621-8_33",

        "Davoh, R., dan Sekyerehene, P. B., 2026. Does depth improve pothole instance segmentation? "
        "A controlled comparison of early and late RGB-D fusion in YOLOv8n-seg. <i>Zenodo Preprint</i>. "
        "https://doi.org/10.5281/zenodo.23202453",

        "Deregnaucourt, L., et al., 2025. A conflict-guided evidential multimodal fusion for semantic "
        "segmentation (ECoLaF). <i>Proceedings of the IEEE/CVF Winter Conference on Applications of "
        "Computer Vision (WACV 2025)</i>, 1373–1382. https://doi.org/10.1109/wacv61041.2025.00141",

        "Fan, R., Wang, H., Wang, Y., Liu, M., dan Pitas, I., 2021. Graph attention layer evolves "
        "semantic segmentation for road pothole detection: A benchmark and algorithms (Pothole-600). "
        "<i>IEEE Transactions on Image Processing</i> 30, 8144–8154. "
        "https://doi.org/10.1109/TIP.2021.3112316",

        "Fu, M., et al., 2025. CAFNet: Cross-modal adaptive fusion network with attention and gated "
        "weighting for RGB-T semantic segmentation. <i>IEEE Access</i> 13, 137384–137395. "
        "https://doi.org/10.1109/access.2025.3595811",

        "Hu, K.-D., et al., 2025. IEMFormer: Internal and external multi-fusion transformer for indoor "
        "RGB-D semantic segmentation. <i>IEEE Signal Processing Letters</i> 32, 4424–4428. "
        "https://doi.org/10.1109/lsp.2025.3631433",

        "Hu, X., dan Assaad, R. H., 2026. Real-time robotic teleoperation for pavement pothole "
        "segmentation, quantification, and localization using multimodal sensing and efficient "
        "multi-scale attention-enhanced edge deep learning. <i>Automation in Construction</i> 183, "
        "106806. https://doi.org/10.1016/j.autcon.2026.106806",

        "Liao, C., Lei, K., Zheng, X., Moon, J., Wang, Z., Wang, Y., Paudel, D. P., Van Gool, L., dan "
        "Hu, X., 2025. Benchmarking multi-modal semantic segmentation under sensor failures: Missing "
        "and noisy modality robustness. <i>IEEE/CVF CVPR Workshops 2025 (Best Paper Award)</i>, "
        "arXiv:2503.18445.",

        "Rossi, P., Cioccolo, E., Cutini, M., Monarca, D., Puri, D., Gattamelata, D., dan Vita, L., "
        "2025. Outdoor characterization and geometry-aware error modelling of an RGB-D stereo camera "
        "for safety-related obstacle detection. <i>Sensors</i> 25(24), 7495. "
        "https://doi.org/10.3390/s25247495",

        "Shahin, M., Maghanaki, M., dan Chen, F. F., 2026. Road Inspection 4.0: A short-video "
        "benchmark for deep learning-based high-resolution pothole detection in autonomous driving. "
        "<i>Big Data and Cognitive Computing</i> 10(7), 234. https://doi.org/10.3390/bdcc10070234",

        "Ultralytics, 2026. YOLO26: Key architectural enhancements and performance benchmarking for "
        "real-time object detection. <i>arXiv preprint arXiv:2509.25164</i>.",

        "Yurdakul, M., dan Taşdemir, Ş., 2025. An enhanced YOLOv8 model for real-time and accurate "
        "pothole detection and measurement (PothRGBD). <i>arXiv preprint arXiv:2505.04207</i>. "
        "https://doi.org/10.21227/z8eq-sf60",

        "Zhang, J., Liu, H., Yang, K., Hu, X., Liu, R., dan Stiefelhagen, R., 2023. CMX: Cross-modal "
        "fusion for RGB-X semantic segmentation with transformers. <i>IEEE Transactions on "
        "Intelligent Transportation Systems</i> 24(12), 14679–14694. "
        "https://doi.org/10.1109/TITS.2023.3300537",

        "Zhong, J., Kong, D., Wei, Y., dan Pan, B., 2025. YOLOv8 and point cloud fusion for enhanced "
        "road pothole detection and quantification. <i>Scientific Reports</i> 15, 94993. "
        "https://doi.org/10.1038/s41598-025-94993-0",
    ]
    for r in refs:
        add_styled_paragraph(
            doc,
            r,
            align=WD_ALIGN_PARAGRAPH.LEFT,
            font_size=9.0,
            line_spacing_pt=11.9,
            left_indent_cm=0.78,
            first_line_cm=-0.78,
            space_after=4.0,
        )

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    print(f"OK: {OUT_DOCX}")


if __name__ == "__main__":
    build_docx()
