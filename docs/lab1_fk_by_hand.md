# Lab 1 — Forward Kinematics (FK) dengan Tangan: Rantai Lengan Kanan 3-Bone

> **Status Data:** **ESTIMASI, BELUM DIUKUR** (nilai tipikal lengan dewasa dalam satuan cm; akan diganti dengan hasil pengukuran asli, lihat `docs/TODO_USER.md`).

## 1. Spesifikasi Rantai (Lengan Kanan, 3 Bone)

Basis bahu diletakkan di titik asal $(0, 0)$ cm dengan sudut referensi global $\theta_0 = 0^\circ$ (sumbu $+x$):

| Segmen | Nama Bone | Panjang $l_i$ (cm) | Sudut Lokal $\theta_{i,\text{lokal}}$ |
|---|---|---:|---:|
| Bone 1 | Bahu → Siku | $30.0$ | $40^\circ$ |
| Bone 2 | Siku → Pergelangan | $26.0$ | $50^\circ$ |
| Bone 3 | Pergelangan → Ujung Jari | $18.0$ | $-15^\circ$ |

Konvensi sudut lokal (mengikuti `fk.py`):
$$\theta_i = \theta_{i-1} + \theta_{i,\text{lokal}}, \qquad \mathbf{p}_i = \mathbf{p}_{i-1} + l_i (\cos \theta_i,\; \sin \theta_i)$$

---

## 2. Perhitungan Langkah demi Langkah ($\ge 3$ Desimal)

1. **Bahu ($\mathbf{p}_0$):**
   $$\mathbf{p}_0 = (0.000,\; 0.000)\text{ cm}$$

2. **Siku ($\mathbf{p}_1$):**
   - Sudut global: $\theta_1 = 0^\circ + 40^\circ = 40^\circ$
   - $\cos 40^\circ \approx 0.766044$, $\sin 40^\circ \approx 0.642788$
   - $x_1 = 0 + 30.0 \times 0.766044 = 22.9813 \approx 22.981\text{ cm}$
   - $y_1 = 0 + 30.0 \times 0.642788 = 19.2836 \approx 19.284\text{ cm}$
   - **$\mathbf{p}_1 = (22.981,\; 19.284)\text{ cm}$**

3. **Pergelangan ($\mathbf{p}_2$):**
   - Sudut global: $\theta_2 = 40^\circ + 50^\circ = 90^\circ$
   - $\cos 90^\circ = 0.000000$, $\sin 90^\circ = 1.000000$
   - $x_2 = 22.9813 + 26.0 \times 0 = 22.981\text{ cm}$
   - $y_2 = 19.2836 + 26.0 \times 1 = 45.2836 \approx 45.284\text{ cm}$
   - **$\mathbf{p}_2 = (22.981,\; 45.284)\text{ cm}$**

4. **Ujung Jari ($\mathbf{p}_3$):**
   - Sudut global: $\theta_3 = 90^\circ + (-15^\circ) = 75^\circ$
   - $\cos 75^\circ \approx 0.258819$, $\sin 75^\circ \approx 0.965926$
   - $x_3 = 22.9813 + 18.0 \times 0.258819 = 22.9813 + 4.6587 = 27.6401 \approx 27.640\text{ cm}$
   - $y_3 = 45.2836 + 18.0 \times 0.965926 = 45.2836 + 17.3867 = 62.6703 \approx 62.670\text{ cm}$ (dengan pembulatan 3 desimal per langkah: $45.284 + 17.387 = 62.671\text{ cm}$, selisih $0.0007\text{ cm}$)
   - **$\mathbf{p}_3 = (27.640,\; 62.670)\text{ cm}$**

---

## 3. Verifikasi Keluaran `python my_chain.py`

```text
Status data: ESTIMASI, BELUM DIUKUR
bahu         = (0.000, 0.000) cm
siku         = (22.981, 19.284) cm   global angle = 40.0 deg
pergelangan  = (22.981, 45.284) cm   global angle = 90.0 deg
ujung_jari   = (27.640, 62.670) cm   global angle = 75.0 deg
```

Seluruh koordinat dari `fk.py` cocok dengan perhitungan tangan hingga $0.001\text{ cm}$.
