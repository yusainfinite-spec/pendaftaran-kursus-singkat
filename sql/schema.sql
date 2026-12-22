CREATE DATABASE IF NOT EXISTS kursus_singkat_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE kursus_singkat_db;

CREATE TABLE IF NOT EXISTS courses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    kode_kursus VARCHAR(20) NOT NULL,
    nama_kursus VARCHAR(100) NOT NULL,
    kategori VARCHAR(50) NOT NULL,
    instruktur VARCHAR(100) NOT NULL,
    tanggal_mulai DATE NOT NULL,
    kuota INT NOT NULL,
    biaya INT NOT NULL DEFAULT 0,
    deskripsi TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_courses_kode UNIQUE (kode_kursus),
    CONSTRAINT chk_courses_kuota CHECK (kuota > 0),
    CONSTRAINT chk_courses_biaya CHECK (biaya >= 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS registrations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT NOT NULL,
    nama_peserta VARCHAR(100) NOT NULL,
    nim_identitas VARCHAR(30) NOT NULL,
    no_hp VARCHAR(20) NOT NULL,
    email VARCHAR(100) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Terdaftar',
    waktu_daftar TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_registrations_course
        FOREIGN KEY (course_id) REFERENCES courses(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT uq_registration_course_email UNIQUE (course_id, email),
    CONSTRAINT uq_registration_course_nim UNIQUE (course_id, nim_identitas)
) ENGINE=InnoDB;
