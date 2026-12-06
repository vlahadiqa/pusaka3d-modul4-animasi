# Kerangka Laporan Praktikum Modul 4 — Animasi, Kinematika & Game Engine

## 1. Rantai Pribadi & Forward Kinematics (FK) dengan Tangan
- **Rantai:** Lengan 3-bone (bahu–siku $l_1 = 29.0\text{ cm}$, siku–pergelangan $l_2 = 25.0\text{ cm}$, pergelangan–ujung jari $l_3 = 18.0\text{ cm}$; sudut lokal $\theta_1 = 30^\circ, \theta_2 = 60^\circ, \theta_3 = -30^\circ$).
- **Ringkasan hasil tangan vs `my_chain.py` / `fk.py`:**
  - Bahu: `(0.000, 0.000)` cm
  - Siku: `(25.115, 14.500)` cm (sudut global `30.0°`)
  - Pergelangan: `(25.115, 39.500)` cm (sudut global `90.0°`)
  - Ujung jari: `(34.115, 55.088)` cm (sudut global `60.0°`).
- Detail langkah demi langkah ada di [lab1_fk_by_hand.md](lab1_fk_by_hand.md).

## 2. Primitif From-Scratch & Cross-Check (`python tests.py`)
Seluruh modul (`fk.py`, `ik.py`, `spline.py`, `quaternion.py`, `foot_slide_bug.py`) ditulis murni dengan Python standard library (`math`, `json`, `dataclasses`).
- **FK & 3-bone (`fk.py`, `my_chain.py`):** E1 starter & rantai 3-bone pribadi lulus cross-check hingga `< 1e-3`.
- **IK Analitik (`ik.py`):**
  - Target `(4, 1)` dengan `l1=3, l2=2`: `elbow="up"` → `theta1=-13.18°`, `theta2=+70.53°`; `elbow="down"` → `theta2=-70.53°`; keduanya mendarat di `(4.0, 1.0)` dengan galat `< 1e-9`.
  - Tepat di batas `d = l1 + l2 = 5.0` dan `d = |l1 - l2| = 1.0` berhasil tanpa error; target di luar jangkauan membangkitkan `UnreachableTarget`.
- **Catmull–Rom Spline (`spline.py`):**
  - E3 `q(0.5) = (3.0, 1.0)`.
  - Jalur tur pribadi `data/my_camera_path.json` (5 titik kontrol, radius `3.0`, tinggi `1.8`, `look_target = [0, 0.75, 0]` yang diturunkan dari bbox `mymodel.obj` Modul 3 `[-1, 0, -1]` s.d. `[1, 1.49, 1]`) menghasilkan 41 titik sampel dari `(3.0, 1.8, 0.0)` hingga `(-3.0, 1.8, 0.0)`.
- **Quaternion, Gimbal Lock, & Drift (`quaternion.py`):**
  - `slerp(id, yaw90, 0.4) = (0.9511, 0, 0.3090, 0)` (sudut `36.0°`).
  - `look_at_quaternion` menghasilkan unit quaternion dengan sumbu `-Z` sejajar target (`dot = 1.0`).
  - `slerp_path_orientations` menghasilkan langkah sudut seragam (`spread = 1.63e-13`).
  - Komposisi `Rz·Ry·Rx` terkunci pada `yaw = 90°` (`max|M diff| = 1.11e-16`), sedangkan `Rx·Rz·Ry` terkunci pada `roll = 90°` (`1.11e-16`) dan **tidak** terkunci pada `yaw = 90°`.
  - Setelah 5.000 perkalian berulang, `renormalize_every=10` menjaga norm `1.000000000000000`, sementara tanpa renormalisasi norm melenceng ke `0.999999999999954`.

## 3. Diagnosis & Perbaikan (*Foot-Sliding*)
- **Diagnosis:** $\text{gap}(t) = (\text{scripted\_speed} - \text{stride\_per\_cycle} \times \text{cycle\_rate}) \cdot t$ (Pitfall §12.5).
- **Hasil (`foot_slide_bug.py`):** pada $t = 5\text{ s}$, kecepatan salah `1.5 m/s` vs animasi `1.0 m/s` menghasilkan gap `2.50 m`; setelah disinkronkan ke `1.0 m/s`, gap = `0.00 m`. Untuk stride yang berubah di tengah jalan (`1.0 -> 1.6 m/s` pada $t = 2.5\text{ s}$), membaca kecepatan langsung dari kurva animasi menjaga gap = `0.000 m` di seluruh sampel.
- Detail ada di [lab2_footslide_diagnosis.md](lab2_footslide_diagnosis.md).

## 4. Scene Godot 4.7.2 & Keputusan Euler vs. Quaternion
- Scene `godot_project/scenes/Main.tscn` memadukan model candi Modul 3 (`mymodel.obj` + `mytex.png`, dengan fallback `temple_blockout.gd`), rig lengan 3-bone (`Space`), kamera Catmull–Rom + `slerp` look-at (`C`), walker di sepanjang jalur spline (`B` untuk demo bug foot-slide), dan kubus `GimbalLockDemo` (`EULER_ORDER_ZYX` vs `Quaternion.slerp`).
- Prediksi, uji paksa, dan rekonsiliasi lengkap ada di [lab3_prediction.md](lab3_prediction.md).

## Refleksi Lab 3: Peran Engine vs Keputusan Developer
Dalam perakitan scene Pusaka3D di Godot 4.7.2, engine mengambil alih bagian mekanis seperti hierarki transformasi parent-child (`world = parent × local`), interpolasi `Quaternion.slerp`, penelusuran lintasan kurva lewat `PathFollow3D`, konversi Euler ke `Basis`, serta pipeline rendering candi dan pencahayaan.

Meski begitu, keputusan matematis dan arsitektural tetap harus dikendalikan sendiri:
1. **Representasi dan urutan rotasi**: Euler dipakai sebatas input manusia, sedangkan interpolasi memakai quaternion. Urutan komposisi Euler harus disamakan secara eksplisit (`EULER_ORDER_ZYX` agar selaras dengan `Rz·Ry·Rx`, bukan default YXZ milik Godot).
2. **Validasi jangkauan IK**: target di luar rentang `[|l1 - l2|, l1 + l2]` harus ditolak lewat exception `UnreachableTarget` sebelum melakukan clamp pengaman floating-point.
3. **Sinkronisasi gerak kaki (root motion)**: kecepatan root walker diturunkan langsung dari parameter animasi sesuai `gap(t) = (scripted_speed - stride_per_cycle × cycle_rate) × t`. Penyamakan `scripted_speed = 1.0 m/s` menghilangkan drift dari `2.50 m` pada `t = 5 s` menjadi `0.00 m`, ditunjukkan oleh penanda footfall di Godot yang berubah dari merah (bug aktif) ke hijau (tersinkronisasi).
4. **Satuan dan toleransi numerik**: menjaga konsistensi derajat vs radian, cm (Python) vs meter (Godot), serta toleransi float32 (`1e-6`) vs float64 (`1e-9`).

## Keterbatasan Sistem
1. **Solver IK analitik terbatas pada 2 bone**: hukum cosinus hanya memberi solusi tertutup untuk dua ruas. Pada rantai 3 bone atau lebih (seperti lengan utuh atau skeleton karakter), sistem menjadi kelebihan derajat kebebasan dan membutuhkan solver iteratif seperti FABRIK atau CCD.
2. **Kontinuitas kurva kamera Catmull-Rom**: spline Catmull-Rom hanya menjamin kontinuitas C1 (posisi dan arah singgung), belum C2 (percepatan). Pada titik kontrol, perubahan percepatan kamera masih dapat terasa patah; jalur kamera yang lebih halus membutuhkan B-spline atau natural cubic spline.
3. **Batas konversi satuan**: perhitungan Python memakai sentimeter sedangkan scene 3D Godot memakai meter, sehingga konversi eksplisit di batas antarmuka wajib dijaga agar proporsi rig terhadap model candi Modul 3 tetap konsisten.

## Refleksi Insiden Dunia Nyata: Gimbal Lock & Animasi Karakter

### 1. Gimbal lock: Apollo 11 (Juli 1969)
IMU Apollo memakai tiga gimbal. Bila gimbal tengah mendekati 90 derajat, dua sumbu menjadi sejajar dan
platform kehilangan satu derajat kebebasan. Sekitar dua jam setelah pendaratan (waktu misi 105:00),
CapCom Owen Garriott memperingatkan Michael Collins di Command Module bahwa ia bermanuver sangat dekat
dengan gimbal lock; Collins menjawab bercanda meminta gimbal keempat sebagai hadiah Natal. Gimbal
keempat sudah diusulkan dalam dokumen MIT E-1344 (Hoag, April 1963) tetapi tidak dipasang di Apollo.
Keputusan yang diambil: komputer LM memberi peringatan pada 70 derajat dan membekukan IMU pada 85 derajat,
dan manuver direncanakan menghindari daerah itu. Pada rantai berurutan Rz*Ry*Rx milikku, yaw = 90
derajat menghasilkan hal serupa: pitch dan roll runtuh ke satu sumbu, hanya (pitch - roll) yang
teramati (bukti: selisih matriks 1.11e-16).

### 2. Cyberpunk 2077 (Desember 2020 - Januari 2021)
Game rilis 10 Desember 2020 dan banyak dilaporkan bermasalah pada konsol generasi lama (PS4/Xbox One):
bug, crash, performa buruk, dan masalah perilaku NPC/AI. CD Projekt Red mengeluarkan pernyataan minta maaf
sekitar 14 Desember 2020 dan menawarkan refund; game sempat ditarik dari PlayStation Store. Pada 13 Januari
2021 co-founder Marcin Iwinski merilis video permintaan maaf beserta peta jalan pembaruan. Sumber yang
kubaca tidak menyebut foot-sliding secara khusus; di modul ini foot-sliding kupakai sebagai contoh kelas
bug animasi yang bisa diukur, bukan sebagai penyebab yang diakui studio.

### 3. Keputusan desain dan pengecekan otomatis
- Apollo: peringatan dini (70) dan pembekuan IMU (85) plus perencanaan manuver; gimbal keempat ditolak.
  Engine modern: orientasi disimpan sebagai quaternion, Euler hanya untuk input manusia.
- Cyberpunk: studio memfokuskan perbaikan pada konsol lama lewat patch berurutan dan menunda konten baru.
- Pengecekan otomatis di repo: tests.py menegaskan selisih matriks gimbal ~ 0 pada yaw = 90 dan gap
  foot-slide = 0.00 m di setiap sampel; check_scene.gd memeriksa hal yang sama di Godot 4.7.2.

### Sumber
- Eric M. Jones dan Paul Fjeld, NASA Apollo Lunar Surface Journal, "Gimbal Angles, Gimbal Lock, and a Fourth Gimbal for Christmas"
  (https://www.hq.nasa.gov/office/pao/History/alsj/gimbals.html)
- Hoag, D., MIT Instrumentation Laboratory E-1344 (April 1963), seperti dikutip pada halaman ALSJ di atas
- PC Gamer, pernyataan permintaan maaf CDPR (Desember 2020):
  https://www.pcgamer.com/cdpr-apologises-for-some-of-cyberpunk-2077s-launch-woes-promises-regular-updates-and-improvements
- CNBC (14 Januari 2021), laporan video permintaan maaf Marcin Iwinski (diunggah 13 Januari 2021) dan penarikan game dari PlayStation Store:
  https://www.cnbc.com/2021/01/14/cyberpunk-2077-cd-projekt-co-founder-apologizes-for-buggy-game-launch.html

## 6. Reproducibility
- `python tests.py` → **ALL CHECKS PASSED (79 ok)** (Python 3.12.6 stdlib only, Windows 11).
- Transkrip *clean clone* tersimpan di [CLEAN_CLONE.md](CLEAN_CLONE.md).
- Panduan ekspor dan cek headless Godot ada di [EXPORT.md](EXPORT.md).
