"""SMTP dengan TLS wajib. Tidak ada pengiriman otomatis maupun mode sukses palsu."""
import re
import ssl
import smtplib
from email.message import EmailMessage

class DeliveryUncertain(RuntimeError):
    """Koneksi putus saat pengiriman; server mungkin sudah menerima pesan."""

def valid_email(value):
    return bool(value and len(value) <= 254 and re.fullmatch(r"[^\s@<>,;]+@[^\s@<>,;]+\.[^\s@<>,;]+", value))

def build_message(sender, recipient, number, pdf):
    if not valid_email(sender) or not valid_email(recipient):
        raise ValueError("Alamat email tidak valid.")
    if not pdf.startswith(b"%PDF"):
        raise ValueError("Lampiran bukan PDF.")
    msg = EmailMessage()
    msg["From"], msg["To"] = sender, recipient
    msg["Subject"] = "Surat rujukan UKS " + number
    msg.set_content("Yth. PIC fasilitas kesehatan mitra,\n\nTerlampir surat rujukan UKS. Mohon ditangani oleh petugas yang berwenang dan dijaga kerahasiaannya.\n\nTerima kasih,\nUKS Kampus")
    msg.add_attachment(pdf, maintype="application", subtype="pdf", filename="surat_rujukan_" + re.sub(r"[^a-zA-Z0-9_-]", "_", number) + ".pdf")
    return msg

def send_pdf(config, recipient, number, pdf):
    if config.get("enabled") is not True:
        raise RuntimeError("SMTP belum diaktifkan.")
    message = build_message(config["sender"], recipient, number, pdf)
    tls = ssl.create_default_context()
    mode = config.get("security", "starttls")
    if mode == "ssl":
        client = smtplib.SMTP_SSL(config["host"], int(config.get("port",465)), timeout=20, context=tls)
    elif mode == "starttls":
        client = smtplib.SMTP(config["host"], int(config.get("port",587)), timeout=20)
    else:
        raise ValueError("SMTP harus menggunakan TLS.")
    # Jangan biarkan kegagalan QUIT mengubah pengiriman yang telah diterima server.
    try:
        if mode == "starttls":
            client.ehlo()
            client.starttls(context=tls)
            client.ehlo()
        client.login(config["username"], config["password"])
        try:
            refused = client.send_message(message)
        except (smtplib.SMTPServerDisconnected, TimeoutError, OSError) as exc:
            # SMTPException inherits OSError; explicit refusal is known failure.
            if isinstance(exc, smtplib.SMTPResponseException) or isinstance(exc, smtplib.SMTPRecipientsRefused):
                raise
            raise DeliveryUncertain("Hasil SMTP tidak pasti.") from exc
        if refused:
            raise RuntimeError("Server menolak penerima.")
    finally:
        try:
            client.quit()
        except Exception:
            client.close()
