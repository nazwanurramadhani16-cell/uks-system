"""Jalankan dari root: python -m db.migrate. Tambah kolom/tabel saja; bisa diulang."""
from db.connection import get_connection

COLUMNS = {
    "faskes_mitra": {
        "nama_pic": "VARCHAR(100) NULL", "jabatan_pic": "VARCHAR(100) NULL",
        "telepon_pic": "VARCHAR(50) NULL", "email_rujukan": "VARCHAR(254) NULL",
        "email_terverifikasi": "BOOLEAN NOT NULL DEFAULT FALSE",
    },
    "mahasiswa": {"tanggal_lahir": "DATE NULL", "jenis_kelamin": "VARCHAR(30) NULL"},
    "rujukan": {
        "pdf_surat": "LONGBLOB NULL", "email_tujuan_pdf": "VARCHAR(254) NULL",
        "status_email": "VARCHAR(30) NOT NULL DEFAULT 'Belum dikirim'",
        "email_dikirim_pada": "DATETIME NULL",
    },
}
CREATE_LOG = """CREATE TABLE IF NOT EXISTS riwayat_email_rujukan (
 id INT AUTO_INCREMENT PRIMARY KEY,
 rujukan_id INT NOT NULL, petugas_id INT NOT NULL,
 penerima VARCHAR(254) NOT NULL, status VARCHAR(30) NOT NULL,
 waktu DATETIME DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY (rujukan_id) REFERENCES rujukan(id),
 FOREIGN KEY (petugas_id) REFERENCES users(id)
) ENGINE=InnoDB"""

def migrate():
    conn = get_connection()
    cur = conn.cursor()
    try:
        for table, columns in COLUMNS.items():
            for col, definition in columns.items():
                cur.execute("SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=%s AND COLUMN_NAME=%s", (table,col))
                if not cur.fetchone()[0]:
                    cur.execute(f"ALTER TABLE `{table}` ADD COLUMN `{col}` {definition}")
                    print(f"Ditambahkan: {table}.{col}")
        cur.execute(CREATE_LOG)
        conn.commit()
        print("Migrasi selesai; data lama tetap ada.")
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    migrate()
