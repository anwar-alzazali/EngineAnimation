# Arsitektur EngineAnimation

## 1. Batas tanggung jawab

EngineAnimation bertanggung jawab mengubah instruksi animasi terstruktur menjadi scene, gerakan, frame, dan keluaran video.

Di luar tanggung jawab inti:
- Memahami atau menulis naskah.
- Menentukan makna cerita.
- Memutuskan dalil, sumber, atau aturan genre.
- Menjadi sistem LLM/agent.

Sistem lain boleh menjadi klien EngineAnimation melalui kontrak data yang stabil.

## 2. Lapisan sistem

~~~~text
Client / Animation Specification
              |
              v
      Public Python API
              |
              v
       Animation Core
       |      |      |
    Scene   Rig   Timeline
       |      |      |
       +------+------+
              |
              v
       Backend Adapter
              |
        Blender Backend
              |
       Rendered Frames
              |
       Video Assembler
          (FFmpeg)
              |
             MP4
~~~~

## 3. Modul inti

| Modul | Tanggung jawab |
|---|---|
| core | Siklus hidup proyek, konfigurasi, dan orkestrasi |
| scene | Scene graph, koleksi, objek, transformasi |
| character | Identitas karakter, rig, tulang, kontrol, deformasi |
| animation | Pose, action clip, keyframe, interpolasi, transisi |
| motion | Constraint, kontak, locomotion, dan integrasi fisika |
| camera | Kamera, framing, tracking, dan pergerakan kamera |
| environment | Geometri lingkungan, material, dan aset |
| lighting | Lampu, bayangan, atmosfer, dan eksposur |
| render | Kontrak backend, pengaturan render, antrean frame |
| pipeline | Validasi output, audio, encoding, dan ekspor |
| io | Skema data, impor, ekspor, dan versi format |

Modul dibuat bertahap. Daftar ini adalah batas tanggung jawab yang direncanakan, bukan klaim bahwa seluruh modul sudah tersedia.

## 4. Kontrak adegan

Format instruksi animasi harus:
- Independen dari Blender.
- Memiliki versi skema.
- Memiliki identitas stabil untuk scene, karakter, objek, kamera, dan klip.
- Menggunakan satuan eksplisit (meter, detik, frame, dan satuan sudut yang ditetapkan).
- Memvalidasi referensi aset dan target animasi.
- Menyimpan seed untuk proses acak yang harus deterministik.

Jangan menaruh objek Python Blender ke dalam kontrak publik.

## 5. Backend render

### Backend pertama: Blender + Cycles CPU

Alasan pemilihan awal:
- Blender menyediakan API Python untuk membangun scene dan mengendalikan render.
- Cycles memiliki jalur rendering CPU.
- Tidak membutuhkan GPU dedicated untuk benchmark awal.

Batasan:
- Rendering CPU dapat jauh lebih lambat daripada GPU.
- Waktu render final harus diukur pada GitHub Actions yang benar-benar digunakan.
- Eevee membutuhkan dukungan GPU; jangan menjadikannya jalur wajib pada runner tanpa GPU.
- Dukungan codec dan dependensi sistem harus diuji secara eksplisit.

### Abstraksi backend

Core hanya memanggil kontrak adapter, misalnya:
- membuat atau memuat scene;
- menerapkan karakter dan action;
- mengatur kamera dan pencahayaan;
- merender rentang frame;
- mengembalikan metadata hasil.

Backend Blender menerjemahkan kontrak tersebut ke Python API Blender.

## 6. Determinisme dan reproduksibilitas

Setiap job render harus mencatat:
- versi EngineAnimation;
- versi Blender;
- konfigurasi render;
- resolusi, FPS, rentang frame;
- seed;
- daftar aset dan checksum bila tersedia;
- waktu render dan status keluaran.

Hasil yang bergantung pada simulasi atau noise harus memiliki kebijakan cache/bake dan seed yang jelas.

## 7. Strategi pengembangan

Tidak membangun semua modul sekaligus. Urutan awal:
1. benchmark Blender Cycles CPU di GitHub Actions;
2. kontrak scene dan backend adapter;
3. karakter uji sederhana dengan rig;
4. pose dan klip animasi;
5. kamera, lingkungan, dan pencahayaan;
6. interaksi dan fisika;
7. render sequence dan ekspor video.

Setiap tahap harus memiliki uji otomatis dan artefak visual yang dapat diperiksa.
