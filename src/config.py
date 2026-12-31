from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
KAB = ["Bulungan", "Malinau", "Nunukan", "Tana Tidung", "Tarakan"]
KALTARA = "Kalimantan Utara"
DOMAIN = {"kab": "6500", "prov": "0000"}
# kode: (label, satuan, kata kunci pencarian variabel BPS)
IND = {
 "p0": ("Persentase penduduk miskin (P0)", "%", "persentase penduduk miskin"),
 "jpm": ("Jumlah penduduk miskin", "ribu jiwa", "jumlah penduduk miskin"),
 "gk": ("Garis kemiskinan", "Rp/kapita/bulan", "garis kemiskinan"),
 "p1": ("Indeks kedalaman (P1)", "indeks", "kedalaman kemiskinan"),
 "p2": ("Indeks keparahan (P2)", "indeks", "keparahan kemiskinan"),
 "exp": ("Rata-rata pengeluaran per kapita", "Rp/kapita/bulan", "pengeluaran per kapita"),
 "tpt": ("Tingkat pengangguran terbuka", "%", "pengangguran terbuka"),
 "upah": ("UMP/UMK", "Rp/bulan", "upah minimum"),
 "kerja": ("Penduduk bekerja per lapangan usaha", "jiwa", "bekerja lapangan"),
 "pddk": ("Jumlah penduduk", "jiwa", "jumlah penduduk"),
 "luas": ("Luas wilayah", "km²", "luas"),
}
