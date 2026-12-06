# Lab 2 — Diagnosis & Perbaikan Foot-Sliding (*Ice Skating*)

## 1. Rumus Diagnosis

*Foot-sliding* terjadi ketika perpindahan node *root* karakter yang digerakkan oleh skrip tidak sama dengan jarak langkah kaki yang sebenarnya ditempuh oleh klip animasi. Secara matematis, selisih posisi (*gap*) pada waktu $t$ adalah:

$$\text{gap}(t) = x_{\text{root}}(t) - x_{\text{anim}}(t) = \left(\text{scripted\_speed} - \text{stride\_per\_cycle} \times \text{cycle\_rate}\right) \cdot t$$

Agar kaki tetap menapak di lantai tanpa tergelincir ($\text{gap}(t) = 0$ untuk semua $t$), kecepatan translasi *root* harus disinkronkan tepat sama dengan kecepatan langkah animasi:

$$\text{scripted\_speed}_{\text{benar}} = \text{stride\_per\_cycle} \times \text{cycle\_rate}$$

---

## 2. Kaitan dengan Pitfall §12.5

Dalam Pitfall §12.5 (*root-motion vs. animation-speed mismatch*), kesalahan yang sering muncul adalah menganggap kecepatan gerak karakter cukup diatur lewat satu konstanta di skrip (misalnya `scripted_speed = 1.5 m/s`), sementara klip animasi berjalan pada laju `stride_per_cycle = 1.0 m/siklus` dan `cycle_rate = 1.0 siklus/s` (`1.0 m/s`). Karena kedua sumber gerak tidak disinkronkan, selisihnya menumpuk secara linear sebesar `0.50 m` setiap detik sehingga kaki terlihat terseret di atas permukaan lantai.

---

## 3. Hasil Pengukuran Sebelum & Sesudah (`python foot_slide_bug.py`)

**Sebelum perbaikan (`scripted_speed = 1.5 m/s` vs animasi `1.0 m/s`):**

```text
-- buggy: scripted_speed = 1.5 m/s, animation authors 1.0 m/s of travel --
  t=0s  root=0.00 m  animation=0.00 m  foot-slide=+0.00 m
  t=1s  root=1.50 m  animation=1.00 m  foot-slide=+0.50 m
  t=2s  root=3.00 m  animation=2.00 m  foot-slide=+1.00 m
  t=3s  root=4.50 m  animation=3.00 m  foot-slide=+1.50 m
  t=4s  root=6.00 m  animation=4.00 m  foot-slide=+2.00 m
  t=5s  root=7.50 m  animation=5.00 m  foot-slide=+2.50 m
```

**Sesudah perbaikan (`scripted_speed = stride_per_cycle * cycle_rate = 1.0 m/s`):**

```text
-- fixed: scripted_speed set to STRIDE_PER_CYCLE * CYCLE_RATE = 1.0 m/s --
  t=0s  root=0.00 m  animation=0.00 m  foot-slide=+0.00 m
  t=1s  root=1.00 m  animation=1.00 m  foot-slide=+0.00 m
  t=2s  root=2.00 m  animation=2.00 m  foot-slide=+0.00 m
  t=3s  root=3.00 m  animation=3.00 m  foot-slide=+0.00 m
  t=4s  root=4.00 m  animation=4.00 m  foot-slide=+0.00 m
  t=5s  root=5.00 m  animation=5.00 m  foot-slide=+0.00 m

foot-slide after 5 s: buggy = 2.50 m, fixed = 0.00 m
```

Pada $t = 5\text{ s}$, celah *foot-slide* turun dari **2.50 m** menjadi **0.00 m**.
