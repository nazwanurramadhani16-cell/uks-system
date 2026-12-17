"""Surat rujukan internal UKS, bukan dokumen BPJS atau tanda tangan elektronik."""
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether

LOGO = Path(__file__).resolve().parents[1] / "assets" / "logo_web.png"

def nomor_rujukan(d):
    return f"{int(d['id']):06d}/SR/UKS/{d['created_at'].year}"

def make_pdf(d):
    out = BytesIO()
    doc = SimpleDocTemplate(out, pagesize=A4, rightMargin=20*mm, leftMargin=20*mm,
                            topMargin=18*mm, bottomMargin=18*mm,
                            title="Surat Rujukan UKS", author="UKS Kampus")
    styles = getSampleStyleSheet()
    body = ParagraphStyle("BodyUKS", parent=styles["Normal"], fontSize=10.5, leading=15, spaceAfter=3)
    title = ParagraphStyle("TitleUKS", parent=body, fontName="Helvetica-Bold", fontSize=14, leading=18, alignment=TA_CENTER)
    right = ParagraphStyle("RightUKS", parent=body, alignment=TA_RIGHT)
    def p(value, style=body):
        return Paragraph(escape(str(value if value not in (None, "") else "-")).replace("\n", "<br/>"), style)
    def fields(rows):
        t = Table([[p(label), p(":"), p(value)] for label, value in rows], colWidths=[43*mm, 5*mm, 122*mm], splitInRow=1)
        t.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),0),
                               ("TOPPADDING",(0,0),(-1,-1),2),("BOTTOMPADDING",(0,0),(-1,-1),2)]))
        return t
    logo = Image(str(LOGO), width=34*mm, height=15*mm, kind="proportional") if LOGO.exists() else p("UKS")
    head = Table([[logo, p("UNIT KESEHATAN KAMPUS\nINSTITUT TEKNOLOGI SAINS BANDUNG", title)]], colWidths=[39*mm,131*mm])
    head.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LINEBELOW",(0,0),(-1,-1),1,colors.black)]))
    def fmt(v):
        return v.strftime("%d-%m-%Y") if hasattr(v,"strftime") else v
    story = [head, Spacer(1,7*mm), p("SURAT RUJUKAN", title),
             p("No. "+nomor_rujukan(d), right), p("Tgl. "+fmt(d["created_at"]), right),
             p("Kepada Yth. / Fasilitas Kesehatan Tujuan"),
             fields([("Nama faskes",d.get("faskes")),("Alamat",d.get("alamat")),("PIC",d.get("nama_pic")),
                     ("Kontak",d.get("telepon_pic") or d.get("kontak")),("Email",d.get("email_rujukan"))]),
             Spacer(1,5*mm), p("Mohon pemeriksaan dan penanganan lebih lanjut terhadap mahasiswa berikut:"),
             fields([("Nama mahasiswa",d.get("nama")),("NIM",d.get("nim")),("Program studi",d.get("prodi")),
                     ("Angkatan",d.get("angkatan")),("Tanggal lahir",fmt(d.get("tanggal_lahir"))),
                     ("Jenis kelamin",d.get("jenis_kelamin")),("Keluhan",d.get("keluhan_utama")),
                     ("Diagnosis awal",d.get("diagnosis_awal")),("Tindakan awal",d.get("tindakan")),
                     ("Keterangan / alasan",d.get("alasan_rujukan"))]),
             Spacer(1,5*mm),p("Demikian surat rujukan ini disampaikan. Terima kasih atas perhatian dan kerja samanya."),
             KeepTogether([p("Mengetahui, Petugas UKS",right),Spacer(1,18*mm),p(d.get("petugas"),right),
                           p("Tanda tangan/pengesahan petugas diperlukan.",right)])]
    def footer(canvas, doc):
        canvas.setFont("Helvetica",8)
        canvas.drawString(20*mm,10*mm,"Dokumen internal UKS • Rahasia • Bukan surat BPJS")
        canvas.drawRightString(190*mm,10*mm,str(doc.page))
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    return out.getvalue()
