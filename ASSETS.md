# Sumber & Lisensi Aset — Modul 4 (Pusaka3D)

| Berkas | Asal / Generator | Ukuran | Lisensi & Atribusi |
|---|---|---|---|
| `godot_project/assets/mymodel.obj` | Disalin dari proyek Modul 3 (`Module3_Code/data/mymodel.obj`), dibangkitkan secara prosedural oleh `make_mymodel.py` (34 balok bertingkat merepresentasikan Candi Prambanan, 272 verteks, 408 segitiga, bbox `[-1.0, 0.0, -1.0]` s.d. `[1.0, 1.49, 1.0]`, *signed volume* `+1.2186`). | ~34 KB | Karya sendiri (praktikum Grafika Komputer, Universitas Muhammadiyah Surabaya). |
| `godot_project/assets/mytex.png` | Dikonversi dari `Module3_Code/data/mytex.ppm` (256×256 piksel), yang diekstrak oleh `make_mytexture.py --crop 350 670 600 920` dari `kontak_foto.jpg` (kolom 1, baris 2 pada grid 4×4 = foto ke-10). | ~100 KB | Turunan dari foto sumber di bawah (**CC BY 4.0**, wajib atribusi penulis asli). |

## Atribusi Foto Sumber Tekstur (`kontak_foto.jpg` → `mytex.png`)

Berdasarkan `pusaka3d-main/data/manifest.csv`, `pusaka3d-main/data/sumber_foto.csv`, dan tata letak grid `contact_sheet.py` (`cols=4`, `box=300`, `pad=8`), area `--crop 350 670 600 920` jatuh pada sel `(baris=2, kolom=1)`, yaitu foto ke-10:

- **Berkas lokal (Modul 1):** `10_relief_dinding_batu.jpg` (*Relief pada dinding batu*)
- **Judul Wikimedia Commons:** `File:Candi_Prambanan_-_Kompleks_Candi_Prambanan_23.jpg`
- **Penulis:** Indonesiagood
- **Lisensi persis:** CC BY 4.0
- **URL Wikimedia Commons:** https://commons.wikimedia.org/wiki/File:Candi_Prambanan_-_Kompleks_Candi_Prambanan_23.jpg
- **Status turunan:** `mytex.png` adalah karya turunan (*crop* 250×250 piksel yang di-resample ke 256×256) dari foto di atas, sehingga dirilis dengan kewajiban atribusi **CC BY 4.0** kepada penulis asli (`Indonesiagood`).
