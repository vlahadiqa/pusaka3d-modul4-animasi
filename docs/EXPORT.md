# Panduan Ekspor & Cek Headless Godot 4.7.2

## 1. Status Export Templates
- Pengecekan sistem (`%APPDATA%\Godot\export_templates\4.7.2.stable`): **belum terpasang**.
- Konfigurasi preset di `godot_project/export_presets.cfg` sudah disiapkan dan bebas path lokal, termasuk filter wajib `include_filter="*.json"` pada preset **Windows Desktop** dan **Web** agar `data/camera_path.json` serta `data/my_camera_path.json` ikut terekspor.

## 2. Langkah Klik-Saja Memasang Export Templates (4.7.2.stable)
1. Buka `Godot_v4.7.2-stable_win64.exe` dan muat proyek `godot_project/project.godot`.
2. Di menu atas, klik **Editor → Manage Export Templates…**.
3. Di jendela *Export Template Manager*, klik tombol **Download and Install** untuk versi **4.7.2.stable** (tunggu hingga unduhan dan ekstraksi ke `%APPDATA%\Godot\export_templates\4.7.2.stable` selesai).
4. Setelah status berubah menjadi *Installed*, klik **Close**.

## 3. Langkah Klik-Saja Ekspor Build ke Luar Repo
1. Klik **Project → Export…**.
2. Pilih preset **Windows Desktop** (pastikan pada tab **Resources**, kolom **Filters to export non-resource files/folders** berisi `*.json`).
3. Klik **Export Project…**, lalu pilih lokasi di **luar** folder repo, misalnya:
   `C:\Users\ADVAN WORKPRO\Desktop\Pusaka3D_Build\Pusaka3D_Modul4.exe`
4. Pastikan kotak *Export With Debug* tidak dicentang (untuk build rilis), lalu klik **Save**. Hasilnya akan membentuk `Pusaka3D_Modul4.exe` dan `Pusaka3D_Modul4.pck`.

> **Aturan Git:** Jangan pernah meletakkan folder build ekspor di dalam repo yang ter-track Git; `export/` dan `build/` juga sudah diabaikan di `.gitignore`.

## 4. Menjalankan Cek Headless (`check_scene.gd`)
```powershell
& "C:\Users\ADVAN WORKPRO\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64.exe" --headless --path godot_project --script res://tools/check_scene.gd
```
Skrip ini memuat `scenes/Main.tscn`, melangkah 300 frame, dan telah terverifikasi keluar dengan `exit 0` (0 error/warning).
