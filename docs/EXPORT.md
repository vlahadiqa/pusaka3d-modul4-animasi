# Panduan Ekspor & Cek Headless Godot 4.7.2

## 1. Prasyarat
- **Godot 4.7.2 Stable (Standard / non-.NET)** untuk Windows 64-bit.
- **Export Templates** versi `4.7.2.stable` yang cocok (unduh dari *Editor → Manage Export Templates…* atau situs resmi Godot).

## 2. Konfigurasi `export_presets.cfg`
File `godot_project/export_presets.cfg` sudah disiapkan dengan dua preset:
1. **Web (HTML5)** → menghasilkan `export/web/index.html`
2. **Windows Desktop** → menghasilkan `export/win64/Pusaka3D_M4.exe`

Keduanya menyertakan filter wajib:
```text
include_filter="*.json"
```
sehingga `res://data/my_camera_path.json` dan `res://data/camera_path.json` ikut dibundel ke dalam `.pck` saat ekspor.

> **Catatan Git:** Folder `export/` dan `build/` diabaikan di `.gitignore` dan tidak di-commit karena berukuran besar.

## 3. Cara Membuat Ulang Build Ekspor
1. Buka `godot_project/project.godot` di Godot 4.7.2.
2. Pilih **Project → Export…**.
3. Pilih preset **Web** atau **Windows Desktop**, lalu klik **Export Project…** (pastikan *Export With Debug* mati untuk build rilis).

Atau lewat CLI (jika `godot` ada di `PATH`):
```powershell
godot --headless --path godot_project --export-release "Windows Desktop" ../export/win64/Pusaka3D_M4.exe
```

## 4. Menjalankan Cek Headless (`check_scene.gd`)
```powershell
godot --headless --path godot_project --script res://tools/check_scene.gd
```
Skrip ini memuat `scenes/Main.tscn`, melangkah 300 frame, dan memverifikasi:
- `PathCamera` aktif (`current == true`)
- Kurva `CameraPath` memiliki 41 titik sampel
- Selisih matriks gimbal lock (`_verify_gimbal_lock_diff()`) $\approx 0$ (`< 1e-6`)
- Gap *footfall* pada `Walker` = `0.0 m` saat `scripted_speed == stride_per_cycle * cycle_rate`
