# Kerangka Laporan Praktikum Modul 4 — Animasi, Kinematika & Game Engine

## 1. Rantai Pribadi & Forward Kinematics (FK) dengan Tangan
- **Rantai:** Lengan kanan 3-bone (bahu–siku $l_1 = 30\text{ cm}$, siku–pergelangan $l_2 = 26\text{ cm}$, pergelangan–ujung jari $l_3 = 18\text{ cm}$; sudut lokal $\theta_1 = 40^\circ, \theta_2 = 50^\circ, \theta_3 = -15^\circ$).
- **Status data:** `ESTIMASI, BELUM DIUKUR` (lihat `docs/TODO_USER.md`).
- **Ringkasan hasil tangan vs `my_chain.py` / `fk.py`:**
  - Bahu: `(0.000, 0.000)` cm
  - Siku: `(22.981, 19.284)` cm (sudut global `40.0°`)
  - Pergelangan: `(22.981, 45.284)` cm (sudut global `90.0°`)
  - Ujung jari: `(27.640, 62.670)` cm (hitungan tangan pembulatan per langkah `62.671` cm, sudut global `75.0°`).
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
- **Prediksi & Refleksi Pribadi:** `TODO_USER` (lihat [lab3_prediction.md](lab3_prediction.md)).

## 5. Keterbatasan Sistem
1. **Rantai panjang ($\ge 3$ bone) pada IK analitik:** `ik.py` hanya menyelesaikan rantai 2-bone secara analitik menggunakan hukum kosinus. Untuk rantai lebih panjang atau memiliki batasan sendi (*joint limits*), dibutuhkan solver IK iteratif seperti **FABRIK** (*Forward And Backward Reaching Inverse Kinematics*) atau **CCD** (*Cyclic Coordinate Descent*).
2. **Kontinuitas kelengkungan jalur kamera:** Spline Catmull–Rom hanya menjamin kontinuitas $C^1$ (posisi dan kecepatan/tangen kontinu), tetapi tidak menjamin kontinuitas percepatan $C^2$. Pada pergantian segmen dengan perubahan arah tajam, orientasi/pergerakan kamera dapat terasa mengalami sentakan (*jerk*), yang membutuhkan B-spline kubik atau optimasi kurva $C^2$.
3. `TODO_USER`: tambahkan analisis/refleksi pribadi mengenai keterbatasan implementasi saat diuji di editor Godot.

## 6. Reproducibility
- `python tests.py` → **ALL CHECKS PASSED (79 ok)** (Python 3.12.6 stdlib only, Windows 11).
- Transkrip *clean clone* tersimpan di [CLEAN_CLONE.md](CLEAN_CLONE.md).
- Panduan ekspor dan cek headless Godot ada di [EXPORT.md](EXPORT.md).
