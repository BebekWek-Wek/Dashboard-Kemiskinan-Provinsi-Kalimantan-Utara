"""Sinkronisasi hemat: hanya tabel BPS ber-ID pasti, unduhan lama dipakai ulang.
python -m src.auto            -> ambil yang belum ada
python -m src.auto --offline  -> olah ulang dari data/raw tanpa internet"""
import html, json, re, shutil, subprocess, sys, time
import pandas as pd
from .config import ROOT, KAB, IND
from . import bps_api, data

STATE = ROOT / "data/processed/sync.json"
LOCK = ROOT / "data/processed/sync.lock"
RAW = ROOT / "data/raw"
JEDA, YEARS, DAY = 2, 5, 86400
# (domain, var): (indikator, tingkat yang diambil)
TABEL = {("0000",621):("p0",["kab"]), ("0000",619):("jpm",["kab"]), ("0000",622):("p1",["kab"]),
         ("0000",623):("p2",["kab"]), ("0000",624):("gk",["kab","prov"]), ("0000",192):("p0",["prov"]),
         ("0000",185):("jpm",["prov"]), ("0000",503):("p1",["prov"]), ("0000",504):("p2",["prov"])}
TOTAL = ("jumlah", "perkotaan+perdesaan", "tidak ada", "")

def rows(domain, var, code, levels):
    out = []
    for f in sorted(RAW.glob(f"{domain}_{var}_*.json")):
        df = data.parse(json.loads(f.read_text()), domain, var)
        if df.empty: continue
        df = df[df.turvar.str.strip().str.lower().isin(TOTAL)]
        maret = df.periode.str.contains("Maret")
        if maret.any(): df = df[maret]  # seluruh angka memakai periode Maret
        for r in df.itertuples():
            raw = html.unescape(r.vervar); name = data.clean_name(raw)
            if var in (619,621,622,623,624):  # tabel kab/kota: baris provinsi bercetak tebal
                level = "prov" if re.search(r"<b\b", raw, re.I) else "kab" if name in KAB else None
            else:
                level = "prov"
            if level in levels and name != "Indonesia":
                out.append([code, level, name, "", r.tahun, "Maret", pd.to_numeric(r.nilai, errors="coerce"),
                            IND[code][1], f"BPS Web API, tabel {var}"])
    return pd.DataFrame(out, columns=data.COLS).dropna(subset=["nilai"])

def build():
    """Gabungkan hasil unduhan ke data lokal; tahun yang tidak diunduh tetap dipertahankan."""
    new = [rows(d, v, c, l) for (d, v), (c, l) in TABEL.items()]
    all_ = pd.concat([data.read(data.STORE), *[n for n in new if len(n)]], ignore_index=True)
    all_["wilayah"] = all_.wilayah.map(data.clean_name)
    all_ = all_.drop_duplicates(["indikator","level","wilayah","tahun"], keep="last")
    data.STORE.parent.mkdir(parents=True, exist_ok=True)
    pct = all_.indikator.isin(["p0","p1","p2"])
    if (pct & ~all_.nilai.between(0, 100)).any() or (all_.nilai < 0).any():
        raise ValueError("Data baru di luar rentang wajar; data lama dipertahankan")
    if data.STORE.exists():  # cadangan sebelum diganti
        bak = ROOT / "data/backup"; bak.mkdir(exist_ok=True)
        shutil.copy2(data.STORE, bak / time.strftime("data_%Y%m%d.csv"))
    meta = [dict(indikator=i, level=l, tahun_awal=int(g.tahun.min()), tahun_akhir=int(g.tahun.max()),
                 satuan=g.satuan.iloc[0], sumber=sorted(g.sumber.unique()), baris=len(g))
            for (i, l), g in all_.groupby(["indikator", "level"])]
    (data.STORE.parent / "metadata.json").write_text(json.dumps({"diperbarui": time.strftime("%Y-%m-%d %H:%M"), "data": meta}, indent=1))
    tmp = data.STORE.with_suffix(".tmp"); all_.to_csv(tmp, index=False); tmp.replace(data.STORE)

def state():
    try: return json.loads(STATE.read_text())
    except (OSError, ValueError): return {}

def running(): return LOCK.exists() and time.time() - LOCK.stat().st_mtime < 300

def start_background():
    if running(): return
    LOCK.parent.mkdir(parents=True, exist_ok=True); LOCK.touch()
    subprocess.Popen([sys.executable, "-m", "src.auto"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def sync():
    old, status, ok = state(), {}, True
    RAW.mkdir(parents=True, exist_ok=True); LOCK.parent.mkdir(parents=True, exist_ok=True); LOCK.touch()
    try:
        for (domain, var), (code, levels) in TABEL.items():
            name = f"{IND[code][0]} ({'/'.join(levels)})"
            try:
                LOCK.touch(); time.sleep(JEDA)
                ths = sorted(bps_api.listing("th", domain=domain, var=var), key=lambda t: int(t["th"]))[-YEARS:]
                n = 0
                for i, t in enumerate(ths):
                    f = RAW / f"{domain}_{var}_{t['th_id']}.json"
                    latest_old = i == len(ths)-1 and f.exists() and time.time() - f.stat().st_mtime > 7*DAY
                    if f.exists() and not latest_old: continue
                    LOCK.touch(); time.sleep(JEDA)
                    f.write_text(json.dumps(bps_api.data(domain, var, t["th_id"]))); n += 1
                status[name] = f"OK ({n} permintaan data baru)"
                build()
            except bps_api.BPSError as e:
                status[name] = str(e); ok = False
                break  # jangan menambah permintaan saat BPS membatasi
            finally:
                print(name, "-", status.get(name, ""), flush=True)
        build()
    finally:
        now = time.time()
        STATE.write_text(json.dumps({"status": status, "cek": now, "ok": ok, "berhasil": now if ok else old.get("berhasil")}))
        LOCK.unlink(missing_ok=True)

if __name__ == "__main__":
    build() if "--offline" in sys.argv else sync()
