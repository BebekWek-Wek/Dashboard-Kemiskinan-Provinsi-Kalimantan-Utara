import itertools, json, re, html
from datetime import datetime
import pandas as pd, streamlit as st
from .config import ROOT, KAB, IND, DOMAIN
from . import bps_api
COLS = ["indikator","level","wilayah","kategori","tahun","periode","nilai","satuan","sumber"]
STORE = ROOT / "data/processed/data.csv"

def clean_name(s):
    s = re.sub(r"<[^>]+>", "", html.unescape(str(s))).strip()
    base = re.sub(r"^(\d+\s+)?(kabupaten|kab\.|kota)\s+", "", s, flags=re.I).strip()
    for k in KAB:
        if base.lower() == k.lower(): return k
    n = s.title().replace("Dki", "DKI").replace("D I Yogyakarta", "DI Yogyakarta").replace("Di Yogyakarta", "DI Yogyakarta")
    return n.replace("Kep. ", "Kepulauan ")

def parse(js, domain, var):
    """datacontent berkunci gabungan vervar+var+turvar+tahun+turtahun."""
    dims = [js.get(k) or [{"val": 0, "label": ""}] for k in ("vervar","turvar","tahun","turtahun")]
    content, out = js.get("datacontent", {}), []
    for v, tv, t, tt in itertools.product(*dims):
        key = f"{v['val']}{var}{tv['val']}{t['val']}{tt['val']}"
        if key in content:
            out.append(dict(vervar=v["label"], turvar=tv["label"], tahun=int(t["label"]),
                            periode=tt["label"], nilai=content[key]))
    return pd.DataFrame(out)

def fetch(domain, var, th_ids):
    frames = []
    for th in th_ids:
        js = bps_api.data(domain, var, th)
        (ROOT / "data/raw").mkdir(exist_ok=True)
        (ROOT / f"data/raw/{domain}_{var}_{th}.json").write_text(json.dumps(js))
        frames.append(parse(js, domain, var))
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

def save(df, code, level, region_dim, factor, source):
    other = "turvar" if region_dim == "vervar" else "vervar"
    d = df.rename(columns={region_dim: "wilayah", other: "kategori"}).copy()
    d["wilayah"] = d.wilayah.map(clean_name)
    d["nilai"] = pd.to_numeric(d.nilai, errors="coerce") * factor
    d = d.assign(indikator=code, level=level, satuan=IND[code][1], sumber=source).dropna(subset=["nilai"])[COLS]
    old = read(STORE)
    old = old[~((old.indikator == code) & (old.level == level))]
    STORE.parent.mkdir(exist_ok=True); tmp = STORE.with_suffix(".tmp")
    pd.concat([old, d]).to_csv(tmp, index=False)
    tmp.replace(STORE)  # tulis utuh: dashboard tidak pernah membaca file setengah jadi

def read(path):
    if not path.exists(): return pd.DataFrame(columns=COLS)
    return pd.read_csv(path, keep_default_na=False, na_values={"nilai": [""]})

def load():
    files = [STORE, *sorted((ROOT/"data/manual").glob("*.csv"))]
    return _load(tuple((str(p), p.stat().st_mtime_ns) for p in files if p.exists()))

@st.cache_data(max_entries=2)
def _load(stamp):  # cache otomatis batal saat file berubah
    frames = [read(ROOT / p) for p, _ in stamp]
    frames = [f for f in frames if len(f)]
    if not frames: return pd.DataFrame(columns=COLS)
    d = pd.concat(frames, ignore_index=True)
    missing = set(COLS) - set(d.columns)
    if missing: st.error(f"Kolom CSV kurang: {missing}"); st.stop()
    d = d.dropna(subset=["nilai","tahun"]).drop_duplicates(COLS[:6], keep="last")
    return d.astype({"tahun": int, "nilai": float})

def get(code, level):
    d = load(); return d[(d.indikator == code) & (d.level == level)]

def updated():
    return datetime.fromtimestamp(STORE.stat().st_mtime).strftime("%d-%m-%Y") if STORE.exists() else "belum disinkronkan"
