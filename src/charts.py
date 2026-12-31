import plotly.express as px, plotly.graph_objects as go
from plotly.subplots import make_subplots
BIRU, ORANYE, AMBER = "#0b3d6e", "#c2410c", "#f5a623"

def bar(d, label, color=BIRU, fmt=".2f"):
    d = d.sort_values("nilai")
    f = px.bar(d, x="nilai", y="wilayah", orientation="h", text="nilai", labels={"nilai":label, "wilayah":""})
    f.update_traces(marker_color=color, texttemplate="%{text:" + fmt + "}", textposition="outside", cliponaxis=False)
    f.update_xaxes(range=[0, d.nilai.max()*1.2])
    return f

def line(d, label, color=None):
    warna = {"Kalimantan Utara":"#d97706", "Indonesia":"#475569", "Malinau":"#009E73", "Nunukan":"#0072B2",
             "Bulungan":"#E69F00", "Tana Tidung":"#CC79A7", "Tarakan":"#D55E00"}  # palet Okabe-Ito
    f = px.line(d.sort_values("tahun"), x="tahun", y="nilai", color="wilayah", markers=True, labels={"nilai":label, "tahun":""},
                color_discrete_map=warna, color_discrete_sequence=[color] if color else px.colors.qualitative.Safe)
    f.update_traces(line_width=3, marker_size=9, selector=dict(name="Kalimantan Utara"))
    f.update_traces(line_dash="dash", marker_symbol="diamond", marker_size=9, selector=dict(name="Indonesia"))
    f.update_layout(legend_entrywidth=150)  # nama di legenda tidak terpotong
    f.update_xaxes(dtick=1)
    return f

def lollipop(d, label, color, hi=None, asc=False):
    d = d.sort_values("nilai", ascending=not asc); sedikit = len(d) <= 12
    f = go.Figure()
    for w, v in zip(d.wilayah, d.nilai):
        f.add_shape(type="line", x0=0, x1=v, y0=w, y1=w, line_color="#cbd5e1")
    teks = [f"{v:,.0f}".replace(",", ".") if v > 1000 else f"{v:.2f}".replace(".", ",") for v in d.nilai]
    f.add_scatter(x=d.nilai, y=d.wilayah, mode="markers+text" if sedikit else "markers", showlegend=False, text=teks if sedikit else None,
                  textposition="middle right", cliponaxis=False, hovertext=teks, hoverinfo="y+text",
                  marker=dict(size=[18 if w == hi else 13 if sedikit else 8 for w in d.wilayah], color=[AMBER if w == hi else color for w in d.wilayah]))
    f.update_layout(xaxis_title=label); f.update_xaxes(range=[0, d.nilai.max()*1.2])
    f.update_yaxes(categoryorder="array", categoryarray=list(d.wilayah), tickfont_size=11)
    return f

def dumbbell(d, a, b, na, nb, label):
    """d: kolom wilayah, a, b. Dua titik per wilayah dihubungkan garis."""
    d = d.dropna().sort_values(b); f = go.Figure()
    for r in d.itertuples():
        f.add_shape(type="line", x0=getattr(r, a), x1=getattr(r, b), y0=r.wilayah, y1=r.wilayah, line=dict(color="#94a3b8", width=4))
    f.add_scatter(x=d[a], y=d.wilayah, mode="markers", name=na, marker=dict(size=14, color="#94a3b8"))
    f.add_scatter(x=d[b], y=d.wilayah, mode="markers", name=nb, marker=dict(size=16, color=BIRU, symbol="diamond"))
    f.update_layout(xaxis_title=label)
    return f
