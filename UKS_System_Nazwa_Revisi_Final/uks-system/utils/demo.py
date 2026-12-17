"""Role switching for the authenticated, explicitly enabled demo account only."""
DEMO_NAME = "Dosen Penilai"
DEMO_ROLES = ("mahasiswa", "petugas", "admin", "mitra")


def demo_config(secrets):
    try:
        cfg = dict(secrets["demo"])
    except Exception:
        return {}
    if cfg.get("enabled") is True and cfg.get("username") and cfg.get("password"):
        return cfg
    return {}


def is_demo_user(user, cfg):
    return bool(
        cfg.get("enabled") is True
        and user.get("email", "").strip().casefold() == str(cfg.get("username", "")).strip().casefold()
        and cfg.get("username")
        and user.get("role") == "admin"
        and user.get("nama") == DEMO_NAME
    )


def start_session(session, user, cfg):
    """Call only after password verification by login()."""
    session["user_id"] = user["id"]
    session["nama"] = user["nama"]
    session["role"] = user["role"]
    session["faskes_id"] = user.get("faskes_id")
    session["_demo_identity"] = (
        {"id": user["id"], "email": user["email"], "nama": user["nama"], "role": user["role"]}
        if is_demo_user(user, cfg) else None
    )


def is_demo_session(session, cfg):
    identity = session.get("_demo_identity")
    return bool(identity and session.get("user_id") == identity.get("id") and is_demo_user(identity, cfg))


def switch_role(session, cfg, target, query):
    """Returns None on success; raises ValueError without changing identity on failure."""
    if not is_demo_session(session, cfg):
        raise ValueError("Hanya akun demo dosen terautentikasi yang dapat mengganti POV.")
    if target not in DEMO_ROLES:
        raise ValueError("POV tidak valid.")
    uid = session["user_id"]
    # Re-check database grant before each role switch.
    users = query("SELECT id,nama,email,role,faskes_id FROM users WHERE id=%s", (uid,))
    if not users or not is_demo_user(users[0], cfg):
        raise ValueError("Akun demo tidak lagi valid. Keluar dan masuk kembali.")
    faskes_id = users[0].get("faskes_id")
    if target == "mahasiswa" and not query("SELECT user_id FROM mahasiswa WHERE user_id=%s", (uid,)):
        raise ValueError("Profil mahasiswa demo belum tersedia. Jalankan python buat_akun_dosen.py.")
    if target == "mitra":
        if not faskes_id or not query("SELECT id FROM faskes_mitra WHERE id=%s", (faskes_id,)):
            raise ValueError("Tambahkan faskes dummy melalui Admin, lalu jalankan python buat_akun_dosen.py.")
    # Same demo user ID in every POV; never modify the user's DB role.
    session["faskes_id"] = faskes_id
    session["role"] = target
    for key in ("kode_terakhir", "pesan", "pesan_admin", "pesan_mitra", "hasil_email", "obat_action", "pic_action"):
        session.pop(key, None)
