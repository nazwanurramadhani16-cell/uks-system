"""Buat akun admin/petugas awal secara lokal tanpa password bawaan."""
from getpass import getpass
from utils.auth import hash_password
from db.connection import run_query

if __name__ == "__main__":
    for role, nama in (("admin","Admin UKS"),("petugas","Petugas UKS")):
        email = input(f"Email {role}: ").strip()
        pw = getpass(f"Password {role} (min. 12 karakter): ")
        if not email or len(pw)<12:
            print("Email atau password tidak memenuhi ketentuan; dilewati.")
            continue
        if run_query("SELECT id FROM users WHERE email=%s",(email,)):
            print("Akun sudah ada; dilewati.")
            continue
        run_query("INSERT INTO users (nama,email,password_hash,role) VALUES (%s,%s,%s,%s)",
                  (nama,email,hash_password(pw),role),fetch=False)
        print(f"Akun {role} dibuat.")
