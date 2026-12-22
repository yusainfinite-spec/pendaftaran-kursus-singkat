USE kursus_singkat_db;

INSERT IGNORE INTO courses (id, kode_kursus, nama_kursus, kategori, instruktur, tanggal_mulai, kuota, biaya, deskripsi) VALUES
(1, 'WEB-101', 'Dasar Pengembangan Web dengan Flask & MySQL', 'Pemrograman', 'Bima Pratama, S.Kom', '2026-12-21', 20, 150000, 'Kursus intensif 3 hari membahas routing Flask, template Jinja2, dan integrasi MySQL menggunakan PyMySQL.'),
(2, 'UIX-102', 'Desain Antarmuka Aplikasi Web Modern', 'Desain', 'Nadia Kusuma, S.Ds', '2026-12-22', 2, 120000, 'Pelatihan praktis menyusun wireframe, hierarki visual, dan komponen CSS responsif untuk aplikasi kampus.'),
(3, 'DAT-201', 'Analisis Data Terapan dengan Python', 'Data', 'Rendra Wijaya, M.Kom', '2026-12-24', 15, 175000, 'Pengolahan data tabel, pembersihan dataset, dan pembuatan visualisasi ringkas untuk pengambilan keputusan.'),
(4, 'ENG-105', 'Bahasa Inggris Presentasi Teknis', 'Bahasa', 'Sinta Maharani, M.Pd', '2026-12-26', 25, 0, 'Kelas gratis persiapan presentasi proyek teknologi dan dokumentasi sistem berbahasa Inggris.'),
(5, 'DIG-108', 'Strategi Pemasaran Konten UMKM', 'Bisnis Digital', 'Bagus Santoso, S.E', '2026-12-28', 18, 100000, 'Menyusun kalender konten, copywriting dasar, dan evaluasi jangkauan kampanye digital.');

INSERT IGNORE INTO registrations (id, course_id, nama_peserta, nim_identitas, no_hp, email, status) VALUES
(1, 1, 'Dina Kartika', '014624001', '081234567801', 'dina.kartika@contoh.ac.id', 'Terdaftar'),
(2, 1, 'Fajar Nugroho', '014624002', '085678901202', 'fajar.nugroho@contoh.ac.id', 'Terdaftar'),
(3, 2, 'Tania Permata', '014624003', '081398765403', 'tania.permata@contoh.ac.id', 'Terdaftar'),
(4, 2, 'Gilang Ramadhan', '014624004', '087811223304', 'gilang.ramadhan@contoh.ac.id', 'Terdaftar'),
(5, 3, 'Hana Safitri', '014624005', '082144556605', 'hana.safitri@contoh.ac.id', 'Terdaftar');
