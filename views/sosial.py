"""Menu 03: pekerjaan, pengangguran, dan upah dihubungkan dengan kemiskinan."""
import pandas as pd, streamlit as st, plotly.express as px, plotly.graph_objects as go
from src.config import KAB
from src.data import get
from src import ui, charts
from src.ui import panel, stat, num

def kab(c):
    d = get(c, "kab"); return d[d.wilayah.isin(KAB)].drop_duplicates(["wilayah","tahun","kategori"], keep="last")
D = {c: kab(c) for c in ("tpt","upah","gk","p0","p1","kerja")}
judul, filt = st.columns([5,1], vertical_alignment="bottom")
judul.markdown("## Pekerjaan, upah, dan kemiskinan")
years = sorted({int(t) for t in D["tpt"].tahun} | {int(t) for t in D["gk"].tahun}, reverse=True)
y = filt.selectbox("Tahun", years, index=years.index(2025) if 2025 in years else 0)
N = {c: d[d.tahun==y] for c, d in D.items()}
for col, (c, t, warna, fmt) in zip(st.columns(4), (("p0","P0 tertinggi","#b91c1c",lambda v: num(v)+"%"), ("tpt","TPT tertinggi","#b86e00",lambda v: num(v)+"%"),
                                             ("gk","Garis kemiskinan tertinggi","#0f766e",lambda v: "Rp"+num(v,0)), ("upah","UMK tertinggi","#1565a8",lambda v: "Rp"+num(v,0)))):
    d = N[c]
    if len(d): r = d.loc[d.nilai.idxmax()]; stat(col, f"{t}, {y}", fmt(r.nilai), r.wilayah, warna)
    else: stat(col, f"{t}, {y}", "–", "Belum ada data tahun ini", warna)

# tabel gabungan satu tahun
T = pd.DataFrame(index=pd.Index(KAB, name="Wilayah"))
for c, nama in (("p0","P0 (%)"),("p1","P1"),("tpt","TPT (%)")): T[nama] = N[c].set_index("wilayah").nilai
share = pd.DataFrame()
if len(N["kerja"]):
    share = N["kerja"].pivot_table(index="wilayah", columns="kategori", values="nilai"); share = share.div(share.sum(axis=1), axis=0)*100
    T["Pekerja pertanian (%)"] = share.Pertanian
if len(N["upah"]) and len(N["gk"]): T["UMK ÷ GK (kali)"] = N["upah"].set_index("wilayah").nilai / N["gk"].set_index("wilayah").nilai
butir = []
if T["P0 (%)"].notna().any() and T["TPT (%)"].notna().any():
    a_, b_ = T["P0 (%)"].idxmax(), T["TPT (%)"].idxmax()
    butir.append(f"Kemiskinan tertinggi ada di <b>{a_}</b>, pengangguran tertinggi di <b>{b_}</b>." + (" Keduanya bukan wilayah yang sama." if a_!=b_ else ""))
if len(share): butir.append(f"Ketergantungan pada pertanian terbesar di <b>{share.Pertanian.idxmax()}</b> ({num(share.Pertanian.max(),1)}%).")
if "UMK ÷ GK (kali)" in T and T["UMK ÷ GK (kali)"].notna().any(): butir.append(f"Ruang antara upah minimum dan garis kemiskinan paling sempit di <b>{T['UMK ÷ GK (kali)'].idxmin()}</b>.")
ui.temuan(butir)

def sebar(x, lx):
    m = T[[x,"P0 (%)"]].dropna().reset_index() if x in T else []
    if not len(m): return None
    f = px.scatter(m, x=x, y="P0 (%)", text="Wilayah", color="Wilayah", labels={x:lx},
                   color_discrete_map={"Malinau":"#009E73","Nunukan":"#0072B2","Bulungan":"#E69F00","Tana Tidung":"#CC79A7","Tarakan":"#D55E00"})
    f.update_traces(marker_size=18, textposition="top center", cliponaxis=False); f.update_layout(showlegend=False)
    return f

ui.bagian(1, "Sumber penghidupan", "Di sektor apa penduduk bekerja, dan apakah berkaitan dengan kemiskinan?")
f = None; note = "Sakernas Agustus, tiga sektor."
if len(share):
    total = N["kerja"].groupby("kategori").nilai.sum()
    urut = share.sort_values("Pertanian", ascending=False)
    k = pd.concat([urut, (total/total.sum()*100).to_frame("Kaltara").T])
    f = go.Figure()
    for s, c in (("Pertanian","#009E73"), ("Industri","#E69F00"), ("Jasa","#0072B2")):
        f.add_bar(y=list(k.index), x=k[s], name=s, orientation="h", marker_color=c, text=[f"{num(v,1)}%" if v >= 6 else "" for v in k[s]],
                  textposition="inside", insidetextanchor="middle", hovertemplate="%{y}: %{x:.1f}%<extra>" + s + "</extra>")
    f.update_layout(barmode="stack", xaxis_title="Persentase pekerja (%)"); f.update_xaxes(range=[0,100]); f.update_yaxes(autorange="reversed")
    note += f" Diurutkan menurut porsi pertanian; jasa menjadi sektor terbesar di {int((share.idxmax(axis=1)=='Jasa').sum())} dari {len(share)} wilayah."
panel(st.container(), "sektor", f"Komposisi pekerjaan, {y}", f, note, 380)
panel(st.container(), "tani_p0", f"Apakah wilayah pertanian lebih miskin? {y}", sebar("Pekerja pertanian (%)","Pekerja pertanian (%)"),
      "Titik yang menyebar tanpa arah jelas berarti porsi pertanian saja tidak menjelaskan kemiskinan. Hanya lima wilayah.", 400)

ui.bagian(2, "Pengangguran dan kemiskinan", "Apakah keduanya turun bersama?")
q = pd.concat([D["p0"].assign(ukuran="P0 (%)"), D["tpt"].assign(ukuran="TPT (%)")]).sort_values("tahun")
f = px.line(q, x="tahun", y="nilai", color="ukuran", facet_col="wilayah", facet_col_wrap=2, markers=True, labels={"nilai":"%","tahun":""},
            category_orders={"wilayah":KAB}, color_discrete_map={"P0 (%)":"#b91c1c","TPT (%)":"#E69F00"}, facet_row_spacing=0.09)
f.for_each_annotation(lambda t: t.update(text=t.text.split("=")[-1])); f.update_xaxes(dtick=1, showticklabels=True)
panel(st.container(), "bersama", "Persentase miskin dan pengangguran per wilayah, semua tahun", f, "Skala sama di semua panel. Arah yang serupa belum berarti sebab-akibat.", 640)
ui.bagian(3, "Upah dan kebutuhan dasar", "Apakah upah minimum mengimbangi naiknya garis kemiskinan?")
r = D["upah"].merge(D["gk"], on=["wilayah","tahun"], suffixes=("_u","_g")); r["nilai"] = r.nilai_u / r.nilai_g
a, b = st.columns(2)
panel(a, "rasio", "UMK dibanding garis kemiskinan (kali), semua tahun", charts.line(r, "UMK ÷ GK") if len(r) else None, "Garis turun berarti garis kemiskinan naik lebih cepat. Hati-hati: UMK berlaku per pekerja, garis kemiskinan per orang per bulan.")
f = None; note = "Memerlukan UMK pada tahun terpilih dan tahun sebelumnya."
if y in set(r.tahun) and (y-1) in set(r.tahun):
    a_, b_ = r[r.tahun==y-1].set_index("wilayah"), r[r.tahun==y].set_index("wilayah")
    m = pd.DataFrame({"gk":100*(b_.nilai_g/a_.nilai_g-1), "umk":100*(b_.nilai_u/a_.nilai_u-1)}).dropna().reset_index()
    f = charts.dumbbell(m, "gk", "umk", "Kenaikan GK", "Kenaikan UMK", "%"); note = f"Membandingkan {len(m)} wilayah yang datanya tersedia."
panel(b, "naik", f"Kenaikan UMK dan garis kemiskinan, {y-1}–{y}", f, note)

ui.bagian(4, "Rangkuman", f"Profil lima wilayah pada {y}")
with st.container(border=True, key="pn_profil"):
    st.dataframe(T.dropna(axis=1, how="all").style.background_gradient(cmap="Blues").format(lambda v: num(v,2), na_rep="–"), width="stretch")
    st.download_button("Unduh tabel (CSV)", T.to_csv().encode(), f"sosial_ekonomi_{y}.csv", "text/csv")
st.caption("Warna lebih pekat berarti nilai lebih tinggi, bukan lebih buruk di semua kolom. UMK bukan pendapatan aktual.")
ui.source(pd.concat(N.values()))
