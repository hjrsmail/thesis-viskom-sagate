"""Visualisasi hasil uji M0/M1/M4 tanpa korupsi depth. Jalankan dari root proyek."""

import argparse
import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

import cv2
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import LinearSegmentedColormap, ListedColormap, to_rgb
from matplotlib.lines import Line2D

from evaluate_target_s4 import MANIFEST, OUT, ROOT, RUNS, load_conditions, load_model, predict_test_frame
from prepare_pothrgbd import D_MAX_MM, D_MIN_MM


FIGURES = ROOT / "02_HASIL_PENELITIAN_FINAL/figures/m4_target"
REFERENCE = ("20250305_121509", "20250305_111604", "20250227_174815")
LABELS = {"dry_lit": "Kering-terang", "shadow": "Bayangan tajam", "wet": "Basah/genangan",
          "shadow_wet": "Bayangan + basah", "uncertain": "Tidak pasti"}
COLORS = {"M0": "#356988", "M1": "#AE581B", "M4": "#88284D"}
MODEL_NAMES = {"M0": "RGB-only", "M1": "Early fusion", "M4": "VG-SA-Gate"}
INK, MUTED, GRID = "#1C292C", "#526066", "#D5DDE0"


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def source_data(metrics, manifest):
    report = json.loads((metrics / "evaluation.json").read_text(encoding="utf-8"))
    if report["test_depth_corruption"] or hashlib.sha256(manifest.read_bytes()).hexdigest() != report["manifest_sha256"]:
        raise ValueError("Evaluasi bukan depth asli atau hash manifest berbeda")
    pairs = {row["key"]: row for row in csv_rows(metrics / "pairs.csv") if row["split"] == "test"}
    labels = load_conditions(manifest, pairs)
    rows = csv_rows(metrics / "per_image.csv")
    scores = {(row["key"], row["model"]): row for row in rows}
    if (len(rows) != len(scores) or set(scores) != {(key, model) for key in labels for model in RUNS} or
            any(row["condition"] != labels[row["key"]] for row in rows) or
            report["conditions"]["all"]["n"] != len(labels)):
        raise ValueError("ID, model, atau strata tidak sama antara hasil per foto dan manifest")
    return report, pairs, labels, scores


def collect_frames(keys, report, scores):
    import torch

    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    frames = {key: {} for key in keys}
    for name in RUNS:
        expected = report["checkpoints"][name]
        model, info = load_model(name, ROOT / expected["path"], device)
        if info["sha256"] != expected["sha256"]:
            raise ValueError(f"Checkpoint {name} berubah sejak evaluasi")
        for key, frame in frames.items():
            image, truth, pred = predict_test_frame(model, name, key, device)
            counts = (int(truth.sum()), int(pred.sum()), int((truth & pred).sum()))
            row = scores[key, name]
            if counts != tuple(int(row[field]) for field in ("gt_px", "pred_px", "inter_px")):
                raise ValueError(f"Mask {name}/{key} tidak mereproduksi evaluasi")
            frame[name] = pred
            if name == "M0":
                frame.update(rgb=image, truth=truth)
            elif not np.array_equal(image[:, :, :3], frame["rgb"]) or not np.array_equal(truth, frame["truth"]):
                raise ValueError(f"Input RGB atau ground truth berbeda untuk {key}")
            if name == "M4":
                gate_rgb, gate_depth, _ = model.gate_p3.last_weights
                if not torch.allclose(gate_depth + gate_rgb, torch.ones_like(gate_depth), atol=1e-6):
                    raise ValueError(f"Bobot gate P3 tidak ternormalisasi untuk {key}")
                frame.update(depth=image[:, :, 3], gate=gate_depth[0, 0].detach().cpu().numpy().copy())
        del model
    return frames


def header(fig, number, category, title, subtitle):
    height = fig.get_figheight()
    fig.text(0.032, 1 - 0.22 / height, f"POTHRGBD   /   {category}", fontsize=9, weight="bold", color=COLORS["M4"], va="top")
    fig.text(0.968, 1 - 0.22 / height, f"GAMBAR {number:02d}", ha="right", va="top", fontsize=9, color=MUTED)
    fig.text(0.032, 1 - 0.47 / height, title, fontsize=20, weight="bold", color=INK, va="top")
    fig.text(0.032, 1 - 0.88 / height, subtitle, fontsize=10, color=MUTED, va="top")


def percent(value, digits=1):
    return f"{100 * value:.{digits}f}".replace(".", ",") + "%"


def mask_overlay(rgb, mask, colour):
    result = np.ascontiguousarray(rgb.copy())
    tint = np.rint(255 * np.array(to_rgb(colour))).astype(np.uint8)
    inside = mask != 0
    result[inside] = 0.60 * result[inside] + 0.40 * tint
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(result, contours, -1, tuple(map(int, tint)), 3, cv2.LINE_AA)
    return result


def qualitative(number, keys, frames, labels, pairs, scores, title, subtitle):
    height = 2.04 * len(keys) + 2.50
    fig = plt.figure(figsize=(17.8, height), facecolor="white")
    header(fig, number, "UJI KUALITATIF", title, subtitle)
    grid = fig.add_gridspec(len(keys), 8, left=0.032, right=0.983, bottom=0.99 / height,
                            top=1 - 1.47 / height, width_ratios=(0.86, 1, 1, 1, 1, 1, 1, 1), wspace=0.075, hspace=0.23)
    depth_palette = ListedColormap(plt.get_cmap("inferno")(np.linspace(0.18, 0.98, 256)))
    depth_palette.set_bad("black")
    depth_min, depth_max = D_MIN_MM / 1000, D_MAX_MM / 1000
    names = ("Input RGB", "Depth", "Ground truth", "M0  /  RGB-only", "M1  /  Early fusion", "M4  /  VG-SA-Gate", r"Gate depth $A_D$ (P3)")
    for index, key in enumerate(keys):
        frame = frames[key]
        label = fig.add_subplot(grid[index, 0])
        label.set_axis_off()
        label.text(0, 0.68, f"FOTO {index + 1:02d}", color=MUTED, fontsize=8, weight="bold")
        label.text(0, 0.50, LABELS[labels[key]], color=INK, fontsize=10.5, weight="bold")
        label.text(0, 0.36, key, color=MUTED, fontsize=8, family="DejaVu Sans Mono")
        encoded = frame["depth"]
        depth = np.ma.masked_where(encoded == 0, depth_min + (encoded.astype(float) - 1) * (depth_max - depth_min) / 254)
        gate = frame["gate"]
        height_px, width_px = encoded.shape
        gate_display = cv2.resize(gate, (width_px, height_px), interpolation=cv2.INTER_LINEAR)
        panels = (frame["rgb"], depth, mask_overlay(frame["rgb"], frame["truth"], "#168253"),
                  *(mask_overlay(frame["rgb"], frame[name], COLORS[name]) for name in RUNS), gate_display)
        for column, panel in enumerate(panels):
            axis = fig.add_subplot(grid[index, column + 1])
            axis.set(xticks=[], yticks=[])
            if column == 1:
                depth_artist = axis.imshow(panel, cmap=depth_palette, vmin=depth_min, vmax=depth_max, interpolation="nearest")
                axis.set_xlabel("Nol mentah: " + percent(float(pairs[key]["zero_pct"]) / 100), color=MUTED, fontsize=8.5)
            elif column == 6:
                gate_artist = axis.imshow(panel, cmap="magma", vmin=0, vmax=1, interpolation="nearest")
                axis.set_xlabel("Rerata " + r"$A_D$: " + f"{gate.mean():.2f}".replace(".", ","), color=MUTED, fontsize=8.5)
            else:
                axis.imshow(panel)
                if 3 <= column <= 5:
                    model_name = list(RUNS)[column - 3]
                    axis.set_xlabel("IoU " + percent(float(scores[key, model_name]["iou"])), fontsize=9,
                                    weight="bold", color=COLORS[model_name])
            for spine in axis.spines.values():
                spine.set(color=GRID, linewidth=0.65)
            if not index:
                axis.set_title(names[column], fontsize=10.1, weight="bold", color=INK, pad=6)
    fig.text(0.032, 0.51 / height, "Hitam pada depth = nol atau di luar rentang sensor yang dipakai (0,2-3,0 m).", fontsize=9, color=INK)
    fig.text(0.032, 0.28 / height, "IoU mask per foto; ambang prediksi 0,25. Gate adalah bobot fusi, bukan probabilitas lubang.", fontsize=8.5, color=MUTED)
    for left, artist, legend, ticks, ticklabels in (
            (0.60, depth_artist, "Depth input (m)", [depth_min, 1, 2, depth_max], ["0,2", "1", "2", "3"]),
            (0.82, gate_artist, r"Bobot depth $A_D$", [0, 0.5, 1], ["0", "0,5", "1"])):
        bar_axis = fig.add_axes((left, 0.42 / height, 0.14, 0.095 / height))
        bar = fig.colorbar(artist, cax=bar_axis, orientation="horizontal", ticks=ticks)
        bar.set_ticklabels(ticklabels)
        bar.outline.set_visible(False)
        bar_axis.tick_params(labelsize=8, length=2, colors=MUTED, pad=2)
        bar_axis.set_title(legend, fontsize=8.5, color=INK, loc="left", pad=3)
    return fig


def chart_axes(axis, grid_axis="y"):
    axis.set_axisbelow(True)
    axis.grid(axis=grid_axis, color=GRID, linewidth=0.7)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.spines["bottom"].set_color(GRID)
    axis.tick_params(length=0, pad=6, labelcolor=MUTED, labelsize=9.5)


def legend(fig, handles):
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.032, 1 - 1.13 / fig.get_figheight()),
               ncols=len(handles), frameon=False, borderaxespad=0, columnspacing=2, fontsize=9.5, labelcolor=INK)


def overall_chart(report):
    block = report["conditions"]["all"]
    metrics = {"iou": "IoU\npiksel", "dice": "Dice", "recall_px": "Recall\npiksel", "bf1": "Boundary F1\n(3 piksel)",
               "mask_mAP50": "Mask\nmAP50", "mask_mAP50_95": "Mask\nmAP50-95", "mask_R": "Recall\ninstance"}
    fig, axis = plt.subplots(figsize=(14.2, 6.0), facecolor="white")
    header(fig, 3, "SPLIT TEST", "Kinerja segmentasi pada seluruh foto uji",
           f"{block['n']} foto, {block['instances']} instance lubang. M0 memakai RGB; M1 dan M4 memakai RGB dan depth asli.")
    fig.subplots_adjust(left=0.065, right=0.985, top=0.70, bottom=0.185)
    positions = np.arange(len(metrics))
    handles = []
    for index, name in enumerate(RUNS):
        values = [100 * block["models"][name][field] for field in metrics]
        bars = axis.bar(positions + (index - 1) * 0.255, values, width=0.235, color=COLORS[name],
                        label=f"{name}  {MODEL_NAMES[name]}")
        axis.bar_label(bars, labels=[f"{value:.2f}".replace(".", ",") for value in values],
                       padding=3, fontsize=8, weight="bold", color=COLORS[name])
        handles.append(bars)
    axis.axvline(3.5, color=GRID, linewidth=1.1, linestyle="--")
    axis.set(xticks=positions, xticklabels=list(metrics.values()), ylim=(0, 106), yticks=range(0, 101, 20), ylabel="Skor (%)")
    chart_axes(axis)
    legend(fig, handles)
    fig.text(0.032, 0.045, "Di kiri garis: rata-rata mask gabungan per foto. Di kanan: validasi mask per instance. Nilai lebih tinggi lebih baik.",
             fontsize=9.5, color=MUTED)
    return fig


def condition_chart(report):
    groups = list(LABELS)
    summaries = report["conditions"]
    fields = {"iou": "IoU piksel", "recall_px": "Recall piksel", "mask_mAP50_95": "Mask mAP50-95"}
    scale = LinearSegmentedColormap.from_list("score", ["#F6F7F1", "#C7E4DA", "#74B9A5", "#2C8272", "#104D49"])
    fig, axes = plt.subplots(1, len(fields), figsize=(13.6, 6.55), facecolor="white")
    header(fig, 4, "SPLIT TEST", "Kinerja menurut kondisi jalan yang terlihat",
           "Label berasal dari tinjauan RGB. Kolom: M0 RGB-only, M1 early fusion dan M4 VG-SA-Gate tanpa depth-dropout.")
    fig.subplots_adjust(left=0.205, right=0.976, top=0.685, bottom=0.21, wspace=0.135)
    for index, (axis, (field, title)) in enumerate(zip(axes, fields.items())):
        values = 100 * np.array([[summaries[group]["models"][name][field] for name in RUNS] for group in groups], dtype=float)
        image = axis.imshow(values, vmin=0, vmax=100, cmap=scale, aspect="auto", interpolation="nearest")
        axis.set_title(title, fontsize=13, weight="bold", color=INK, pad=13)
        axis.set_xticks(np.arange(len(RUNS)), list(RUNS), color=INK, weight="bold")
        axis.set_yticks(np.arange(len(groups)), [f"{LABELS[group]}  (n={summaries[group]['n']})" for group in groups])
        axis.tick_params(axis="y", labelleft=index == 0, labelsize=10, labelcolor=INK, pad=8)
        axis.tick_params(axis="both", length=0)
        axis.tick_params(axis="x", labelsize=10, top=True, labeltop=True, bottom=False, labelbottom=False, pad=5)
        for name, tick in zip(RUNS, axis.get_xticklabels()):
            tick.set_color(COLORS[name])
        axis.set_xticks(np.arange(len(RUNS) + 1) - 0.5, minor=True)
        axis.set_yticks(np.arange(len(groups) + 1) - 0.5, minor=True)
        axis.grid(which="minor", color="white", linewidth=2)
        axis.tick_params(which="minor", length=0)
        axis.spines[:].set_visible(False)
        for (row, column), value in np.ndenumerate(values):
            colour = "white" if np.dot(scale(value / 100)[:3], [0.2126, 0.7152, 0.0722]) < 0.51 else INK
            axis.text(column, row, f"{value:.2f}".replace(".", ",") if np.isfinite(value) else "n/a",
                      ha="center", va="center", fontsize=12, weight="bold", color=colour)
    bar = fig.colorbar(image, cax=fig.add_axes((0.752, 0.099, 0.21, 0.019)), orientation="horizontal", ticks=[0, 25, 50, 75, 100])
    bar.ax.set_title("Skor (%)", loc="left", fontsize=8.5, color=MUTED, pad=3)
    bar.ax.tick_params(labelsize=8, length=2, colors=MUTED)
    bar.outline.set_visible(False)
    fig.text(0.032, 0.105, "n adalah jumlah foto, bukan jumlah ruas atau lubang independen.", fontsize=9.5, color=INK)
    fig.text(0.032, 0.061, "Strata bayangan dan kombinasi terlalu kecil untuk menyimpulkan keunggulan model.", fontsize=9.5, color=MUTED)
    return fig


def wet_chart(labels, scores, report):
    keys = sorted(key for key, group in labels.items() if group == "wet")
    if not keys:
        raise ValueError("Tidak ada foto dengan label basah/genangan untuk plot berpasangan")
    fields = {"iou": "Selisih IoU piksel", "recall_px": "Selisih recall piksel"}
    differences = {(field, base): np.array([100 * (float(scores[key, "M4"][field]) - float(scores[key, base][field]))
                                            for key in keys]) for field in fields for base in ("M0", "M1")}
    limit = max(10, 10 * np.ceil(max(np.max(np.abs(values)) for values in differences.values()) / 10))
    fig, axes = plt.subplots(1, 2, sharey=True, figsize=(13, 8.6), facecolor="white")
    header(fig, 5, "FOTO BERPASANGAN", "Di foto basah mana M4 membantu?",
           f"{len(keys)} foto basah/genangan, diurutkan menurut waktu. Di kiri nol M4 lebih rendah; di kanan nol M4 lebih tinggi.")
    fig.subplots_adjust(left=0.16, right=0.965, top=0.775, bottom=0.14, wspace=0.14)
    shapes = {"M0": "o", "M1": "D"}
    positions = np.arange(len(keys))
    sessions = sorted({key[:8] for key in keys})
    handles = [Line2D([], [], linestyle="none", color=COLORS[base], marker=shape, label=f"M4 dikurangi {base} ({MODEL_NAMES[base]})")
               for base, shape in shapes.items()]
    legend(fig, handles)
    for index, (axis, (field, title)) in enumerate(zip(axes, fields.items())):
        for session_index, session in enumerate(sessions):
            group = [pos for pos, key in enumerate(keys) if key.startswith(session)]
            if not session_index % 2:
                axis.axhspan(group[0] - 0.5, group[-1] + 0.5, color="#F1F6F5", linewidth=0, zorder=-2)
        axis.axvline(0, color=INK, linewidth=1.1)
        for sign, (base, shape) in zip((-1, 1), shapes.items()):
            values = differences[field, base]
            y_pos = positions + sign * 0.14
            axis.hlines(y_pos, 0, values, color=COLORS[base], alpha=0.65, linewidth=1.2)
            axis.scatter(values, y_pos, color=COLORS[base], marker=shape, s=24, zorder=3)
        axis.set_title(title, fontsize=13, weight="bold", color=INK, pad=11, loc="left")
        axis.set(xlim=(-limit, limit), ylim=(len(keys) - 0.5, -0.5), xlabel="Poin persentase")
        axis.set_yticks(positions, [datetime.strptime(key, "%Y%m%d_%H%M%S").strftime("%d/%m  %H:%M:%S") for key in keys])
        chart_axes(axis, "x")
        axis.tick_params(axis="y", labelleft=index == 0, labelsize=8.3)
        for tick in axis.get_yticklabels():
            tick.set_family("DejaVu Sans Mono")
        means = []
        for base in shapes:
            mean = differences[field, base].mean()
            if not np.isclose(mean / 100, report["conditions"]["wet"]["paired"][f"M4_minus_{base}"][field]):
                raise ValueError(f"Rerata selisih basah berbeda untuk {field}/{base}")
            means.append(f"vs {base}: {mean:+.2f}".replace(".", ","))
        fig.text(axis.get_position().x0, 0.048, "Rerata   " + "    /    ".join(means) + " poin", fontsize=9.5, weight="bold", color=INK)
    return fig


def validation_chart(report):
    fields = {"val/seg_loss": "Loss segmentasi", "metrics/mAP50-95(M)": "Mask mAP50-95 (%)", "metrics/recall(M)": "Recall instance (%)"}
    fig, axes = plt.subplots(1, len(fields), figsize=(13.6, 5.85), facecolor="white")
    header(fig, 6, "SPLIT VALIDASI", "Kurva validasi sepanjang pelatihan",
           "Nilai asli per epoch dari tiga run pilot, tanpa penghalusan. Kurva validasi ini bukan hasil split test.")
    fig.subplots_adjust(left=0.061, right=0.977, top=0.665, bottom=0.195, wspace=0.21)
    handles = []
    for name, style, marker in zip(RUNS, ("-", "--", "-."), ("o", "s", "D")):
        checkpoint = ROOT / report["checkpoints"][name]["path"]
        rows = csv_rows(checkpoint.parents[1] / "results.csv")
        epochs = [int(row["epoch"]) for row in rows]
        if not epochs or epochs != sorted(set(epochs)):
            raise ValueError(f"Epoch kosong, ganda, atau tak berurutan untuk {name}")
        for index, (axis, (field, title)) in enumerate(zip(axes, fields.items())):
            values = [float(row[field]) * (100 if index else 1) for row in rows]
            line, = axis.plot(epochs, values, color=COLORS[name], linewidth=1.9, linestyle=style, marker=marker,
                              markevery=5, ms=4, label=f"{name}  {MODEL_NAMES[name]}")
            if not index:
                handles.append(line)
            axis.set_title(title, loc="left", fontsize=12.5, weight="bold", color=INK, pad=11)
            axis.set_xlabel("Epoch")
            if index:
                axis.set(ylim=(0, 100), yticks=range(0, 101, 20))
            else:
                axis.set_ylim(bottom=0)
            chart_axes(axis)
    legend(fig, handles)
    fig.text(0.032, 0.046, "Loss yang lebih rendah lebih baik; mAP dan recall yang lebih tinggi lebih baik. Satu run per model.",
             fontsize=9.5, color=MUTED)
    return fig


def generate(metrics, manifest, output):
    report, pairs, labels, scores = source_data(metrics, manifest)
    extra = [next(key for key in sorted(labels) if labels[key] == group)
             for group in ("dry_lit", "shadow_wet") if group in labels.values()]
    frames = collect_frames((*REFERENCE, *extra), report, scores)
    output.mkdir(parents=True, exist_ok=True)
    with PdfPages(output / "visualisasi_m0_m1_m4.pdf", metadata={"Title": "PothRGBD: M0, M1 dan M4 tanpa depth-dropout"}) as book:
        def save(fig, stem):
            fig.savefig(output / f"{stem}.png", dpi=300, facecolor="white")
            book.savefig(fig, dpi=240, facecolor="white")
            plt.close(fig)
            print(stem, flush=True)

        save(qualitative(1, REFERENCE, frames, labels, pairs, scores, "Segmentasi pada tiga foto referensi",
                         "Frame sama dengan gambar acuan; kondisi ditinjau dari RGB. Prediksi memakai depth asli, tanpa dropout uji."),
             "01_panel_referensi")
        if extra:
            save(qualitative(2, extra, frames, labels, pairs, scores, "Kondisi pembanding: kering dan kombinasi",
                             "Foto test pertama menurut timestamp untuk setiap kondisi ini; pemilihan tidak memakai skor model."),
                 "02_panel_pelengkap")
        save(overall_chart(report), "03_metrik_test")
        save(condition_chart(report), "04_metrik_per_kondisi")
        save(wet_chart(labels, scores, report), "05_selisih_foto_basah")
        save(validation_chart(report), "06_kurva_validasi")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metrics", type=Path, default=OUT)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--out", type=Path, default=FIGURES)
    args = parser.parse_args()
    generate(args.metrics, args.manifest, args.out)