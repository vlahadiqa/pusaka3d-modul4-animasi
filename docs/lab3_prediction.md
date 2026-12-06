# Lab 3: Prediksi, Uji Paksa, dan Rekonsiliasi Gimbal Lock

## 1. Joint dan Konvensi yang Dipilih
Joint yang diuji adalah sendi bahu (bone 1) pada rantai lengan 3-bone. Bahu dipilih karena sendi ini berotasi bebas di ketiga sumbu sehingga paling rentan menyentuh singularitas representasi Euler.
Di scene Godot, rig lengan 3-bone dimodelkan sebagai rantai planar (2D di bidang XY), sedangkan perilaku rotasi 3D bahu diuji secara langsung melalui kubus `GimbalLockDemo`.
Konvensi komposisi rotasi mengikuti `quaternion.py`, yaitu:
`M = Rz(roll) · Ry(yaw) · Rx(pitch)`

## 2. Prediksi Sebelum Pengujian
- Pada urutan `Rz · Ry · Rx`, sumbu yang terkunci adalah sumbu tengah, yaitu **yaw** saat mencapai `90°`.
- Saat `yaw = 90°`, rotasi `Ry(90°)` memetakan sumbu X ke -Z (dan Z ke X). Akibatnya rotasi `pitch` (sumbu X) dan `roll` (sumbu Z) memutar objek di sekitar sumbu hasil yang sama, sehingga hanya selisih `(pitch - roll)` yang menentukan orientasi akhir.
- Pasangan sudut `(pitch, yaw, roll)` berupa `(20°, 90°, 10°)`, `(15°, 90°, 5°)`, dan `(10°, 90°, 0°)` diprediksi menghasilkan matriks rotasi yang identik karena ketiganya memiliki `pitch - roll = 10°`. Satu derajat kebebasan (DoF) hilang sehingga Euler gagal mencapai orientasi yang menuntut perubahan `pitch` dan `roll` secara terpisah pada `yaw = 90°`.
- Representasi quaternion (`Quaternion.slerp`) tidak mengalami singularitas koordinat karena bergerak sepanjang busur great-circle pada bola satuan 4D dengan kecepatan sudut konstan, sehingga semua orientasi tetap tercapai tanpa kehilangan derajat kebebasan.

## 3. Metode Uji Paksa
- **Python (`quaternion.py` & `tests.py`)**: membandingkan selisih maksimum elemen matriks antara `M(20, 90, 10)` dengan `M(15, 90, 5)` dan `M(10, 90, 0)`, uji kontrol menggunakan urutan `Rx · Rz · Ry`, serta pencarian numerik apakah ada `(pitch, roll)` pada `yaw = 90°` yang menghasilkan matriks yang sama dengan `Quaternion(normalize(1, 1, 0), 120°)`.
- **Godot 4.7.2 (`gimbal_lock_demo.gd`)**: membandingkan kubus merah (Euler dengan `Basis.from_euler(..., EULER_ORDER_ZYX)` dan `yaw = 90°`) berdampingan dengan kubus biru (`Quaternion.slerp`), serta mencetak selisih maksimum matriksnya.

## 4. Hasil Terukur
| Pengujian | Selisih Maks Matriks | Status |
|---|---:|---|
| Python (`Rz·Ry·Rx`): `M(20,90,10)` vs `M(15,90,5)` | `1.11e-16` | Terkunci (identik) |
| Python (`Rz·Ry·Rx`): `M(20,90,10)` vs `M(10,90,0)` | `1.06e-17` | Terkunci (identik) |
| Godot 4.7.2 (`EULER_ORDER_ZYX`, `yaw = 90°`) | `4.47e-08` | Terkunci (identik) |
| Godot starter (`Node3D.rotation` default YXZ) | `0.0865` dan `0.1736` | Tidak terkunci |
| Python pembanding (`Rx·Rz·Ry`, `roll = 90°`) | `1.11e-16` | Terkunci pada roll |
| Pencarian `(pitch, roll)` pada `yaw = 90°` vs `Quaternion(normalize(1,1,0), 120°)` | `0.7500` (min) | Gagal dicapai Euler (`yaw` dipatok `90°`) |
| Euler bebas (`pitch=129.2315°, yaw=37.7612°, roll=71.5651°`) vs `Quaternion(normalize(1,1,0), 120°)` | `2.22e-16` | Tercapai oleh Euler saat `yaw` bebas |

## 5. Rekonsiliasi
- Selisih `4.47e-08` di Godot dibandingkan `~1e-16` di Python berasal dari perbedaan presisi floating-point: Godot menggunakan float 32-bit (presisi ~`1e-7`), sedangkan Python menggunakan float 64-bit. Karena `4.47e-08` jauh di bawah toleransi `1e-6` dan jauh di bawah `0.0865`, hasilnya konsisten membuktikan kedua matriks identik dan satu derajat kebebasan hilang.
- Pada uji pencarian numerik, orientasi `Quaternion(normalize(1, 1, 0), 120°)` **tidak** mustahil bagi Euler secara umum: dari `M[2][0] = -sin(yaw)` pada urutan `Rz·Ry·Rx`, orientasi ini tepat dicapai oleh `(pitch, yaw, roll) = (129.231520°, 37.761244°, 71.565051°)` dengan selisih matriks `2.22e-16` (`< 1e-9`). Yang gagal hanyalah mencapainya **dengan yaw dipatok 90°**, di mana selisih minimumnya tetap `0.7500` (karena kolom pertama matriks Euler terkunci di `(0, 0, -1)` sedangkan matriks quaternion memiliki entri `(0.25, 0.75, -0.6124)`). Kesimpulannya sederhana: saat gimbal lock (`yaw` dipatok `90°`), Euler kehilangan satu arah gerak sehingga orientasi tersebut gagal dicapai **dengan yaw dipatok 90°**, sedangkan quaternion mencapainya langsung tanpa singularitas.
- Pada starter awal, kubus Euler di Godot tidak terkunci karena `Node3D.rotation` memakai urutan YXZ (sumbu tengah X), berbeda dari `Rz·Ry·Rx` di Python. Penetapan `EULER_ORDER_ZYX` secara eksplisit menyamakan perilaku Godot dengan Python.
- Uji pembanding `Rx·Rz·Ry` yang terkunci di `roll = 90°` menegaskan bahwa sumbu terkunci selalu mengikuti urutan komposisi rotasi pada engine yang digunakan.
