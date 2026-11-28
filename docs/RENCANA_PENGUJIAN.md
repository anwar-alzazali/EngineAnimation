# Rencana Pengujian EngineAnimation

## Tujuan

Membuktikan bahwa backend animasi dapat dipasang, dijalankan, dan menghasilkan frame/video di GitHub Actions tanpa GPU dedicated.

## Gerbang 1 — kelayakan runtime

- [ ] Runner Ubuntu GitHub Actions menjalankan versi Blender yang dipatok secara eksplisit dan lolos validasi ulang.
- [x] Blender berjalan dalam mode background.
- [x] Scene minimal dapat dibuat melalui Python.
- [x] Cycles device disetel ke CPU secara eksplisit.
- [x] Frame berhasil dirender dan file hasil dapat diverifikasi.
- [x] Log menyimpan versi Blender, konfigurasi, durasi, dan status proses.

Workflow kini dipatok ke runner `ubuntu-26.04` dan paket `blender=5.0.1+dfsg-1ubuntu1`. Validasi versi Blender 5.0.1 dilakukan sebelum render dan pada laporan hasil. Gerbang 1 menunggu satu eksekusi ulang workflow yang sudah dipatok ini.

## Gerbang 2 — baseline performa

Uji beberapa ukuran, bukan langsung mengasumsikan 1080x1920:
- 320x568 untuk smoke test.
- 540x960 untuk uji menengah.
- 1080x1920 untuk uji target.

Workflow `.github/workflows/benchmark-matrix.yml` menjalankan ketiganya dengan Cycles CPU dan 8 samples. Eksekusi awal berhasil pada Blender 5.0.1 dan mengunggah seluruh PNG serta laporan JSON.

### Hasil baseline awal

| Resolusi | Waktu render | Ukuran PNG |
|---|---:|---:|
| 320x568 | 0,594 detik | 146.110 byte |
| 540x960 | 1,363 detik | 405.716 byte |
| 1080x1920 | 5,495 detik | 1.548.649 byte |

- Renderer: Blender 5.0.1, Cycles CPU, 8 samples.
- FPS scene: 24.
- Puncak RSS proses: 603,89 MB (indikator penggunaan memori proses, bukan RAM scene yang terisolasi).
- Artefak: `blender-cycles-resolution-matrix`, berisi tiga PNG dan `benchmark-report.json`.
- Run: https://github.com/anwar-alzazali/EngineAnimation/actions/runs/46112956722

Hasil tersebut merupakan baseline satu kali pada runner GitHub Actions, bukan jaminan waktu render pada semua mesin atau beban produksi. Gerbang 2 lulus untuk keberhasilan render dan verifikasi teknis; pengulangan benchmark setelah runtime dipatok tetap diperlukan untuk memastikan reproduktibilitas. Jangan menetapkan target FPS produksi hanya dari satu sampel benchmark.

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


## Tahap 4 — kontinuitas siluet dan siklus gerak (sedang diuji)

Cabang `tahap-4/kontinuitas-rangka` menambahkan:
- volume badan atas dan kepala untuk mengurangi tampilan ruas silinder terpisah;
- bola sendi pada bahu, siku, pinggul, dan lutut yang mengikuti tulang terkait;
- keyframe lengan dan kaki pada lima titik waktu dalam siklus 24 frame;
- lima frame bukti dan laporan JSON yang memuat versi Blender serta durasi render.

Workflow `.github/workflows/continuity-rig.yml` memakai Blender 5.0.1 yang dipatok dan runner Ubuntu 26.04. Kelulusan workflow hanya membuktikan frame dan laporan berhasil dibuat; bukti visual tetap harus diperiksa untuk menilai celah sendi, clipping, kontak kaki, dan kontinuitas gerak.

**Batas tahap:** ini masih mannequin prototipe. Belum mencakup anatomi produksi, telapak tangan/kaki terperinci, wajah ekspresif, deformasi kulit, atau interaksi objek.


## Tahap 5 — eksperimen mesh kontinu berbobot armature

Cabang `tahap-5/mesh-kontinu-berbobot` menguji pendekatan berbeda dari kumpulan silinder dan bola:
- satu graf 19 titik pusat dan 18 sambungan;
- Skin Modifier membangun permukaan kontinu dari graf;
- Subdivision Surface menghaluskan permukaan;
- Armature Modifier mendeformasi mesh melalui kelompok bobot tulang;
- lima pose pada frame 1, 7, 13, 19, dan 24 dirender sebagai bukti.

Workflow `.github/workflows/skin-mesh.yml` menggunakan Blender 5.0.1 pada CPU. Artefak harus diperiksa untuk bentuk torso, transisi bahu/pinggul, distorsi di siku/lutut, dan apakah mesh benar-benar mengikuti tulang. Kelulusan CI tidak otomatis meluluskan kualitas bentuk atau bobot deformasi.

**Batas eksperimen:** mesh ini masih pendekatan prosedural kasar. Belum ada tangan, telapak kaki, anatomi otot, wajah, pakaian, atau rig produksi. Bila Skin Modifier menghasilkan distorsi atau bobot yang tidak stabil, hasil harus direvisi sebelum detail karakter ditambahkan.


## Tahap 6 — bentuk dasar tangan dan kaki (sedang diuji)

Cabang `tahap-6/bentuk-tangan-kaki` memperluas graf mesh dari 19 menjadi 31 titik dan dari 18 menjadi 30 sambungan:
- telapak tangan sederhana berbentuk mitten dengan cabang ibu jari dan ujung jari;
- bentuk kaki dengan punggung kaki, tumit, dan ujung depan;
- geometri telapak diwariskan ke kelompok bobot lengan bawah atau betis agar mengikuti gerak anggota tubuh;
- workflow memverifikasi jumlah titik/sambungan dan identitas geometri ekstremitas.

**Batas tahap:** ini baru siluet telapak, bukan jari-jari terpisah yang dapat digerakkan. Belum ada kontrol pergelangan tangan/kaki tersendiri, anatomi detail, atau uji kontak kaki berjalan. Artefak lima pose wajib diperiksa untuk memastikan cabang Skin Modifier tidak menghasilkan tonjolan atau lipatan yang tidak wajar.
