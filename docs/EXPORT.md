# Panduan Ekspor & Cek Headless Godot 4.7.2

## 1. Status Export Templates & Preset
- **Export Templates `4.7.2.stable`:** terpasang dan sudah digunakan untuk ekspor build **Windows Desktop** pada **2026-12-06** (Windows 11, Godot `4.7.2.stable`).
- **Preset aktif (`godot_project/export_presets.cfg`):**
  - Nama preset: **Windows Desktop** (`x86_64`)
  - **Embed PCK:** aktif (`binary_format/embed_pck=true`), sehingga seluruh resource tergabung di dalam satu file `.exe`.
  - **Filter non-resource:** `include_filter="*.json, *.obj, *.png"` agar `data/camera_path.json`, `data/my_camera_path.json`, `assets/mymodel.obj`, dan `assets/mytex.png` ikut terekspor.
  - **Lokasi output build:** `export/win64/Pusaka3D_M4.exe` (folder `export/` diabaikan di `.gitignore` agar binary build tidak masuk ke repo Git).

## 2. Langkah Ekspor Ulang di Godot 4.7.2
1. Buka `godot_project/project.godot` di Godot 4.7.2.
2. Klik **Project → Export…** dan pilih preset **Windows Desktop**.
3. Pastikan **Embed PCK** aktif dan **Filters to export non-resource files/folders** berisi `*.json, *.obj, *.png`.
4. Klik **Export Project…** → simpan ke `export/win64/Pusaka3D_M4.exe`.

## 3. Menjalankan Cek Headless (`check_scene.gd`)
```powershell
& "C:\path\to\Godot_v4.7.2-stable_win64.exe" --headless --path godot_project --script res://tools/check_scene.gd
```
Skrip ini memuat `scenes/Main.tscn`, melangkah 300 frame, dan telah terverifikasi keluar dengan `exit 0` (0 error/warning).
