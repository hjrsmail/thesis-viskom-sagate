"""Generator Presentasi Proposal & Hasil Pra-Penelitian Topik S4
menggunakan persis template PowerPoint Unhas milik pengguna (Slide 1–11 s.d. TERIMA KASIH).

Menghasilkan:
  02_presentasi/Presentasi_Tesis_S4_Template_Unhas.pptx  (11 slide, 20.0 x 11.25 in)
  beserta 4 gambar grafik/diagram 300-DPI seragam palet Navy/Slate/Crimson.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
METRICS_JSON = ROOT / "02_HASIL_PENELITIAN_FINAL" / "metrics" / "ablation_metrics.json"
FIG_DIR = ROOT / "02_HASIL_PENELITIAN_FINAL" / "figures"
TPL_PATH = Path(
    r"C:\Users\Hijir Ismail\.gemini\antigravity\brain\cbb51516-a08d-4c77-8a13-e85e6e329d20\.user_uploaded\media_1796101375827_a061f03a.pptx"
)
OUT_PPTX = Path(__file__).resolve().parents[1] / "Presentasi_Tesis_S4_Template_Unhas.pptx"

# Palet warna template Unhas (Navy / Deep Teal / Slate / Crimson Highlight)
NAVY_DARK = RGBColor(0x1B, 0x36, 0x5D)
NAVY_HDR = RGBColor(0x2B, 0x54, 0x8A)
TEAL_TITLE = RGBColor(0x00, 0x4B, 0x79)
INK = RGBColor(0x1A, 0x24, 0x33)
BODY = RGBColor(0x2B, 0x36, 0x45)
MUTED = RGBColor(0x5A, 0x67, 0x78)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ROW_ALT = RGBColor(0xEE, 0xF3, 0xF9)
ROW_HL = RGBColor(0xDF, 0xEB, 0xF7)

FONT_MAIN = "Arial"


# =============================================================================
# 1. PEMBUATAN 4 GRAFIK / DIAGRAM 300-DPI SELURUHNYA SERAGAM PALET TEMPLATE
# =============================================================================
def generate_template_figures(data: dict) -> dict[str, Path]:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    c_gray = "#64748B"
    c_blue = "#2B548A"
    c_navy = "#1B365D"
    c_slate = "#475569"
    c_red = "#8B1E24"
    c_orange = "#C2410C"

    val = data["val_metrics_test"]
    pix = data["pixel_summary_test"]
    stress = data["stress_test"]
    eff = data["efficiency"]

    paths: dict[str, Path] = {}

    # ---------------- FIG COVER: Stress Test Ringkas (Slide 1) ----------------
    p_cov = FIG_DIR / "tpl_fig_cover_stress.png"
    fig, ax = plt.subplots(figsize=(8.2, 3.25), dpi=300)
    rates = [0, 30, 60, 90]
    y_m0 = [stress["M0"][str(r)]["iou"] * 100 for r in rates]
    y_m1 = [stress["M1"][str(r)]["iou"] * 100 for r in rates]
    y_m4 = [stress["M4"][str(r)]["iou"] * 100 for r in rates]
    y_dd = [stress["M4_dd"][str(r)]["iou"] * 100 for r in rates]

    ax.plot(rates, y_m0, "--o", color="#475569", lw=1.7, ms=4.5, label="M0: YOLO26n-seg RGB-Only (81,4%)")
    ax.plot(rates, y_m1, "-s", color=c_orange, lw=2.0, ms=5.0, label="M1: Early Fusion 4-ch (Turun ke 76,9%)")
    ax.plot(rates, y_m4, "-^", color=c_blue, lw=2.1, ms=5.5, label="M4: VG-SA-Gate P3-P5 (81,7% -> 80,1%)")
    ax.plot(rates, y_dd, "-o", color=c_red, lw=2.5, ms=5.8, label="M4_dd: VG-SA-Gate + DepthDrop (Stabil 80,7%)")

    for r, v1, vd in zip(rates, y_m1, y_dd):
        if r == 0:
            ax.annotate(f"{v1:.1f}%", (r, v1), textcoords="offset points", xytext=(8, -16), ha="left", fontsize=7.5, fontweight="bold", color=c_orange)
        else:
            ax.annotate(f"{v1:.1f}%", (r, v1), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=7.5, fontweight="bold", color=c_orange)
    ax.annotate(f"{y_m4[0]:.1f}%", (0, y_m4[0]), textcoords="offset points", xytext=(10, 6), ha="left", fontsize=7.5, fontweight="bold", color=c_blue)
    ax.annotate(f"{y_dd[-1]:.1f}%", (90, y_dd[-1]), textcoords="offset points", xytext=(-6, -12), ha="right", fontsize=7.5, fontweight="bold", color=c_red)

    ax.set_title("Ketahanan Segmentasi Lubang Jalan (Pixel IoU) pada Korupsi Permukaan Basah (PothRGBD, n=147)",
                 fontsize=8.6, fontweight="bold", color="#1A2433", pad=8)
    ax.set_xlabel("Intensitas Korupsi Basah: Zero-Depth + Flying Pixels (%)", fontsize=8, color="#2B3645")
    ax.set_ylabel("Pixel IoU (%)", fontsize=8, color="#2B3645")
    ax.set_xticks(rates)
    ax.set_xticklabels([f"{r}%" for r in rates], fontsize=8)
    ax.set_ylim(75.2, 83.2)
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend(loc="lower left", fontsize=7.0, frameon=True, facecolor="white", framealpha=0.92, edgecolor="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(p_cov, dpi=300, facecolor="white")
    plt.close(fig)
    paths["cover"] = p_cov

    # ---------------- FIG ARCH: Skema Arsitektur Bergaya Slide 7 Template ----------------
    p_arch = FIG_DIR / "tpl_fig_arch_s4.png"
    fig, ax = plt.subplots(figsize=(15.6, 8.8), dpi=300)
    ax.set_xlim(0, 15.6)
    ax.set_ylim(0, 8.8)
    ax.axis("off")

    def draw_box(x, y, w, h, title, sub="", changed=False, dashed=False, fill=None):
        fc = fill if fill else ("#E5ECF5" if changed else "#FFFFFF")
        ec = "#1B365D" if changed else "#475569"
        lw = 2.2 if changed else 1.2
        ls = "--" if dashed else "-"
        rect = mpatches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.12",
            facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls
        )
        ax.add_patch(rect)
        if sub:
            ax.text(x + w / 2, y + h * 0.63, title, ha="center", va="center",
                    fontsize=10.5, fontweight="bold", color="#111827")
            ax.text(x + w / 2, y + h * 0.30, sub, ha="center", va="center",
                    fontsize=8.6, color="#374151")
        else:
            ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                    fontsize=10.5, fontweight="bold", color="#111827")

    def arrow(x1, y1, x2, y2, dashed=False):
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>,head_length=0.55,head_width=0.32",
                            color="#1E293B", lw=1.4, linestyle="--" if dashed else "-")
        )

    # Legend atas kanan (persis gaya template Slide 7)
    ax.add_patch(mpatches.FancyBboxPatch((9.8, 8.22), 0.30, 0.28, boxstyle="round,pad=0.02,rounding_size=0.04", facecolor="#FFFFFF", edgecolor="#475569", lw=1.2))
    ax.text(10.22, 8.36, "Komponen Standar", va="center", fontsize=9.5, color="#1F2937")
    ax.add_patch(mpatches.FancyBboxPatch((12.4, 8.22), 0.30, 0.28, boxstyle="round,pad=0.02,rounding_size=0.04", facecolor="#E5ECF5", edgecolor="#1B365D", lw=2.2))
    ax.text(12.82, 8.36, "Bagian yang Diubah / Ditambah", va="center", fontsize=9.5, fontweight="bold", color="#1B365D")

    # Container (a) Baseline
    ax.add_patch(mpatches.FancyBboxPatch((0.25, 5.05), 15.1, 2.90, boxstyle="round,pad=0.05,rounding_size=0.14",
                                         facecolor="#FAFAFC", edgecolor="#94A3B8", lw=1.3, linestyle="--"))
    ax.text(0.55, 7.62, "(a) Model Baseline — YOLO26n-seg RGB-Only (M0) & Early Fusion 4-Kanal (M1)",
            fontsize=11, fontweight="bold", color="#1E293B", va="center")

    draw_box(0.55, 6.25, 2.55, 0.95, "Citra RGB (3-ch)", "Tekstur & Warna Jalan")
    draw_box(0.55, 5.20, 2.55, 0.85, "Peta Depth (1-ch)", "Raw Depth RealSense", dashed=True)
    draw_box(3.75, 5.65, 2.55, 1.15, "Stem 4-Kanal (M1)", "Gabung Mentah di Awal\n(Merusak Bobot Pretrained)", dashed=True, fill="#FEF2F2")
    draw_box(6.95, 5.65, 2.55, 1.15, "Backbone Tunggal", "Fitur RGB + Derau Air\nTercampur Tanpa Filter")
    draw_box(10.15, 5.65, 2.30, 1.15, "Neck PANet", "Fitur Multi-Skala P3-P5")
    draw_box(13.05, 5.65, 2.00, 1.15, "Head YOLO26", "NMS-Free Seg\n(Rentan Air)")

    arrow(3.12, 6.65, 3.73, 6.38)
    arrow(3.12, 5.62, 3.73, 6.02, dashed=True)
    arrow(6.32, 6.22, 6.93, 6.22)
    arrow(9.52, 6.22, 10.13, 6.22)
    arrow(12.47, 6.22, 13.03, 6.22)

    # Container (b) Model Usulan (M4 / M4_dd)
    ax.add_patch(mpatches.FancyBboxPatch((0.25, 0.30), 15.1, 4.45, boxstyle="round,pad=0.05,rounding_size=0.14",
                                         facecolor="#FFFFFF", edgecolor="#1B365D", lw=1.8))
    ax.text(0.55, 4.42, "(b) Model Usulan (M4 / M4_dd) — Dual-Branch YOLO26n-seg + VG-SA-Gate (P3–P5) + Random Depth-Dropout",
            fontsize=11, fontweight="bold", color="#1B365D", va="center")

    draw_box(0.55, 3.05, 2.40, 1.00, "Citra RGB (3-ch)", "Masukan Utuh 3-Kanal")
    draw_box(3.55, 3.05, 2.55, 1.00, "Backbone YOLO26", "Bobot Pretrained Utuh\n(F_R pada P3, P4, P5)")

    draw_box(0.55, 1.65, 2.40, 1.05, "Peta Depth + M_valid", "+ Random Depth-Dropout\n(p=0,35 saat Latih)", changed=True)
    draw_box(3.55, 1.65, 2.55, 1.05, "DepthEncoder Ringan", "GroupNorm + Depthwise\n(F_D pada P3, P4, P5)", changed=True)

    draw_box(6.80, 2.15, 3.05, 1.55, "VG-SA-Gate (P3, P4, P5)",
             "1. Pre-Masking (F_D * M)\n2. Separation (GAP + MLP)\n3. Spatial Softmax + log(M)\n+ Residual RGB 0.5(F_R + ...)",
             changed=True)

    draw_box(6.80, 0.55, 3.05, 0.95, "Depth Validity Mask M(x,y)",
             "I(D > 0) * exp(-lam * sigma_loc)\nBlokir Zero-Depth & Flying Pixels",
             changed=True, dashed=True, fill="#F1F5F9")

    draw_box(10.50, 2.35, 2.15, 1.15, "Neck PANet", "F_fused (P3, P4, P5)\nTetap Asli YOLO26")
    draw_box(13.20, 2.35, 1.85, 1.15, "Head YOLO26", "NMS-Free & DFL-Free\nMask Presisi", changed=True)

    arrow(2.97, 3.55, 3.53, 3.55)
    arrow(2.97, 2.17, 3.53, 2.17)
    arrow(6.12, 3.55, 6.78, 3.22)
    arrow(6.12, 2.17, 6.78, 2.58)
    arrow(8.32, 1.52, 8.32, 2.13, dashed=True)
    arrow(9.87, 2.92, 10.48, 2.92)
    arrow(12.67, 2.92, 13.18, 2.92)

    plt.tight_layout(pad=0.2)
    plt.savefig(p_arch, dpi=300, facecolor="white")
    plt.close(fig)
    paths["arch"] = p_arch

    # ---------------- FIG PRA-PENELITIAN (Slide 8, 2-panel) ----------------
    p_pra = FIG_DIR / "tpl_fig_pra_s4.png"
    keys_pra = ["B1", "B2", "M0", "M1", "M4", "M4_dd"]
    lbl_pra = ["B1\n(v8n)", "B2\n(11n)", "M0\n(26n RGB)", "M1\n(Early)", "M4\n(VG-SA)", "M4_dd\n(+DD)"]
    cols_pra = ["#94A3B8", "#64748B", c_blue, c_orange, c_navy, c_red]

    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.55), dpi=300)
    x = np.arange(len(keys_pra))

    v_map = [val[k]["mask_mAP50_95"] * 100 for k in keys_pra]
    bars0 = axes[0].bar(x, v_map, width=0.58, color=cols_pra)
    for b in bars0:
        h = b.get_height()
        axes[0].text(b.get_x() + b.get_width() / 2, h + 0.35, f"{h:.1f}%", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color="#1A2433")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(lbl_pra, fontsize=7.2)
    axes[0].set_ylim(56, 68.5)
    axes[0].set_ylabel("Mask mAP50-95 (%)", fontsize=8, fontweight="bold")
    axes[0].set_title("A. Mask mAP50-95 (Test Set Bersih, n=147)", fontsize=8.5, fontweight="bold", color="#1A2433")
    axes[0].grid(axis="y", linestyle="--", alpha=0.35)
    axes[0].spines["top"].set_visible(False)
    axes[0].spines["right"].set_visible(False)

    x1 = np.arange(len(keys_pra)) * 1.22
    w = 0.44
    v_iou0 = [stress[k]["0"]["iou"] * 100 for k in keys_pra]
    v_iou60 = [stress[k]["60"]["iou"] * 100 for k in keys_pra]
    b_c = axes[1].bar(x1 - w / 2 - 0.02, v_iou0, w, label="Bersih (0%)", color=c_blue)
    b_w = axes[1].bar(x1 + w / 2 + 0.02, v_iou60, w, label="Basah (60%)", color=c_red)
    for b in b_c:
        h = b.get_height()
        axes[1].text(b.get_x() + b.get_width() / 2 - 0.02, h + 0.22, f"{h:.1f}", ha="center", va="bottom", fontsize=6.0, fontweight="bold", color=c_navy)
    for b in b_w:
        h = b.get_height()
        axes[1].text(b.get_x() + b.get_width() / 2 + 0.02, h + 0.22, f"{h:.1f}", ha="center", va="bottom", fontsize=6.0, fontweight="bold", color=c_red)
    axes[1].set_xticks(x1)
    axes[1].set_xticklabels(lbl_pra, fontsize=7.2)
    axes[1].set_ylim(74, 84.8)
    axes[1].set_ylabel("Pixel IoU (%)", fontsize=8, fontweight="bold")
    axes[1].set_title("B. Pixel IoU: Kondisi Bersih vs. Basah 60%", fontsize=8.5, fontweight="bold", color="#1A2433")
    axes[1].legend(frameon=False, fontsize=7.2, loc="upper left", ncol=2)
    axes[1].grid(axis="y", linestyle="--", alpha=0.35)
    axes[1].spines["top"].set_visible(False)
    axes[1].spines["right"].set_visible(False)

    fig.suptitle("Evaluasi Pra-Penelitian PothRGBD (30 Epoch, Split Blok Waktu 70/15/15)", fontsize=9.2, fontweight="bold", color="#1A2433")
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(p_pra, dpi=300, facecolor="white")
    plt.close(fig)
    paths["pra"] = p_pra

    # ---------------- FIG ABLASI (Slide 9, 2-panel) ----------------
    p_ab = FIG_DIR / "tpl_fig_ablation_s4.png"
    ab_keys = ["M1", "M2", "M3a", "M3b", "M3c", "M4", "M4_dd"]
    ab_lbl = ["M1\nEarly", "M2\nLate", "M3a\nNo M", "M3b\nNo Sep", "M3c\nP3", "M4\nVG-SA", "M4_dd\n+DD"]

    fig, axes = plt.subplots(1, 2, figsize=(8.8, 3.45), dpi=300)
    xa = np.arange(len(ab_keys))
    vals_m = [val[k]["mask_mAP50_95"] * 100 for k in ab_keys]
    cols_a = [c_slate, c_slate, c_blue, c_blue, c_blue, c_navy, c_red]
    ba = axes[0].bar(xa, vals_m, width=0.58, color=cols_a)
    for b in ba:
        h = b.get_height()
        axes[0].text(b.get_x() + b.get_width() / 2, h + 0.25, f"{h:.1f}", ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    axes[0].set_xticks(xa)
    axes[0].set_xticklabels(ab_lbl, fontsize=6.8)
    axes[0].set_ylim(59.5, 67.2)
    axes[0].set_ylabel("Mask mAP50-95 (%)", fontsize=7.8, fontweight="bold")
    axes[0].set_title("A. Kontribusi Komponen (mAP50-95)", fontsize=8.4, fontweight="bold", color="#1A2433")
    axes[0].grid(axis="y", linestyle="--", alpha=0.35)
    axes[0].spines["top"].set_visible(False)
    axes[0].spines["right"].set_visible(False)

    # Panel B: Kurva Recall pada korupsi basah 0% -> 90%
    for k, lbl, sty, col, lw in [
        ("M0", "M0 (RGB Ref)", "--o", "#64748B", 1.5),
        ("M1", "M1 (Early)", "-s", c_orange, 1.9),
        ("M3b", "M3b (No Sep)", ":v", "#2563EB", 1.6),
        ("M4", "M4 (VG-SA)", "-^", c_navy, 2.0),
        ("M4_dd", "M4_dd (+DepthDrop)", "-*", c_red, 2.4),
    ]:
        ys = [stress[k][str(r)]["recall_px"] * 100 for r in rates]
        axes[1].plot(rates, ys, sty, color=col, lw=lw, ms=5.5 if k != "M4_dd" else 7.5, label=lbl)
    axes[1].set_xticks(rates)
    axes[1].set_xticklabels([f"{r}%" for r in rates], fontsize=7.5)
    axes[1].set_ylim(83.2, 92.5)
    axes[1].set_xlabel("Korupsi Basah (%)", fontsize=7.8, fontweight="bold")
    axes[1].set_ylabel("Pixel Recall (%)", fontsize=7.8, fontweight="bold")
    axes[1].set_title("B. Ketahanan Recall Basah (0%–90%)", fontsize=8.4, fontweight="bold", color="#1A2433")
    axes[1].legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=6.4, loc="lower left")
    axes[1].grid(True, linestyle="--", alpha=0.35)
    axes[1].spines["top"].set_visible(False)
    axes[1].spines["right"].set_visible(False)

    plt.tight_layout()
    plt.savefig(p_ab, dpi=300, facecolor="white")
    plt.close(fig)
    paths["ablation"] = p_ab

    # ---------------- FIG KOMPUTASI (Slide 10, 2 horizontal bar panels) ----------------
    p_cmp = FIG_DIR / "tpl_fig_compute_s4.png"
    ckeys = ["B1", "B2", "M0", "M1", "M2", "M4", "M4_dd"]
    clbls = [
        "B1 (YOLOv8n RGB)",
        "B2 (YOLO11n RGB)",
        "M0 (YOLO26n RGB)",
        "M1 (Early Fusion)",
        "M2 (Late Fusion)",
        "M4 (VG-SA-Gate)",
        "M4_dd (+DepthDrop)",
    ]
    ccols = ["#94A3B8", "#64748B", c_blue, "#475569", "#475569", c_navy, c_red]

    fig, axes = plt.subplots(2, 1, figsize=(8.2, 5.2), dpi=300)
    y_pos = np.arange(len(ckeys))

    params_m = [eff[k]["params_m"] for k in ckeys]
    fps_vals = [eff[k]["fps"] for k in ckeys]

    b_p = axes[0].barh(y_pos, params_m, height=0.58, color=ccols)
    axes[0].invert_yaxis()
    axes[0].set_yticks(y_pos)
    axes[0].set_yticklabels(clbls, fontsize=8.0, fontweight="bold")
    axes[0].set_xlim(0, 4.75)
    axes[0].set_title("1. Total Parameter Model (Juta Parameter — Lebih Kecil Lebih Ringan)", fontsize=9.0, fontweight="bold", color="#1B365D")
    for b, pv in zip(b_p, params_m):
        axes[0].text(pv + 0.08, b.get_y() + b.get_height() / 2, f"{pv:.2f}M", va="center", fontsize=8.0, fontweight="bold", color="#1A2433")
    axes[0].grid(axis="x", linestyle="--", alpha=0.35)
    axes[0].spines["top"].set_visible(False)
    axes[0].spines["right"].set_visible(False)

    b_f = axes[1].barh(y_pos, fps_vals, height=0.58, color=ccols)
    axes[1].invert_yaxis()
    axes[1].set_yticks(y_pos)
    axes[1].set_yticklabels(clbls, fontsize=8.0, fontweight="bold")
    axes[1].set_xlim(0, 74)
    axes[1].set_xlabel("Kecepatan Inferensi PyTorch FP32 (FPS, Batch = 1, RTX 2060 SUPER)", fontsize=8.2, fontweight="bold")
    axes[1].set_title("2. Kecepatan Inferensi & Latensi per Frame (sebelum ekspor TensorRT FP16)", fontsize=9.0, fontweight="bold", color="#1B365D")
    for b, fv in zip(b_f, fps_vals):
        ms = 1000.0 / fv
        axes[1].text(fv + 1.0, b.get_y() + b.get_height() / 2, f"{fv:.1f} FPS ({ms:.1f} ms)", va="center", fontsize=8.0, fontweight="bold", color="#1A2433")
    axes[1].grid(axis="x", linestyle="--", alpha=0.35)
    axes[1].spines["top"].set_visible(False)
    axes[1].spines["right"].set_visible(False)

    plt.tight_layout(pad=1.0)
    plt.savefig(p_cmp, dpi=300, facecolor="white")
    plt.close(fig)
    paths["compute"] = p_cmp

    return paths


# =============================================================================
# 2. UTILITAS EDITING TEMPLATE PPTX (PRESERVASI LOGO, FRAME, & DEKORASI)
# =============================================================================
def remove_shape(shape):
    el = shape._element
    el.getparent().remove(el)


def remove_shapes_by_indices(slide, indices: list[int]):
    targets = [slide.shapes[i] for i in indices]
    for sh in targets:
        remove_shape(sh)


def delete_slides_after(prs: Presentation, keep_count: int):
    sldIdLst = prs.slides._sldIdLst
    while len(sldIdLst) > keep_count:
        sldId = sldIdLst[-1]
        rId = sldId.rId
        prs.part.drop_rel(rId)
        sldIdLst.remove(sldId)


def add_textbox(slide, left, top, width, height, paragraphs,
                valign=MSO_ANCHOR.TOP, line_spacing=1.22):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)

    for idx, p_spec in enumerate(paragraphs):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = p_spec.get("align", PP_ALIGN.LEFT)
        p.line_spacing = p_spec.get("line_spacing", line_spacing)
        if p_spec.get("space_before"):
            p.space_before = Pt(p_spec["space_before"])
        if p_spec.get("space_after"):
            p.space_after = Pt(p_spec["space_after"])
        for txt, opts in p_spec["runs"]:
            r = p.add_run()
            r.text = txt
            r.font.name = opts.get("font", FONT_MAIN)
            r.font.size = Pt(opts.get("size", 20))
            r.font.bold = opts.get("bold", False)
            r.font.italic = opts.get("italic", False)
            r.font.color.rgb = opts.get("color", BODY)
    return box


def set_cell_border(cell, color_hex="334E73", width_emu="9525"):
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


def style_table(slide, left, top, width, height, col_widths, headers, rows,
                hdr_size=15.5, body_size=14.0, highlight_rows=None, center_cols=None):
    highlight_rows = set(highlight_rows or [])
    center_cols = set(center_cols or [])
    tbl_shape = slide.shapes.add_table(
        len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height)
    )
    tbl = tbl_shape.table
    for i, cw in enumerate(col_widths):
        tbl.columns[i].width = Inches(cw)

    # Header
    for c, htxt in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY_HDR
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.10)
        cell.margin_right = Inches(0.10)
        cell.margin_top = Inches(0.08)
        cell.margin_bottom = Inches(0.08)
        set_cell_border(cell, "1B365D", "12700")
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_MAIN
        r.font.size = Pt(hdr_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    # Body rows
    for r_idx, row in enumerate(rows):
        is_hl = r_idx in highlight_rows
        bg = ROW_HL if is_hl else (WHITE if r_idx % 2 == 0 else ROW_ALT)
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.10)
            cell.margin_right = Inches(0.10)
            cell.margin_top = Inches(0.07)
            cell.margin_bottom = Inches(0.07)
            set_cell_border(cell, "5C7699", "9525")
            tf = cell.text_frame
            tf.word_wrap = True
            align = PP_ALIGN.CENTER if c_idx in center_cols else PP_ALIGN.LEFT

            if isinstance(val, list):
                for li, (ltxt, lopts) in enumerate(val):
                    p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
                    p.alignment = align
                    p.line_spacing = 1.15
                    if li > 0:
                        p.space_before = Pt(3)
                    r = p.add_run()
                    r.text = ltxt
                    r.font.name = FONT_MAIN
                    r.font.size = Pt(lopts.get("size", body_size))
                    r.font.bold = lopts.get("bold", is_hl and c_idx == 0)
                    r.font.italic = lopts.get("italic", False)
                    r.font.color.rgb = lopts.get("color", NAVY_DARK if is_hl else INK)
            else:
                p = tf.paragraphs[0]
                p.alignment = align
                p.line_spacing = 1.15
                r = p.add_run()
                r.text = str(val)
                r.font.name = FONT_MAIN
                r.font.size = Pt(body_size)
                r.font.bold = is_hl or (c_idx == 0)
                r.font.color.rgb = NAVY_DARK if is_hl else INK
    return tbl_shape


def add_picture_fit(slide, img_path: Path, box_left, box_top, box_w, box_h):
    from PIL import Image
    im = Image.open(img_path)
    iw, ih = im.size
    aspect = iw / ih
    if box_w / box_h > aspect:
        h = box_h
        w = h * aspect
    else:
        w = box_w
        h = w / aspect
    left = box_left + (box_w - w) / 2
    top = box_top + (box_h - h) / 2
    return slide.shapes.add_picture(str(img_path), Inches(left), Inches(top), width=Inches(w), height=Inches(h))


# =============================================================================
# 3. BANGUN 11 SLIDE DARI TEMPLATE PENGGUNA (S.D. TERIMA KASIH)
# =============================================================================
def build():
    data = json.loads(METRICS_JSON.read_text(encoding="utf-8"))
    figs = generate_template_figures(data)

    prs = Presentation(str(TPL_PATH))
    # Sisakan tepat Slide 1–11 (sampai Slide TERIMA KASIH saja)
    delete_slides_after(prs, 11)

    # ---------------- SLIDE 1: COVER ----------------
    s1 = prs.slides[0]
    remove_shapes_by_indices(s1, [3, 8, 9])  # Hapus judul lama, caption gambar lama, gambar EUR/USD lama
    add_textbox(
        s1, 0.89, 2.05, 9.25, 4.10,
        [{
            "runs": [(
                "PENAMBAHAN SEPARATION-AND-AGGREGATION GATE PADA YOLO26-SEG "
                "UNTUK SEGMENTASI LUBANG JALAN RGB-D PADA KONDISI BAYANGAN "
                "DAN PERMUKAAN BASAH",
                {"size": 31, "bold": True, "color": TEAL_TITLE}
            )],
            "line_spacing": 1.18,
        }],
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        s1, 10.55, 3.28, 8.58, 0.45,
        [{"runs": [("Uji Ketahanan Permukaan Basah: Baseline vs. VG-SA-Gate", {"size": 19, "bold": False, "color": WHITE})],
          "align": PP_ALIGN.CENTER}],
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_picture_fit(s1, figs["cover"], 10.65, 3.88, 8.38, 3.92)

    # ---------------- SLIDE 2: LATAR BELAKANG ----------------
    s2 = prs.slides[1]
    remove_shapes_by_indices(s2, [7, 8, 10, 11, 13, 14])  # Pertahankan semua card frame & dekorasi!
    add_textbox(
        s2, 1.85, 3.28, 7.95, 1.84,
        [{"runs": [(
            "Pada kondisi bayangan tajam dan permukaan jalan basah/tergenang air, detektor RGB murni "
            "(YOLO26-seg) sering tertipu bayangan gelap (false positive) dan gagal menangkap batas lubang "
            "akibat pantulan spekular air (recall turun).",
            {"size": 19.5, "color": BODY}
        )], "line_spacing": 1.22}],
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        s2, 1.85, 6.02, 7.95, 1.84,
        [{"runs": [(
            "Sensor kedalaman stereo luar ruang (Intel RealSense) membantu melihat cekungan 3D di bayangan kering, "
            "tetapi pada genangan air menghasilkan piksel kosong (zero-depth) dan derau tepi (flying pixels) "
            "(Rossi dkk., Sensors 2025).",
            {"size": 19.5, "color": BODY}
        )], "line_spacing": 1.22}],
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        s2, 11.15, 4.15, 7.95, 2.95,
        [
            {"runs": [("Permasalahan Utama", {"size": 26, "bold": True, "color": WHITE})], "align": PP_ALIGN.CENTER},
            {"runs": [(
                "Penggabungan RGB-D secara langsung (early/late fusion) tanpa penyaringan keandalan justru "
                "membocorkan derau kedalaman ke fitur RGB, sehingga akurasinya turun di bawah model RGB saja "
                "(Davoh & Sekyerehene, 2026).",
                {"size": 21, "color": WHITE}
            )], "space_before": 18, "line_spacing": 1.30},
        ],
        valign=MSO_ANCHOR.MIDDLE,
    )

    # ---------------- SLIDE 3: RUMUSAN MASALAH & TUJUAN PENELITIAN ----------------
    s3 = prs.slides[2]
    remove_shapes_by_indices(s3, [7, 8, 9, 10])  # Pertahankan heading RUMUSAN MASALAH & TUJUAN PENELITIAN!
    add_textbox(
        s3, 1.25, 3.65, 8.05, 5.80,
        [
            {"runs": [(
                "1. Bagaimana mengintegrasikan Validity-Guided Separation-and-Aggregation Gate (VG-SA-Gate) "
                "pada level fitur P3–P5 YOLO26-seg agar tahan terhadap bayangan tajam dan derau permukaan basah?",
                {"size": 22, "color": BODY}
            )], "line_spacing": 1.28},
            {"runs": [(
                "2. Seberapa besar peningkatan akurasi (Mask mAP50-95, Pixel IoU, Recall) dan ketahanan korupsi basah "
                "dibanding baseline RGB-only (YOLOv8n, YOLO11n, YOLO26n) serta Early/Late Fusion, dan bagaimana efisiensi komputasinya?",
                {"size": 22, "color": BODY}
            )], "space_before": 28, "line_spacing": 1.28},
        ],
    )
    add_textbox(
        s3, 10.75, 3.65, 8.05, 5.80,
        [
            {"runs": [(
                "1. Merancang dan mengimplementasikan arsitektur dual-branch YOLO26-seg + VG-SA-Gate (P3–P5) "
                "berbantuan Depth Validity Mask serta augmentasi Random Depth-Dropout.",
                {"size": 22, "color": BODY}
            )], "line_spacing": 1.28},
            {"runs": [(
                "2. Menganalisis peningkatan akurasi dan kontribusi tiap komponen melalui studi ablasi 10 model, "
                "uji signifikansi statistik (Wilcoxon), serta evaluasi efisiensi parameter dan kecepatan inferensi (FPS).",
                {"size": 22, "color": BODY}
            )], "space_before": 28, "line_spacing": 1.28},
        ],
    )

    # ---------------- SLIDE 4: STATE OF THE ART (1/2) ----------------
    s4 = prs.slides[3]
    remove_shapes_by_indices(s4, [8])  # Hapus tabel lama, pertahankan header & dekorasi
    sota1_rows = [
        [
            [("Davoh & Sekyerehene (2026)", {"bold": True}), ("Zenodo Preprint (Baseline S4)", {"italic": True, "size": 12.5}),
             ('Judul: "Does Depth Improve Pothole Instance Segmentation?"', {"size": 12.0})],
            "PothRGBD: 993 pasang citra RGB + Depth RealSense D415 (split 80/10/10).",
            "Perbandingan YOLOv8n-seg RGB-only vs. Early Fusion (4-ch) & Late Fusion.",
            "RGB-only (66,8% mAP50-95) unggul +1,4 poin di atas Early Fusion (65,4%) dan Late Fusion (64,2%).",
            "Masih pada pendahulu YOLOv8n-seg tanpa gerbang penyaring derau kedalaman; belum uji kondisi basah/bayangan.",
        ],
        [
            [("Rossi dkk. (2025)", {"bold": True}), ("Sensors (MDPI — Scopus Q1/Q2)", {"italic": True, "size": 12.5}),
             ('Judul: "Outdoor Characterization and Geometry-Aware Error Modelling of an RGB-D Stereo Camera"', {"size": 12.0})],
            "Pengujian luar ruang kamera stereo RGB-D RealSense jarak 4–16 m.",
            "Karakterisasi & pemodelan galat kedalaman berbasis geometri, jarak, sudut, & cahaya.",
            "Galat kedalaman stereo luar ruang membesar signifikan menurut pencahayaan dan sudut permukaan.",
            "Landasan fisik perlunya Depth Validity Mask, tetapi belum merancang model segmentasi lubang jalan.",
        ],
        [
            [("Chen dkk. (2020)", {"bold": True}), ("ECCV 2020 (CORE A* — SA-Gate)", {"italic": True, "size": 12.5}),
             ('Judul: "Bi-directional Cross-Modality Feature Propagation with Separation-and-Aggregation Gate"', {"size": 12.0})],
            "Benchmark RGB-D indoor (NYUDv2 & SUN-RGBD).",
            "SA-Gate: Feature Separation (rekalibrasi kanal silang) + Spatial Aggregation.",
            "Berhasil menyaring derau kedalaman secara adaptif sebelum fusi sehingga mIoU meningkat.",
            "Dirancang untuk segmentasi semantik indoor (ResNet/DeepLab), belum diadaptasi ke YOLO26-seg (P3–P5) & tanpa M_valid outdoor.",
        ],
        [
            [("Alghamdi & Qasim (2026); Zhong dkk. (2025); Hu & Assaad (2026)", {"bold": True}),
             ("Sensors; Sci. Rep. (Q1); AutCon (Q1)", {"italic": True, "size": 12.5})],
            "Dataset lubang RGB, proyeksi point cloud 3D, & robot inspeksi jalan RGB-D.",
            "PotholeBAF-Net (RGB), YOLOv8 + elevasi 3D pasca-deteksi, & atensi EMA edge.",
            "Kegagalan RGB didominasi turunnya recall di bayangan; informasi 3D menekan false positive datar.",
            "Integrasi 3D masih pasca-deteksi atau memakai atensi EMA umum tanpa validity gating piksel air (zero-depth).",
        ],
    ]
    style_table(
        s4, 0.84, 1.50, 18.30, 8.65,
        [4.15, 3.10, 3.65, 3.70, 3.70],
        ["Penulis & Jurnal", "Data Uji Asli", "Metode Utama", "Temuan Utama", "Celah / Kekurangan"],
        sota1_rows, hdr_size=15.0, body_size=13.0,
    )

    # ---------------- SLIDE 5: STATE OF THE ART (2/2) ----------------
    s5 = prs.slides[4]
    remove_shapes_by_indices(s5, [5])  # Hapus tabel lama
    sota2_rows = [
        [
            [("Fan dkk. (2021) & Zhang dkk. (2023)", {"bold": True}), ("IEEE TIP (Q1) & IEEE T-ITS (Q1)", {"italic": True, "size": 12.5}),
             ("Pothole-600 & CMX Transformer", {"size": 12.2})],
            "Lubang jalan stereo ZED & adegan jalan RGB-X.",
            "Backbone CNN / Dual Vision Transformer.",
            "Disparitas ZED / rektifikasi fitur CM-FRM.",
            "Graph Attention / Cross-Attention berat.",
            "Disparitas membedakan bayangan, tetapi Transformer ganda berat untuk edge & belum tangani zero-depth air.",
        ],
        [
            [("Davoh & Sekyerehene (2026)", {"bold": True}), ("Zenodo Preprint (Baseline RGB-D)", {"italic": True, "size": 12.5}),
             ("YOLOv8n-seg Early & Late Fusion", {"size": 12.2})],
            "PothRGBD (RealSense D415, 993 pasang).",
            "YOLOv8n-seg (3-ch).",
            "Depth mentah tanpa masker validitas.",
            "Early 4-ch (tumpuk awal) / Late score avg.",
            "Fusi sederhana kalah -1,4 poin dari RGB-only; derau kedalaman langsung mencemari fitur warna.",
        ],
        [
            [("Usulan Tesis S4 (2026)", {"bold": True, "color": NAVY_DARK}), ("YOLO26-seg + VG-SA-Gate", {"bold": True, "size": 13.0, "color": TEAL_TITLE})],
            "PothRGBD + Stress Test Basah & rencana primer Makassar (D435i).",
            "Backbone YOLO26-seg utuh (NMS-free).",
            "DepthEncoder GroupNorm + M_valid + Random Depth-Dropout.",
            "VG-SA-Gate multi-skala pada P3–P5 + residual RGB.",
            "Menyatukan kecepatan NMS-free YOLO26-seg dengan fusi selektif tahan bayangan & genangan air.",
        ],
    ]
    style_table(
        s5, 0.85, 2.35, 18.25, 6.20,
        [3.65, 2.85, 2.65, 2.95, 2.85, 3.30],
        ["Model & Rujukan", "Data & Fokus", "Olah RGB", "Olah Depth", "Cara Gabung", "Hasil & Celah"],
        sota2_rows, hdr_size=15.0, body_size=13.2, highlight_rows={2},
    )

    # ---------------- SLIDE 6: GAP PENELITIAN ----------------
    s6 = prs.slides[5]
    remove_shapes_by_indices(s6, [7, 8])  # Pertahankan kotak Navy besar [6] & judul GAP PENELITIAN
    add_textbox(
        s6, 2.35, 4.35, 15.30, 3.55,
        [{
            "runs": [(
                "Penelitian ini mengisi celah SOTA dengan mengintegrasikan Validity-Guided "
                "Separation-and-Aggregation Gate (VG-SA-Gate) pada level fitur P3–P5 arsitektur "
                "dual-branch YOLO26-seg (NMS-free), dipandu Depth Validity Mask serta augmentasi "
                "Random Depth-Dropout, untuk mengatasi kegagalan fusi RGB-D naif pada kondisi "
                "bayangan tajam dan permukaan basah secara efisien.",
                {"size": 25, "color": WHITE}
            )],
            "align": PP_ALIGN.CENTER,
            "line_spacing": 1.32,
        }],
        valign=MSO_ANCHOR.MIDDLE,
    )

    # ---------------- SLIDE 7: ARSITEKTUR MODEL ----------------
    s7 = prs.slides[6]
    remove_shapes_by_indices(s7, [6])  # Hapus gambar arsitektur EUR/USD lama
    add_picture_fit(s7, figs["arch"], 1.35, 1.48, 17.30, 9.25)

    # ---------------- SLIDE 8: HASIL PRA-PENELITIAN ----------------
    s8 = prs.slides[7]
    remove_shapes_by_indices(s8, [5, 6, 7, 8, 9, 10])  # Pertahankan logo, judul, corner kanan bawah

    val = data["val_metrics_test"]
    pix = data["pixel_summary_test"]
    st_r = data["stress_test"]
    eff = data["efficiency"]

    def pct(v):
        return f"{v * 100:.1f}%".replace(".", ",")

    pra_rows = [
        ["B1", "YOLOv8n-seg (RGB-Only)", pct(val["B1"]["mask_mAP50_95"]), pct(pix["B1"]["all"]["iou"]), pct(st_r["B1"]["60"]["iou"])],
        ["B2", "YOLO11n-seg (RGB-Only)", pct(val["B2"]["mask_mAP50_95"]), pct(pix["B2"]["all"]["iou"]), pct(st_r["B2"]["60"]["iou"])],
        ["M0", "YOLO26n-seg (RGB-Only)", pct(val["M0"]["mask_mAP50_95"]), pct(pix["M0"]["all"]["iou"]), pct(st_r["M0"]["60"]["iou"])],
        ["M1", "Baseline Early Fusion (4-ch)", pct(val["M1"]["mask_mAP50_95"]), pct(pix["M1"]["all"]["iou"]), pct(st_r["M1"]["60"]["iou"])],
        ["M4", "Usulan VG-SA-Gate (P3–P5)", pct(val["M4"]["mask_mAP50_95"]), pct(pix["M4"]["all"]["iou"]), pct(st_r["M4"]["60"]["iou"])],
        ["M4_dd", "VG-SA-Gate + DepthDrop", pct(val["M4_dd"]["mask_mAP50_95"]), pct(pix["M4_dd"]["all"]["iou"]), pct(st_r["M4_dd"]["60"]["iou"])],
    ]
    style_table(
        s8, 0.90, 1.95, 8.95, 5.05,
        [1.15, 3.65, 1.40, 1.35, 1.40],
        ["Kode", "Model Inti", "mAP50-95", "Pixel IoU", "Basah 60%"],
        pra_rows, hdr_size=14.5, body_size=13.5, highlight_rows={4, 5}, center_cols={0, 2, 3, 4},
    )
    add_textbox(
        s8, 0.90, 7.25, 8.95, 2.20,
        [{"runs": [(
            "Dataset PothRGBD (977 pasang valid) dibagi bebas kebocoran blok waktu: 70% data latih (684), "
            "15% validasi (146), dan 15% data uji (147), dilatih seragam 30 epoch pada GPU RTX 2060 SUPER.",
            {"size": 17.5, "color": BODY}
        )], "line_spacing": 1.28}],
    )
    add_picture_fit(s8, figs["pra"], 10.15, 1.95, 9.10, 4.15)
    add_textbox(
        s8, 10.15, 6.35, 9.10, 3.10,
        [{"runs": [(
            "Hasil pra-penelitian mengonfirmasi Davoh (2026): Early Fusion (M1) turun di bawah RGB-Only (M0) "
            "dan anjlok ke 76,9% IoU saat 60% basah. Model M4 meraih skor bersih tertinggi (64,7% mAP50-95; "
            "81,7% IoU; 91,2% Recall), sedangkan M4_dd stabil 0% degradasi di kondisi basah dan tertinggi di "
            "subset bayangan (85,3% IoU).",
            {"size": 17.5, "color": BODY}
        )], "line_spacing": 1.28}],
    )

    # ---------------- SLIDE 9: STUDI ABLASI MODEL ----------------
    s9 = prs.slides[8]
    remove_shapes_by_indices(s9, [5, 7, 8, 9])  # Pertahankan logo, judul, white card kanan [6]
    add_textbox(
        s9, 6.92, 1.02, 12.15, 0.38,
        [{"runs": [("Kontribusi Komponen & Random Depth-Dropout pada PothRGBD (147 Citra Uji)", {"size": 16.5, "color": MUTED})],
          "align": PP_ALIGN.RIGHT}],
    )
    ab_rows = [
        ["M1", "Early Fusion 4-ch (Tanpa Gate)", pct(val["M1"]["mask_mAP50_95"]), pct(st_r["M1"]["0"]["iou"]), pct(st_r["M1"]["90"]["recall_px"])],
        ["M2", "Dual-Branch Late Fusion (P3–P5)", pct(val["M2"]["mask_mAP50_95"]), pct(st_r["M2"]["0"]["iou"]), pct(st_r["M2"]["90"]["recall_px"])],
        ["M3a", "SA-Gate P3–P5 (Tanpa M_valid)", pct(val["M3a"]["mask_mAP50_95"]), pct(st_r["M3a"]["0"]["iou"]), pct(st_r["M3a"]["90"]["recall_px"])],
        ["M3b", "VG-SA-Gate (Tanpa Separation)", pct(val["M3b"]["mask_mAP50_95"]), pct(st_r["M3b"]["0"]["iou"]), pct(st_r["M3b"]["90"]["recall_px"])],
        ["M3c", "VG-SA-Gate (1 Skala P3 Saja)", pct(val["M3c"]["mask_mAP50_95"]), pct(st_r["M3c"]["0"]["iou"]), pct(st_r["M3c"]["90"]["recall_px"])],
        ["M4", "VG-SA-Gate Penuh (P3–P5)", pct(val["M4"]["mask_mAP50_95"]), pct(st_r["M4"]["0"]["iou"]), pct(st_r["M4"]["90"]["recall_px"])],
        ["M4_dd", "VG-SA-Gate + Random DepthDrop", pct(val["M4_dd"]["mask_mAP50_95"]), pct(st_r["M4_dd"]["0"]["iou"]), pct(st_r["M4_dd"]["90"]["recall_px"])],
    ]
    style_table(
        s9, 0.83, 1.65, 9.40, 4.45,
        [1.10, 4.10, 1.40, 1.40, 1.40],
        ["Kode", "Konfigurasi Komponen", "mAP50-95", "IoU 0%", "Rec 90%"],
        ab_rows, hdr_size=14.0, body_size=13.0, highlight_rows={5, 6}, center_cols={0, 2, 3, 4},
    )
    add_picture_fit(s9, figs["ablation"], 10.75, 1.85, 8.50, 3.98)

    # Kotak Navy bawah (seragam gaya Slide 9 template)
    box_ab = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(3.25), Inches(6.55), Inches(13.50), Inches(3.45))
    box_ab.adjustments[0] = 0.08
    box_ab.fill.solid()
    box_ab.fill.fore_color.rgb = NAVY_DARK
    box_ab.line.fill.background()
    add_textbox(
        s9, 3.65, 6.72, 12.70, 3.12,
        [
            {"runs": [("TEMUAN UTAMA ABLASI PRA-PENELITIAN", {"size": 21, "bold": True, "color": WHITE})], "align": PP_ALIGN.CENTER},
            {"runs": [(
                "• Menghapus Separation (M3b: -1,7%), M_valid (M3a: -1,2%), atau hanya memakai 1 skala P3 "
                "(M3c: -2,3%) semuanya menurunkan Mask mAP50-95 dibanding M4 penuh (64,7%).",
                {"size": 17.5, "color": WHITE}
            )], "space_before": 14, "line_spacing": 1.25},
            {"runs": [(
                "• Augmentasi Random Depth-Dropout (M4_dd) menghilangkan degradasi basah (0% drop hingga 90% "
                "korupsi; Wilcoxon Recall vs M4 p = 0,013 & vs M1 p = 1,4e-13) serta meraih IoU tertinggi di bayangan (85,3%).",
                {"size": 17.5, "color": WHITE}
            )], "space_before": 10, "line_spacing": 1.25},
        ],
        valign=MSO_ANCHOR.MIDDLE,
    )

    # ---------------- SLIDE 10: WAKTU KOMPUTASI ----------------
    s10 = prs.slides[9]
    remove_shapes_by_indices(s10, [5, 7, 8])  # Pertahankan logo, judul, white card kanan [6], corner kiri bawah [9]
    add_textbox(
        s10, 10.50, 1.02, 8.60, 0.38,
        [{"runs": [("Pra-Penelitian PothRGBD — Efisiensi GPU RTX 2060 SUPER", {"size": 16.5, "color": MUTED})],
          "align": PP_ALIGN.RIGHT}],
    )
    cmp_rows = []
    for k, name in [
        ("B1", "B1 (YOLOv8n-seg RGB)"),
        ("B2", "B2 (YOLO11n-seg RGB)"),
        ("M0", "M0 (YOLO26n-seg RGB)"),
        ("M1", "M1 (Early Fusion 4-ch)"),
        ("M2", "M2 (Late Fusion P3–P5)"),
        ("M4", "M4 (VG-SA-Gate P3–P5)"),
        ("M4_dd", "M4_dd (+ DepthDrop)"),
    ]:
        e = eff[k]
        ms = 1000.0 / e["fps"]
        cmp_rows.append([
            name,
            f"{e['params_m']:.2f}M".replace(".", ","),
            f"{e['iou_per_mparams']:.2f}".replace(".", ","),
            f"{e['fps']:.1f}".replace(".", ","),
            f"{ms:.1f} ms".replace(".", ","),
        ])
    style_table(
        s10, 0.71, 1.95, 9.65, 5.20,
        [3.55, 1.50, 1.65, 1.45, 1.50],
        ["Model Terlatih", "Param Total", "IoU/MParam", "FPS (B=1)", "Latensi"],
        cmp_rows, hdr_size=14.5, body_size=13.5, highlight_rows={5, 6}, center_cols={1, 2, 3, 4},
    )
    add_textbox(
        s10, 0.71, 7.45, 9.65, 2.00,
        [{"runs": [(
            "Catatan Efisiensi: Model usulan (M4 & M4_dd) hanya menambah +0,62M parameter dibanding M0 "
            "(3,70M vs 3,08M), lebih ringan dari Late Fusion M2 (3,80M), dan sudah berjalan 24,5–25,6 FPS "
            "pada PyTorch FP32 mentah (belum diakselerasi TensorRT FP16 di perangkat edge).",
            {"size": 16.5, "color": BODY}
        )], "line_spacing": 1.25}],
    )
    add_picture_fit(s10, figs["compute"], 11.00, 2.08, 8.25, 5.65)

    # ---------------- SLIDE 11: TERIMA KASIH (100% ASLI TEMPLATE) ----------------
    # Tidak disentuh — sudah persis template!

    prs.save(str(OUT_PPTX))
    print(f"SUKSES: {OUT_PPTX} ({len(prs.slides)} slide)")


if __name__ == "__main__":
    build()
