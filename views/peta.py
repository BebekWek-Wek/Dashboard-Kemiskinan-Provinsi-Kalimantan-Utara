"""Menu 02. Filter tahun berlaku untuk semua grafik kecuali grafik garis."""
import pandas as pd, streamlit as st, plotly.express as px
from plotly.subplots import make_subplots
import plotly.graph_objects as go
from src.config import KAB, KALTARA
from src.data import get
from src.geo import peta
from src import ui, charts
from src.ui import panel, stat, num

def ambil(c, level="kab", w=KAB):
    d = get(c, level); return d[d.wilayah.isin(w)].drop_duplicates(["wilayah","tahun"], keep="last")
judul, filt = st.columns([5,1], vertical_alignment="bottom")
judul.markdown("## Peta dan perkembangan kemiskinan Kalimantan Utara")
K = {c: ambil(c) for c in ("p0","jpm","gk","p1","p2")}
if K["p0"].empty: st.info("Data belum tersedia."); st.stop()
y = filt.selectbox("Tahun", sorted({int(t) for t in K["p0"].tahun}, reverse=True))
N = {c: d[d.tahun==y] for c, d in K.items()}

for col, (c, t, warna, n, unit) in zip(st.columns(5), (("p0","Persentase miskin (P0)","#b91c1c",2,"%"), ("jpm","Penduduk miskin","#b91c1c",2," ribu"),
        ("gk","Garis kemiskinan","#0f766e",0,""), ("p1","Kedalaman (P1)","#b91c1c",2,""), ("p2","Keparahan (P2)","#7f1d1d",2,""))):
    d = ambil(c, "prov", [KALTARA]); now, old = d[d.tahun==y].nilai, d[d.tahun==y-1].nilai
    nilai = "–" if now.empty else ("Rp" if c=="gk" else "") + num(now.iloc[0], n) + unit
    ket = f"Provinsi, {y}"
    if len(now) and len(old):
        x = now.iloc[0]-old.iloc[0]; satuan = {"p0":" poin","jpm":" ribu"}.get(c,""); arti = "" if c=="gk" else (" (memburuk)" if x>0 else " (membaik)" if x<0 else ""); ket = f"{'▲ naik' if x>0 else '▼ turun' if x<0 else '■ tetap'} {num(abs(x), n)}{satuan} dari {y-1}{arti}"
    stat(col, t, nilai, ket, warna)

butir = []
pv = ambil("p0","prov",[KALTARA,"Indonesia"]).pivot_table(index="tahun", columns="wilayah", values="nilai").dropna()
if y in pv.index:
    k_, i_ = pv.loc[y, KALTARA], pv.loc[y, "Indonesia"]; t0 = pv.index.min()
    teks = f"Kemiskinan Kaltara {y} sebesar <b>{num(k_)}%</b>, {num(abs(i_-k_))} poin {'di bawah' if k_<i_ else 'di atas'} nasional ({num(i_)}%)."
    if y > t0: teks += f" Pada {t0} angkanya {num(pv.loc[t0, KALTARA])}%."
    butir.append(teks)
w0 = K["p0"].pivot_table(index="wilayah", columns="tahun", values="nilai").dropna()
if len(N["p0"]):
    hi = N["p0"].loc[N["p0"].nilai.idxmax()]; butir.append(f"Proporsi penduduk miskin tertinggi pada {y} ada di <b>{hi.wilayah}</b> ({num(hi.nilai)}%).")
if len(N["jpm"]) == 5:
    big = N["jpm"].loc[N["jpm"].nilai.idxmax()]; butir.append(f"Orang miskin terbanyak ada di <b>{big.wilayah}</b> ({num(big.nilai)} ribu jiwa).")
if y in w0 and w0.columns[0] < y:
    a0 = w0.columns[0]; butir.append(f"Selisih persentase tertinggi dan terendah berubah dari {num(w0[a0].max()-w0[a0].min())} poin ({a0}) menjadi {num(w0[y].max()-w0[y].min())} poin ({y}).")
ui.temuan(butir)

ui.bagian(1, "Arah perkembangan", "Apakah kemiskinan turun, dan apakah turunnya merata?")
a, b = st.columns(2)
p0t = ambil("p0","prov",[KALTARA,"Indonesia"])
panel(a, "tren_p0", "Apakah Kaltara lebih baik dari angka nasional? (%)", charts.line(p0t, "%"), "Semua tahun. Jarak antargaris menunjukkan selisih dengan Indonesia.")
note = ""
w = K["p0"].pivot_table(index="wilayah", columns="tahun", values="nilai").dropna()
if w.shape[1] > 1:
    note = f"Rentang antarwilayah berubah dari {num(w.iloc[:,0].max()-w.iloc[:,0].min())} menjadi {num(w.iloc[:,-1].max()-w.iloc[:,-1].min())} poin ({w.columns[0]}–{w.columns[-1]})."
panel(b, "tren_kab", "Apakah kesenjangan antarwilayah menyempit? (%)", charts.line(K["p0"], "P0 (%)"), note)

ui.bagian(2, "Sebaran dan prioritas", "Wilayah dengan proporsi tertinggi belum tentu yang orang miskinnya terbanyak.")
a, b = st.columns(2)
with a, st.container(border=True, key="pn_peta"):
    st.markdown(f"<div class='judul'>Di mana proporsi penduduk miskin tertinggi, {y}?</div>", unsafe_allow_html=True)
    if len(N["p0"]): peta(N["p0"], "P0 (%)")
    else: st.info("Data tahun ini belum tersedia.")
def titik(cx, cy):
    return N[cx][["wilayah","nilai"]].merge(N[cy][["wilayah","nilai"]], on="wilayah", suffixes=("_x","_y"))
def sebar(m, lx, ly):
    f = px.scatter(m, x="nilai_x", y="nilai_y", text="wilayah", color="wilayah", labels={"nilai_x":lx,"nilai_y":ly},
                   color_discrete_map={"Malinau":"#009E73","Nunukan":"#0072B2","Bulungan":"#E69F00","Tana Tidung":"#CC79A7","Tarakan":"#D55E00"})
    f.update_traces(marker_size=18, textposition="top center", cliponaxis=False); f.update_layout(showlegend=False)
    f.add_vline(x=m.nilai_x.mean(), line_dash="dot", line_color="#94a3b8"); f.add_hline(y=m.nilai_y.mean(), line_dash="dot", line_color="#94a3b8")
    return f
m = titik("p0","jpm").sort_values("nilai_x"); f = None; note = ""
if len(m):
    f = make_subplots(cols=2, shared_yaxes=True, horizontal_spacing=0.08, subplot_titles=["Persentase miskin (%)", "Penduduk miskin (ribu)"])
    for i, kol in enumerate(("nilai_x", "nilai_y"), 1):
        f.add_bar(x=m[kol], y=m.wilayah, orientation="h", row=1, col=i, hoverinfo="y+text",
                  marker_color=["#c2410c" if v == m[kol].max() else "#94a3b8" for v in m[kol]],
                  text=[num(v) for v in m[kol]], textposition="outside", cliponaxis=False)
        f.update_xaxes(range=[0, m[kol].max()*1.25], visible=False, row=1, col=i)
    f.update_layout(showlegend=False)
    note = f"Proporsi tertinggi: {m.loc[m.nilai_x.idxmax()].wilayah}. Orang miskin terbanyak: {m.loc[m.nilai_y.idxmax()].wilayah}. Batang oranye menandai nilai tertinggi."
    if len(m) < 5: note += f" Jumlah baru tersedia untuk {len(m)} wilayah."
panel(b, "prioritas", f"Proporsi dan jumlah penduduk miskin, {y}", f, note)
ui.bagian(3, "Kedalaman kemiskinan", "Seberapa jauh penduduk miskin dari garis kemiskinan?")
a, b = st.columns(2)
h = K["p1"].pivot_table(index="wilayah", columns="tahun", values="nilai"); h.columns = h.columns.astype(str)
f = px.imshow(h, text_auto=".2f", aspect="auto", color_continuous_scale="Reds", labels={"x":"","y":"","color":"P1"}); f.update_xaxes(type="category")
panel(a, "p1h", "Kedalaman (P1) per wilayah, semua tahun", f, "Angkanya naik-turun tajam. Sampel kabupaten kecil, jadi jangan dibaca sebagai tren pasti.")
m = titik("p1","p2"); f = sebar(m, "Kedalaman (P1)", "Keparahan (P2)") if len(m) else None
panel(b, "p1p2", f"Seberapa dalam dan parah, {y}?", f, f"Kanan atas lebih berat. Terdalam: {m.loc[m.nilai_x.idxmax()].wilayah}." if len(m) else "")

ui.bagian("4", "Perubahan tiap wilayah", "Seberapa besar persentase penduduk miskin berubah dari tahun awal ke tahun akhir?")
w4 = K["p0"].pivot_table(index="wilayah", columns="tahun", values="nilai").dropna()
f, judul_g, note = None, "Perubahan persentase miskin", ""
if w4.shape[1] > 1 and len(w4):
    a0, a1 = w4.columns[0], w4.columns[-1]
    w4 = w4.loc[(w4[a1]-w4[a0]).sort_values().index]  # penurunan terbesar di kiri
    n = int((w4[a1] < w4[a0]).sum())
    judul_g = f"Persentase miskin turun di {n} dari {len(w4)} wilayah, {a0}–{a1}"
    label = [f"<b>{r}</b><br>{'turun' if d<0 else 'naik' if d>0 else 'tetap'} {num(abs(d))} poin" for r, d in zip(w4.index, w4[a1]-w4[a0])]
    f = go.Figure()
    for t, c in ((a0, "#cbd5e1"), (a1, "#0b3d6e")):
        f.add_bar(x=label, y=w4[t], name=str(t), marker_color=c, text=[num(v)+"%" for v in w4[t]], textposition="outside", cliponaxis=False)
    f.update_layout(barmode="group"); f.update_yaxes(range=[0, w4.values.max()*1.15], visible=False)
    note = f"Batang kiri {a0}, batang kanan {a1}. Selisih kecil belum tentu bermakna karena berasal dari survei."
panel(st.container(), "perubahan", judul_g, f, note, 420)

ui.bagian("5", "Cek satu wilayah", f"Bagaimana posisinya pada {y} dibanding tahun sebelumnya dan provinsi?")
pilih = st.selectbox("Kabupaten/kota", KAB)
for col, (c, t, n) in zip(st.columns(4), (("p0","Persentase miskin (%)",2), ("jpm","Penduduk miskin (ribu)",2), ("p1","Kedalaman (P1)",2), ("p2","Keparahan (P2)",2))):
    d = K[c][K[c].wilayah==pilih].set_index("tahun").nilai
    selisih = d[y]-d[y-1] if y in d and y-1 in d else None
    col.metric(t, num(d[y],n) if y in d else "–", None if selisih is None else f"{'+' if selisih>0 else ''}{num(selisih,n)} dari {y-1}", delta_color="inverse", border=True)
    prov = ambil(c, "prov", [KALTARA]).set_index("tahun").nilai
    if c != "jpm" and y in prov: col.caption(f"Provinsi: {num(prov[y],n)}")

naik = [(w.iloc[-1]/w.iloc[0]-1)*100 for _, w in K["gk"].sort_values("tahun").groupby("wilayah").nilai]
st.caption(f"Sepanjang periode data, garis kemiskinan kelima wilayah naik {num(min(naik),1)}% sampai {num(max(naik),1)}%.")
t = pd.DataFrame(index=pd.Index(KAB, name="Wilayah"))
for c, nama in (("p0","P0 (%)"),("jpm","Miskin (ribu)"),("gk","GK (Rp)"),("p1","P1"),("p2","P2")): t[nama] = N[c].set_index("wilayah").nilai
with st.container(border=True, key="pn_tabel"):
    st.markdown(f"<div class='judul'>Profil lima wilayah, {y} (warna lebih pekat = nilai lebih tinggi)</div>", unsafe_allow_html=True)
    st.dataframe(t.style.background_gradient(cmap="Blues").format(lambda v: num(v,2), na_rep="–").format(lambda v: num(v,0), subset=["GK (Rp)"], na_rep="–"), width="stretch")
    st.download_button("Unduh tabel (CSV)", t.to_csv().encode(), f"profil_wilayah_{y}.csv", "text/csv")
st.caption("Sumber: " + "; ".join(sorted(pd.concat(N.values()).sumber.unique())) + ". Angka survei sampel; selisih kecil belum tentu bermakna.")
