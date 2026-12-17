from db.connection import run_query, get_connection
from utils.pdf_rujukan import make_pdf, nomor_rujukan
from utils.email_service import valid_email, send_pdf, DeliveryUncertain

def detail(rid, faskes_id=None):
    sql = """SELECT r.*, f.nama AS faskes, f.alamat, f.kontak, f.nama_pic,
        f.telepon_pic, f.email_rujukan, f.email_terverifikasi,
        u.nama, m.nim, m.prodi, m.angkatan, m.tanggal_lahir, m.jenis_kelamin,
        k.keluhan_utama, p.diagnosis_awal, p.tindakan, staf.nama AS petugas
        FROM rujukan r JOIN faskes_mitra f ON f.id=r.faskes_id
        JOIN pelayanan p ON p.id=r.pelayanan_id JOIN users staf ON staf.id=p.petugas_id
        JOIN keluhan k ON k.id=p.keluhan_id JOIN mahasiswa m ON m.user_id=k.mahasiswa_id
        JOIN users u ON u.id=m.user_id WHERE r.id=%s"""
    params = (rid,)
    if faskes_id is not None:
        sql += " AND r.faskes_id=%s"
        params += (faskes_id,)
    rows = run_query(sql, params)
    return rows[0] if rows else None

def generate(rid):
    d = detail(rid)
    if not d:
        raise ValueError("Rujukan tidak ditemukan.")
    pdf = make_pdf(d)
    # Jangan mengubah lampiran setelah adanya percobaan pengiriman.
    run_query("""UPDATE rujukan SET pdf_surat=%s, email_tujuan_pdf=%s
        WHERE id=%s AND status_email='Belum dikirim' AND pdf_surat IS NULL""",
        (pdf,d["email_rujukan"],rid),fetch=False)
    return detail(rid)

def kirim(rid, petugas_id, config):
    if config.get("enabled") is not True:
        raise ValueError("SMTP belum diaktifkan.")
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("""SELECT r.id, r.status_email, r.pdf_surat, r.email_tujuan_pdf,
            r.created_at, f.email_rujukan, f.email_terverifikasi
            FROM rujukan r JOIN faskes_mitra f ON f.id=r.faskes_id
            WHERE r.id=%s FOR UPDATE""",(rid,))
        d = cur.fetchone()
        if not d or not d["pdf_surat"]:
            raise ValueError("Buat PDF dahulu.")
        if d["status_email"] not in ("Belum dikirim","Gagal dikirim"):
            raise ValueError("Pengiriman sudah berhasil atau sedang diproses.")
        email = d["email_tujuan_pdf"]
        if not d["email_terverifikasi"] or not valid_email(email) or email != d["email_rujukan"]:
            raise ValueError("Email PDF tidak sama dengan email resmi terverifikasi. Hubungi admin.")
        cur.execute("UPDATE rujukan SET status_email='Memproses' WHERE id=%s",(rid,))
        cur.execute("""INSERT INTO riwayat_email_rujukan (rujukan_id,petugas_id,penerima,status)
            VALUES (%s,%s,%s,'Memproses')""",(rid,petugas_id,email))
        log_id = cur.lastrowid
        conn.commit()
        try:
            send_pdf(config,email,nomor_rujukan(d),bytes(d["pdf_surat"]))
            status = "Berhasil dikirim"
        except DeliveryUncertain:
            status = "Tidak pasti"
        except Exception:
            status = "Gagal dikirim"
        cur.execute("""UPDATE rujukan SET status_email=%s,
            email_dikirim_pada=CASE WHEN %s='Berhasil dikirim' THEN NOW() ELSE email_dikirim_pada END
            WHERE id=%s""",(status,status,rid))
        cur.execute("UPDATE riwayat_email_rujukan SET status=%s WHERE id=%s",(status,log_id))
        conn.commit()
        return status
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()
