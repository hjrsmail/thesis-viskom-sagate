# Tesis S2 Informatika — Topik S4 (`YOLO26-seg + VG-SA-Gate`)

**Judul:** *Penambahan Separation-and-Aggregation Gate pada YOLO26-seg untuk Segmentasi Lubang Jalan RGB-D pada Kondisi Bayangan dan Permukaan Basah*  
*(Adding a Separation-and-Aggregation Gate to YOLO26-seg for RGB-D Pothole Segmentation under Shadow and Wet-Surface Conditions)*

---

## Struktur Proyek

```text
thesis-viskom-sagate/
├── README.md                                        # Panduan & peta struktur proyek
├── 01_PRESENTASI_DAN_PANDUAN/                       # PPT utama, proposal, ringkasan, & generator
│   ├── D082261032_SYAMSUL ALAM_PPT.pptx             # [UTAMA] PPT Seminar Proposal (9 slide, termasuk hasil M4_v2)
│   ├── DRAFT_PROPOSAL_SYAMSUL ALAM.docx / .pdf      # [UTAMA] Naskah proposal tesis
│   ├── Ringkasan_Proposal_Tesis_S4.docx / .pdf      # Ringkasan proposal 5 halaman A4
│   ├── Presentasi_Minimalis_Tesis_S4.pptx           # PPT 14 slide lengkap (pilot + ablasi 10 model)
│   ├── Draft_Proposal_Tesis_S4.md                   # Draf markdown Bab I–III + daftar pustaka
│   ├── Usulan_Judul_Tesis_S2_Informatika_v2.pdf
│   └── skrip_generator/                             # Skrip Python generator PPT & PDF/DOCX proposal
├── 02_HASIL_PENELITIAN_FINAL/                       # Kode model, checkpoint final, metrik, & grafik
│   ├── src/                                         # Kode arsitektur & eksperimen aktif
│   │   ├── vg_sa_gate_model.py                      # DualBranchYOLO26Seg + VG-SA-Gate v1 & v2
│   │   ├── run_tuning_m4v2.py                       # Pelatihan & evaluasi adil M0_v2 vs M4_v2 (100 epoch)
│   │   ├── run_ablation_s4.py                       # Studi ablasi lengkap 10 model (B1, B2, M0–M4_dd)
│   │   ├── run_pilot_s4.py                          # Pilot awal 3 model (M0, M1, M4) & heatmap gerbang
│   │   ├── prepare_pothrgbd.py                      # Split blok waktu PothRGBD (977 pasang)
│   │   ├── evaluate_target_s4.py                    # Audit pasangan & evaluasi per kondisi visual
│   │   └── plot_target_s4.py                        # Visualisasi panel RGB/Depth/Mask/Gate
│   ├── figures/                                     # Grafik final, diagram arsitektur minimalis, & m4_target/
│   ├── metrics/                                     # ablation_metrics.json, pilot_metrics.json, m4_v2_tuning_e100.json
│   └── runs/                                        # Checkpoint final (10 model ablasi + M0_rgb_v2_e100 + M4_v2_vg_sa_gate_e100)
├── 03_DATASET_UTAMA/                                # Dataset PothRGBD & bobot pra-latih YOLO26n-seg
│   ├── PothRGBD_raw/                                # Sumber asli RGB + Depth (.npy uint16 mm) + Label
│   ├── pothrgbd_rgb/                                # Split RGB 3-kanal (M0 / M0_v2)
│   ├── pothrgbd_rgbd/                               # Split RGB-D 4-kanal [R, G, B, D_u8] (M1–M4_v2)
│   ├── weights/yolo26n-seg.pt                       # Bobot pra-latih Ultralytics YOLO26n-seg
│   ├── pothrgbd_meta.json                           # Metadata kondisi & split per citra
│   └── pothrgbd_test_conditions.csv                 # Manifest review kondisi visual test set
├── 04_REFERENSI_JURNAL/                             # Folder simpan PDF jurnal referensi + daftar pustaka
│   └── Daftar_Referensi_Jurnal_S4.md                # Daftar 20 rujukan terverifikasi + DOI
└── 99_ARSIP_TIDAK_DIPAKAI/                          # Arsip percobaan perantara (aman dihapus kapan saja)
    ├── runs_tuning_antara/                          # Run percobaan e80..e80d & stage1_e45
    ├── metrics_tuning_antara/                       # Metrik percobaan e80..e80d & val_logs
    ├── figures_antara/                              # Grafik perantara & diagram arsitektur versi padat
    └── presentasi_draft_awal/                       # Draf presentasi 12 slide awal
```

---

## Ringkasan Hasil Utama (`PothRGBD`, Split Uji $n = 147$, RTX 2060 SUPER)

| Model | Epoch | Mask mAP50-95 | Box mAP50-95 | Pixel IoU | Pixel Recall | Boundary F1 | Basah Nyata ($n=20$) | Basah 90% IoU | Params | FPS |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`M0` lama** (RGB-Only) | 30 | 64.23% | 61.09% | 81.44% | 90.69% | 33.24% | 76.24% | 81.44% | 3.08M | 34.1 |
| **`M4` lama** (`VG-SA-Gate`) | 30 | 64.72% | 60.30% | 81.69% | 91.17% | 33.01% | 76.04% | 80.06% | 3.70M | 29.6 |
| **`M4+DD` lama** (`+ DepthDrop`) | 30 | 62.98% | 60.58% | 80.56% | 90.03% | 32.94% | 75.75% | 80.73% | 3.70M | 29.2 |
| **`M0_v2` adil** (RGB-Only) | 100 | 65.46% | 62.68% | **82.78%** | 92.68% | 33.66% | 78.33% | 82.78% | 3.08M | 32.5 |
| **`M4_v2` usulan** (`VG-SA-Gate v2`) | 100 | **65.78%** | **64.69%** | 82.69% | **92.69%** | **34.31%** | **78.44%** | **82.82%** | 3.70M | 26.5 |

---

## Cara Menjalankan Ulang dari Root Proyek

```bash
# 1. Evaluasi ulang perbandingan M0 vs M4 lama vs M4_v2 (100 epoch) tanpa melatih ulang
python 02_HASIL_PENELITIAN_FINAL/src/run_tuning_m4v2.py --epochs 100 --tag e100 --skip-train

# 2. Evaluasi ulang seluruh 10 model ablasi & grafik tanpa melatih ulang
python 02_HASIL_PENELITIAN_FINAL/src/run_ablation_s4.py --epochs 30 --skip-train

# 3. Evaluasi ulang pilot awal 3 model (termasuk heatmap gerbang)
python 02_HASIL_PENELITIAN_FINAL/src/run_pilot_s4.py --epochs 30 --skip-train

# 4. Audit pasangan asli dan uji per kondisi visual
python 02_HASIL_PENELITIAN_FINAL/src/evaluate_target_s4.py evaluate
```
