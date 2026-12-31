"""Batas wilayah dari Badan Informasi Geospasial (BIG). Dashboard membaca berkas lokal;
unduhan hanya saat diminta: tombol di kotak peta atau `python -m src.geo`."""
import json
import requests, streamlit as st, plotly.graph_objects as go
from plotly.colors import sample_colorscale
from shapely.geometry import shape
from .config import ROOT, KAB, KALTARA
from .data import clean_name

GEO = ROOT / "data/geo"
BIG = ["https://geoservices.big.go.id/rbi/rest/services/BATASWILAYAH/Administrasi_AR_KabKota_50K/MapServer/0/query",
       "https://geoservices.big.go.id/gis/rest/services/PKLP/BatasWilayah/MapServer/0/query"]
WHERE = {"kab": ["WADMKK IN ('Bulungan','Malinau','Nunukan','Tana Tidung','Kota Tarakan','Tarakan')", "WADMPR='Kalimantan Utara'"],
         "prov": ["1=1"]}

def download(level):
    error = "tidak ada respons"
    for url in BIG:
        for where in WHERE[level]:
            feats, offset = [], 0
            try:
                while True:
                    js = requests.get(url, timeout=120, headers={"User-Agent":"Mozilla/5.0"}, params=dict(
                        where=where, outFields="*", outSR=4326, f="geojson", resultOffset=offset, geometryPrecision=4,
                        maxAllowableOffset=0.002 if level == "kab" else 0.03)).json()
                    if "error" in js: error = js["error"].get("message", "kueri ditolak"); feats = []; break
                    feats += js.get("features", [])
                    more = js.get("exceededTransferLimit") or js.get("properties", {}).get("exceededTransferLimit")
                    if not more or not js.get("features"): break
                    offset = len(feats)
            except (requests.RequestException, ValueError) as e:
                error = type(e).__name__; continue
            if feats:
                GEO.mkdir(parents=True, exist_ok=True)
                (GEO / f"{level}.geojson").write_text(json.dumps({"type":"FeatureCollection","features":feats}))
                return len(feats)
    raise RuntimeError(f"Gagal mengunduh dari BIG: {error}")

def source_file(level):
    if level == "prov": p = GEO / "prov.geojson"; return p if p.exists() else None
    files = [p for e in ("*.shp","*.gpkg","*.geojson") for p in GEO.glob(e) if p.name != "prov.geojson"]
    return files[0] if files else None

@st.cache_data
def build(path, level, stamp):
    import geopandas as gpd
    from shapely import make_valid
    from shapely.geometry import MultiPolygon
    from shapely.geometry.polygon import orient
    g = gpd.read_file(path)
    if g.crs: g = g.to_crs(4326)
    cols = {c.lower(): c for c in g.columns}
    col = next((cols[c] for c in (("wadmkk","namobj","wilayah") if level == "kab" else ("wadmpr","wilayah")) if c in cols), None)
    if not col: raise RuntimeError("Kolom nama wilayah tidak ditemukan.")
    g = g[g[col].notna()].copy(); g["wilayah"] = g[col].map(clean_name)
    if level == "kab": g = g[g.wilayah.isin(KAB)]
    g["geometry"] = g.geometry.map(make_valid)
    g = g[["wilayah","geometry"]].dissolve("wilayah").reset_index()
    if level == "kab" and len(g) != 5: raise RuntimeError(f"Berkas hanya memuat {len(g)} dari 5 kabupaten/kota.")
    def cw(geom):  # Plotly memerlukan cincin luar searah jarum jam
        polys = [q for p in getattr(geom,"geoms",[geom]) for q in getattr(p,"geoms",[p]) if q.geom_type == "Polygon"]
        return MultiPolygon([orient(q, sign=-1.0) for q in polys])
    g["geometry"] = g.geometry.map(cw)
    return json.loads(g.to_json())

def peta(d=None, label=None, level="kab"):
    path = source_file(level)
    if path is None:
        st.info("Berkas peta belum ada di komputer ini.")
        if st.button("Unduh peta dari BIG", key=f"unduh_{level}"):
            try:
                with st.spinner("Mengunduh..."): download(level)
                st.rerun()
            except RuntimeError as e: st.error(str(e))
        return
    try: geo = build(str(path), level, path.stat().st_mtime_ns)
    except Exception as e: st.warning(f"Peta tidak dapat dibaca: {e}"); return
    # digambar sebagai poligon biasa, sehingga tidak perlu peta dasar dari internet
    nilai = {} if d is None else dict(zip(d.wilayah, d.nilai))
    lo = hi = 0
    if nilai: lo, hi = d.attrs.get("min", d.nilai.min()), d.attrs.get("max", d.nilai.max())
    f, teks = go.Figure(), []
    for x in geo["features"]:
        nama = x["properties"]["wilayah"]
        if d is None: warna = "#6aaee0"
        elif nama in nilai: warna = sample_colorscale("OrRd", [0.15 + 0.85*((nilai[nama]-lo)/(hi-lo) if hi > lo else 0.5)])[0]
        else: warna = "#d7dde5"
        polys = x["geometry"]["coordinates"]
        if x["geometry"]["type"] == "Polygon": polys = [polys]
        xs, ys = [], []
        for p in polys:
            xs += [c[0] for c in p[0]] + [None]; ys += [c[1] for c in p[0]] + [None]
        utama = level == "prov" and nama == KALTARA
        info = nama if d is None else f"{nama}<br>{label}: " + (f"{nilai[nama]:,.2f}".translate(str.maketrans(",.", ".,")) if nama in nilai else "tidak tersedia")
        f.add_scatter(x=xs, y=ys, fill="toself", fillcolor=warna, mode="lines", hoveron="fills", text=info, hoverinfo="text",
                      line=dict(color="#0b2a4a" if utama else "white", width=2.5 if utama else 0.8), showlegend=False)
        if level == "kab":
            pt = shape(x["geometry"]).representative_point()
            gelap = nama in nilai and hi > lo and (nilai[nama]-lo)/(hi-lo) > 0.55
            teks.append((pt.x + (0.33 if nama == "Tarakan" else 0), pt.y, nama, "white" if gelap else "#0b2a4a"))
    if teks:
        f.add_scatter(x=[t[0] for t in teks], y=[t[1] for t in teks], text=[t[2] for t in teks], mode="text",
                      textfont=dict(color=[t[3] for t in teks], size=13), hoverinfo="skip", showlegend=False)
    if nilai:  # skala warna
        f.add_scatter(x=[None], y=[None], mode="markers", showlegend=False, marker=dict(
            color=[lo, hi], cmin=lo, cmax=hi, showscale=True, colorbar=dict(thickness=12, len=0.8, title=dict(text=label, side="right")),
            colorscale=[[i/4, sample_colorscale("OrRd", [0.15+0.85*i/4])[0]] for i in range(5)]))
    f.update_xaxes(visible=False); f.update_yaxes(visible=False, scaleanchor="x", scaleratio=1)
    f.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=360, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(f, width="stretch", key=f"peta_{level}_{label}")
    st.caption("Batas wilayah: © Badan Informasi Geospasial (BIG), edisi 2026. Batas indikatif, bukan acuan hukum.")

if __name__ == "__main__":
    for lv in ("kab", "prov"):
        try: print(lv, "OK:", download(lv), "poligon")
        except RuntimeError as e: print(lv, e)

def lokasi():
    """Posisi Kalimantan Utara di Indonesia."""
    path = source_file("prov")
    if path is None: st.info("Berkas peta Indonesia tidak ditemukan."); return
    f = go.Figure()
    for x in build(str(path), "prov", path.stat().st_mtime_ns)["features"]:
        nama = x["properties"]["wilayah"]; polys = x["geometry"]["coordinates"]
        if x["geometry"]["type"] == "Polygon": polys = [polys]
        xs, ys = [], []
        for p in polys: xs += [c[0] for c in p[0]] + [None]; ys += [c[1] for c in p[0]] + [None]
        f.add_scatter(x=xs, y=ys, mode="lines", fill="toself", fillcolor="#f5a623" if nama == KALTARA else "#cbd5e1",
                      line=dict(color="white", width=0.6), hoveron="fills", text=nama, hoverinfo="text", showlegend=False)
    f.add_annotation(x=116.3, y=3.3, text="<b>Kalimantan Utara</b>", ax=90, ay=-25, arrowcolor="#0b2a4a", font=dict(color="#0b2a4a", size=14))
    f.update_xaxes(visible=False); f.update_yaxes(visible=False, scaleanchor="x")
    f.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=340, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(f, width="stretch", key="lokasi")

WARNA_DAERAH = {"Malinau":"#009E73", "Nunukan":"#0072B2", "Bulungan":"#E69F00", "Tana Tidung":"#CC79A7", "Tarakan":"#D55E00"}

def _xy(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    xs, ys = [], []
    for p in polys: xs += [c[0] for c in p[0]] + [None]; ys += [c[1] for c in p[0]] + [None]
    return xs, ys

def peta_gabung():
    """Satu peta: lima kabupaten/kota berwarna di dalam konteks Indonesia; bisa digeser dan diperbesar."""
    pp, pk = source_file("prov"), source_file("kab")
    if pp is None or pk is None: st.info("Berkas peta tidak ditemukan di data/geo."); return
    f = go.Figure()
    def bidang(x, warna, tebal, info):
        xs, ys = _xy(x["geometry"])
        f.add_scatter(x=xs, y=ys, mode="lines", fill="toself", fillcolor=warna, line=dict(color="white", width=tebal),
                      hoveron="fills", text=info, hoverinfo="text", showlegend=False)
    for x in build(str(pp), "prov", pp.stat().st_mtime_ns)["features"]:
        nama = x["properties"]["wilayah"]
        if nama != KALTARA: bidang(x, "#cfd8e3", 0.6, nama)
    dekat, pusat = [], {}
    for x in build(str(pk), "kab", pk.stat().st_mtime_ns)["features"]:
        nama = x["properties"]["wilayah"]; bidang(x, WARNA_DAERAH[nama], 1.4, nama)
        pt = shape(x["geometry"]).representative_point(); pusat[nama] = (pt.x, pt.y)
    fam = "PJS, Segoe UI, sans-serif"
    for nama, (px_, py_) in pusat.items():
        a = dict(x=px_, y=py_, text=f"<b>{nama}</b>", font=dict(family=fam, size=13, color="#0b2a4a"), bgcolor="rgba(255,255,255,0.92)",
                 bordercolor=WARNA_DAERAH[nama], borderwidth=2, borderpad=4, showarrow=False)
        if nama in ("Tarakan", "Tana Tidung"):  # wilayah kecil: label di luar dengan garis penunjuk
            a.update(showarrow=True, arrowcolor="#0b2a4a", arrowwidth=1.2, arrowhead=0, ax=105, ay=-28 if nama == "Tana Tidung" else 22)
        dekat.append(a)
    dekat.append(dict(x=115.1, y=4.55, text="M A L A Y S I A", showarrow=False, font=dict(family=fam, size=13, color="#64748b")))
    jauh = [dict(x=116.3, y=3.0, text="<b>Kalimantan Utara</b>", ax=95, ay=-35, arrowcolor="#0b2a4a", bgcolor="white", borderpad=4,
                 font=dict(family=fam, size=14, color="#0b2a4a"))]
    X1, Y1, X2, Y2 = [112.5, 121.0], [0.8, 4.9], [94.5, 141.5], [-11.5, 7.0]
    tombol = [dict(label="Kalimantan Utara", method="relayout", args=[{"xaxis.range": X1, "yaxis.range": Y1, "annotations": dekat}]),
              dict(label="Seluruh Indonesia", method="relayout", args=[{"xaxis.range": X2, "yaxis.range": Y2, "annotations": jauh}])]
    f.update_xaxes(visible=False, range=X1, constrain="domain" if False else "range")
    f.update_yaxes(visible=False, range=Y1, scaleanchor="x", scaleratio=1)
    f.update_layout(annotations=dekat, dragmode="pan", height=560, margin=dict(l=0, r=0, t=46, b=0), font=dict(family=fam),
                    plot_bgcolor="#e8f3fc", paper_bgcolor="rgba(0,0,0,0)", hoverlabel=dict(font=dict(family=fam, size=13)),
                    updatemenus=[dict(type="buttons", direction="right", x=0, y=1.01, xanchor="left", yanchor="bottom", buttons=tombol,
                                      bgcolor="white", bordercolor="#1565a8", font=dict(family=fam, size=13, color="#0b2a4a"))])
    st.plotly_chart(f, width="stretch", theme=None, key="peta_gabung",
                    config={"scrollZoom": True, "displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]})
    st.caption("Geser dengan menyeret, perbesar dengan roda tetikus. Batas wilayah: © Badan Informasi Geospasial (BIG), edisi 2026; bersifat indikatif.")

_ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services/{}/MapServer/tile/{{z}}/{{y}}/{{x}}"
BASEMAP = {"Jalan": (_ESRI.format("World_Street_Map"), "© Esri"),
           "Satelit": (_ESRI.format("World_Imagery"), "© Esri, Maxar, Earthstar Geographics"),
           "Topografi": (_ESRI.format("World_Topo_Map"), "© Esri"),
           "OpenStreetMap": ("https://tile.openstreetmap.org/{z}/{x}/{y}.png", "© OpenStreetMap contributors")}

def peta_dunia():
    """Lima kabupaten/kota di atas basemap dunia (ubin peta memerlukan internet di browser)."""
    pk = source_file("kab")
    if pk is None: st.info("Berkas peta tidak ditemukan."); return
    g = build(str(pk), "kab", pk.stat().st_mtime_ns)
    pilih = st.radio("Peta dasar", [*BASEMAP, "Tanpa internet"], horizontal=True, key="basemap")
    if pilih == "Tanpa internet": peta_gabung(); return
    url, kredit = BASEMAP[pilih]
    f, pts = go.Figure(), {}
    for x in g["features"]:
        n = x["properties"]["wilayah"]; p = shape(x["geometry"]).representative_point(); pts[n] = (p.x, p.y)
        f.add_choroplethmapbox(geojson={"type":"FeatureCollection","features":[x]}, locations=[n], featureidkey="properties.wilayah", z=[1],
                               colorscale=[[0, WARNA_DAERAH[n]], [1, WARNA_DAERAH[n]]], showscale=False, name=n,
                               marker=dict(opacity=0.45, line=dict(color="white", width=1.5)), hovertemplate=f"<b>{n}</b><extra></extra>")
    for n, (lon, lat) in pts.items():  # satu jejak per label: textposition mapbox hanya menerima satu nilai
        f.add_scattermapbox(lon=[lon], lat=[lat], text=[n], mode="markers+text", textposition="middle right" if n == "Tarakan" else "top center",
                            marker=dict(size=7, color="#0b2a4a"), textfont=dict(size=13, color="#0b2a4a"), hoverinfo="text", showlegend=False)
    def tampil(label, lon, lat, z):
        return dict(label=label, method="relayout", args=[{"mapbox.center": {"lon": lon, "lat": lat}, "mapbox.zoom": z}])
    f.update_layout(mapbox=dict(style="white-bg", center=dict(lon=116.3, lat=2.9), zoom=6, layers=[dict(below="traces", sourcetype="raster",
                      sourceattribution=kredit, source=[url])]), height=580, uirevision="peta", margin=dict(l=0, r=0, t=46, b=0), showlegend=False,
                    updatemenus=[dict(type="buttons", direction="right", x=0, y=1.01, xanchor="left", yanchor="bottom", bgcolor="white", bordercolor="#1565a8",
                                      buttons=[tampil("Kalimantan Utara",116.3,2.9,6), tampil("Indonesia",118,-2,3.4), tampil("Asia Tenggara",112,6,2.8), tampil("Dunia",60,15,0.6)])])
    st.plotly_chart(f, width="stretch", theme=None, key="peta_dunia", config={"scrollZoom": True, "displaylogo": False})
    st.caption(f"Peta dasar {kredit}. Batas kabupaten/kota: © Badan Informasi Geospasial (BIG), edisi 2026; bersifat indikatif.")
