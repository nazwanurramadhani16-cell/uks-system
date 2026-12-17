"""Siapkan akun dosen di database demo, tanpa menghapus akun/data yang ada."""
import streamlit as st
from db.connection import get_connection
from utils.auth import hash_password, login
from utils.demo import demo_config, DEMO_NAME


def main():
    cfg = demo_config(st.secrets)
    if not cfg:
        raise SystemExit("Isi [demo] dengan enabled=true, username, password pada secrets.toml. Gunakan database dummy.")
    email, password = str(cfg["username"]).strip(), str(cfg["password"])
    if not email or "@" not in email or len(email)>120 or not password or password=="CHANGE_ME":
        raise SystemExit("Isi username/email dan password demo yang valid.")
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT id,nama,role,faskes_id FROM users WHERE email=%s FOR UPDATE", (email,))
        existing = cur.fetchone()
        if existing and (existing["nama"] != DEMO_NAME or existing["role"] != "admin"):
            raise ValueError("Email sudah milik akun lain. Gunakan email demo khusus; akun tersebut tidak diubah.")
        cur.execute("SELECT id FROM faskes_mitra ORDER BY id LIMIT 1")
        first = cur.fetchone()
        faskes_id = (existing.get("faskes_id") if existing else None) or (first["id"] if first else None)
        hashed = hash_password(password)
        if existing:
            uid=existing["id"]
            cur.execute("UPDATE users SET password_hash=%s,faskes_id=%s WHERE id=%s",(hashed,faskes_id,uid))
            status = "DIPERBARUI"
        else:
            cur.execute("INSERT INTO users (nama,email,password_hash,role,faskes_id) VALUES (%s,%s,%s,'admin',%s)",
                        (DEMO_NAME,email,hashed,faskes_id))
            uid=cur.lastrowid
            status = "DIBUAT"
        cur.execute("SELECT user_id FROM mahasiswa WHERE user_id=%s",(uid,))
        if not cur.fetchone():
            cur.execute("INSERT INTO mahasiswa (user_id,nim,prodi,angkatan,no_hp) VALUES (%s,%s,%s,%s,%s)",
                        (uid,f"DOSEN-{uid}","Dosen Penilai (Dummy)",2025,None))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()
    print(f"Akun demo {status}.")
    print("Login:", "BERHASIL" if login(email,password) else "GAGAL")
    print("POV Mahasiswa, Petugas, Admin: siap.")
    print("POV Mitra: siap." if faskes_id else "POV Mitra: tambahkan faskes dummy, lalu jalankan script ini lagi.")


if __name__ == "__main__":
    main()
