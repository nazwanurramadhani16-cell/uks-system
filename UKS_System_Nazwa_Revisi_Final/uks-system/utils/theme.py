"""
utils/theme.py  -  SATU-SATUNYA tempat font, ukuran teks, dan animasi.
Dipanggil dari ui.setup() sehingga otomatis berlaku di SEMUA halaman.
"""
import streamlit as st

FONT = "Plus Jakarta Sans"
FONT_STACK = ('"Plus Jakarta Sans", system-ui, -apple-system, "Segoe UI", Roboto, '
              '"Helvetica Neue", Arial, sans-serif')

# dipakai di ui.plot(): fig.update_layout(font=theme.PLOTLY_FONT)
PLOTLY_FONT = dict(family=FONT_STACK, size=13, color="#262B3D")

_IMPORT = ('<style>@import url("https://fonts.googleapis.com/css2?'
           'family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap");</style>')

_CSS = """
:root{
  --uks-font: __STACK__;
  --fs-xs:13px; --fs-sm:14px; --fs-base:15px;
  --fs-lg:18px; --fs-xl:22px; --fs-2xl:28px;
}

/* ===== FONT: satu keluarga untuk semua elemen (ikon Material dikecualikan) ===== */
html, body, .stApp,
.stApp :where(div,span,p,label,li,a,button,input,textarea,select,
              th,td,small,b,strong,em,h1,h2,h3,h4,h5,h6,[data-baseweb]):not([class*="material" i]):not([data-testid="stIconMaterial"]):not(.ms):not([class*="material" i] *){
  font-family: var(--uks-font) !important;
}

/* ===== UKURAN: skala yang sama di semua halaman ===== */
.stApp{ font-size:var(--fs-base); line-height:1.55; }
.stApp h1{ font-size:var(--fs-2xl) !important; font-weight:700; line-height:1.25; }
.stApp h2{ font-size:var(--fs-xl) !important;  font-weight:700; line-height:1.3; }
.stApp h3{ font-size:var(--fs-lg) !important;  font-weight:600; line-height:1.35; }
.stApp p, .stApp li, .stApp label,
[data-testid="stMarkdownContainer"] p{ font-size:var(--fs-base); }
.stApp .ms{font-family:"Material Symbols Rounded" !important;}
.stApp small, [data-testid="stCaptionContainer"], .stApp .stCaption{ font-size:var(--fs-sm); }
.stApp input, .stApp textarea, .stApp [data-baseweb="select"] *{ font-size:var(--fs-base); }
.stApp .stButton button, .stApp .stFormSubmitButton button{ font-size:var(--fs-base); font-weight:600; }
.stApp [data-baseweb="tab"]{ font-size:var(--fs-base); font-weight:600; }

.stApp .top h1{font-size:var(--fs-2xl) !important;}
.stApp .hero h1{font-size:var(--fs-2xl) !important;}
.stApp .row b,.stApp .fact b,.stApp .me b{font-size:var(--fs-base);}
.stApp .row small,.stApp .fact small,.stApp .me small,.stApp .chip,.stApp .stat .l,.stApp .sec span{font-size:var(--fs-sm);}
.stApp .stat .v{font-size:var(--fs-2xl);}
.stApp [data-testid="stDataFrame"]{font-family:var(--uks-font);font-size:var(--fs-sm);}
.stApp [data-testid="stPageLink"] p{font-size:var(--fs-base);}
/* ===== ANIMASI MASUK HALAMAN ===== */
@keyframes uksPageIn{ from{opacity:0; transform:translateY(10px);} to{opacity:1; transform:none;} }
.stApp .block-container{ animation:uksPageIn .5s cubic-bezier(.22,.61,.36,1) both; }

/* ===== SPLASH LOADING ===== */
.uks-splash{
  position:fixed; inset:0; z-index:999999;
  display:flex; flex-direction:column; align-items:center; justify-content:center; gap:6px;
  background:linear-gradient(160deg,#F5F6FF 0%,#EEF0FF 55%,#F7F3FF 100%);
  animation:splashIn .25s ease both;
}
.uks-splash.keluar{ animation:splashOut .55s ease .1s forwards; }
.uks-logo{
  position:relative; width:88px; height:88px; border-radius:26px; background:#fff;
  display:flex; align-items:center; justify-content:center;
  font-size:44px; font-weight:700; color:#7C66D6;
  box-shadow:0 10px 34px rgba(124,102,214,.22);
}
.uks-logo::after{
  content:""; position:absolute; inset:-10px; border-radius:34px;
  border:2px solid rgba(124,102,214,.35); animation:ring 1.6s ease-out infinite;
}
.uks-splash h2{ margin:26px 0 0; font-size:var(--fs-xl); color:#262B3D; font-weight:700; }
.uks-splash p{ margin:0; font-size:var(--fs-sm); color:#6B7190; }
.uks-bar{ width:180px; height:5px; margin-top:22px; border-radius:99px; background:rgba(124,102,214,.15); overflow:hidden; }
.uks-bar span{ display:block; width:45%; height:100%; border-radius:99px;
  background:linear-gradient(90deg,#7C66D6,#A592F0); animation:slide 1.1s ease-in-out infinite; }
@keyframes splashIn{ from{opacity:0} to{opacity:1} }
@keyframes splashOut{ from{opacity:1; visibility:visible} to{opacity:0; visibility:hidden} }
@keyframes ring{ 0%{transform:scale(.92); opacity:.9} 100%{transform:scale(1.28); opacity:0} }
@keyframes slide{ 0%{transform:translateX(-110%)} 100%{transform:translateX(320%)} }

@media (prefers-reduced-motion: reduce){
  .stApp .block-container, .uks-splash, .uks-logo::after, .uks-bar span{ animation:none !important; }
  .uks-splash.keluar{ display:none; }
}
""".replace("__STACK__", FONT_STACK)


def apply():
    """Pasang font + ukuran + animasi global. Panggil SEKALI dari ui.setup()."""
    st.markdown(_IMPORT, unsafe_allow_html=True)
    st.markdown(f"<style>{_CSS}</style>", unsafe_allow_html=True)


def splash_html(pesan="Menyiapkan layanan kesehatan kampus...", keluar=False):
    """HTML layar loading. keluar=True -> memudar sendiri (dipakai setelah dashboard siap)."""
    kelas = "uks-splash keluar" if keluar else "uks-splash"
    return (f'<div class="{kelas}"><div class="uks-logo">✚</div>'
            f'<h2>UKS Kampus</h2><p>{pesan}</p>'
            f'<div class="uks-bar"><span></span></div></div>')
