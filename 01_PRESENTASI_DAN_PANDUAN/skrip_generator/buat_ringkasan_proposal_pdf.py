"""Generator PDF Ringkasan Proposal Tesis S2 (Maksimal 5 Halaman, A4).

Mengikuti gaya tata letak, tipografi, tabel booktabs, diagram arsitektur,
dan struktur 5 halaman dari template ringkasan proposal Magister Teknik
Informatika, Fakultas Teknik, Universitas Hasanuddin.

Keluaran:
- 01_dokumen/Ringkasan_Proposal_Tesis_S4.pdf (tepat 5 halaman A4)
- 05_hasil_pilot/figures/gambar1_arsitektur_s4.png (diagram arsitektur 300 DPI)
"""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable,
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[2]
OUT_PDF = ROOT / "01_PRESENTASI_DAN_PANDUAN" / "Ringkasan_Proposal_Tesis_S4.pdf"
FIG_ARCH = ROOT / "02_HASIL_PENELITIAN_FINAL" / "figures" / "gambar1_arsitektur_s4.png"


def register_fonts() -> None:
    win_fonts = Path(r"C:\Windows\Fonts")
    pdfmetrics.registerFont(TTFont("Arial", str(win_fonts / "arial.ttf")))
    pdfmetrics.registerFont(TTFont("Arial-Bold", str(win_fonts / "arialbd.ttf")))
    pdfmetrics.registerFont(TTFont("Arial-Italic", str(win_fonts / "ariali.ttf")))
    pdfmetrics.registerFont(TTFont("Arial-BoldItalic", str(win_fonts / "arialbi.ttf")))
    pdfmetrics.registerFontFamily(
        "Arial",
        normal="Arial",
        bold="Arial-Bold",
        italic="Arial-Italic",
        boldItalic="Arial-BoldItalic",
    )

    dv_dir = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    pdfmetrics.registerFont(TTFont("DejaVu", str(dv_dir / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(dv_dir / "DejaVuSans-Bold.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVu-Italic", str(dv_dir / "DejaVuSans-Oblique.ttf")))


def draw_architecture_diagram(out_path: Path) -> None:
    """Gambar 1 bergaya diagram akademik hitam-putih minimalis (selaras template referensi)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.rcParams["font.family"] = "Arial"

    fig, ax = plt.subplots(figsize=(10.4, 4.05), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 44)
    ax.axis("off")

    def box(x, y, w, h, title, sub="", modified=False, dashed=False, fontsize=7.6):
        lw = 1.65 if modified else 0.9
        ls = "--" if dashed else "-"
        fc = "#F7F7F7" if modified else "#FFFFFF"
        ec = "#111111" if modified else "#444444"
        patch = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.25,rounding_size=0.6",
            linewidth=lw, linestyle=ls, facecolor=fc, edgecolor=ec,
        )
        ax.add_patch(patch)
        if sub:
            ax.text(x + w / 2, y + h * 0.65, title, ha="center", va="center",
                    fontsize=fontsize, fontweight="bold" if modified else "normal", color="#111111")
            ax.text(x + w / 2, y + h * 0.30, sub, ha="center", va="center",
                    fontsize=fontsize - 1.1, color="#333333")
        else:
            ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                    fontsize=fontsize, fontweight="bold" if modified else "normal", color="#111111")

    def arrow(x1, y1, x2, y2):
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>", lw=0.9, color="#222222", mutation_scale=9),
        )

    # Legenda kanan atas (identik gaya template referensi)
    ax.add_patch(Rectangle((63.5, 41.3), 2.1, 1.5, facecolor="#FFFFFF", edgecolor="#444444", lw=0.9))
    ax.text(66.3, 42.05, "Komponen Standar", va="center", fontsize=7.2, color="#222222")
    ax.add_patch(Rectangle((80.5, 41.3), 2.1, 1.5, facecolor="#F7F7F7", edgecolor="#111111", lw=1.65))
    ax.text(83.3, 42.05, "Bagian yang Diubah", va="center", fontsize=7.2, fontweight="bold", color="#111111")

    # ---------------- Panel (a): Baseline Early Fusion (M1) ----------------
    ax.add_patch(Rectangle((1.2, 24.5), 97.6, 15.5, facecolor="none", edgecolor="#999999", lw=0.8))
    ax.text(2.5, 38.3, "(a) Model Baseline — YOLO26-seg Early Fusion 4-Kanal (M1)",
            fontsize=8.0, fontweight="bold", color="#111111", va="center")

    box(3.0, 31.3, 15.0, 5.2, "Citra RGB (3-ch)", "Tekstur & Warna")
    box(3.0, 25.5, 15.0, 4.9, "Peta Depth (1-ch)", "Raw Depth D415/D435i")
    box(22.2, 28.4, 15.5, 5.5, "Konkatenasi Awal", "Input 4-Kanal [R,G,B,D]", dashed=True)
    box(41.8, 28.4, 17.0, 5.5, "Backbone Tunggal", "Stem 4-ch (Derau Campur)")
    box(63.0, 28.4, 15.0, 5.5, "Neck PANet", "Fitur P3, P4, P5")
    box(82.0, 28.4, 14.8, 5.5, "Head YOLO26-seg", "Mask (Rentan Air)")

    arrow(18.2, 33.9, 22.0, 32.0)
    arrow(18.2, 28.0, 22.0, 30.2)
    arrow(37.9, 31.15, 41.6, 31.15)
    arrow(59.0, 31.15, 62.8, 31.15)
    arrow(78.2, 31.15, 81.8, 31.15)

    # ---------------- Panel (b): Model Usulan (M4 / M4_dd) ----------------
    ax.add_patch(Rectangle((1.2, 1.2), 97.6, 21.8, facecolor="none", edgecolor="#444444", lw=1.05))
    ax.text(2.5, 21.2, "(b) Model Usulan — Dual-Branch YOLO26-seg + VG-SA-Gate P3–P5 (M4 / M4_dd)",
            fontsize=8.0, fontweight="bold", color="#111111", va="center")

    box(3.0, 14.0, 14.8, 5.1, "Citra RGB (3-ch)", "Pretrained Utuh")
    box(3.0, 7.6, 14.8, 5.1, "Peta Depth (1-ch)", "+ Random DepthDrop*")
    box(3.0, 2.2, 14.8, 4.2, "Validity Mask (M)", "I(d) · exp(-λ·σ_loc)", modified=True, fontsize=7.3)

    box(21.8, 14.0, 16.5, 5.1, "Backbone RGB", "YOLO26-seg (P3–P5)")
    box(21.8, 7.6, 16.5, 5.1, "DepthEncoder (GN)", "Asimetris [D·M, M]", modified=True)

    box(43.0, 9.4, 19.5, 8.6, "VG-SA-Gate (P3–P5)",
        "1. Pre-Masking ($F_D \\odot M$)\n2. Separation (GAP + MLP)\n3. Spatial Softmax + Residual",
        modified=True, fontsize=7.5)

    box(66.5, 11.0, 13.8, 5.4, "Neck PANet", "F_fused^(P3–P5)")
    box(83.6, 11.0, 13.2, 5.4, "Head YOLO26", "NMS-Free Mask")

    # Panah cabang RGB & Depth
    arrow(18.0, 16.55, 21.6, 16.55)
    arrow(18.0, 10.15, 21.6, 10.15)
    # Panah M_valid ke DepthEncoder & langsung ke VG-SA-Gate
    arrow(18.0, 4.3, 29.8, 7.4)
    ax.plot([18.0, 52.75, 52.75], [4.3, 4.3, 9.15], color="#111111", lw=1.0)
    arrow(52.75, 8.2, 52.75, 9.25)
    ax.text(35.8, 5.15, "Panduan M^(l) & log(M)", fontsize=6.7, color="#222222", ha="center")

    arrow(38.5, 16.55, 42.8, 15.2)
    arrow(38.5, 10.15, 42.8, 12.2)
    arrow(62.7, 13.7, 66.3, 13.7)
    arrow(80.5, 13.7, 83.4, 13.7)

    plt.tight_layout(pad=0.1)
    plt.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)


def m(text: str) -> str:
    """Wrap simbol matematika khusus dengan DejaVu agar terender tajam di ReportLab."""
    return f'<font name="DejaVu">{text}</font>'


def build_pdf() -> None:
    register_fonts()
    draw_architecture_diagram(FIG_ARCH)

    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUT_PDF),
        pagesize=A4,
        leftMargin=2.45 * cm,
        rightMargin=2.45 * cm,
        topMargin=2.15 * cm,
        bottomMargin=1.95 * cm,
        title="Ringkasan Proposal Tesis S2 — Topik S4 (YOLO26-seg + VG-SA-Gate)",
        author="Hijir Ismail (D082261003)",
    )

    def on_page(canvas, doc_obj):
        pnum = canvas.getPageNumber()
        if pnum > 1:
            canvas.saveState()
            canvas.setFont("Arial", 10)
            canvas.setFillColor(colors.HexColor("#111111"))
            canvas.drawRightString(A4[0] - 2.45 * cm, A4[1] - 1.35 * cm, str(pnum))
            canvas.restoreState()

    # Styles (identik gaya template referensi Hijir Ismail)
    s_title = ParagraphStyle(
        "TitleID", fontName="Arial-Bold", fontSize=11.8, leading=14.8,
        alignment=TA_CENTER, textColor=colors.HexColor("#111111"), spaceAfter=4,
    )
    s_title_en = ParagraphStyle(
        "TitleEN", fontName="Arial-Italic", fontSize=10.0, leading=12.6,
        alignment=TA_CENTER, textColor=colors.HexColor("#111111"), spaceAfter=5,
    )
    s_author = ParagraphStyle(
        "Author", fontName="Arial", fontSize=9.4, leading=12.0,
        alignment=TA_CENTER, textColor=colors.HexColor("#111111"), spaceAfter=6,
    )
    s_bab = ParagraphStyle(
        "Bab", fontName="Arial-Bold", fontSize=11.2, leading=13.8,
        alignment=TA_CENTER, textColor=colors.HexColor("#111111"), spaceBefore=4, spaceAfter=5,
        keepWithNext=True,
    )
    s_sub = ParagraphStyle(
        "Sub", fontName="Arial-Bold", fontSize=10.3, leading=13.2,
        alignment=TA_LEFT, textColor=colors.HexColor("#111111"), spaceBefore=6, spaceAfter=3,
        keepWithNext=True,
    )
    s_body = ParagraphStyle(
        "Body", fontName="Arial", fontSize=9.8, leading=13.3,
        alignment=TA_JUSTIFY, firstLineIndent=0.72 * cm,
        textColor=colors.HexColor("#111111"), spaceAfter=4.0,
    )
    s_body_noind = ParagraphStyle(
        "BodyNoInd", parent=s_body, firstLineIndent=0,
    )
    s_hyp = ParagraphStyle(
        "Hyp", fontName="Arial", fontSize=9.8, leading=13.4,
        alignment=TA_JUSTIFY, leftIndent=0.80 * cm, firstLineIndent=-0.80 * cm,
        textColor=colors.HexColor("#111111"), spaceAfter=5.5,
    )
    s_tbl_cap = ParagraphStyle(
        "TblCap", fontName="Arial", fontSize=9.1, leading=11.6,
        alignment=TA_LEFT, textColor=colors.HexColor("#111111"), spaceBefore=4.5, spaceAfter=3.0,
        keepWithNext=True,
    )
    s_note = ParagraphStyle(
        "Note", fontName="Arial-Italic", fontSize=8.1, leading=10.3,
        alignment=TA_JUSTIFY, textColor=colors.HexColor("#222222"), spaceBefore=3.0, spaceAfter=4.5,
    )
    s_fig_cap = ParagraphStyle(
        "FigCap", fontName="Arial", fontSize=9.2, leading=11.6,
        alignment=TA_CENTER, textColor=colors.HexColor("#111111"), spaceBefore=3, spaceAfter=2,
    )
    s_eq = ParagraphStyle(
        "Eq", fontName="Arial", fontSize=9.2, leading=12.0,
        alignment=TA_CENTER, textColor=colors.HexColor("#111111"), spaceBefore=1.5, spaceAfter=1.5,
    )
    s_th = ParagraphStyle(
        "TH", fontName="Arial-Bold", fontSize=7.8, leading=9.4,
        alignment=TA_LEFT, textColor=colors.HexColor("#111111"),
    )
    s_th_c = ParagraphStyle("THC", parent=s_th, alignment=TA_CENTER)
    s_td = ParagraphStyle(
        "TD", fontName="Arial", fontSize=7.8, leading=9.4,
        alignment=TA_LEFT, textColor=colors.HexColor("#111111"),
    )
    s_td_c = ParagraphStyle("TDC", parent=s_td, alignment=TA_CENTER)
    s_td_b = ParagraphStyle("TDB", parent=s_td, fontName="Arial-Bold")
    s_td_bc = ParagraphStyle("TDBC", parent=s_td_c, fontName="Arial-Bold")
    s_ref = ParagraphStyle(
        "Ref", fontName="Arial", fontSize=9.1, leading=12.1,
        alignment=TA_LEFT, leftIndent=0.78 * cm, firstLineIndent=-0.78 * cm,
        textColor=colors.HexColor("#111111"), spaceAfter=4.2,
    )

    def booktabs_style(num_rows: int) -> TableStyle:
        return TableStyle([
            ("LINEABOVE", (0, 0), (-1, 0), 1.15, colors.HexColor("#111111")),
            ("LINEBELOW", (0, 0), (-1, 0), 0.75, colors.HexColor("#111111")),
            ("LINEBELOW", (0, num_rows - 1), (-1, num_rows - 1), 1.15, colors.HexColor("#111111")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 3.0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3.0),
            ("TOPPADDING", (0, 0), (-1, -1), 2.4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.4),
        ])

    story = []
    avail_w = A4[0] - 4.90 * cm  # ~16.1 cm

    # =========================================================================
    # HALAMAN 1: JUDUL + BAB I (1.1 + TABEL 1)
    # =========================================================================
    story.append(Paragraph(
        "PENAMBAHAN SEPARATION-AND-AGGREGATION GATE PADA YOLO26-SEG<br/>"
        "UNTUK SEGMENTASI LUBANG JALAN RGB-D PADA KONDISI<br/>"
        "BAYANGAN DAN PERMUKAAN BASAH",
        s_title,
    ))
    story.append(Paragraph(
        "Adding a Separation-and-Aggregation Gate to YOLO26-seg for RGB-D Pothole<br/>"
        "Segmentation under Shadow and Wet-Surface Conditions",
        s_title_en,
    ))
    story.append(Paragraph(
        "<b>Hijir Ismail</b> (D082261003) &nbsp;|&nbsp; Magister Teknik Informatika, Fakultas Teknik, Universitas Hasanuddin, 2026",
        s_author,
    ))
    story.append(HRFlowable(width="100%", thickness=0.75, color=colors.HexColor("#333333"), spaceAfter=6))

    story.append(Paragraph("BAB I<br/>PENDAHULUAN", s_bab))
    story.append(Paragraph("1.1 Latar Belakang dan Kesenjangan Penelitian", s_sub))
    story.append(Paragraph(
        "Kerusakan permukaan jalan berupa lubang jalan (<i>pothole</i>) mengancam keselamatan pengendara "
        "dan meningkatkan biaya pemeliharaan infrastruktur, terutama di kota beriklim tropis seperti Makassar "
        "yang kerap menghadapi kombinasi bayangan tajam dan genangan air hujan. Dalam pemantauan otomatis "
        "berbasis kamera, keluarga YOLO terbukti memberikan rasio akurasi terhadap parameter terbaik "
        "(Shahin et al., 2026), dan generasi terbaru Ultralytics <b>YOLO26-seg</b> (Ultralytics, 2026) "
        "memperkuat fondasi ini lewat inferensi <i>end-to-end</i> bebas <i>Non-Maximum Suppression</i> (NMS-free), "
        "penghapusan DFL, <i>ProgLoss</i>, STAL, dan pengoptimal MuSGD. Meski demikian, model RGB murni "
        "tetap rentan mengalami penurunan <i>recall</i> dan <i>false positive</i> ketika batas lubang "
        "tertutup bayangan tajam atau pantulan spekular permukaan basah (Alghamdi dan Qasim, 2026).",
        s_body,
    ))
    story.append(Paragraph(
        "Integrasi peta kedalaman (<i>depth</i>) dari kamera stereo RGB-D seperti Intel RealSense "
        "secara teoretis menyediakan bukti cekungan 3D yang kebal bayangan (Fan et al., 2021). Namun, "
        "penelitian terbaru menunjukkan tiga kelemahan mendasar pada strategi fusi yang ada: "
        "(1) Davoh dan Sekyerehene (2026) membuktikan bahwa <i>early fusion</i> dan <i>late fusion</i> RGB-D "
        "sederhana pada YOLOv8n-seg di dataset PothRGBD belum mengungguli RGB-only (selisih "
        f"{m('−')}1,36 poin persentase Mask mAP50-95); (2) Rossi et al. (2025) membuktikan galat kedalaman "
        "stereo RealSense luar ruang membesar menurut cahaya, jarak, dan sudut, sehingga pantulan genangan air "
        "memicu piksel kosong (<i>zero-depth</i>) dan <i>flying pixels</i> yang mencemari fitur RGB bila digabung "
        "tanpa penyaringan (Liao et al., 2025); serta (3) integrasi 3D terkini masih bersifat pasca-deteksi "
        "(Zhong et al., 2025), memakai atensi umum tanpa gerbang validitas air (Hu dan Assaad, 2026), "
        "atau berbasis <i>Vision Transformer</i> berat (Zhang et al., 2023) (Tabel 1).",
        s_body,
    ))

    story.append(Paragraph(
        "<b>Tabel 1.</b> Ringkasan peta penelitian terdahulu dan posisi kebaruan arsitektur usulan",
        s_tbl_cap,
    ))

    t1_data = [
        [Paragraph("Peneliti (Tahun)", s_th), Paragraph("Domain & Model", s_th),
         Paragraph("Mekanisme Fusi", s_th), Paragraph("Proteksi Derau Air", s_th),
         Paragraph("Celah Utama", s_th)],
        [Paragraph("Chen et al. (2020)", s_td), Paragraph("Semantik <i>indoor</i> (ResNet)", s_td),
         Paragraph("SA-Gate (<i>Sep + Agg</i>)", s_td), Paragraph("Implisit (tanpa <i>M</i><sub>valid</sub>)", s_td),
         Paragraph("Bukan YOLO26-seg / jalan basah", s_td)],
        [Paragraph("Zhang et al. (2023)", s_td), Paragraph("Semantik RGB-X (CMX)", s_td),
         Paragraph("Rektifikasi + <i>Cross-Attn</i>", s_td), Paragraph("Rektifikasi fitur silang", s_td),
         Paragraph("Dual-ViT berat untuk <i>edge</i>", s_td)],
        [Paragraph("Zhong et al. (2025)", s_td), Paragraph("Lubang jalan (YOLOv8+3D)", s_td),
         Paragraph("Pasca-deteksi <i>point cloud</i>", s_td), Paragraph("Ambang elevasi akhir", s_td),
         Paragraph("Bukan fusi fitur <i>end-to-end</i>", s_td)],
        [Paragraph("Hu & Assaad (2026)", s_td), Paragraph("Lubang jalan <i>edge</i> RGB-D", s_td),
         Paragraph("Atensi multi-skala EMA", s_td), Paragraph("Umum (tanpa masker air)", s_td),
         Paragraph("Tanpa <i>validity gating</i> <i>zero-depth</i>", s_td)],
        [Paragraph("Davoh & Sekyerehene (2026)", s_td), Paragraph("Lubang (YOLOv8n-seg)", s_td),
         Paragraph("<i>Early</i> & <i>late fusion</i>", s_td), Paragraph("Tidak ada", s_td),
         Paragraph("Kalah dari RGB-only; tanpa <i>gate</i>", s_td)],
        [Paragraph("<b>Usulan Tesis (M4/M4_dd)</b>", s_td_b),
         Paragraph("<b>Instance YOLO26-seg RGB-D</b>", s_td_b),
         Paragraph("<b>Dual-Branch + VG-SA-Gate (P3–P5)</b>", s_td_b),
         Paragraph("<b>Eksplisit <i>M</i><sub>valid</sub> + <i>DepthDrop</i></b>", s_td_b),
         Paragraph("<b>Menutup celah bayangan & basah</b>", s_td_b)],
    ]
    t1 = Table(t1_data, colWidths=[3.15 * cm, 3.25 * cm, 3.35 * cm, 3.15 * cm, 3.20 * cm])
    t1.setStyle(booktabs_style(len(t1_data)))
    story.append(t1)
    story.append(Paragraph(
        "Catatan: Posisi kebaruan penelitian terletak pada adaptasi SA-Gate (Chen et al., 2020) berpandu "
        "Depth Validity Mask fisik (D415/D435i) pada level fitur P3–P5 arsitektur NMS-free YOLO26-seg "
        "disertai regularisasi Random Depth-Dropout.",
        s_note,
    ))
    story.append(Paragraph(
        "Menjawab celah tersebut, penelitian ini mengusulkan arsitektur <i>dual-branch</i> asimetris "
        "<b>YOLO26-seg + Validity-Guided Separation-and-Aggregation Gate (VG-SA-Gate)</b> pada skala "
        "P3–P5 dengan <i>backbone</i> RGB pra-latih tetap utuh dan cabang kedalaman ringan berbasis "
        "<i>GroupNorm</i>. Efektivitas setiap komponen diuji melalui studi ablasi terkontrol 10 model pada "
        "tahap pra-penelitian (PothRGBD) sebagai pijakan menuju akuisisi data primer Makassar empat strata.",
        s_body,
    ))

    # =========================================================================
    # HALAMAN 2 (LANJUTAN ALAMI TANPA PAGEBREAK): 1.2 RUMUSAN & TUJUAN + 1.3 HIPOTESIS
    # =========================================================================
    story.append(Paragraph("1.2 Rumusan Masalah dan Tujuan Penelitian", s_sub))
    story.append(Paragraph(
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
        s_body,
    ))
    story.append(Paragraph(
        "Tujuan penelitian ini adalah: (1) merancang dan mengimplementasikan YOLO26-seg <i>dual-branch</i> "
        "berbantuan VG-SA-Gate serta membandingkannya terhadap <i>baseline</i> RGB-only lintas generasi "
        "menggunakan metrik Mask mAP50-95, Pixel IoU, Dice, Recall, dan Boundary F1; (2) membuktikan "
        "keunggulan fusi adaptif terhadap <i>early/late fusion</i> dan <i>cross-attention</i> pada protokol "
        "pembagian data bebas kebocoran; (3) mengisolasi peran tiap komponen gerbang dan augmentasi "
        "<i>Random Depth-Dropout</i> melalui studi ablasi serta <i>wet-surface stress test</i> berpasangan; "
        "dan (4) memvalidasi profil efisiensi komputasi (Parameter, IoU/MParams, FPS) untuk kelayakan "
        "inspeksi jalan mendekati waktu-nyata.",
        s_body,
    ))

    story.append(Paragraph("1.3 Hipotesis Penelitian", s_sub))
    story.append(Paragraph(
        "Berdasarkan landasan teoretis dan rancangan studi ablasi terkontrol 10 model (B1, B2, M0–M4, "
        "serta M4_dd), ditetapkan empat hipotesis penelitian:",
        s_body,
    ))
    story.append(Paragraph(
        "<b>H1 (Keunggulan atas Baseline RGB-Only &amp; Fusi Naif — M4 vs. B1, B2, M0, M1, M2):</b> "
        "Penambahan cabang kedalaman ringan dan VG-SA-Gate pada P3–P5 YOLO26-seg menghasilkan kualitas "
        "segmentasi mask ketat (Mask mAP50-95, Pixel IoU, Dice, dan Pixel Recall) lebih tinggi "
        "dibandingkan pendahulu RGB-only (YOLOv8n-seg, YOLO11n-seg), YOLO26n-seg RGB-only, maupun "
        "fusi naif (<i>early fusion</i> 4-kanal dan <i>late fusion</i>).",
        s_hyp,
    ))
    story.append(Paragraph(
        "<b>H2 (Kontribusi Komponen &amp; Multi-Skala — M4 vs. M3a, M3b, M3c):</b> "
        "Menghapus <i>Depth Validity Mask</i> (M3a), tahap <i>Feature Separation</i> (M3b), atau "
        "membatasi fusi hanya pada satu skala P3 (M3c) akan menurunkan kualitas mask secara konsisten "
        "dibandingkan konfigurasi penuh VG-SA-Gate pada P3–P5 (M4).",
        s_hyp,
    ))
    story.append(Paragraph(
        "<b>H3 (Ketahanan Permukaan Basah &amp; Efek Random Depth-Dropout — M4 / M4_dd vs. M1):</b> "
        "Pada simulasi kerusakan kedalaman permukaan basah (<i>zero-depth</i> + <i>flying pixels</i> "
        "hingga 90%), VG-SA-Gate menekan penurunan IoU dan Recall secara signifikan (<i>Wilcoxon "
        "signed-rank</i>) dibandingkan <i>early fusion</i> M1, dan pelatihan dengan augmentasi "
        "<i>Random Depth-Dropout</i> (M4_dd) menghilangkan degradasi kinerja saat kedalaman hilang parah.",
        s_hyp,
    ))
    story.append(Paragraph(
        "<b>H4 (Efisiensi Waktu-Nyata — RQ4):</b> Arsitektur <i>dual-branch</i> asimetris dengan "
        "VG-SA-Gate hanya menambah beban parameter minimal (&lt;1 juta parameter) sehingga mempertahankan "
        "kecepatan inferensi mendekati waktu-nyata pada GPU maupun perangkat <i>edge</i> dibandingkan "
        "fusi berbasis <i>Cross-Attention Transformer</i>.",
        s_hyp,
    ))

    # =========================================================================
    # HALAMAN 3: BAB II METODE PENELITIAN (2.1, 2.2, PERSAMAAN, GAMBAR 1)
    # =========================================================================
    story.append(PageBreak())
    story.append(Paragraph("BAB II<br/>METODE PENELITIAN", s_bab))
    story.append(Paragraph("2.1 Akuisisi Data dan Protokol Validasi Bebas Kebocoran", s_sub))
    story.append(Paragraph(
        "Penelitian dirancang dalam dua tahap evaluasi. <b>Tahap pra-penelitian</b> (telah selesai "
        "dijalankan) menggunakan dataset publik <b>PothRGBD</b> (Yurdakul dan Taşdemir, 2025) yang "
        "diakuisisi dengan kamera Intel RealSense D415 (977 pasangan valid RGB dan <i>raw depth</i> "
        "16-bit <i>uint16</i> milimeter beranotasi poligon). Untuk mencegah kebocoran antar-frame yang "
        "berdekatan secara spasial/waktu, pembagian data dilakukan secara <b>blok kronologis terpisah "
        "(70%/15%/15%)</b>: 684 latih, 146 validasi, dan 147 uji (mencakup 8 kandidat bayangan/gelap "
        "dan 35 citra dengan proporsi <i>zero-depth</i> " + m("≥") + "12%).",
        s_body,
    ))
    story.append(Paragraph(
        "<b>Tahap tesis utama</b> (rencana lanjutan) memadukan benchmark publik Scopus Q1 "
        "<b>Pothole-600</b> (Fan et al., 2021) dan <b>dataset primer lokal Makassar</b> (target "
        "600–1.000 pasang <i>aligned</i> RGB + <i>raw depth uint16</i> kamera Intel RealSense D435i) "
        "yang distratifikasi merata ke empat kondisi: (1) kering-terang, (2) bayangan tajam (+ <i>hard "
        "negative</i>), (3) permukaan basah/genangan, dan (4) kombinasi bayangan + basah, menggunakan "
        "<i>road-disjoint split</i> antar ruas jalan berbeda, multi-<i>seed</i> (" + m("≥") + "3 <i>seed</i>), "
        "serta pengujian akselerasi TensorRT FP16 pada Jetson Orin.",
        s_body,
    ))

    story.append(Paragraph("2.2 Arsitektur Usulan dan Rancangan Studi Ablasi", s_sub))
    story.append(Paragraph(
        "Arsitektur usulan (<b>M4</b>) mempertahankan <i>backbone</i> RGB 3-kanal pra-latih YOLO26n-seg "
        "secara utuh dan menambahkan cabang <i>DepthEncoder</i> asimetris ringan berbasis <i>GroupNorm</i> "
        "(kebal pergeseran statistik <i>BatchNorm</i> saat <i>zero-depth</i>). Dari peta kedalaman "
        "mentah <i>D</i><sub>raw</sub>, diekstraksi <i>Depth Validity Mask</i> <i>M</i><sub>valid</sub> "
        "yang mematikan piksel kosong dan meredam varians tepi liar (" + m("σ") + "<sub>loc</sub>) "
        "sebelum di-<i>downsample</i> ke skala <i>l</i> " + m("∈") + " {P3, P4, P5}:",
        s_body,
    ))

    eq1 = Table([
        [Paragraph(
            "<i>M</i><sub>valid</sub>(<i>x, y</i>) = " + m("𝕀") + "(<i>d</i><sub>min</sub> "
            + m("≤") + " <i>D</i><sub>raw</sub>(<i>x, y</i>) " + m("≤")
            + " <i>d</i><sub>max</sub>) " + m("·") + " exp(" + m("−λ · σ") + "<sub>loc</sub>(<i>x, y</i>))",
            s_eq,
        ), Paragraph("(1)", ParagraphStyle("EqNum", parent=s_eq, alignment=TA_RIGHT))],
    ], colWidths=[avail_w - 1.1 * cm, 1.1 * cm])
    eq1.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    story.append(eq1)

    story.append(Paragraph(
        "Pada setiap skala P3 (indeks 4), P4 (indeks 6), dan P5 (indeks 10) tepat sebelum <i>neck</i> "
        "PANet, modul <b>VG-SA-Gate</b> menerapkan: (1) <i>pre-masking</i> <i>F</i>&#770;<sub><i>D</i></sub> "
        "= <i>F</i><sub><i>D</i></sub> " + m("⊙") + " <i>M</i><sup>(<i>l</i>)</sup> sebelum GAP; "
        "(2) <i>Feature Separation</i> dua arah (<i>F'</i><sub><i>R</i></sub> = <i>F</i><sub><i>R</i></sub> "
        "+ <i>g</i><sub><i>D</i></sub> " + m("⊙") + " <i>F</i>&#770;<sub><i>D</i></sub>; "
        "<i>F'</i><sub><i>D</i></sub> = <i>F</i>&#770;<sub><i>D</i></sub> + <i>g</i><sub><i>R</i></sub> "
        + m("⊙") + " <i>F</i><sub><i>R</i></sub>); dan (3) <i>Validity-Guided Spatial Aggregation</i> "
        "dengan bias log-validitas log(<i>M</i><sup>(<i>l</i>)</sup>) pada Softmax [<i>A</i><sub><i>R</i></sub>, "
        "<i>A</i><sub><i>D</i></sub>] serta pelestari skala residual ke RGB:",
        s_body_noind,
    ))

    eq2 = Table([
        [Paragraph(
            "<i>F</i><sub>fused</sub><sup>(<i>l</i>)</sup> = 0,5 " + m("·") + " (<i>F</i><sub><i>R</i></sub><sup>(<i>l</i>)</sup> "
            "+ <i>A</i><sub><i>R</i></sub><sup>(<i>l</i>)</sup> " + m("⊙") + " <i>F'</i><sub><i>R</i></sub><sup>(<i>l</i>)</sup> "
            "+ <i>A</i><sub><i>D</i></sub><sup>(<i>l</i>)</sup> " + m("⊙") + " <i>F'</i><sub><i>D</i></sub><sup>(<i>l</i>)</sup>)",
            s_eq,
        ), Paragraph("(2)", ParagraphStyle("EqNum2", parent=s_eq, alignment=TA_RIGHT))],
    ], colWidths=[avail_w - 1.1 * cm, 1.1 * cm])
    eq2.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    story.append(eq2)

    story.append(Paragraph(
        "Saat permukaan basah merusak kedalaman (<i>M</i> " + m("→") + " 0), log(<i>M</i>) menekan "
        "<i>A</i><sub><i>D</i></sub> " + m("→") + " 0 dan <i>A</i><sub><i>R</i></sub> " + m("→")
        + " 1 sehingga Persamaan (2) kembali persis ke fitur RGB murni <i>F</i><sub><i>R</i></sub> "
        "(Gambar 1). Pada varian <b>M4_dd</b>, ditambahkan augmentasi <i>Random Depth-Dropout</i> "
        "(<i>p</i> = 0,35 saat pelatihan: 15% <i>full zero-depth</i> + 20% <i>patch</i> genangan "
        "&amp; <i>flying-pixels spikes</i>). Seluruh 10 model (B1, B2, M0, M1, M2, M3a–M3c, M4, M4_dd) "
        "dilatih seragam (30 epoch, <i>imgsz</i> = 640, <i>rect</i> = True, <i>seed</i> = 42, RTX 2060 SUPER).",
        s_body_noind,
    ))

    story.append(Spacer(1, 2))
    img_w = avail_w * 0.98
    img_h = img_w * (4.05 / 10.4)
    story.append(Image(str(FIG_ARCH), width=img_w, height=img_h))
    story.append(Paragraph(
        "<b>Gambar 1.</b> Perbandingan arsitektur <i>baseline Early Fusion</i> (M1) dan model usulan VG-SA-Gate (M4/M4_dd)",
        s_fig_cap,
    ))

    # =========================================================================
    # HALAMAN 4: 2.3 EVALUASI & RINGKASAN HASIL EKSPERIMEN (TABEL 2 & TABEL 3)
    # =========================================================================
    story.append(PageBreak())
    story.append(Paragraph("2.3 Evaluasi dan Ringkasan Hasil Eksperimen Pra-Penelitian", s_sub))
    story.append(Paragraph(
        "Evaluasi mencakup metrik segmentasi instans resmi Ultralytics (Mask mAP50, Mask mAP50-95), "
        "metrik piksel dan batas (Pixel IoU, Dice, Pixel Recall, Boundary F1), efisiensi komputasi "
        "(Parameter, IoU/MParams, FPS <i>batch</i> = 1 pada RTX 2060 SUPER), serta uji ketahanan "
        "<i>Wet-Surface Stress Test</i> (korupsi <i>zero-depth</i> + <i>flying pixels</i> 0%, 30%, 60%, 90%) "
        "dengan uji signifikansi berpasangan <i>Wilcoxon signed-rank</i>. Hasil empiris 10 model pada "
        "<i>test set</i> PothRGBD (<i>n</i> = 147) dirangkum pada Tabel 2 dan Tabel 3.",
        s_body,
    ))

    story.append(Paragraph(
        "<b>Tabel 2.</b> Perbandingan kinerja lintas generasi YOLO dan strategi fusi RGB-D (PothRGBD <i>test</i>, <i>n</i> = 147)",
        s_tbl_cap,
    ))

    t2_data = [
        [Paragraph("Model", s_th), Paragraph("mAP50 (%)", s_th_c), Paragraph("mAP50-95 (%)", s_th_c),
         Paragraph("IoU (%)", s_th_c), Paragraph("Dice (%)", s_th_c), Paragraph("Recall (%)", s_th_c),
         Paragraph("Shadow IoU", s_th_c), Paragraph("Params (M)", s_th_c), Paragraph("FPS", s_th_c)],
        [Paragraph("B1 (YOLOv8n-seg RGB)", s_td), Paragraph("93,8", s_td_c), Paragraph("60,2", s_td_c),
         Paragraph("80,1", s_td_c), Paragraph("88,2", s_td_c), Paragraph("87,9", s_td_c),
         Paragraph("77,3", s_td_c), Paragraph("3,39", s_td_c), Paragraph("61,3", s_td_c)],
        [Paragraph("B2 (YOLO11n-seg RGB)", s_td), Paragraph("93,4", s_td_c), Paragraph("60,6", s_td_c),
         Paragraph("78,7", s_td_c), Paragraph("86,7", s_td_c), Paragraph("88,8", s_td_c),
         Paragraph("81,8", s_td_c), Paragraph("2,86", s_td_c), Paragraph("50,3", s_td_c)],
        [Paragraph("M0 (YOLO26n-seg RGB)", s_td), Paragraph("<b>96,7</b>", s_td_bc), Paragraph("64,2", s_td_c),
         Paragraph("81,4", s_td_c), Paragraph("89,0", s_td_c), Paragraph("90,7", s_td_c),
         Paragraph("84,2", s_td_c), Paragraph("3,08", s_td_c), Paragraph("36,5", s_td_c)],
        [Paragraph("M1 (Early Fusion 4-ch)", s_td), Paragraph("95,3", s_td_c), Paragraph("63,1", s_td_c),
         Paragraph("80,8", s_td_c), Paragraph("88,5", s_td_c), Paragraph("89,7", s_td_c),
         Paragraph("84,3", s_td_c), Paragraph("3,08", s_td_c), Paragraph("34,1", s_td_c)],
        [Paragraph("M2 (Late Fusion P3–P5)", s_td), Paragraph("96,0", s_td_c), Paragraph("62,8", s_td_c),
         Paragraph("81,0", s_td_c), Paragraph("88,9", s_td_c), Paragraph("89,7", s_td_c),
         Paragraph("85,0", s_td_c), Paragraph("3,80", s_td_c), Paragraph("33,2", s_td_c)],
        [Paragraph("<b>M4 (VG-SA-Gate P3–P5)</b>", s_td_b), Paragraph("94,6", s_td_c), Paragraph("<b>64,7</b>", s_td_bc),
         Paragraph("<b>81,7</b>", s_td_bc), Paragraph("<b>89,3</b>", s_td_bc), Paragraph("<b>91,2</b>", s_td_bc),
         Paragraph("83,0", s_td_c), Paragraph("3,70", s_td_c), Paragraph("24,5", s_td_c)],
        [Paragraph("<b>M4_dd (+ DepthDrop)</b>", s_td_b), Paragraph("94,9", s_td_c), Paragraph("63,0", s_td_c),
         Paragraph("80,6", s_td_c), Paragraph("88,3", s_td_c), Paragraph("90,0", s_td_c),
         Paragraph("<b>85,3</b>", s_td_bc), Paragraph("3,70", s_td_c), Paragraph("25,6", s_td_c)],
    ]
    t2 = Table(t2_data, colWidths=[3.75*cm, 1.45*cm, 1.85*cm, 1.35*cm, 1.35*cm, 1.45*cm, 1.65*cm, 1.75*cm, 1.50*cm])
    t2.setStyle(booktabs_style(len(t2_data)))
    story.append(t2)
    story.append(Paragraph(
        "Keterangan: Seluruh model dilatih 30 epoch pada RTX 2060 SUPER (684/146/147). Rasio IoU/MParams: "
        "M0 = 26,42; M4 = 22,09; M2 = 21,34. Secara kualitatif, bobot gerbang depth A_D pada P3 turun ke "
        "0,05 pada citra 55,4% zero-depth dan menaikkan IoU genangan lokal hingga 81,9% (+8,0 poin atas M0 &amp; M1).",
        s_note,
    ))

    story.append(Paragraph(
        "<b>Tabel 3.</b> Hasil studi ablasi komponen gerbang &amp; ketahanan korupsi permukaan basah (<i>test</i> <i>n</i> = 147)",
        s_tbl_cap,
    ))

    t3_data = [
        [Paragraph("Varian Model / Ablasi", s_th), Paragraph("mAP50-95", s_th_c),
         Paragraph("IoU 0%", s_th_c), Paragraph("IoU 60%", s_th_c), Paragraph("IoU 90%", s_th_c),
         Paragraph("Rec 60%", s_th_c), Paragraph("Rec 90%", s_th_c), Paragraph("Wilcoxon 90% (M4_dd &gt;)", s_th_c)],
        [Paragraph("M1 (Early Fusion 4-ch)", s_td), Paragraph("63,1", s_td_c),
         Paragraph("80,8", s_td_c), Paragraph("76,9", s_td_c), Paragraph("78,4", s_td_c),
         Paragraph("84,2", s_td_c), Paragraph("85,2", s_td_c), Paragraph("IoU p=2,7e-5; Rec p=1,4e-13", s_td_c)],
        [Paragraph("M3a (SA-Gate Tanpa M_valid)", s_td), Paragraph("63,5", s_td_c),
         Paragraph("81,3", s_td_c), Paragraph("81,2", s_td_c), Paragraph("81,2", s_td_c),
         Paragraph("90,7", s_td_c), Paragraph("90,6", s_td_c), Paragraph("IoU p=0,203; Rec p=0,394", s_td_c)],
        [Paragraph("M3b (VG-SA Tanpa Separation)", s_td), Paragraph("63,0", s_td_c),
         Paragraph("80,4", s_td_c), Paragraph("79,9", s_td_c), Paragraph("79,9", s_td_c),
         Paragraph("88,3", s_td_c), Paragraph("88,2", s_td_c), Paragraph("IoU p=0,039; Rec p=0,0007", s_td_c)],
        [Paragraph("M3c (VG-SA 1 Skala P3 Saja)", s_td), Paragraph("62,4", s_td_c),
         Paragraph("80,8", s_td_c), Paragraph("80,7", s_td_c), Paragraph("80,7", s_td_c),
         Paragraph("90,6", s_td_c), Paragraph("90,6", s_td_c), Paragraph("IoU p=0,123; Rec p=0,134", s_td_c)],
        [Paragraph("<b>M4 (VG-SA-Gate P3–P5)</b>", s_td_b), Paragraph("<b>64,7</b>", s_td_bc),
         Paragraph("<b>81,7</b>", s_td_bc), Paragraph("80,1", s_td_c), Paragraph("80,1", s_td_c),
         Paragraph("88,5", s_td_c), Paragraph("88,3", s_td_c), Paragraph("Rec p=0,0129 (vs M4_dd)", s_td_c)],
        [Paragraph("<b>M4_dd (VG-SA + DepthDrop)</b>", s_td_b), Paragraph("63,0", s_td_c),
         Paragraph("80,6", s_td_c), Paragraph("80,7", s_td_c), Paragraph("80,7", s_td_c),
         Paragraph("90,3", s_td_c), Paragraph("90,3", s_td_c), Paragraph("<b>0% Degradasi (Acuan)</b>", s_td_bc)],
    ]
    t3 = Table(t3_data, colWidths=[3.95*cm, 1.70*cm, 1.30*cm, 1.35*cm, 1.35*cm, 1.40*cm, 1.40*cm, 3.65*cm])
    t3.setStyle(booktabs_style(len(t3_data)))
    story.append(t3)
    story.append(Paragraph(
        "Catatan: Pada uji pilot M4 vs. M1 di korupsi 60%, M4 unggul signifikan (Wilcoxon IoU "
        "p = 7,32×10<sup>-6</sup>; Recall p = 1,26×10<sup>-9</sup>). Referensi RGB-only M0 konstan di 81,4% IoU / 90,7% Recall.",
        s_note,
    ))

    story.append(Paragraph(
        "Hasil Tabel 2 dan Tabel 3 mengonfirmasi keempat hipotesis secara empiris. "
        "<b>Pertama (H1)</b>, YOLO26n-seg (M0) melampaui YOLOv8n-seg (+4,0 poin mAP50-95) dan YOLO11n-seg "
        "(+3,6 poin), sedangkan <i>early fusion</i> M1 turun di bawah RGB-only (" + m("−") + "1,1 poin), "
        "mengonfirmasi Davoh dan Sekyerehene (2026); sebaliknya <b>M4</b> meraih skor tertinggi pada "
        "mAP50-95 (64,7%), IoU (81,7%), Dice (89,3%), dan Recall (91,2%). <b>Kedua (H2)</b>, ablasi "
        "membuktikan tiap komponen krusial: menghapus <i>M</i><sub>valid</sub> (M3a: " + m("−") + "1,2 poin), "
        "<i>Separation</i> (M3b: " + m("−") + "1,7 poin), atau skala P3 saja (M3c: " + m("−") + "2,3 poin) "
        "semuanya menurunkan mAP50-95 di bawah M4. <b>Ketiga (H3)</b>, M1 anjlok ke 76,9% IoU dan 84,2% Recall "
        "saat 60% basah, sedangkan <b>M4_dd</b> menjaga kurva datar <b>0% degradasi</b> hingga 90% korupsi "
        "(IoU 80,6% " + m("→") + " 80,7%; Recall 90,0% " + m("→") + " 90,3%, signifikan atas M4 dan M1) serta "
        "meraih <b>IoU bayangan tertinggi (85,3%)</b>. <b>Keempat (H4)</b>, tambahan M4 hanya +0,62M parameter "
        "(24,5–25,6 FPS PyTorch). Karena <i>p</i> = 0,35 pada 30 epoch sedikit menurunkan puncak bersih M4_dd "
        "(63,0% vs. 64,7%), tahap tesis penuh (100+ epoch pada data primer Makassar 4 strata) menerapkan "
        "<i>progressive depth-dropout</i> ringan (<i>p</i> = 0,15–0,20) untuk menyatukan puncak M4 dan ketahanan M4_dd.",
        s_body,
    ))

    # =========================================================================
    # HALAMAN 5: DAFTAR PUSTAKA
    # =========================================================================
    story.append(PageBreak())
    story.append(Paragraph("DAFTAR PUSTAKA", s_bab))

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
        story.append(Paragraph(r, s_ref))

    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print(f"OK: {OUT_PDF}")


if __name__ == "__main__":
    build_pdf()
