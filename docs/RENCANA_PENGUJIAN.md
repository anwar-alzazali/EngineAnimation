# Rencana Pengujian EngineAnimation

## Tujuan

Membuktikan bahwa backend animasi dapat dipasang, dijalankan, dan menghasilkan frame/video di GitHub Actions tanpa GPU dedicated.

## Gerbang 1 — kelayakan runtime

- [ ] Runner Ubuntu GitHub Actions menjalankan versi Blender yang dipatok secara eksplisit.
- [x] Blender berjalan dalam mode background.
- [x] Scene minimal dapat dibuat melalui Python.
- [x] Cycles device disetel ke CPU secara eksplisit.
- [x] Frame berhasil dirender dan file hasil dapat diverifikasi.
- [x] Log menyimpan versi Blender, konfigurasi, durasi, dan status proses.

Catatan: smoke test awal berhasil menggunakan Blender 5.0.1 dari paket Ubuntu. Versi runtime sudah tercatat, tetapi instalasi belum dipatok ke versi/arsip tertentu; karena itu Gerbang 1 belum sepenuhnya lulus.

## Gerbang 2 — baseline performa

Uji beberapa ukuran, bukan langsung mengasumsikan 1080x1920:
- 320x568 untuk smoke test.
- 540x960 untuk uji menengah.
- 1080x1920 untuk uji target.

Workflow `.github/workflows/benchmark-matrix.yml` menjalankan ketiganya dengan Cycles CPU dan 8 samples. Catat:
- waktu render per resolusi;
- ukuran file PNG;
- puncak RSS proses Blender (indikator penggunaan memori proses, bukan pengukuran RAM scene yang terisolasi);
- versi Blender, device, dan konfigurasi render.

Gerbang ini baru lulus setelah semua resolusi menghasilkan PNG valid dan laporan benchmark berhasil diunggah. Jangan menetapkan target FPS produksi sebelum baseline terukur.

## Gerbang 3 — kemampuan animasi

- [x] Karakter sederhana dengan armature.
- [x] Pose pada beberapa frame.
- [x] Perubahan pose antarframe terbukti secara visual pada prototipe awal.
- [ ] Transisi pose yang terukur dan bebas patahan sendi.
- [ ] Gerakan root dan gerakan anggota tubuh.
- [ ] Kamera tetap dan kamera bergerak.
- [ ] Render beberapa frame dengan identitas karakter konsisten.

Catatan: bukti awal baru menunjukkan mannequin berbentuk ruas silinder. Ini bukan bukti deformasi anatomi atau kualitas karakter produksi.

## Gerbang 4 — scene representatif

Gunakan adegan berbeda agar hasil tidak bias pada satu demo:
1. satu karakter berjalan;
2. dua karakter saling berinteraksi;
3. karakter mengambil atau memindahkan objek;
4. karakter dan lingkungan luar ruang;
5. beberapa karakter dalam satu scene.

Setiap adegan harus memeriksa anatomi, kontak, clipping, framing, pencahayaan, dan konsistensi antarframe.

## Gerbang 5 — video

- [ ] Frame sequence lengkap dan urut.
- [ ] FPS dan durasi sesuai konfigurasi.
- [ ] FFmpeg merakit MP4.
- [ ] Audio opsional dapat disinkronkan.
- [ ] File akhir dapat dibuka dan metadata diverifikasi.

## Aturan keputusan

Blender ditetapkan sebagai backend utama hanya setelah Gerbang 1 dan baseline Gerbang 2 berhasil. Jika runtime atau performa tidak memenuhi kebutuhan, bandingkan backend lain sebelum membangun fitur karakter secara besar-besaran.

CI tidak boleh mengklaim kualitas visual lulus hanya karena proses render keluar dengan kode 0. Artefak frame harus disimpan untuk pemeriksaan visual.
