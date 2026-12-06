# Lab 3 — Prediksi Tertulis: Euler vs. Quaternion pada Joint Terpilih

## 1. Joint / Tulang yang Dipilih
- **Node / Demo:** `GimbalLockDemo` (`_euler_cube` vs `_quat_cube` di `godot_project/scripts/gimbal_lock_demo.gd`) dan rantai lengan 3-bone (`Arm` di `godot_project/scripts/arm_kinematics.gd`).
- **Urutan Euler:** `EULER_ORDER_ZYX` ($M = R_z(\text{roll}) \cdot R_y(\text{yaw}) \cdot R_x(\text{pitch})$), sesuai `quaternion.py`.

## 2. Prediksi Sebelum Uji Paksa (`TODO_USER`)
- **Kombinasi sudut yang diprediksi gagal dicapai / kehilangan DOF pada Euler:**  
  `TODO_USER: tuliskan kombinasi sudut (mis. pada yaw = 90° ketika pitch dan roll diubah dengan pitch - roll konstan) dan jelaskan mengapa menurutmu satu derajat kebebasan hilang.`
- **Di mana quaternion diprediksi tidak gagal:**  
  `TODO_USER: jelaskan mengapa interpolasi slerp antar dua quaternion orientasi tidak mengalami penguncian sumbu pada kondisi yang sama.`

## 3. Metode Uji Paksa
1. Buka `godot_project/scenes/Main.tscn` di Godot 4.7.2 dan jalankan scene (`F5`).
2. Amati `GimbalLockDemo`: `_euler_cube` (kiri, merah) dikunci pada `yaw = 90°` dengan `pitch = 20° sin(t)` dan `roll = 20° sin(t) - 10°` (`pitch - roll = 10°`), sedangkan `_quat_cube` (kanan, biru) melakukan `slerp` antar dua orientasi independen.
3. Catat nilai `ZYX max |M diff|` yang tampil pada `Label3D` di atas `_euler_cube` dan di panel Output Godot.

## 4. Hasil Terukur
- Dari `quaternion.py` (Python): `max|M(20,90,10) - M(15,90,5)| = 1.11e-16`, `max|M(20,90,10) - M(10,90,0)| = 1.06e-17`.
- Dari Godot (`gimbal_lock_demo.gd` / `check_scene.gd`): `TODO_USER: catat angka ZYX max |M diff| yang muncul di Godot 4.7.2 setelah menjalankan scene`.

## 5. Rekonsiliasi & Refleksi (`TODO_USER`)
- `TODO_USER: bandingkan prediksimu di Bagian 2 dengan hasil terukur di Bagian 4. Apakah ada perbedaan antara teori dan tampilan visual di Godot?`
