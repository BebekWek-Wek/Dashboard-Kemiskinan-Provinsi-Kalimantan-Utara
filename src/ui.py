import streamlit as st, plotly.express as px
from .config import IND, KALTARA
from .data import get, updated
import base64
from .config import ROOT
CSS = """<style>
[data-testid=stSidebar]{background:linear-gradient(#0b2a4a,#08203a)}
[data-testid=stSidebar] *{color:#fff}
[data-testid=stMetric]{background:#fff;border-radius:12px;padding:14px 18px;border-left:4px solid #f5a623}
.hero{background:linear-gradient(100deg,#0b2a4a,#1565a8);color:#fff;border-radius:14px;padding:32px;font-size:1.2rem;line-height:1.7;min-height:230px;background-size:cover}
h1,h2,h3{color:#0b2a4a}
</style>"""
COLOR = {"p0":"#c2410c","jpm":"#c2410c","p1":"#b91c1c","p2":"#7f1d1d","gk":"#d97706","exp":"#0f766e","tpt":"#ea580c","upah":"#1565a8"}

def show(fig, ask, how, limit):
    st.subheader(ask)
    fig.update_layout(separators=",.", template="plotly_white", margin=dict(l=10,r=10,t=30,b=10))
    st.plotly_chart(fig, width="stretch")
    with st.expander("Cara membaca dan batasan"):
        st.write(f"**Cara membaca:** {how}\n\n**Batasan:** {limit}")

def need(df, label):
    if df.empty:
        st.info(f"Data tidak tersedia: {label}. Lihat 'Data dan filter' di sidebar untuk status sinkronisasi.")
        return False
    return True

def series(code, level, key):
    """Ambil satu seri; pengguna memilih periode/kategori bila lebih dari satu."""
    d = get(code, level)
    for col, name in (("periode","Periode"), ("kategori","Kategori")):
        opts = list(d[col].unique())
        if len(opts) > 1:
            d = d[d[col] == st.selectbox(f"{name} · {IND[code][0]}", opts, key=f"{key}{col}")]
    return d

def source(d):
    if len(d): st.caption(f"Sumber: {'; '.join(d.sumber.unique())} · Terakhir disinkronkan: {updated()}")

def b64(name):
    p = ROOT / "assets" / name
    return f"url(data:image/jpeg;base64,{base64.b64encode(p.read_bytes()).decode()})" if p.exists() else "none"

def banner(title, sub):
    st.markdown(f"<div style='background:linear-gradient(90deg,#0b2a4a 35%,#0b2a4a55),{b64('hero.jpg')} center 62%/cover;border-radius:14px;padding:34px 30px;margin-bottom:18px;color:#fff'><div style='font-size:2rem;font-weight:700'>{title}</div><div>{sub}</div></div>", unsafe_allow_html=True)

def sidebar_art():
    st.markdown(f"<style>[data-testid=stSidebar]{{background:{b64('hutan.jpg')} bottom/100% auto no-repeat,#0b2a4a}}</style>", unsafe_allow_html=True)

CSS = CSS.replace("</style>", "") + """

html,body,[class*=st-],h1,h2,h3{font-family:Inter,sans-serif}
[data-testid=stIconMaterial]{font-family:'Material Symbols Rounded'!important}
.block-container{padding:2.5rem 1.5rem 1rem}
.brand{font-size:1.65rem;font-weight:700;line-height:1.2;border-bottom:1px solid #ffffff44;padding-bottom:14px}
.brand span{display:block;font-size:1.1rem;font-weight:400;margin-top:6px}
[data-testid=stPageLink] a{padding:12px 10px;border-radius:8px}
[data-testid=stPageLink] a[aria-current=page],[data-testid=stPageLink] a:hover{background:#1565a8}
[data-testid=stPageLink] p{white-space:normal}
[data-testid=stSidebar] [data-testid=stExpander]{background:#0b2a4acc;border-radius:8px}
[data-testid=stSidebar] button{background:#1565a8}
.slogan{font-family:Caveat,cursive;font-size:2rem;text-align:center;transform:rotate(-5deg);margin:90px 0 30px}
.card{background:#fff;border-radius:12px;padding:14px 16px;box-shadow:0 2px 8px #0b2a4a14;margin-bottom:12px;color:#0b2a4a}
.row{display:flex;gap:12px;align-items:center;margin:9px 0}
.row small{display:block;line-height:1.35}
.dot{flex:0 0 52px;height:52px;border-radius:50%;display:flex;align-items:center;justify-content:center}
.row img{width:36px}
.kpi{min-height:112px}.kpi b{display:block;font-size:1.5rem}
.icons{display:flex;gap:28px;margin-top:22px;font-size:.85rem;text-align:center;font-weight:600}
.h{font-weight:700;font-size:1.15rem;display:flex;gap:10px;align-items:center}
</style>"""

def ic(name, size=24, color="#fff"):
    svg = (ROOT/f"assets/icons/{name}.svg").read_text()
    svg = svg.replace("currentColor", color).replace('width="16" height="16"', f'width="{size}" height="{size}"')
    return f"<img style='width:{size}px' src='data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}'>"

# Ornamen belah ketupat (buatan sendiri, bukan motif adat tertentu)
_P = "<svg xmlns='http://www.w3.org/2000/svg' width='28' height='14'><path d='M0 7L7 0l7 7-7 7zM14 7l7-7 7 7-7 7z' fill='#f5a623'/><path d='M4 7l3-3 3 3-3 3zM18 7l3-3 3 3-3 3z' fill='#0b2a4a'/></svg>"
_U = "url(data:image/svg+xml;base64," + base64.b64encode(_P.encode()).decode() + ")"
CSS = CSS.replace("</style>", "") + f".brand::before,.hero::after{{content:'';display:block;height:14px;background:{_U} repeat-x;margin-bottom:14px}}.hero{{position:relative}}.hero::after{{position:absolute;left:0;right:0;bottom:0;margin:0}}</style>"

def num(v, n=2): return f"{v:,.{n}f}".translate(str.maketrans(",.", ".,"))

CSS = CSS.replace("</style>", "") + """[class*=st-key-pn]{background:#fff;border-radius:12px}
.judul{font-weight:700;color:#0b2a4a;text-align:center;font-size:.95rem}
.stat{background:#fff;border-radius:12px;padding:10px 14px;border-left:5px solid #1565a8;box-shadow:0 2px 8px #0b2a4a14;min-height:108px;color:#0b2a4a}
.stat b{display:block;font-size:1.45rem}.stat small{display:block;line-height:1.3}</style>"""

def stat(col, title, value, note, color="#1565a8"):
    col.markdown(f"<div class='stat' style='border-color:{color}'><small>{title}</small><b>{value}</b><small>{note}</small></div>", unsafe_allow_html=True)

def panel(col, key, title, fig=None, note="", height=360):
    """Kotak grafik: judul, grafik, lalu satu kalimat temuan."""
    with col, st.container(border=True, key=f"pn_{key}"):
        st.markdown(f"<div class='judul'>{title}</div>", unsafe_allow_html=True)
        if fig is None:
            st.info("Data tahun ini belum tersedia."); return
        fig.update_layout(height=height, margin=dict(l=8, r=8, t=34 if fig.layout.annotations and any(a.yref=="paper" for a in fig.layout.annotations) else 8, b=8), separators=",.", template="plotly_white",
                          legend=dict(orientation="h", y=-0.25, title_text=""))
        fig.update_xaxes(exponentformat="none"); fig.update_yaxes(exponentformat="none")  # "M" terbaca miliar
        st.plotly_chart(fig, width="stretch", key=f"fig_{key}", config={"displayModeBar": False} if key == "perubahan" else None)
        if note: st.caption(note)

# Font disertakan di folder agar sama di komputer mana pun (lisensi OFL)
_FONT = "".join("@font-face{font-family:PJS;font-weight:%d;src:url(data:font/woff2;base64,%s) format('woff2')}" % (
    w, base64.b64encode((ROOT/f"assets/font/pjs-{w}.woff2").read_bytes()).decode()) for w in (400, 600, 700))
CSS = CSS.replace("<style>", "<style>" + _FONT, 1)
CSS = CSS.replace("</style>", "") + """html,body,.stApp,h1,h2,h3,h4,p,small,label,button,input,[class*=st-],.hero,.card,.daerah,.brand,.stat,.judul,.js-plotly-plot text{font-family:PJS,'Segoe UI',sans-serif !important}
[data-testid=stIconMaterial]{font-family:'Material Symbols Rounded' !important}</style>"""

def bagian(no, judul, tanya):
    st.markdown(f"<div style='margin:22px 0 8px;display:flex;gap:12px;align-items:center;color:#0b2a4a'><div style='flex:0 0 38px;height:38px;border-radius:50%;background:#0b2a4a;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700'>{no}</div><div><b style='font-size:1.25rem'>{judul}</b><br><span style='color:#64748b'>{tanya}</span></div></div>", unsafe_allow_html=True)

def temuan(butir):
    if butir:
        st.markdown("<div style='background:#fff;border-left:5px solid #f5a623;border-radius:12px;padding:12px 18px;margin:10px 0;color:#0b2a4a;box-shadow:0 2px 8px #0b2a4a14'><b>Temuan utama</b><ul style='margin:6px 0 0'>" + "".join(f"<li>{b}</li>" for b in butir) + "</ul></div>", unsafe_allow_html=True)
