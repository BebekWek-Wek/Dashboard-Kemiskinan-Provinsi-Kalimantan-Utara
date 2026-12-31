import pandas as pd, streamlit as st
from src.data import load, updated
from src import ui, auto

st.markdown("## Sumber data")
d = load()
ui.temuan([f"{len(d):,} baris data untuk {d.indikator.nunique()} indikator. Terakhir diperbarui {updated()}.".replace(",", "."),
           "Sebagian data dikutip lewat media; cocokkan dengan publikasi BPS dan SK Gubernur sebelum dipakai sebagai rujukan akademik."])
NAMA = {"p0":"Persentase miskin","jpm":"Jumlah miskin","gk":"Garis kemiskinan","p1":"Kedalaman (P1)","p2":"Keparahan (P2)","tpt":"Pengangguran terbuka","upah":"UMK","kerja":"Pekerja per sektor"}
ui.bagian(1, "Data statistik", "Indikator, cakupan tahun, dan asal angka")
t = d.groupby(["indikator","level","sumber"]).agg(Dari=("tahun","min"), Sampai=("tahun","max"), Baris=("nilai","size"), Satuan=("satuan","first")).reset_index()
t["indikator"] = t.indikator.map(NAMA).fillna(t.indikator); t["level"] = t.level.map({"kab":"Kabupaten/kota","prov":"Provinsi"})
st.dataframe(t.rename(columns={"indikator":"Indikator","level":"Tingkat","sumber":"Sumber"})[["Indikator","Tingkat","Dari","Sampai","Satuan","Baris","Sumber"]], hide_index=True, width="stretch")
st.download_button("Unduh seluruh data (CSV)", d.to_csv(index=False).encode(), "data_dashboard_kaltara.csv", "text/csv")
with st.expander("Arti indikator"):
    st.markdown("""
- **P0, persentase miskin:** bagian penduduk dengan pengeluaran per kapita di bawah garis kemiskinan.
- **Garis kemiskinan (GK):** batas pengeluaran per kapita per bulan untuk kebutuhan dasar.
- **P1, kedalaman:** rata-rata jarak pengeluaran penduduk miskin dari GK.
- **P2, keparahan:** ketimpangan pengeluaran di antara penduduk miskin.
- **TPT:** persentase angkatan kerja yang menganggur.
- **UMK:** upah minimum kabupaten/kota.
""")

@st.fragment(run_every=5 if auto.running() else None)
def sinkron():
    busy = auto.running()
    if busy: st.caption("Sinkronisasi berjalan…"); st.session_state.menunggu = True
    elif st.session_state.pop("menunggu", False): st.rerun(scope="app")
    if st.button("Perbarui dari BPS", disabled=busy):
        auto.start_background(); st.rerun(scope="app")
    for k, v in auto.state().get("status", {}).items(): st.caption(f"**{k}**: {v}")
with st.expander("Sinkronisasi data (untuk pengelola)"): sinkron()

ui.bagian(2, "Sumber lain", "Peta, profil wilayah, dan gambar")
st.markdown("""
- **Portal resmi:** [BPS](https://www.bps.go.id), [BPS Kalimantan Utara](https://kaltara.bps.go.id), dan [BPS Web API](https://webapi.bps.go.id).
- **Batas wilayah:** Badan Informasi Geospasial 2026, lewat [dmxsan/indonesia-admin-boundaries](https://github.com/dmxsan/indonesia-admin-boundaries).
- **Peta dasar:** Esri atau © OpenStreetMap contributors, sesuai pilihan di menu pertama.
- **Profil wilayah (luas, penduduk, administrasi):** Wikipedia; sebaiknya diganti dengan *Kalimantan Utara Dalam Angka*.
- **Informasi daerah:** media daerah dan indonesia.travel untuk Tugu Cinta Damai dan Iraw Tengkayu.
- **Foto dan lambang daerah:** koleksi penyusun; cantumkan pemilik foto bila diketahui. **Ikon:** Bootstrap Icons (MIT). **Font:** Plus Jakarta Sans (OFL).
""")
