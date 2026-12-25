# Panduan Load Testing — `https://gilisekotong.com`

Folder ini berisi skrip dan rencana pengujian **Load Testing** untuk tugas akhir / UAS mata kuliah **Penjaminan Produk Perangkat Lunak** (S1 Rekayasa Perangkat Lunak, Universitas Bumigora).

> **Wajib sebelum pengujian beban (10/25/50 VU):**
> 1. Dapatkan **izin tertulis/chat** dari teman pemilik `gilisekotong.com`.
> 2. Lakukan pengujian pada **jam sepi trafik** (misalnya malam/dini hari WITA).
> 3. Pengujian ini **hanya** melakukan request `GET` pada 8 halaman publik read-only (tidak menyentuh `/masuk`, `/pesanan`, atau form transaksi).

## Daftar File
| File | Tool | Keterangan |
| :--- | :--- | :--- |
| [run_load_test.py](run_load_test.py) | Python 3 (built-in) | Siap pakai tanpa install library tambahan. Ekspor CSV & JSON ringkasan. |
| [load_test.js](load_test.js) | Grafana k6 | Skrip staged load test `10 -> 25 -> 50 VU` dengan threshold `p(95)<2000ms` & `error<1%`. |
| [gilisekotong_load_test.jmx](gilisekotong_load_test.jmx) | Apache JMeter 5.6+ | Rencana uji lengkap dengan 3 Thread Group (10, 25, 50 VU) + *Summary Report* & *Aggregate Report*. |

## Endpoint Publik yang Diuji
1. `/` (Beranda)
2. `/perahu` (Daftar Perahu)
3. `/perahu/bintang-tawun` (Detail Perahu)
4. `/destinasi` (Destinasi)
5. `/cara-pesan` (Cara Pesan)
6. `/kondisi-laut-cuaca` (Kondisi Laut & Cuaca)
7. `/tentang-kami` (Tentang Kami)
8. `/kontak` (Kontak)

## Cara Menjalankan

### Opsi A — Python (Langsung Jalan, Tanpa Install)
```powershell
cd "e:\Kampus\Semester 7\Jaminan PL\UAS\load-testing"

# 1. Smoke test aman (1 VU, 1 iterasi)
python run_load_test.py --smoke --output hasil_smoke

# 2. Skenario Load Testing (jalankan HANYA setelah izin pemilik web)
python run_load_test.py --vus 10 --loops 3 --ramp-up 10 --output hasil_10vu
python run_load_test.py --vus 25 --loops 3 --ramp-up 20 --output hasil_25vu
python run_load_test.py --vus 50 --loops 3 --ramp-up 30 --output hasil_50vu
```
Hasil akan otomatis tersimpan sebagai `.csv` (data mentah) dan `_summary.json` (statistik rata-rata, min, max, p90, p95, throughput, error rate).

### Opsi B — Apache JMeter (Direkomendasikan untuk Screenshot Jurnal)
1. Download & buka **Apache JMeter** (`https://jmeter.apache.org/`).
2. Buka menu **File → Open** → pilih `gilisekotong_load_test.jmx`.
3. Untuk hasil akurat (non-GUI mode):
   ```powershell
   jmeter -n -t gilisekotong_load_test.jmx -l hasil_jmeter.jtl -e -o report_html
   ```
4. Buka `report_html/index.html` di browser untuk mengambil **grafik & tabel HTML Dashboard** untuk dimasukkan ke artikel jurnal.

### Opsi C — Grafana k6
1. Install k6 (misal via Winget: `winget install GrafanaLabs.k6`).
2. Jalankan:
   ```powershell
   k6 run --summary-export=hasil_k6_summary.json load_test.js
   ```

## Data yang Harus Dicatat untuk Artikel Jurnal
- Tanggal & jam pengujian (beserta spesifikasi laptop & kecepatan internet penguji)
- Nilai untuk setiap skenario (10, 25, 50 VU):
  - **Response Time** (`Avg`, `Min`, `Max`, `p90`, `p95` dalam ms)
  - **Throughput** (`req/s`)
  - **Error Rate** (`%`)
  - **Rata-rata ukuran halaman** (`KB`)
- Bukti screenshot *Summary Report* / *Aggregate Report* JMeter atau output k6 / HTML report.
