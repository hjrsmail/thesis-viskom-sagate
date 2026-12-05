# Uji ulang M4 tanpa depth-dropout pada kondisi jalan yang terlihat di RGB

**Keputusan:** M4 mereproduksi hasil pilot secara keseluruhan, tetapi belum menunjukkan keunggulan yang konsisten atas RGB-only pada sasaran penelitian. Pada foto basah, mask mAP50-95 membaik sementara IoU dan recall piksel tidak. Bukti untuk bayangan tajam dan kombinasi masih terlalu sedikit.

## Kualitas pasangan foto dan depth

- Sumber PothRGBD berisi 1.000 foto, 1.000 depth, dan 1.000 berkas label untuk 998 timestamp. Sebanyak 977 timestamp digunakan tanpa mengubah split pilot: 684 train, 146 val, 147 test. Pada 21 timestamp di luar split, 15 memiliki ukuran RGB/depth berbeda, 4 berlabel kosong, dan 2 memiliki pasangan ganda. Empat foto tanpa label memperlihatkan kerusakan jalan; tidak dianggap sebagai contoh negatif.
- Untuk 977 pasangan, RGB siap-model identik dengan foto sumber terdekode; tiga kanal pertama PNG empat kanal cocok dengan RGB, kanal keempat persis hasil encoding depth mentah, dan poligon cocok dengan sumber. Tidak ada salinan piksel RGB atau depth mentah yang identik antar-ID. Ini tidak menyingkirkan foto berbeda dari lubang yang sama.
- Semua frame test berukuran 640 x 480 dengan depth mentah `uint16`. Valid berarti 200 sampai 3.000 mm, bukan jaminan bahwa pengukuran sensor benar. Median fraksi valid per frame adalah **91,53%**. Khusus di dalam poligon lubang, median **100,00%**, minimum **55,48%**; pada 20 foto basah, mediannya **98,31%**.
- Pemeriksaan spasial membandingkan gradien depth (perubahan setidaknya 10 mm sepanjang 8 piksel valid) dengan tepi RGB dalam radius 3 piksel, lalu dengan kontrol yang digeser 12 piksel ke empat arah. Sebanyak 114/147 foto memiliki minimal 50 piksel gradien pembanding; median kelebihan kecocokan terhadap kontrol hanya **0,17 poin persentase**. Pada [enam contoh overlay](review/alignment.jpg) beberapa struktur berimpit, lainnya didominasi kemiringan jalan. Kesamaan timestamp, ukuran, dan encoding **tidak membuktikan registrasi geometris atau sinkronisasi sensor**. Tidak ada frame dibuang atau digeser berdasarkan skor ini.

## Protokol kondisi dan model

[Manifest kondisi](../../../04_data/pothrgbd_test_conditions.csv) memuat tepat satu keputusan dan alasan per foto test (SHA-256 berawalan `7f83acae2c50`). Ini tinjauan visual tunggal oleh asisten AI atas RGB, dikunci sebelum inferensi uji ulang, **bukan** anotasi manusia independen atau pengukuran cuaca. Label merujuk ke permukaan pada lubang/bibirnya:

- **Kering-terang:** dasar/agregat tampak kering dan cukup terang; tidak ada tanda air atau bayangan jatuh yang melintasi target.
- **Bayangan tajam:** kontras terang-teduh dari objek luar melintasi target. Gelap pada dinding cekungan saja tidak cukup.
- **Basah/genangan:** permukaan air, batu yang muncul dari genangan, atau kilap air terlihat. **Kombinasi** memerlukan bukti air dan bayangan jatuh pada foto yang sama.
- **Tidak pasti:** materi, kelembapan, atau batas bayangan ambigu. Tetap dihitung dalam keseluruhan, tidak dialihkan ke kontrol kering. Pada strata basah saja, hanya **6/20** foto memenuhi proksi lama zero-depth minimal 12%; **16/73** foto kering juga memenuhinya. Persentase zero-depth bukan label basah.

Checkpoint pilot `M4_vg_sa_gate`, bukan `M4_dd`, menggunakan VG-SA-Gate penuh P3/P4/P5. Checkpoint lama tidak menyimpan atribut dropout; jalur model membacanya sebagai `0.0`. Pada uji satu frame, seluruh kanal depth yang masuk ke ekstraktor validitas cocok dengan PNG setelah normalisasi. Semua model memakai `eval()`, tanpa pelatihan ulang, augmentasi uji, dropout buatan, atau injeksi flying pixels. M0 (RGB-only) dan M1 (early fusion) diuji pada ID, label, dan split yang sama; satu checkpoint per model, seed pelatihan 42.

## Hasil

Semua metrik dalam persen. IoU, Dice, recall piksel, dan Boundary F1 (BF1) adalah rata-rata per foto atas gabungan mask instance pada `conf=0.25`, resolusi asli; toleransi batas BF1 adalah 3 piksel. Mask mAP50-95 dihitung dari pencocokan **instance** Ultralytics pada setiap strata, bukan rata-rata AP per foto. Validasi AP memakai `imgsz=640`, `rect=True`, `conf=0.001`. Pada seluruh test ada 157 instance; hasil agregat cocok dengan pilot lama hingga presisi pembulatannya.

| Kondisi | Foto | IoU M0 | IoU M1 | IoU M4 | Recall piksel M4 | BF1 M4 | Mask mAP50-95 M4 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Seluruh test | 147 | 81,44 | 80,84 | 81,69 | 91,17 | 33,01 | 64,72 |
| Kering-terang | 73 | 81,75 | 81,39 | 83,01 | 92,06 | 33,11 | 69,59 |
| Bayangan tajam | 3 | 84,32 | 85,50 | 85,56 | 98,45 | 35,81 | 55,75 |
| Basah/genangan | 20 | 76,24 | 75,80 | 76,04 | 83,32 | 28,37 | 51,92 |
| Bayangan + basah | 1 | 82,70 | 87,89 | 87,05 | 99,17 | 17,55 | 59,70 |
| Tidak pasti | 50 | 82,86 | 81,64 | 81,69 | 92,40 | 34,87 | 67,20 |

Pada **basah/genangan**, selisih berpasangan M4 terhadap M0 adalah **-0,20 poin IoU** dan **-1,83 poin recall piksel** (83,32% vs 85,16%). Sebaliknya, mask mAP50-95 M4 mencapai **51,92% vs 50,03%** untuk M0. Selisih IoU berganti arah: **+1,34 poin** pada 27 Februari (9 foto), **-1,46 poin** pada 5 Maret (11 foto). Tujuh foto sesi kedua diambil dalam 43 detik. Jumlah foto tidak sama dengan jumlah lubang atau ruas independen.

Pada **bayangan tajam**, selisih IoU M4 terhadap M0 +1,24 poin, tetapi mask mAP50-95 justru lebih rendah (55,75% vs 56,79%). Pada **kombinasi**, satu foto memberi IoU M4 87,05%, di antara M0 dan M1. Keduanya hasil deskriptif, bukan bukti superioritas. Tidak ada foto negatif di test, sehingga false positive pada bayangan tanpa lubang belum terukur.

## Visualisasi

[PDF enam halaman: panel segmentasi dan plot M0/M1/M4](../../figures/m4_target/visualisasi_m0_m1_m4.pdf). Setiap gambar juga tersedia sebagai PNG 300 dpi:

1. [Panel tiga foto referensi](../../figures/m4_target/01_panel_referensi.png): RGB, depth, ground truth, mask ketiga model, dan bobot depth aktual pada gate P3. Timestamp sama dengan panel pilot; `20250227_174815` berlabel basah/genangan pada tinjauan RGB, bukan kering meski zero-depth hanya 6,3%.
2. [Panel kering-terang dan kombinasi](../../figures/m4_target/02_panel_pelengkap.png): foto pertama menurut timestamp untuk masing-masing kondisi, bukan contoh yang dipilih karena M4 menang. Kedua panel memakai skala depth dan gate yang sama; gate bukan probabilitas lubang.
3. [Metrik seluruh test](../../figures/m4_target/03_metrik_test.png): pisahkan IoU, Dice, recall piksel, dan Boundary F1 dari mAP dan recall mask per instance.
4. [Metrik per kondisi](../../figures/m4_target/04_metrik_per_kondisi.png): perbandingan tiga model dengan jumlah foto per strata, termasuk strata tidak pasti.
5. [Selisih per foto basah](../../figures/m4_target/05_selisih_foto_basah.png): setiap titik adalah M4 dikurangi M0 atau M1 pada timestamp yang sama; nilai negatif berarti M4 lebih rendah.
6. [Kurva validasi](../../figures/m4_target/06_kurva_validasi.png): loss segmentasi, mask mAP50-95, dan recall instance selama 30 epoch. Ini berasal dari log split validasi, bukan dari test.

Untuk merender ulang dari hasil evaluasi dan checkpoint yang sudah ada, tanpa pelatihan ulang:

```bash
python 03_src/plot_target_s4.py
```

## Tindak lanjut

Sebelum menarik kesimpulan tesis, verifikasi manifest dengan dua penilai yang tidak melihat prediksi, lalu tambah data primer D435i Makassar pada ruas dan sesi berbeda, terutama kombinasi serta bayangan tanpa lubang. Verifikasi registrasi dengan titik acuan RGB/depth; ukur galat dalam piksel. Pertahankan negatif terverifikasi untuk melaporkan FP per foto negatif. Gunakan split per ruas/lubang dan minimal tiga seed seperti proposal. Split pilot ini memakai blok waktu dari dua tanggal; pemisahan per ruas tidak terverifikasi dan tidak dilakukan uji signifikansi berbasis asumsi frame independen.

## Reproduksi

Jalankan dari root proyek (uji ini: PyTorch 2.6.0+cu124, Ultralytics 8.4.215, RTX 2060 SUPER):

```bash
python 03_src/evaluate_target_s4.py evaluate
```

Perintah mengulang audit sebelum inferensi; gunakan `audit` untuk pemeriksaan data saja. [Audit ringkas](audit.json), [audit per timestamp](pairs.csv), [tinjauan RGB](review/rgb_01.jpg), [hasil semua model dan hash checkpoint](evaluation.json), dan [441 skor per foto/model](per_image.csv) tersedia terpisah dari metrik historis. Label yang telah ditinjau ulang dapat diberikan melalui `--manifest`; gunakan `--out` baru agar snapshot ini tetap utuh.