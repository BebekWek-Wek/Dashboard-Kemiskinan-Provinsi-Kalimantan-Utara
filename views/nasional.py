import pandas as pd, streamlit as st, plotly.express as px
from src.config import KALTARA
from src.data import get
from src.geo import peta
from src import ui, charts
from src.ui import panel, stat, num

def prov(c):
    d = get(c, "prov"); return d.drop_duplicates(["wilayah","tahun"], keep="last")
judul, filt = st.columns([5,1], vertical_alignment="bottom")
judul.markdown("## Kalimantan Utara dalam perspektif nasional")
all_ = {c: prov(c) for c in ("p0","p1","p2","gk","jpm")}
if all_["p0"].empty: st.info("Data provinsi belum tersedia."); st.stop()
y = filt.selectbox("Tahun", sorted(all_["p0"].tahun.unique(), reverse=True))
one = {c: d[(d.tahun==y) & (d.wilayah!="Indonesia")] for c, d in all_.items()}
for col, (c, title, n) in zip(st.columns(4), (("p0","Persentase miskin",2),("gk","Garis kemiskinan",0),("p1","Kedalaman (P1)",2),("p2","Keparahan (P2)",2))):
    d = one[c]; v = d[d.wilayah==KALTARA].nilai
    if len(v): stat(col, f"{title}, peringkat nasional", f"{int((d.nilai>v.iloc[0]).sum())+1} dari {len(d)}", f"Nilai {num(v.iloc[0],n)} · median {num(d.nilai.median(),n)} · 1 = tertinggi")
    else: stat(col, title, "–", "Belum tersedia")

butir = []
def pos(c):
    d = one[c]; v = d[d.wilayah==KALTARA].nilai
    return (int((d.nilai>v.iloc[0]).sum())+1, len(d)) if len(v) else None
if pos("gk") and pos("p0"):
    butir.append(f"Garis kemiskinan Kaltara peringkat <b>{pos('gk')[0]} dari {pos('gk')[1]}</b>, sedangkan persentase miskinnya peringkat <b>{pos('p0')[0]}</b> (1 = tertinggi).")
    if pos("gk")[0] <= pos("gk")[1]/3 and pos("p0")[0] > pos("p0")[1]/2:
        butir.append("Artinya, biaya kebutuhan dasar di Kaltara tergolong tinggi, tetapi proporsi penduduk miskinnya tergolong rendah.")
ui.temuan(butir)
rk = []
for c, nama in (("p0","Persentase miskin"),("gk","Garis kemiskinan"),("p1","Kedalaman"),("p2","Keparahan")):
    d = all_[c][lambda x: x.wilayah!="Indonesia"].copy(); d["peringkat"] = d.groupby("tahun").nilai.rank(ascending=False, method="min")
    rk.append(d[d.wilayah==KALTARA].assign(indikator=nama))
f = px.line(pd.concat(rk).sort_values("tahun"), x="tahun", y="peringkat", color="indikator", markers=True, text="peringkat", labels={"tahun":"","peringkat":"Peringkat"},
            color_discrete_map={"Persentase miskin":"#b91c1c","Garis kemiskinan":"#0f766e","Kedalaman":"#E69F00","Keparahan":"#6d28d9"})
f.update_traces(textposition="top center")
for t in f.data: t.textposition = {"Persentase miskin":"top left", "Kedalaman":"bottom center", "Keparahan":"top right"}.get(t.name, "top center")
n_prov = all_["p0"][lambda x: x.wilayah!="Indonesia"].wilayah.nunique()
f.update_yaxes(range=[n_prov+2, -3], tickvals=[1,10,20,30,n_prov]); f.update_xaxes(dtick=1)
ui.bagian(1, "Posisi dari waktu ke waktu", "Apakah peringkat Kalimantan Utara berubah?")
panel(st.container(), "bump", "Peringkat nasional Kaltara, semua tahun (1 = tertinggi)", f, "Posisi lebih atas berarti nilainya lebih tinggi dibanding provinsi lain. Jumlah provinsi yang dibandingkan: " + ", ".join(f"{t}: {n}" for t, n in all_["p0"][lambda x: x.wilayah!="Indonesia"].groupby("tahun").wilayah.nunique().items()) + ".")
g = one["gk"][["wilayah","nilai"]].merge(one["p0"][["wilayah","nilai"]], on="wilayah", suffixes=("_gk","_p0"))
f = None
if len(g):
    f = px.scatter(g, x="nilai_gk", y="nilai_p0", hover_name="wilayah", labels={"nilai_gk":"Garis kemiskinan (Rp)", "nilai_p0":"Persentase miskin (%)"})
    f.update_traces(marker=dict(size=10, color="#94a3b8"))
    k = g[g.wilayah==KALTARA]
    f.add_scatter(x=k.nilai_gk, y=k.nilai_p0, mode="markers+text", text=k.wilayah, textposition="top center", marker=dict(size=17, color="#f5a623"), hoverinfo="text")
    f.add_vline(x=g.nilai_gk.median(), line_dash="dot", line_color="#94a3b8"); f.add_hline(y=g.nilai_p0.median(), line_dash="dot", line_color="#94a3b8")
    f.update_layout(showlegend=False)
panel(st.container(), "sebar_nas", f"Posisi Kaltara di antara semua provinsi, {y}", f, "Titik amber: Kalimantan Utara. Garis putus: median provinsi. Ganti tahun lewat filter di atas.", 500)
ui.bagian(2, "Banding dengan provinsi pilihan", "Pilih pembanding atau tampilkan semua provinsi.")

# ---- pilihan pembanding ----
semua_prov = sorted(set(one["p0"].wilayah) - {KALTARA})
pilih, sakelar = st.columns([4,1], vertical_alignment="bottom")
semua = sakelar.toggle("Semua provinsi")
dipilih = pilih.multiselect("Provinsi pembanding", semua_prov, [f"Kalimantan {x}" for x in ("Barat","Tengah","Selatan","Timur") if f"Kalimantan {x}" in semua_prov], disabled=semua)
tampil = [KALTARA, *(semua_prov if semua else dipilih)]
sub = {c: d[d.wilayah.isin(tampil)] for c, d in one.items()}
WARNA = {"p0":"#c2410c", "gk":"#0f766e", "p1":"#b91c1c", "p2":"#7f1d1d"}
JUDUL = {"p0":"Persentase miskin (%)", "gk":"Garis kemiskinan (Rp)", "p1":"Kedalaman kemiskinan (P1)", "p2":"Keparahan kemiskinan (P2)"}

def peringkat(col, key):
    d = sub[key]
    tinggi = max(360, 22*len(d))
    panel(col, "rank_"+key, f"{JUDUL[key]}, {y}", charts.lollipop(d, "", WARNA[key], KALTARA) if len(d) else None, "Titik amber: Kalimantan Utara.", tinggi)

a, b = st.columns(2)
peringkat(a, "p0"); peringkat(b, "gk")
a, b = st.columns(2)
peringkat(a, "p1"); peringkat(b, "p2")

ui.bagian(3, "Peta nasional", "Bagaimana sebaran persentase miskin antarprovinsi?")
with st.container(border=True, key="pn_petanas"):
    st.markdown(f"<div class='judul'>Peta persentase miskin seluruh provinsi, {y}</div>", unsafe_allow_html=True)
    peta(one["p0"], "P0 (%)", "prov")
def tren(col, key):
    d = all_[key][lambda x: x.wilayah.isin([*tampil, "Indonesia"])]
    f = None
    if len(d):
        f = charts.line(d, JUDUL[key])
        for t in f.data:
            utama = t.name in (KALTARA, "Indonesia")
            if t.name == KALTARA: t.update(line=dict(color="#f5a623", width=4))
            elif t.name == "Indonesia": t.update(line=dict(color="#0b2a4a", width=3, dash="dash"))
            elif semua: t.update(line=dict(color="#cbd5e1", width=1), mode="lines", showlegend=False)
            if semua and not utama: t.update(opacity=0.7)
    panel(col, "tren_"+key, f"Tren {JUDUL[key].lower()}, semua tahun", f)

ui.bagian(4, "Arah perubahan", "Bagaimana tren dibanding pembanding dan nasional?")
a, b = st.columns(2)
tren(a, "p0"); tren(b, "gk")
ui.source(all_["p0"])
