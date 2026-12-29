# Load Testing — Website GiliSekotong.com

Repositori ini berisi skrip pengujian beban (*Load Testing*), data mentah hasil pengujian (CSV & JSON), dan laporan akhir untuk evaluasi kinerja website **`https://gilisekotong.com`** (layanan informasi dan pemesanan sewa perahu wisata Trip 3 Gili Sekotong, Lombok).

> **Catatan Etika Pengujian:** Seluruh pengujian dilakukan atas izin pemilik website, dibatasi hanya pada permintaan baca (`HTTP GET`) terhadap delapan halaman publik *read-only*, dan tidak menyentuh halaman autentikasi maupun transaksi.

---

## Ringkasan Metodologi

Pengujian dilakukan secara bertahap untuk mengamati perubahan waktu respons, *throughput*, dan *error rate* pada beban pengguna normal hingga ramai:

| Skenario | Virtual Users (VU) | Ramp-up | Loop / VU | Think Time | Total Request (GET) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| *Smoke Test* (Validasi) | 1 | 0 s | 1 | 0,2–0,3 s | 8 |
| Skenario 1 (Beban Ringan) | 10 | 10 s | 3 | 0,5–1,5 s | 240 |
| Skenario 2 (Beban Normal–Ramai) | 25 | 20 s | 3 | 0,5–1,5 s | 600 |
| Skenario 3 (Beban Puncak Wajar) | 50 | 30 s | 3 | 0,5–1,5 s | 1.200 |
| **Total Pengujian Utama** | — | — | — | — | **2.040** |

### Halaman Publik yang Diuji
`/` · `/perahu` · `/perahu/bintang-tawun` · `/destinasi` · `/cara-pesan` · `/kondisi-laut-cuaca` · `/tentang-kami` · `/kontak`

---

## Ringkasan Hasil Pengujian

| Skenario | Total Req | Error Rate | Durasi (s) | Throughput | Avg (ms) | Min (ms) | Max (ms) | P90 (ms) | P95 (ms) |
| :--- | :---: | :---: | :---: | :---: | ---: | ---: | ---: | ---: | ---: |
| *Smoke* (1 VU) | 8 | 0,00% | 18,54 | 0,43 req/s | 2.067,35 | 821,72 | 4.649,42 | 4.514,37 | 4.581,89 |
| **10 VU** | 240 | **0,00%** | 63,72 | 3,77 req/s | 1.250,03 | 492,73 | 5.748,50 | 2.198,01 | 2.660,88 |
| **25 VU** | 600 | **0,00%** | 109,86 | 5,46 req/s | 2.825,12 | 517,66 | 9.367,84 | 4.548,60 | 5.248,72 |
| **50 VU** | 1.200 | **0,00%** | 190,99 | 6,28 req/s | 5.756,68 | 527,13 | 15.731,97 | 8.029,54 | 9.191,26 |

### Temuan Utama
1. **Ketersediaan Tinggi (`0,00%` error rate)**: Seluruh 2.040 permintaan pada skenario 10, 25, dan 50 VU berhasil dijawab dengan status `HTTP 200` tanpa *timeout* maupun HTTP 429/5xx.
2. **Saturasi Throughput di ~6,28 req/s**: Saat beban naik dari `25 → 50 VU`, rata-rata waktu respons meningkat `2,04×` (`2.825,12 ms → 5.756,68 ms`), sementara *throughput* hanya bertambah `1,15×` (`5,46 → 6,28 req/s`). Nilai P95 pada ketiga skenario melampaui batas acuan ideal `2.000 ms`.
3. **Bottleneck `/kondisi-laut-cuaca`**: Halaman ini memiliki ukuran respons HTML terbesar (`160,24 KB`, sekitar 3–7× halaman lain) dan waktu respons tertinggi (rata-rata `7.644,39 ms` dan P95 `10.078,12 ms` pada 50 VU).

---

## Struktur Repositori

```text
.
├── Laporan_UAS_Load_Testing_GiliSekotong_Final.docx   # Laporan akhir pengujian
├── README.md
└── load-testing/
    ├── README.md                      # Panduan menjalankan skrip uji
    ├── run_load_test.py               # Skrip Load & Smoke Test (Python 3 standard library)
    ├── load_test.js                   # Skrip ekuivalen Grafana k6 (10 -> 25 -> 50 VU)
    ├── gilisekotong_load_test.jmx     # Test Plan ekuivalen Apache JMeter 5.6.3
    ├── generate_charts.py             # Generator grafik SVG
    ├── build_laporan_docx.py          # Generator dokumen laporan & grafik PNG
    ├── hasil_smoke.csv & _summary.json
    ├── hasil_10vu.csv  & _summary.json
    ├── hasil_25vu.csv  & _summary.json
    └── hasil_50vu.csv  & _summary.json
```

---

## Cara Menjalankan Skrip Pengujian

### 1. Python 3 (Tanpa Instalasi Library Tambahan)
```bash
cd load-testing

# Smoke test ringan (1 VU, 8 request)
python run_load_test.py --smoke --output hasil_smoke

# Skenario Load Testing bertahap (pastikan sudah mendapat izin pemilik situs)
python run_load_test.py --vus 10 --loops 3 --ramp-up 10 --output hasil_10vu
python run_load_test.py --vus 25 --loops 3 --ramp-up 20 --output hasil_25vu
python run_load_test.py --vus 50 --loops 3 --ramp-up 30 --output hasil_50vu
```

### 2. Grafana k6
```bash
cd load-testing
k6 run --summary-export=hasil_k6_summary.json load_test.js
```

### 3. Apache JMeter (Non-GUI Mode)
```bash
cd load-testing
jmeter -n -t gilisekotong_load_test.jmx -l hasil_jmeter.jtl -e -o report_html
```
