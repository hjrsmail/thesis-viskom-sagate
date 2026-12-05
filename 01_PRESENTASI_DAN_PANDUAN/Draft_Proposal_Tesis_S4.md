# DRAFT PROPOSAL TESIS MAGISTER (S2) TEKNIK INFORMATIKA

**Judul (Indonesia):**  
**Penambahan *Separation-and-Aggregation Gate* pada YOLO26-seg untuk Segmentasi Lubang Jalan RGB-D pada Kondisi Bayangan dan Permukaan Basah**

**Judul (Inggris):**  
*Adding a Separation-and-Aggregation Gate to YOLO26-seg for RGB-D Pothole Segmentation under Shadow and Wet-Surface Conditions*

---

| Informasi Usulan | Keterangan |
| :--- | :--- |
| **Sumber Topik** | Cadangan S4 — *Usulan Judul Tesis Magister (S2) Informatika v2* (Lab AI & AIMP Research Group, Departemen Teknik Informatika, Universitas Hasanuddin) |
| **Klaster Riset** | Transportasi Cerdas / *Computer Vision* & *RGB-D Multimodal Instance Segmentation* |
| **Rujukan Inti S4** | `[1]` Davoh et al. (2026, Zenodo `10.5281/zenodo.23202452`), `[2]` Rossi et al. (*Sensors* 2025, `10.3390/s25247495`), `[3]` Chen et al. (*ECCV* 2020 `SA-Gate`, `10.1007/978-3-030-58621-8_33`) |
| **Baseline SOTA** | Ultralytics `YOLO26-seg` (RGB-only dan *Early Fusion* 4-kanal), replikasi `YOLOv8n-seg` (`[1]`), serta pembanding `YOLO11-seg`, *Late Fusion*, & *Cross-Attention* |
| **Kontribusi Algoritmik** | Penyisipan *Validity-Guided Separation-and-Aggregation Gate* (`SA-Gate [3]` + *depth validity mask* `D435i`) pada level fitur `P3`–`P5` antara cabang RGB dan cabang kedalaman |
| **Dataset Utama** | Publik RealSense (`PothRGBD`, sesuai `[1]`) + Publik Scopus Q1 (`Pothole-600`, IEEE TIP 2021) + Primer Lokal Makassar (`Intel RealSense D435i`, 4 strata kondisi) |

---

## Ringkasan Eksekutif

Deteksi dan segmentasi lubang jalan (*pothole segmentation*) secara otomatis merupakan komponen penting dalam sistem pemantauan infrastruktur jalan dan keselamatan transportasi. Model segmentasi berbasis citra RGB murni seperti `YOLO26-seg` sering mengalami penurunan akurasi (terutama *recall*) pada kondisi **bayangan tajam** (kontras gelap menyerupai lubang atau mengaburkan batas lubang) dan **permukaan jalan basah atau tergenang air** (pantulan spekular menyamarkan tekstur cekungan). Penambahan kanal kedalaman (*depth*) dari kamera stereo aktif RGB-D seperti Intel RealSense secara teoretis menyediakan informasi geometris cekungan 3D yang kebal terhadap perubahan warna permukaan. Namun, kamera stereo RGB-D di luar ruang menghasilkan galat yang bergantung pada pencahayaan serta piksel kosong (*zero-depth*) akibat refleksi permukaan basah, sehingga penggabungan naif (*early/late fusion*) tanpa penyaringan keandalan modalitas berisiko mencemari fitur RGB.

Penelitian ini mengusulkan modifikasi arsitektur `YOLO26-seg` dua cabang (*dual-branch*) dengan menyisipkan modul ***Separation-and-Aggregation Gate* (`SA-Gate`)** yang dipandu oleh ***depth validity mask*** dari kamera RealSense `D435i` pada tingkat piramida fitur `P3`, `P4`, dan `P5`. Melalui mekanisme *Feature Separation* (rekalibrasi kanal silang antar-modalitas) dan *Feature Aggregation* (pembobotan spasial dinamis dengan jalur residual ke cabang RGB), fitur kedalaman direkalibrasi oleh fitur RGB sementara bobot kontribusinya diturunkan secara otomatis pada piksel kedalaman yang kosong atau berderau tinggi sebelum diagregasikan menuju *neck* dan *head* segmentasi NMS-free `YOLO26-seg`. Evaluasi dilakukan secara terstratifikasi (`kering-terang`, `berbayang`, `basah`, dan `kombinasi`) menggunakan protokol *road-disjoint split* (70/15/15%), minimal 3 *random seed*, uji signifikansi berpasangan (*Wilcoxon signed-rank*), *depth-dropout stress test*, serta pengukuran efisiensi (`Parameter`, `GFLOPs`, `IoU/MParams`, dan `FPS` pada GPU & perangkat *edge*).

---

## BAB I — PENDAHULUAN

### 1.1 Latar Belakang

Kerusakan permukaan jalan, khususnya lubang jalan (*pothole*), berdampak langsung terhadap keselamatan pengendara, kerusakan kendaraan, dan biaya pemeliharaan infrastruktur perkotaan. Di wilayah beriklim tropis seperti Indonesia (khususnya Kota Makassar dan sekitarnya), kombinasi curah hujan tinggi, drainase yang kurang optimal, serta beban lalu lintas padat mempercepat terbentuknya lubang jalan yang sering kali tertutup genangan air atau berada di bawah bayangan pohon dan bangunan. Inspeksi manual memerlukan biaya tinggi dan waktu lama, sehingga pendekatan pemantauan otomatis berbasis pembelajaran mendalam (*deep learning*) dari kamera kendaraan menjadi solusi yang sangat dibutuhkan.

Dalam literatur segmentasi lubang jalan berbasis kamera, keluarga YOLO terbukti memberikan keseimbangan terbaik antara akurasi dan efisiensi komputasi. Benchmark video jalan beresolusi tinggi di Kalimantan Selatan, Indonesia oleh Shahin, Maghanaki, & Chen (2026) (*Big Data and Cognitive Computing*) membuktikan bahwa model segmentasi *per-frame* (`YOLOv8-seg`) jauh mengungguli pendekatan berbasis video dan menjadi model paling efisien dalam rasio `IoU per juta parameter`. Generasi terbaru **Ultralytics `YOLO26-seg`** (2026; `arXiv:2509.25164`) semakin memperkuat fondasi ini melalui inferensi *end-to-end* tanpa *Non-Maximum Suppression* (NMS-free), penghapusan *Distribution Focal Loss* (DFL), *ProgLoss*, *Small-Target-Aware Label Assignment* (STAL), serta pengoptimal `MuSGD`.

Meskipun demikian, ketangguhan segmentasi lubang jalan berbasis RGB murni masih menjadi persoalan terbuka. Alghamdi & Qasim (2026) (*Sensors*, `PotholeBAF-Net`) dan Elhence et al. (2025) (*IEEE T-ITS*, `HARP-UNET`) menunjukkan bahwa variasi iluminasi, **bayangan tajam**, batas objek yang lemah, dan permukaan perkerasan yang ambigu secara visual menyebabkan penurunan kinerja yang didominasi oleh jatuhnya **recall** (lubang gagal terdeteksi) maupun *false positive* akibat bayangan gelap.

Untuk mengatasi keterbatasan visual 2D, integrasi informasi kedalaman (*depth* / disparitas 3D) menawarkan bukti geometris cekungan fisik. Namun, berdasarkan rujukan inti topik ini dan literatur Scopus terbaru, terdapat tiga masalah mendasar pada baseline fusi yang ada:
1. **Kegagalan fusi naif pada pendahulu YOLO (`[1]` Davoh et al., 2026) & keterbatasan SOTA terkini:** Studi `Davoh et al. (2026)` (Zenodo preprint, `10.5281/zenodo.23202452`) melaporkan bahwa strategi *early fusion* maupun *late fusion* RGB-D sederhana pada `YOLOv8n-seg` tidak mengungguli model RGB-only pada dataset `PothRGBD` secara agregat *(catatan: naskah lengkap Zenodo ini perlu diverifikasi aksesnya dan direplikasi langsung pada uji pilot)*. Sementara itu, Fan et al. (2021) (`Pothole-600`, *IEEE TIP*) dan Huang et al. (2025) (*IEEE T-ITS*) membuktikan manfaat disparitas/kedalaman terhadap bayangan, namun integrasi `YOLOv8` + *point cloud* terbaru oleh Zhong et al. (2025) (*Scientific Reports*) masih bersifat **pasca-deteksi**, dan Hu & Assaad (2026) (*Automation in Construction*) memakai atensi `EMA` umum tanpa *validity gating* permukaan basah.
2. **Karakteristik derau sensor stereo RGB-D luar ruang (`[2]` Rossi et al., 2025):** Rossi et al. (2025) (*Sensors*, `10.3390/s25247495`) membuktikan secara empiris bahwa galat kedalaman kamera stereo aktif RealSense di luar ruang berubah terhadap jarak, sudut datang, dan intensitas cahaya. Pada permukaan jalan basah atau tergenang air, pantulan spekular memperparah munculnya piksel kedalaman kosong (`zero-depth`) dan derau (*flying pixels*) sehingga fusi naif ikut membawa derau.
3. **Kegagalan fusi tanpa rektifikasi & celah adopsi `SA-Gate` (`[3]` Chen et al., 2020) pada `YOLO26-seg`:** Literatur fusi multimodal seperti `SA-Gate` (Chen et al., *ECCV 2020*), `CMX` (Zhang et al., *IEEE T-ITS 2023*), `IEMFormer` (Hu et al., *IEEE SPL 2025*), `ECoLaF` (Deregnaucourt et al., *WACV 2025*), dan *Benchmark Sensor Failures* (Liao et al., *CVPRW 2025 Best Paper*) menegaskan bahwa menggabungkan fitur RGB dan kedalaman tanpa mekanisme penyaringan saat modalitas berderau justru merusak fitur RGB. Hingga kini, belum ada studi yang menyisipkan `SA-Gate` `[3]` berbantuan *mask validitas* `D435i` pada level `P3`–`P5` arsitektur `YOLO26-seg` untuk segmentasi lubang jalan berbayang dan basah.

Berdasarkan celah tersebut, penelitian ini mengusulkan arsitektur **`YOLO26-seg` dua cabang (*dual-branch*)** yang dilengkapi ***Validity-Guided Separation-and-Aggregation Gate* (`VG-SA-Gate`)** pada skala *neck* `P3`, `P4`, dan `P5`. Mengadaptasi prinsip `SA-Gate` (Chen et al., 2020) dan penyaringan *channel-spasial* (`IEMFormer`/`CAFNet`), tahap **separasi** menghitung bobot keandalan tiap modalitas dengan panduan eksplisit ***depth validity mask*** dari kamera `Intel RealSense D435i` agar piksel kedalaman kosong/berderau pada genangan air ditekan, sedangkan tahap **agregasi** menggabungkan fitur terkalibrasi secara adaptif dengan jalur residual ke cabang RGB.

---

### 1.2 Rumusan Masalah (`RQ1`–`RQ4`)

1. **`RQ1` (Perbandingan terhadap Baseline RGB-Only Lintas Generasi YOLO):** Sejauh mana `YOLO26-seg` dua cabang RGB-D dengan gerbang separasi-agregasi (`VG-SA-Gate`) meningkatkan kinerja segmentasi lubang jalan dibandingkan `YOLO26-seg`, `YOLO11-seg`, dan `YOLOv8-seg` RGB-only yang diukur menggunakan `Mask mAP50`, `Mask mAP50-95`, `IoU`, `Dice`, `Recall`, dan `Boundary F1 / Boundary IoU` secara terpisah pada subset **kering-terang**, **berbayang**, dan **basah**?
2. **`RQ2` (Perbandingan terhadap Strategi Fusi RGB-D Lain):** Bagaimana kinerja gerbang separasi-agregasi dibandingkan strategi fusi RGB-D lain pada arsitektur `YOLO26-seg` yang sama, meliputi *early fusion* 4-kanal, *late fusion* berbasis penjumlahan/konkatenasi, dan modul *cross-attention*, khususnya pada subset berbayang dan basah?
3. **`RQ3` (Ablasi Komponen & Posisi Skala Neck):** Bagaimana kontribusi masing-masing komponen gerbang terhadap kinerja segmentasi, meliputi tahap separasi, tahap agregasi, *depth validity mask*, varian pembobotan *channel-only* dibandingkan *channel-spasial*, serta variasi posisi penyisipan modul pada skala *neck* (`1 skala` vs. `multi-skala P3–P5`)?
4. **`RQ4` (Biaya Komputasi & Kelayakan Waktu-Nyata):** Berapa besar biaya komputasi tambahan dari arsitektur dua cabang dengan gerbang separasi-agregasi yang diukur melalui jumlah `Parameter`, `GFLOPs`, `IoU per juta parameter`, serta `FPS` pada GPU dan perangkat *edge*?

---

### 1.3 Hipotesis Penelitian (`H1`–`H4`)

* **`H1`:** `YOLO26-seg` RGB-D dengan gerbang separasi-agregasi menghasilkan `Recall` dan `IoU/Dice` yang lebih tinggi secara signifikan daripada `YOLO26-seg` RGB-only pada subset berbayang dan basah (diuji dengan uji signifikansi berpasangan atas minimal 3 *seed* acak).
* **`H2`:** Pada subset berbayang dan basah, gerbang separasi-agregasi menghasilkan `Mask mAP50-95` dan `Boundary IoU` yang lebih tinggi daripada *early fusion* dan *late fusion* penjumlahan/konkatenasi, serta mencapai akurasi yang setidaknya kompetitif/setara dengan modul *cross-attention*.
* **`H3`:** Menghapus tahap separasi, tahap agregasi, atau *depth validity mask* akan menurunkan kinerja pada subset berbayang dan basah; pembobotan *channel-spasial* mengungguli *channel-only*, dan penyisipan multi-skala (`P3–P5`) mengungguli penyisipan satu skala.
* **`H4`:** Model usulan membutuhkan parameter dan GFLOPs lebih besar daripada `YOLO26-seg` RGB-only, namun kecepatan inferensinya (`FPS`) tetap lebih tinggi secara nyata daripada model fusi berbasis *cross-attention* pada GPU dan perangkat *edge* yang sama.

---

### 1.4 Tujuan Penelitian

1. Merancang dan mengimplementasikan `YOLO26-seg` dua cabang RGB-D dengan *Validity-Guided Separation-and-Aggregation Gate* (`VG-SA-Gate`), serta mengevaluasinya terhadap baseline RGB-only (`YOLO26-seg`, `YOLO11-seg`, `YOLOv8-seg`) menggunakan metrik mask, *recall*, dan metrik batas per subset kondisi.
2. Membandingkan `VG-SA-Gate` terhadap *early fusion* 4-kanal, *late fusion* (`Add/Concat`), dan modul *cross-attention* pada arsitektur `YOLO26-seg` dengan protokol pelatihan dan pembagian data berbasis ruas jalan (*road-disjoint split*) yang identik.
3. Menganalisis kontribusi tahap separasi, tahap agregasi, *depth validity mask*, jenis pembobotan (*channel-only* vs. *channel-spasial*), dan posisi penyisipan skala *neck* melalui eksperimen ablasi bertahap serta *depth-dropout stress test*.
4. Mengukur efisiensi model usulan dan model pembanding melalui jumlah parameter, `GFLOPs`, `IoU/MParams`, serta `FPS` pada GPU dan perangkat *edge* (`Jetson Orin`).

---

## BAB II — KAJIAN PUSTAKA DAN STATE OF THE ART (TERVERIFIKASI SCOPUS)

### 2.1 Ringkasan Perbandingan Studi SOTA Terverifikasi

| No | Penulis, Tahun & Venue (Reputasi) | Metode & Data | Temuan Utama | Celah / Posisi terhadap Penelitian Ini |
| :-: | :--- | :--- | :--- | :--- |
| **0** | **`[1]` Davoh et al. (2026)** — *Zenodo Preprint* (**Baseline Asal S4**, `10.5281/zenodo.23202452`) | `YOLOv8n-seg` RGB-only vs. *early* & *late fusion* RGB-D pada dataset `PothRGBD`. | Melaporkan fusi RGB-D sederhana belum mengungguli RGB-only secara agregat. | Masih pada pendahulu `YOLOv8n-seg` tanpa modul *gating*; menjadi pemicu masalah & replikasi baseline awal *(wajib cek tautan/PDF asli Zenodo)*. |
| **1** | **Fan et al. (2021)** — *IEEE Trans. Image Processing* (**Scopus Q1**, `10.1109/TIP.2021.3112316`) | *Graph Attention Layer* pada benchmark **`Pothole-600`** (RGB + *Transformed Disparity* stereo ZED). | Fusi disparitas membedakan depresi lubang fisik dari bayangan jalan datar. | Fokus segmentasi semantik (bukan *instance* `YOLO26-seg`); belum menangani `zero-depth` pada genangan air. |
| **2** | **Shahin, Maghanaki & Chen (2026)** — *Big Data Cogn. Comput.* (**Scopus Q1/Q2**, `10.3390/bdcc10070234`) | Benchmark 7 model segmentasi pada 619 video jalan di Kalimantan Selatan, Indonesia. | Model *per-frame* (`YOLOv8-seg`) jauh melampaui metode video dan paling efisien dalam `IoU/MParams`. | Hanya modalitas RGB dan belum memisahkan evaluasi menurut kondisi bayangan/basah. |
| **3** | **Alghamdi & Qasim (2026)** — *Sensors* (**Scopus Q1/Q2**, `10.3390/s26154796`) | `PotholeBAF-Net` (*EfficientNet-B3* + *Low-Rank Transformer Bridge* + *Boundary-Aware Fusion*), uji *zero-shot* 3 *seed*. | Menghapus *boundary prior* menurunkan IoU; kegagalan utama RGB didominasi rendahnya **recall** akibat bayangan & tepi kabur. | Murni RGB; memotivasi penggunaan kedalaman, metrik `Boundary F1/IoU`, fokus `Recall`, dan pelaporan 3 *seed*. |
| **4** | **Huang et al. (2025)** — *IEEE T-ITS* (**Scopus Q1**, `10.1109/TITS.2025.3588921`) | Survei perkerasan jalan otonom berbasis kendaraan dengan sensor RGB-D terjangkau (8 kelas kerusakan). | Sensor RGB-D komersial efektif untuk pemantauan kerusakan jalan kontinu. | Tidak merancang modul *gating* lintas-fitur untuk meredam kehilangan kedalaman pada permukaan basah. |
| **5** | **Zhong et al. (2025)** — *Scientific Reports* (**Scopus Q1**, `10.1038/s41598-025-94993-0`) | `YOLOv8` + proyeksi *point cloud* 3D + penyaringan ambang elevasi kedalaman. | Ambang elevasi kedalaman menekan *false positive* noda/tambalan jalan datar. | Fusi bersifat **pasca-deteksi** (sekuensial), bukan fusi fitur *end-to-end* di dalam *neck* jaringan. |
| **6** | **Hu & Assaad (2026)** — *Automation in Construction* (**Scopus Q1**, `10.1016/j.autcon.2026.106806`) | Robot 4WD multimodal RGB-D + *Efficient Multi-Scale Attention* (`EMA`) untuk segmentasi *edge*. | Mengungguli `YOLOv9` pada mAP kotak dan mask di perangkat *edge*. | Memakai atensi `EMA` umum tanpa *validity-guided gating* khusus piksel depth kosong pada air. |
| **7** | **Chen et al. (2020)** — *ECCV 2020* (**CORE A\***, `10.1007/978-3-030-58621-8_33`) | **`SA-Gate`** (*Separation-and-Aggregation Gate*) pada `NYUDv2` & `SUN-RGBD`. | Rekalibrasi kanal silang (*Separation*) + agregasi spasial (*Aggregation*) efektif menyaring derau depth. | Dirancang untuk semantik *indoor* (ResNet/DeepLab); belum diadaptasi ke `YOLO26-seg` & tanpa *validity mask* fisik *outdoor*. |
| **8** | **Zhang et al. (2023)** — *IEEE T-ITS* (**Scopus Q1**, `10.1109/TITS.2023.3300537`) | **`CMX`** (*Cross-Modal Feature Rectification* + *Cross-Attention Transformer*). | Rektifikasi channel & spasial sebelum fusi krusial untuk mengatasi derau modalitas X. | Berbasis *Vision Transformer* ganda yang berat; menjadi acuan pembanding fusi berbasis *cross-attention*. |
| **9** | **Kai-Di Hu et al. (2025)** (`IEMFormer`, *IEEE SPL* Q1) & **Meiling Fu et al. (2025)** (`CAFNet`, *IEEE Access*) | Modul `EACF`/`GSGF` (RGB-D *indoor*) dan `AWFM` (RGB-T siang/malam). | Pembobotan adaptif *channel-spasial* menekan derau dan menurunkan FLOPs; pelaporan per kondisi (siang/malam). | Belum diterapkan pada detektor *instance* `YOLO26-seg` untuk lubang jalan berbayang/basah. |
| **10** | **Deregnaucourt et al. (2025)** (`ECoLaF`, *WACV*) & **Qashqai et al. (2024/2026)** (`CSFNet`, *EAAI* Q1) | Fusi konflik *Dempster-Shafer* (`DeLiVER`) & fusi kemiripan kosinus cepat (`Cityscapes`). | Menangani kegagalan salah satu sensor & menjaga FPS *real-time* adegan berkendara. | `ECoLaF` bekerja di level keluaran (*late*), sedangkan tesis ini bekerja di level fitur multi-skala *neck*. |
| **11** | **Rossi et al. (2025)** — *Sensors* (**Scopus Q1/Q2**, `10.3390/s25247495`) | Karakterisasi luar ruang kamera stereo RGB-D RealSense. | Membuktikan galat depth stereo luar ruang membesar menurut cahaya, jarak, dan sudut permukaan. | Landasan fisik perlunya *Depth Validity Mask* dan studi pilot permukaan basah. |

---

## BAB III — METODE PENELITIAN

### 3.1 Desain Penelitian & Dataset

Penelitian menggunakan pendekatan eksperimental terkendali (*design-and-evaluate*) dengan tiga sumber data komplementer:
1. **Benchmark Publik Scopus Q1 (`Pothole-600`, Fan et al., 2021):** 600 pasangan citra RGB dan *transformed disparity* untuk validasi lintas-literatur.
2. **Benchmark Publik RealSense (`PothRGBD`, Yurdakul & Taşdemir, 2025):** 1.000 pasangan citra RGB dan kedalaman `RealSense D415` beranotasi poligon YOLO-seg untuk pra-latih dan eksperimen awal.
3. **Dataset Primer Lokal Makassar (`Intel RealSense D435i`):**
   * Diakuisisi menggunakan kamera stereo aktif `RealSense D435i` (registrasi *depth-to-color aligned*, penyimpanan RGB 8-bit dan *raw depth* 16-bit `uint16` dalam mm).
   * Didahului **studi pilot** untuk mengukur proporsi piksel `zero-depth` pada permukaan basah/genangan serta mengoptimalkan sudut dan tinggi pemasangan kamera.
   * **Stratifikasi Kondisi:** (1) *Kering-Terang*, (2) *Bayangan Tajam* (termasuk *hard negative* bayangan tanpa lubang), (3) *Permukaan Basah/Genangan*, dan (4) *Kombinasi Bayangan + Basah*.
   * **Pembagian Data Bebas Kebocoran (*Road-Disjoint Split*):** Pemisahan `train / val / test` (`70% / 15% / 15%`) dilakukan per ruas jalan dan per sesi akuisisi agar frame dari lubang yang sama tidak pernah bocor antar-subset.

### 3.2 Formulasi Arsitektur `YOLO26-seg + VG-SA-Gate`

Dari peta kedalaman mentah $D_{\text{raw}}(x, y)$, dibentuk peta kedalaman ternormalisasi $\tilde{D}(x, y) \in [0, 1]$ dan ***Depth Validity Mask*** $M_{\text{valid}}(x, y) \in [0, 1]$:

$$M_{\text{valid}}(x, y) = \mathbb{I}\!\left(d_{\min} \le D_{\text{raw}}(x, y) \le d_{\max}\right) \cdot \exp\!\left(-\lambda \cdot \sigma_{\text{loc}}(x, y)\right)$$

Pada setiap skala *neck* $l \in \{P3, P4, P5\}$, fitur cabang RGB $F_R \in \mathbb{R}^{C \times H \times W}$, fitur cabang kedalaman $F_D \in \mathbb{R}^{C \times H \times W}$, dan mask validitas $M^{(l)} \in [0, 1]^{1 \times H \times W}$ diproses melalui tiga langkah:

1. ***Validity Pre-Masking*:**  
   $$\hat{F}_D = F_D \odot M^{(l)}$$
2. **Tahap Separasi (*Cross-Modality Channel & Spatial Recalibration*):**  
   $$g_R = \sigma(\text{MLP}_R(\text{GAP}([F_R,\ \hat{F}_D]))), \qquad g_D = \sigma(\text{MLP}_D(\text{GAP}([F_R,\ \hat{F}_D])))$$
   $$F'_R = F_R + g_D \odot \hat{F}_D, \qquad F'_D = \hat{F}_D + g_R \odot F_R$$
3. **Tahap Agregasi (*Validity-Guided Spatial Aggregation* + Jalur Residual):**  
   $$[A_R, A_D] = \text{Softmax}\!\left(\text{Conv}_{1\times 1}\!\left([F'_R,\ F'_D,\ M^{(l)}]\right)\right)$$
   $$F_{\text{fused}}^{(l)} = F_R + \left(A_R \odot F'_R + A_D \odot F'_D\right)$$

Fitur $F_{\text{fused}}^{(l)}$ diteruskan ke *neck* PANet dan kepala segmentasi *end-to-end* NMS-free `YOLO26-seg`.

---

## DAFTAR PUSTAKA TERVERIFIKASI & RUJUKAN INTI S4

1. **Davoh, et al. (2026).** `[1]` *(Zenodo Preprint — rujukan baseline asal topik S4 terkait perbandingan early/late fusion RGB-D pada YOLOv8n-seg di PothRGBD; pastikan verifikasi tautan dan naskah penuh sebelum seminar proposal).* `https://doi.org/10.5281/zenodo.23202452`
2. **Rossi, P., Cioccolo, E., Cutini, M., Monarca, D., Puri, D., Gattamelata, D., & Vita, L. (2025).** `[2]` Outdoor Characterization and Geometry-Aware Error Modelling of an RGB-D Stereo Camera for Safety-Related Obstacle Detection. *Sensors*, 25(24), 7495. `https://doi.org/10.3390/s25247495`
3. **Chen, X., Lin, K.-Y., Wang, J., Wu, W., Qian, C., Li, H., & Zeng, G. (2020).** `[3]` Bi-directional Cross-Modality Feature Propagation with Separation-and-Aggregation Gate for RGB-D Semantic Segmentation. *European Conference on Computer Vision (ECCV 2020)*, LNCS. `https://doi.org/10.1007/978-3-030-58621-8_33`
4. **Alghamdi, M. M., & Qasim, Y. (2026).** PotholeBAF-Net: Boundary-Aware Fusion Network with Low-Rank Transformer Bridge for Zero-Shot Cross-Dataset Pothole Segmentation. *Sensors*, 26(15), 4796. `https://doi.org/10.3390/s26154796`
5. **Deregnaucourt, L., et al. (2025).** A Conflict-Guided Evidential Multimodal Fusion for Semantic Segmentation (`ECoLaF`). *2025 IEEE/CVF Winter Conference on Applications of Computer Vision (WACV)*, 1373–1382. `https://doi.org/10.1109/wacv61041.2025.00141`
6. **Elhence, A., Jeswani, H., & Chamola, V. (2025).** HARP-UNET: A Hardware-Accelerated TinyML Framework for Pothole Segmentation and Road Quality Assessment Using UAVs. *IEEE Transactions on Intelligent Transportation Systems*. `https://doi.org/10.1109/TITS.2025.3617492`
7. **Fan, R., Wang, H., Wang, Y., Liu, M., & Pitas, I. (2021).** Graph Attention Layer Evolves Semantic Segmentation for Road Pothole Detection: A Benchmark and Algorithms (`Pothole-600`). *IEEE Transactions on Image Processing*, 30, 8144–8154. `https://doi.org/10.1109/TIP.2021.3112316`
8. **Fu, M., et al. (2025).** CAFNet: Cross-Modal Adaptive Fusion Network With Attention and Gated Weighting for RGB-T Semantic Segmentation. *IEEE Access*, 13, 137384–137395. `https://doi.org/10.1109/access.2025.3595811`
9. **Hao, Z.-W., et al. (2024).** PrimKD: Primary Modality Guided Multimodal Fusion for RGB-D Semantic Segmentation. *Proceedings of the 32nd ACM International Conference on Multimedia*. `https://doi.org/10.1145/3664647.3681253`
10. **Hu, K.-D., et al. (2025).** IEMFormer: Internal and External Multi-Fusion Transformer for Indoor RGB-D Semantic Segmentation. *IEEE Signal Processing Letters*, 32, 4424–4428. `https://doi.org/10.1109/lsp.2025.3631433`
11. **Hu, X., & Assaad, R. H. (2026).** Real-time robotic teleoperation for pavement pothole segmentation, quantification, and localization using multimodal sensing and efficient multi-scale attention-enhanced edge deep learning. *Automation in Construction*, 183, 106806. `https://doi.org/10.1016/j.autcon.2026.106806`
12. **Huang, Y.-T., Jahanshahi, M. R., Sankar, N. V. V., & Shen, F. (2025).** Affordable, Autonomous, and Comprehensive Road Condition Assessment Using RGB-D Sensors: Enhancing Pavement Condition Evaluation. *IEEE Transactions on Intelligent Transportation Systems*. `https://doi.org/10.1109/TITS.2025.3588921`
13. **Li, J., Zhang, Y., Yun, P., Zhou, G., Chen, Q., & Fan, R. (2024).** RoadFormer: Duplex Transformer for RGB-Normal Semantic Road Scene Parsing. *IEEE Transactions on Intelligent Vehicles*, 9, 5163–5172. `https://doi.org/10.1109/TIV.2024.3388726`
14. **Liao, C., Lei, K., Zheng, X., Moon, J., Wang, Z., Wang, Y., Paudel, D. P., Van Gool, L., & Hu, X. (2025).** Benchmarking Multi-modal Semantic Segmentation under Sensor Failures: Missing and Noisy Modality Robustness. *IEEE/CVF CVPR Workshops 2025 (Best Paper Award)*. `arXiv:2503.18445`
15. **Qashqai, D., et al. (2024/2026).** CSFNet: A Cosine Similarity Fusion Network for Real-Time RGB-X Semantic Segmentation of Driving Scenes. *Engineering Applications of Artificial Intelligence*, 174, 114362. `https://doi.org/10.1016/j.engappai.2026.114362`
16. **Shahin, M., Maghanaki, M., & Chen, F. F. (2026).** Road Inspection 4.0: A Short-Video Benchmark for Deep Learning-Based High-Resolution Pothole Detection in Autonomous Driving. *Big Data and Cognitive Computing*, 10(7), 234. `https://doi.org/10.3390/bdcc10070234`
17. **Ultralytics (2025/2026).** YOLO26: Key Architectural Enhancements and Performance Benchmarking for Real-Time Object Detection. `arXiv:2509.25164`
18. **Yurdakul, M., & Taşdemir, Ş. (2025).** An Enhanced YOLOv8 Model for Real-Time and Accurate Pothole Detection and Measurement (`PothRGBD`). `arXiv:2505.04207` | `https://doi.org/10.21227/z8eq-sf60`
19. **Zhang, J., Liu, H., Yang, K., Hu, X., Liu, R., & Stiefelhagen, R. (2023).** CMX: Cross-Modal Fusion for RGB-X Semantic Segmentation With Transformers. *IEEE Transactions on Intelligent Transportation Systems*, 24(12), 14679–14694. `https://doi.org/10.1109/TITS.2023.3300537`
20. **Zhong, J., Kong, D., Wei, Y., & Pan, B. (2025).** YOLOv8 and point cloud fusion for enhanced road pothole detection and quantification. *Scientific Reports*, 15. `https://doi.org/10.1038/s41598-025-94993-0`
