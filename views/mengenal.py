import base64, json
import streamlit as st
from src.config import ROOT
from src.data import updated
from src import ui
from src.ui import ic
from src.geo import peta_dunia

def uri(name):
    p = ROOT / "assets" / name
    kind = "png" if p.suffix == ".png" else "jpeg"
    return f"data:image/{kind};base64,{base64.b64encode(p.read_bytes()).decode()}"
def judul(icon, text, color="#1565a8"):
    st.markdown(f"<div class='h' style='margin:6px 0'>{ic(icon,26,color)}{text}</div>", unsafe_allow_html=True)

st.markdown("""<style>
.foto{width:100% !important;max-width:none !important;height:300px;object-fit:cover !important;border-radius:10px}
.daerah{background:#fff;border-radius:14px;padding:12px;box-shadow:0 2px 10px #0b2a4a18;margin-bottom:14px;color:#0b2a4a;min-height:430px}
.daerah p{margin:6px 0;font-size:.93rem;line-height:1.55}.daerah small{color:#64748b}
.nama{display:flex;gap:10px;align-items:center;margin-top:8px;font-weight:700;font-size:1.15rem}.nama img{height:46px}
</style>""", unsafe_allow_html=True)

st.markdown(f"<div class='row'><img style='width:56px' src='{uri('lambang_kaltara.png')}'><div><h2 style='margin:0;padding:0'>Mengenal Kalimantan Utara</h2>Provinsi di perbatasan Indonesia dan Malaysia</div></div>", unsafe_allow_html=True)
icons = "".join(f"<div>{ic(i,34)}<br>{t}</div>" for i,t in (("tree","Kekayaan<br>alam"),("shield-check","Wilayah<br>perbatasan"),("briefcase","Potensi<br>ekonomi")))
st.markdown(f"<div class='hero' style='min-height:345px;background:linear-gradient(90deg,#0b2a4a 30%,#0b2a4a00 68%),{ui.b64('hero.jpg')} right center/62% auto no-repeat,#0b2a4a'><div style='max-width:42%'>Kalimantan Utara memiliki <b style='color:#fbbf24'>kekayaan alam</b>, wilayah yang luas, serta posisi strategis di garis perbatasan.<div class='icons'>{icons}</div></div></div>", unsafe_allow_html=True)
st.caption("Foto: Sungai Kayan.")

P = json.loads((ROOT/"data/manual/profil.json").read_text())
def num(v, n=2): return "–" if v is None else f"{v:,.{n}f}".translate(str.maketrans(",.", ".,"))
def baris(cards):
    for col, (i, c, t, v, s) in zip(st.columns(4), cards):
        col.markdown(f"<div class='info' style='border-top-color:{c}'><div class='dot' style='background:{c}'>{ic(i,24)}</div><span>{t}</span><b>{v}</b><small>{s}</small></div>", unsafe_allow_html=True)
st.markdown("""<style>.info{background:#fff;border-top:5px solid;border-radius:14px;padding:14px 12px;text-align:center;color:#0b2a4a;box-shadow:0 2px 10px #0b2a4a18;min-height:178px;margin-bottom:10px}
.info .dot{margin:0 auto 8px;width:46px;height:46px;border-radius:50%;display:flex;align-items:center;justify-content:center}.info .dot img{width:24px}
.info span{display:block;font-size:.9rem}.info b{display:block;font-size:1.55rem}.info small{display:block;color:#64748b;line-height:1.35}</style>""", unsafe_allow_html=True)
luas, pddk = P["luas_km2"]["nilai"], P["penduduk"]["nilai"]
judul("geo-alt-fill", "Sekilas Kalimantan Utara")
baris((("map-fill","#0f766e","Luas wilayah", num(luas,0)+" km²", "Daratan provinsi"),
       ("people-fill","#1565a8","Jumlah penduduk", num(pddk,0), "Jiwa, "+P["penduduk"]["ket"]),
       ("geo-alt-fill","#6d28d9","Kepadatan", num(pddk/luas,1), "Jiwa per km² (dihitung)"),
       ("buildings-fill","#b45309","Administrasi", "5 kab/kota", f"{P['kecamatan']} kecamatan · {P['desa_kelurahan']} desa/kelurahan")))
st.caption("Luas wilayah berbeda antarsumber (data BIG/Kemendagri menyebut sekitar 69.901 km²). ")

with st.container(border=True, key="pn_admin"):
    judul("map-fill", "Kalimantan Utara di peta dunia")
    peta_dunia()

judul("buildings-fill", "Lima kabupaten/kota")
DAERAH = (
 ("Bulungan","bulungan","Tugu Cinta Damai, Tanjung Selor","Wilayah Tanjung Selor, ibu kota provinsi, di tepi Sungai Kayan. Daerah ini punya sejarah Kesultanan Bulungan. Tugu Cinta Damai, dengan burung enggang di puncaknya, menjadi ikon kerukunan antaretnis."),
 ("Malinau","malinau","Gedung pemerintahan dan lapangan upacara","Kabupaten terluas di Kalimantan Utara, didominasi hutan dan pegunungan. Sebagian Taman Nasional Kayan Mentarang berada di wilayah ini, yang berbatasan dengan Malaysia."),
 ("Nunukan","nunukan","Tugu berlambang Kabupaten Nunukan","Gerbang perbatasan darat dan laut. Pulau Sebatik terbagi antara Indonesia dan Malaysia, sedangkan Pelabuhan Tunon Taka menghubungkan Nunukan dengan Tawau."),
 ("Tana Tidung","tana_tidung","Tugu dan taman di Tana Tidung","Kabupaten termuda di provinsi ini, dibentuk pada 2007 dengan pusat pemerintahan di Tideng Pale. Wilayahnya dilalui Sungai Sesayap."),
 ("Tarakan","tarakan","Masjid di Kota Tarakan","Kota pulau dan pusat perdagangan provinsi. Dikenal dengan Iraw Tengkayu, pesta laut suku Tidung yang melarung perahu Padaw Tuju Dulung."),
)
def kartu(k, n, ket, teks):
    return (f"<div class='daerah'><img class='foto' src='{uri(f'daerah_{n}.jpg')}'><div class='nama'><img src='{uri(f'lambang_{n}.png')}'>{k}</div>"
            f"<p>{teks}</p><small>Foto: {ket}</small></div>")
cols = None
for i, row in enumerate(DAERAH):
    if i % 2 == 0: cols = st.columns(2)
    cols[i % 2].markdown(kartu(*row), unsafe_allow_html=True)
cols[1].markdown(f"<div class='daerah'><img class='foto' src='{uri('tanjung_selor.jpg')}'><div class='nama'><img src='{uri('lambang_kaltara.png')}'>Satu provinsi, lima wajah</div>"
    "<p>Dimekarkan dari Kalimantan Timur pada 2012, provinsi ini memadukan kota pulau, pesisir, aliran sungai besar, hutan pedalaman, dan beranda perbatasan.</p><small>Foto: permukiman di tepi sungai, Bulungan</small></div>", unsafe_allow_html=True)

judul("star-fill", "Budaya dan tradisi", "#f5a623")
BUDAYA = (("budaya_dayak","Busana dan tari Dayak","Hiasan kepala dan bulu enggang menjadi ciri busana tari."),
          ("tari_tidung","Tari khas Tidung","Penari berbusana kuning dan hitam dalam perayaan adat."),
          ("perahu_tidung","Perahu hias Tidung","Perahu berwarna cerah dalam tradisi pesta laut."))
a, b = st.columns(2)
for col, (n, t, s) in zip((a, b), BUDAYA[:2]):
    col.markdown(f"<div class='daerah' style='min-height:0'><img class='foto' style='height:340px;object-position:top' src='{uri(n+'.jpg')}'><div class='nama'>{t}</div><p>{s}</p></div>", unsafe_allow_html=True)
n, t, s = BUDAYA[2]
a, b = st.columns(2)
a.markdown(f"<div class='daerah' style='min-height:0'><img class='foto' style='height:340px' src='{uri(n+'.jpg')}'><div class='nama'>{t}</div><p>{s}</p></div>", unsafe_allow_html=True)
with b.container(border=True, key="pn_unik"):
    judul("tree", "Keunikan Kalimantan Utara", "#0f8a5b")
    st.markdown("".join(f"<div class='row' style='margin:26px 0'>{ic(i,34,c)}<div><b>{t}</b><small>{s}</small></div></div>" for i,c,t,s in (
        ("tree","#0f8a5b","Potensi alam","Hasil hutan, perikanan, perkebunan, dan energi."),
        ("people-fill","#1565a8","Wilayah perbatasan","Berbatasan darat dengan Sabah dan Sarawak, Malaysia."),
        ("buildings-fill","#b45309","Simpul ekonomi","Tarakan sebagai pusat perdagangan dan transportasi."))), unsafe_allow_html=True)

st.markdown(f"<div class='card row'>{ic('info-circle-fill',22,'#1565a8')}<div style='flex:1'><b>Sumber:</b> profil wilayah dari Wikipedia; batas wilayah BIG; Tugu Cinta Damai dan Iraw Tengkayu dari media daerah dan indonesia.travel; foto dan lambang dari koleksi penyusun.</div>Data diperbarui: {updated()}</div>", unsafe_allow_html=True)
