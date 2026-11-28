# EngineAnimation

Mesin animasi modular berbasis Python dengan Blender sebagai kandidat backend grafis dan GitHub Actions sebagai lingkungan pengujian serta render otomatis.

## Tujuan

Membangun mesin animasi yang dapat:
- Membuat dan mengelola scene secara terstruktur.
- Mengendalikan karakter, rig, pose, ekspresi, dan gerakan.
- Mengatur objek, interaksi, kamera, pencahayaan, dan lingkungan.
- Merender frame secara deterministik.
- Merakit frame dan audio menjadi video melalui FFmpeg.

EngineAnimation adalah **mesin animasi**, bukan aplikasi penulis naskah atau pengarah cerita. Sistem eksternal dapat mengirimkan instruksi animasi melalui kontrak data yang terdokumentasi.

## Prinsip teknis

1. Python menjadi bahasa orkestrasi dan API mesin.
2. Blender diisolasi di belakang adapter/backend agar dapat diganti.
3. Jalur CI wajib dapat berjalan pada GitHub-hosted runner tanpa GPU dedicated.
4. Cycles CPU menjadi jalur benchmark awal. Eevee tidak diasumsikan dapat berjalan tanpa GPU.
5. Uji kemampuan dengan adegan representatif, bukan satu demo saja.
6. Setiap fitur harus memiliki kontrak, pengujian, dan bukti hasil render.
7. Tidak mengunci format adegan ke API internal Blender.

## Status

Tahap awal: spesifikasi arsitektur dan pembuktian kelayakan backend. Belum ada klaim bahwa target kualitas atau performa telah tercapai.

## Dokumen

- [Arsitektur](docs/ARSITEKTUR.md)
- [Rencana pengujian](docs/RENCANA_PENGUJIAN.md)
