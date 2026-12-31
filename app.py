import streamlit as st
from src.ui import CSS, sidebar_art
from src.config import ROOT
from src import data, gaya
st.set_page_config("Poverty Intelligence Dashboard – Kalimantan Utara", "📍", layout="wide")
st.markdown(CSS, unsafe_allow_html=True); sidebar_art()
pages = [st.Page("views/mengenal.py", title="Mengenal Kalimantan Utara", icon=":material/home:", default=True),
    st.Page("views/peta.py", title="Peta dan Perkembangan Kemiskinan", icon=":material/map:"),
    st.Page("views/sosial.py", title="Kemiskinan dan Kondisi Sosial Ekonomi", icon=":material/work:"),
    st.Page("views/nasional.py", title="Kalimantan Utara dalam Perspektif Nasional", icon=":material/public:"),
    st.Page("views/sumber.py", title="Sumber Data", icon=":material/menu_book:")]
gaya.pasang(ROOT/"assets/slogan.png")
nav = st.navigation(pages, position="hidden")
with st.sidebar:
    if (ROOT/"assets/logo_bps.png").exists(): st.image(str(ROOT/"assets/logo_bps.png"), width=180)
    st.markdown("<div class='brand'>Poverty<br>Intelligence<br>Dashboard<span>Kalimantan Utara</span></div>", unsafe_allow_html=True)
    for p in pages: st.page_link(p)
    with st.expander("Arti istilah"):
        st.markdown("""**P0**: persen penduduk miskin.

**Garis kemiskinan**: batas pengeluaran per orang per bulan.

**P1**: seberapa jauh penduduk miskin di bawah garis itu.

**P2**: ketimpangan di antara penduduk miskin.

**TPT**: persen angkatan kerja yang menganggur.

**UMK**: upah minimum kabupaten/kota.

Untuk P0, P1, P2, dan TPT: makin kecil makin baik.""")
    st.image(str(ROOT/"assets/slogan.png"), width="stretch")
    st.markdown("<div class='slogan-ombak'></div>", unsafe_allow_html=True)
with st.sidebar:
    st.caption(f"Data lokal diperbarui: {data.updated()}")
nav.run()
