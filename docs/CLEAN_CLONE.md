# Transkrip Reproduksi dari Bersih (*Clean Clone*)

Pengujian dilakukan pada **2026-12-06** (Windows 11 `10.0.26300`, Python `3.12.6`, Git `2.54.0`) dengan meng-clone repositori ke folder sementara `%TEMP%\m4_clean_clone`, menjalankan `python tests.py`, dan memeriksa keberadaan seluruh skrip yang dirujuk `godot_project/scenes/Main.tscn`.

## Perintah yang Dijalankan

```powershell
$tmp = Join-Path $env:TEMP "m4_clean_clone"
git clone . $tmp
Push-Location $tmp
python tests.py
Select-String -Path "godot_project\scenes\Main.tscn" -Pattern 'res://scripts/[^"]+' |
  ForEach-Object { $p = $_.Matches[0].Value -replace 'res://','godot_project/'; Write-Host "$p exists:" (Test-Path $p) }
Pop-Location
Remove-Item -Recurse -Force $tmp
```

## Ringkasan Keluaran

```text
Cloning into 'C:\Users\ADVANW~1\AppData\Local\Temp\m4_clean_clone'...
done.
...
ALL CHECKS PASSED (79 ok)
--- Check Main.tscn script paths ---
godot_project/scripts/arm_kinematics.gd exists: True
godot_project/scripts/spline_camera.gd exists: True
godot_project/scripts/foot_slide_demo.gd exists: True
godot_project/scripts/temple_blockout.gd exists: True
godot_project/scripts/gimbal_lock_demo.gd exists: True
```

Seluruh 79 pemeriksaan Python lulus pada clone bersih dan tidak ada *missing script* pada `Main.tscn`.
