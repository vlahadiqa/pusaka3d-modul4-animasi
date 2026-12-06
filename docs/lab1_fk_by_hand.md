# Lab 1 — Forward Kinematics (FK) dengan Tangan: Rantai Lengan 3-Bone

## 1. Spesifikasi Rantai (Bahu → Siku → Pergelangan → Ujung Jari)

Basis bahu diletakkan di titik asal $(0, 0)$ cm dengan sudut referensi global $\theta_0 = 0^\circ$ (sumbu $+x$):

| Segmen | Nama Bone | Panjang $l_i$ (cm) | Sudut Lokal $\theta_{i,\text{lokal}}$ | Sudut Global $\theta_i$ |
|---|---|---:|---:|---:|
| Bone 1 | Bahu → Siku | $29.0$ | $30^\circ$ | $30^\circ$ |
| Bone 2 | Siku → Pergelangan | $25.0$ | $60^\circ$ | $90^\circ$ |
| Bone 3 | Pergelangan → Ujung Jari | $18.0$ | $-30^\circ$ | $60^\circ$ |

Konvensi sudut lokal (mengikuti `fk.py`):
$$\theta_i = \theta_{i-1} + \theta_{i,\text{lokal}}, \qquad \mathbf{p}_i = \mathbf{p}_{i-1} + l_i (\cos \theta_i,\; \sin \theta_i)$$

---

## 2. Perhitungan Langkah demi Langkah ($\ge 3$ Desimal)

1. **Bahu ($\mathbf{p}_0$):**
   $$\mathbf{p}_0 = (0.000,\; 0.000)\text{ cm}$$

2. **Siku ($\mathbf{p}_1$):**
   - Sudut global: $\theta_1 = 0^\circ + 30^\circ = 30^\circ$
   - $\cos 30^\circ \approx 0.866025$, $\sin 30^\circ = 0.500000$
   - $x_1 = 0 + 29.0 \times 0.866025 = 25.1147 \approx 25.115\text{ cm}$
   - $y_1 = 0 + 29.0 \times 0.500000 = 14.5000 = 14.500\text{ cm}$
   - **$\mathbf{p}_1 = (25.115,\; 14.500)\text{ cm}$**

3. **Pergelangan ($\mathbf{p}_2$):**
   - Sudut global: $\theta_2 = 30^\circ + 60^\circ = 90^\circ$
   - $\cos 90^\circ = 0.000000$, $\sin 90^\circ = 1.000000$
   - $x_2 = 25.1147 + 25.0 \times 0.000000 = 25.115\text{ cm}$
   - $y_2 = 14.5000 + 25.0 \times 1.000000 = 39.500\text{ cm}$
   - **$\mathbf{p}_2 = (25.115,\; 39.500)\text{ cm}$**

4. **Ujung Jari ($\mathbf{p}_3$):**
   - Sudut global: $\theta_3 = 90^\circ + (-30^\circ) = 60^\circ$
   - $\cos 60^\circ = 0.500000$, $\sin 60^\circ \approx 0.866025$
   - $x_3 = 25.1147 + 18.0 \times 0.500000 = 25.1147 + 9.0000 = 34.1147 \approx 34.115\text{ cm}$
   - $y_3 = 39.5000 + 18.0 \times 0.866025 = 39.5000 + 15.5885 = 55.0885 \approx 55.088\text{ cm}$
   - **$\mathbf{p}_3 = (34.115,\; 55.088)\text{ cm}$**

---

## 3. Verifikasi Keluaran `python my_chain.py`

```text
bahu         = (0.000, 0.000) cm
siku         = (25.115, 14.500) cm   global angle = 30.0 deg
pergelangan  = (25.115, 39.500) cm   global angle = 90.0 deg
ujung_jari   = (34.115, 55.088) cm   global angle = 60.0 deg
```

Seluruh koordinat dari `fk.py` cocok dengan perhitungan tangan hingga $0.001\text{ cm}$.
