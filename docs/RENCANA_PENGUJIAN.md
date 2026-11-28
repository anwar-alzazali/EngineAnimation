# Rencana Pengujian EngineAnimation

## Tujuan

Membuktikan bahwa backend animasi dapat dipasang, dijalankan, dan menghasilkan frame/video di GitHub Actions tanpa GPU dedicated.

## Gerbang 1 — kelayakan runtime

- [ ] Runner Ubuntu GitHub Actions dapat mengunduh dan menjalankan versi Blender yang dipatok.
- [ ] Blender berjalan dalam mode background.
- [ ] Scene minimal dapat dibuat melalui Python.
- [ ] Cycles device disetel ke CPU secara eksplisit.
- [ ] Satu frame berhasil dirender dan file hasil dapat diverifikasi.
- [ ] Log menyimpan versi Blender, konfigurasi, durasi, dan status proses.

## Gerbang 2 — baseline performa

Uji beberapa ukuran, bukan langsung mengasumsikan 1080x1920:
- 320x568 untuk smoke test.
- 540x960 untuk uji menengah.
- 1080x1920 untuk uji target.

Catat:
- waktu render per frame;
- total waktu render;
- penggunaan RAM maksimum jika dapat diukur;
- ukuran file;
- kegagalan atau timeout.

Jangan menetapkan target FPS produksi sebelum baseline terukur.

## Gerbang 3 — kemampuan animasi

- [ ] Karakter sederhana dengan armature.
- [ ] Pose pada beberapa frame.
- [ ] Transisi antarpose.
- [ ] Gerakan root dan gerakan anggota tubuh.
- [ ] Kamera tetap dan kamera bergerak.
- [ ] Render beberapa frame dengan identitas karakter konsisten.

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
