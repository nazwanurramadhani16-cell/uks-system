-- Alternatif manual untuk database lama yang BELUM pernah dimigrasi.
-- Disarankan: python -m db.migrate (idempoten dan bisa dilanjutkan).
-- Pilih database lama pada MySQL client, lakukan backup dahulu.
-- Jangan menjalankan file ini bersama script migrate.py. Tidak menghapus data.
ALTER TABLE faskes_mitra
  ADD COLUMN nama_pic VARCHAR(100) NULL,
  ADD COLUMN jabatan_pic VARCHAR(100) NULL,
  ADD COLUMN telepon_pic VARCHAR(50) NULL,
  ADD COLUMN email_rujukan VARCHAR(254) NULL,
  ADD COLUMN email_terverifikasi BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE mahasiswa
  ADD COLUMN tanggal_lahir DATE NULL,
  ADD COLUMN jenis_kelamin VARCHAR(30) NULL;
ALTER TABLE rujukan
  ADD COLUMN pdf_surat LONGBLOB NULL,
  ADD COLUMN email_tujuan_pdf VARCHAR(254) NULL,
  ADD COLUMN status_email VARCHAR(30) NOT NULL DEFAULT 'Belum dikirim',
  ADD COLUMN email_dikirim_pada DATETIME NULL;
CREATE TABLE IF NOT EXISTS riwayat_email_rujukan (
 id INT AUTO_INCREMENT PRIMARY KEY,
 rujukan_id INT NOT NULL, petugas_id INT NOT NULL,
 penerima VARCHAR(254) NOT NULL, status VARCHAR(30) NOT NULL,
 waktu DATETIME DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY (rujukan_id) REFERENCES rujukan(id),
 FOREIGN KEY (petugas_id) REFERENCES users(id)
) ENGINE=InnoDB;
