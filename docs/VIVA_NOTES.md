# Catatan Persiapan Viva — Modul 4

## 1. Jawaban Singkat Pertanyaan Dosen

### Mengapa sudut lokal, bukan global?
Dalam hierarki tulang (*bone hierarchy*) di game engine maupun robotika, tiap sendi anak menempel pada tulang induknya. Jika kita menyimpan **sudut lokal** (rotasi relatif terhadap tulang induk), maka ketika bahu diputar sebesar $\Delta\theta$, seluruh lengan bawah dan tangan ikut berputar secara alami tanpa harus menghitung ulang sudut setiap anak secara manual. Sudut global tinggal dijumlahkan dari akar: $\theta_{\text{global}, i} = \theta_{\text{global}, i-1} + \theta_{\text{lokal}, i}$.

### Apa yang berubah jika rantai punya lima bone?
- **Untuk Forward Kinematics (FK):** hampir tidak ada yang berubah — fungsi `forward_kinematics` tetap mengiterasi 5 elemen dalam list dan menjumlahkan sudut lokal serta vektor $(l_i \cos \theta_i, l_i \sin \theta_i)$ secara berurutan.
- **Untuk Inverse Kinematics (IK):** hukum kosinus analitik di `ik.py` tidak lagi cukup karena hanya memiliki 2 variabel untuk 1 target 2D (sistem menjadi *underdetermined* / punya tak hingga solusi). Untuk rantai 5-bone, kita memerlukan solver IK numerik/iteratif seperti **FABRIK** atau **CCD** (atau Jacobian *pseudoinverse*) yang memperbarui sendi secara bertahap hingga ujung rantai mendekati target.

---

## 2. Daftar Commit & Penjelasan Singkat (Viva)

| Hash | Ringkasan | Apa yang Berubah & Mengapa | Bukti Angka / Hasil |
|---|---|---|---|
| `8b63ca2` | `chore(m4): import lecturer starter unchanged` | Impor starter repo Modul 4 apa adanya sebagai baseline perbandingan. | `40 ok` (`tests.py`) |
| `7f7d3b7` | `fix(m4/godot): match gimbal demo Euler order to quaternion.py (Rz*Ry*Rx)` | Mengubah `gimbal_lock_demo.gd` dari `rotation` (`YXZ`) ke `Basis.from_euler(..., EULER_ORDER_ZYX)` agar sesuai `quaternion.py`. | `YXZ diff = 0.1736`, `ZYX diff ~ 1e-16` |
| `cd26cfd` | `feat(m4/quat): add look_at_quaternion and slerp_path_orientations` | Menambahkan `look_at_quaternion` dan `slerp_path_orientations` stdlib di `quaternion.py`. | `norm = 1.0`, `dot = 1.0`, `spread = 1.63e-13` |
| `5dd9a1a` | `feat(m4/godot): add slerp camera orientation option to spline_camera` | Menambahkan `use_slerp_orientation` (default `true`) dengan fallback `look_at()` di `spline_camera.gd`. | Terintegrasi di `PathCamera` |
| `96de3e1` | `test(m4/tests): assert both camera_path.json copies share control points` | Memastikan `data/camera_path.json` dan `godot_project/data/camera_path.json` identik. | `46 ok` (`tests.py`) |
| `7789e5f` | `docs(m4/ik): clarify post-reachability cos_theta2 float clamp` | Menjelaskan clamp `cos_theta2` di `ik.py` hanya pengaman float setelah cek `UnreachableTarget`. | Pitfall §12.6 terjaga |
| `62befb0` | `chore(m4): ignore Godot cache, imports, exports, and local prompt` | Mengabaikan `.godot/`, `*.import`, `export/`, `build/`, dan `prompt_antigravity_modul4.md`. | `.uid` tetap dilacak |
| `5d1fe27` | `docs(m4/docs): update README paths and local Verified table` | Menyesuaikan rujukan file eksternal dan tabel `Verified` lokal. | Python `3.12.6` tercatat |
| `8a6d51a` | `fix(m4/godot): use String.num_scientific instead of unsupported %.2e` | Mengganti `%.2e` yang tidak didukung `String.%` di GDScript Godot 4.7.2. | Menghilangkan teks mentah `%.2e` |
| `55c7f18` | `fix(m4/godot): orthonormalize DirectionalLight3D and OverviewCamera transforms` | Mengortonormalkan basis `DirectionalLight3D` dan `OverviewCamera` di `Main.tscn`. | Hilangkan warning transform |
| `f46332c` | `feat(m4/fk): add personal 3-bone right-arm chain in my_chain.py` | Menambahkan rantai pribadi 3-bone (`30, 26, 18 cm`; `40°, 50°, -15°`, status `ESTIMASI`). | `ujung_jari = (27.640, 62.670)` |
| `313cf8e` | `docs(m4/fk): add hand-worked 3-bone FK derivation for Lab 1` | Menulis perhitungan FK tangan langkah demi langkah di `docs/lab1_fk_by_hand.md`. | Cocok hingga `0.001 cm` |
| `8e73825` | `docs(m4/docs): add TODO_USER checklist for measured chain and reflections` | Mendaftarkan semua item yang butuh pengukuran/refleksi pribadi. | 5 item `TODO_USER` |
| `c3ec2b0` | `test(m4/fk): verify personal 3-bone right-arm FK against hand calculation` | Menguji `my_chain.py` terhadap hitungan tangan user di `tests.py`. | `55 ok` (`tests.py`) |
| `3be5201` | `feat(m4/fk): add personal 3-bone example with hand-worked notes in fk.py` | Menambahkan `personal_three_bone_example()` dan komentar hitungan di `fk.py`. | `58 ok` (`tests.py`) |
| `5bb3990` | `feat(m4/ik): add elbow='up'|'down' option and boundary tests` | Menambahkan solusi `elbow="down"` (`-theta2`) dan uji tepi `l1+l2` / `|l1-l2|`. | Galat FK `< 1e-9`, `65 ok` |
| `236b20e` | `feat(m4/spline): add personal temple tour path data/my_camera_path.json` | Menurunkan 5 titik kontrol (`R=3.0, y=1.8`) dari bbox `mymodel.obj`. | `look_target = [0, 0.75, 0]` |
| `e4e53d7` | `feat(m4/spline): load and test personal temple tour path in spline.py` | Menambahkan `load_my_camera_path()` dan tes endpoint di `tests.py`. | 41 sampel, `72 ok` |
| `4c71cc5` | `feat(m4/quat): prove Rx*Rz*Ry locks on roll=90 rather than yaw=90` | Membuktikan urutan `Rx*Rz*Ry` terkunci di `roll=90°` bukan `yaw=90°`. | `diff(roll=90)=1.11e-16`, `74 ok` |
| `c2ccc14` | `docs(m4/footslide): add mathematical diagnosis and before/after results` | Menulis rumus diagnosis `gap(t)` dan kaitan Pitfall §12.5. | Gap `2.50 m -> 0.00 m` |
| `5987462` | `feat(m4/quat): add renormalize_every drift demo and unit-norm check` | Membandingkan norm 5000 perkalian dengan vs tanpa renormalisasi. | `1.0` vs `0.999999999999954`, `76 ok` |
| `8ff253e` | `feat(m4/footslide): support variable-stride animation curve with zero gap` | Membaca kecepatan dari kurva stride yang berubah (`1.0 -> 1.6 m/s`). | Gap `0.000 m` di semua sampel, `78 ok` |
| `1f55737` | `feat(m4/godot): import Module 3 temple mesh and stone texture with ASSETS.md` | Menyalin `mymodel.obj` & `mytex.png` dari Modul 3 serta mencatat lisensi di `ASSETS.md`. | Mesh 408 segitiga, tekstur 256×256 |
| `766d15a` | `feat(m4/godot): load Module 3 mymodel.obj with procedural blockout fallback` | Memuat `mymodel.obj` di `temple_blockout.gd` dengan fallback kotak bertingkat. | Aman jika `.obj` tidak ada |
| `3698f1a` | `feat(m4/godot): use my_camera_path.json and look_target (0, 0.75, 0) for temple` | Menghubungkan kamera Godot ke `my_camera_path.json` dan tes sinkronisasinya. | `79 ok` (`tests.py`) |
| `1ea4bab` | `feat(m4/godot): upgrade arm rig to Lab 1 3-bone chain (Option A)` | Meng-upgrade `arm_kinematics.gd` ke 3-bone Lab 1 (skala 1 unit = 10 cm). | Pose FK `(40°, 50°, -15°)` + IK `Space` |
| `43afb57` | `feat(m4/godot): walk along spline path at matched speed with B-key bug toggle` | Menggerakkan walker di sepanjang kurva spline candi dengan tombol `B` untuk demo bug. | Default `1.0 m/s` (hijau) |
| `0863876` | `docs(m4/docs): add Lab 3 Euler vs quaternion prediction template` | Menyediakan template prediksi & refleksi Lab 3 dengan penanda `TODO_USER`. | Siap diisi setelah uji editor |
| `78793c6` | `chore(m4/godot): add export presets (*.json filter) and EXPORT.md` | Menyiapkan preset ekspor Web & Windows Desktop dengan filter `*.json`. | Build `export/` di-ignore |
| `f4fca90` | `test(m4/godot): add headless check_scene.gd verification script` | Menambahkan skrip cek headless 300 frame untuk `Main.tscn`. | Siap dijalankan di Godot CLI |
| `66a66ae` | `docs(m4/docs): update README unit table, Godot controls, and Verified status` | Memperbarui tabel unit, daftar tombol (`Space/C/B`), dan status verifikasi. | `79 ok` tercatat |
| `6119a04` | `docs(m4/docs): add REPORT_SKELETON.md with real test outputs and limitations` | Menyusun kerangka laporan lengkap + ≥2 keterbatasan konkret. | Siap untuk laporan akhir |
