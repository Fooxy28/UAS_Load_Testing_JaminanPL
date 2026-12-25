# EVALUASI KINERJA WEBSITE SEWA PERAHU WISATA GILISEKOTONG.COM MENGGUNAKAN METODE LOAD TESTING

**[Nama Penulis 1]¹, [Nama Penulis 2]², [Nama Penulis 3]³**  
Program Studi S1 Rekayasa Perangkat Lunak, Universitas Bumigora, Mataram, Indonesia  
Email: `[email1@universitasbumigora.ac.id]`, `[email2@...]`, `[email3@...]`

> **Catatan sebelum submit:**
> - Target jurnal rekomendasi (Gratis / No APC, SINTA 4): **JIKSI** (`https://journal.untar.ac.id/index.php/jiksi`) atau **PETIR** (`https://jurnal.itpln.ac.id/petir`). Format ulang ke template `.docx` resmi jurnal target sebelum upload.
> - Isi bagian nama/email penulis serta spesifikasi laptop/jaringan penguji sesuai perangkat yang digunakan.

---

## Abstrak
Website **GiliSekotong** (`https://gilisekotong.com`) merupakan platform layanan informasi dan pemesanan sewa perahu wisata untuk perjalanan 3 Gili di kawasan Sekotong, Lombok. Seiring meningkatnya kebutuhan informasi wisata secara daring, stabilitas dan kecepatan respons situs saat diakses banyak pengunjung secara bersamaan menjadi indikator penting kualitas perangkat lunak. Penelitian ini bertujuan mengevaluasi performa situs `gilisekotong.com` menggunakan metode *Load Testing* secara bertahap pada skenario 10, 25, dan 50 *virtual users* (VU) terhadap delapan halaman publik (total 2.040 permintaan HTTP GET). Parameter yang diamati meliputi *response time* (rata-rata, minimum, maksimum, persentil ke-90, dan persentil ke-95), *throughput*, dan *error rate*. Hasil pengujian menunjukkan tingkat keandalan sangat tinggi dengan *error rate* sebesar **0,00%** di seluruh skenario. Namun, rata-rata *response time* meningkat tajam seiring bertambahnya beban, yaitu **1.250,03 ms** (10 VU), **2.825,12 ms** (25 VU), dan **5.756,68 ms** (50 VU), dengan nilai P95 masing-masing **2.660,88 ms**, **5.248,72 ms**, dan **9.191,26 ms**. Sementara itu, *throughput* mulai melandai dari **3,77 req/s** (10 VU) ke **5,46 req/s** (25 VU) hingga **6,28 req/s** (50 VU), yang mengindikasikan gejala saturasi antrean server. Endpoint `/kondisi-laut-cuaca` teridentifikasi sebagai halaman terberat (**160,24 KB**) dan terlambat (**7.644,39 ms** rata-rata pada 50 VU). Temuan ini menjadi dasar rekomendasi optimasi *caching*, kompresi payload, dan peningkatan kapasitas server bagi pengelola situs.

**Kata Kunci**: *Load Testing*, *Performance Testing*, *Response Time*, *Throughput*, *Error Rate*, GiliSekotong.

---

## Abstract
*The GiliSekotong website (`https://gilisekotong.com`) is a digital information and boat rental service platform for 3 Gili trips in Sekotong, Lombok. As online tourism inquiries grow, system stability and response speed under concurrent user access become crucial indicators of software quality. This study evaluates the performance of `gilisekotong.com` using staged Load Testing across 10, 25, and 50 virtual users (VUs) targeting eight public read-only endpoints (2,040 HTTP GET requests in total). Measured metrics include response time (average, minimum, maximum, 90th, and 95th percentiles), throughput, and error rate. Results show high availability with a **0.00%** error rate across all scenarios. However, average response time increases substantially under higher concurrency—from **1,250.03 ms** (10 VUs) to **2,825.12 ms** (25 VUs) and **5,756.68 ms** (50 VUs)—with P95 reaching **2,660.88 ms**, **5,248.72 ms**, and **9,191.26 ms**, respectively. Throughput exhibits diminishing returns from **3.77 req/s** (10 VUs) to **5.46 req/s** (25 VUs) and **6.28 req/s** (50 VUs), indicating emerging server queueing saturation. The `/kondisi-laut-cuaca` endpoint is consistently the heaviest (**160.24 KB**) and slowest (**7,644.39 ms** average at 50 VUs). These findings provide an empirical baseline and optimization recommendations focusing on caching, payload reduction, and server scaling.*

**Keywords**: *Load Testing*, *Performance Testing*, *Response Time*, *Throughput*, *Error Rate*, GiliSekotong.

---

## 1. PENDAHULUAN
Pemanfaatan website sebagai media promosi dan pemesanan layanan pariwisata menuntut keandalan sistem yang tinggi, terutama ketika calon wisatawan mengakses halaman informasi armada, destinasi, dan kondisi cuaca secara bersamaan. Penurunan performa situs seperti lambatnya waktu muat (*response time*) atau kegagalan permintaan (*error*) berpotensi menurunkan kepuasan pengguna dan menghambat peluang transaksi.

Situs **GiliSekotong** (`https://gilisekotong.com`) menyediakan informasi layanan *Sewa Perahu Trip 3 Gili Sekotong, Lombok* yang mencakup daftar perahu, detail armada, destinasi wisata, cara pemesanan, informasi kondisi laut dan cuaca, profil, serta kontak. Berdasarkan karakteristik operasional tersebut, diperlukan evaluasi kualitas perangkat lunak dari sisi efisiensi kinerja (*performance efficiency*).

Penelitian ini menerapkan metode **Load Testing** untuk mengukur perilaku situs pada beban pengguna normal hingga ramai secara bertahap (10, 25, dan 50 *virtual users*). Berbeda dengan *Stress Testing* yang mendorong sistem hingga titik kegagalan (*breaking point*), *Load Testing* dipilih agar relevan dengan kebutuhan operasional layanan *live* serta aman dilakukan atas izin pengelola situs.

---

## 2. TINJAUAN PUSTAKA
Pengujian kinerja (*performance testing*) merupakan proses evaluasi stabilitas, kecepatan, dan skalabilitas aplikasi di bawah beban kerja tertentu [1]. Salah satu pendekatan utamanya adalah **Load Testing**, yaitu pengujian untuk menilai bagaimana sistem merespons jumlah pengguna bersamaan pada rentang beban operasional yang diharapkan [2].

Setiawan dan Enda [2] melakukan pengujian *load testing* pada website akademik menggunakan Apache JMeter dengan parameter *load time*, *latency*, *throughput*, *error rate*, dan *response time*, serta menunjukkan bahwa perbandingan skenario bertahap membantu memetakan kapasitas layanan server. Hamidah dkk. [1] juga menegaskan bahwa parameter *response time*, *throughput*, dan tingkat kegagalan permintaan (*error rate*) merupakan indikator utama dalam menilai stabilitas layanan berbasis web.

---

## 3. METODE PENELITIAN
Penelitian ini menggunakan pendekatan eksperimen kuantitatif dengan tahapan sebagai berikut:

1. **Observasi & Identifikasi Endpoint Publik**  
   Objek pengujian adalah website `https://gilisekotong.com` (dilakukan atas izin pemilik sistem). Pengujian dibatasi hanya pada request baca (`GET`) terhadap 8 halaman publik (tidak menyentuh halaman autentikasi `/masuk` maupun `/pesanan`):
   - `/` (Beranda)
   - `/perahu` (Daftar Perahu)
   - `/perahu/bintang-tawun` (Detail Perahu)
   - `/destinasi` (Destinasi Wisata)
   - `/cara-pesan` (Cara Pemesanan)
   - `/kondisi-laut-cuaca` (Kondisi Laut & Cuaca)
   - `/tentang-kami` (Tentang Kami)
   - `/kontak` (Kontak)

2. **Perancangan Skenario Pengujian**  
   Pengujian diawali dengan *smoke test* (1 VU, 8 request) untuk memvalidasi konektivitas seluruh endpoint, dilanjutkan dengan tiga skenario *Load Testing* bertahap menggunakan *think time* acak 0,5–1,5 detik antar halaman:

   | Skenario | Jumlah VU | Ramp-up | Iterasi/Loop | Total Request (GET) |
   | :--- | :---: | :---: | :---: | :---: |
   | *Smoke Test* (Validasi) | 1 VU | 0 detik | 1 | 8 |
   | Skenario 1 (Beban Ringan) | 10 VU | 10 detik | 3 | 240 |
   | Skenario 2 (Beban Normal–Ramai) | 25 VU | 20 detik | 3 | 600 |
   | Skenario 3 (Beban Puncak Wajar) | 50 VU | 30 detik | 3 | 1.200 |

3. **Lingkungan Pengujian**
   - Tanggal pengujian: **25 Desember 2026** (sekitar pukul 18.32–18.39 WITA)
   - Server/Proxy target: `DNSCloud` (`https://gilisekotong.com`, HTTPS)
   - Tool pengujian: `run_load_test.py` (Python 3.12 *standard library*, `ThreadPoolExecutor` + `urllib.request`; rencana uji ekuivalen tersedia dalam format Grafana k6 `load_test.js` dan Apache JMeter `gilisekotong_load_test.jmx`)
   - Perangkat & jaringan penguji: `[ISI: spesifikasi CPU, RAM, OS, dan ISP/kecepatan internet]`

4. **Parameter & Ambang Evaluasi**
   - **Response Time** (*Avg, Min, Max, p90, p95*) — target baik: `p95 < 2.000 ms`
   - **Throughput** (*req/s*) — semakin tinggi/stabil menunjukkan kapasitas layanan yang baik
   - **Error Rate** (`%`) — target baik: `< 1%`

---

## 4. HASIL DAN PEMBAHASAN

### 4.1 Rekapitulasi Hasil Pengujian per Skenario
Seluruh permintaan pada tahap validasi dan ketiga skenario utama berhasil memperoleh respons HTTP 200 tanpa kegagalan. Ringkasan hasil pengujian disajikan pada Tabel 1.

| Skenario | Total Req | Sukses | Gagal | Error Rate (%) | Durasi Uji (s) | Throughput (req/s) | Avg (ms) | Min (ms) | Max (ms) | P90 (ms) | P95 (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| *Smoke* (1 VU) | 8 | 8 | 0 | 0,00 | 18,54 | 0,43 | 2.067,35 | 821,72 | 4.649,42 | 4.514,37 | 4.581,89 |
| **10 VU** | 240 | 240 | 0 | **0,00** | 63,72 | **3,77** | **1.250,03** | 492,73 | 5.748,50 | 2.198,01 | **2.660,88** |
| **25 VU** | 600 | 600 | 0 | **0,00** | 109,86 | **5,46** | **2.825,12** | 517,66 | 9.367,84 | 4.548,60 | **5.248,72** |
| **50 VU** | 1.200 | 1.200 | 0 | **0,00** | 190,99 | **6,28** | **5.756,68** | 527,13 | 15.731,97 | 8.029,54 | **9.191,26** |

*(Sumber: data mentah tersimpan pada `load-testing/hasil_10vu.csv`, `hasil_25vu.csv`, dan `hasil_50vu.csv`)*

![Gambar 1. Response Time dan Throughput terhadap Jumlah Virtual Users](gambar/gambar_1_response_time_throughput.svg)  
*Gambar 1. Perbandingan Response Time (Avg & P95) dan tren saturasi Throughput terhadap kenaikan jumlah Virtual Users.*

### 4.2 Analisis Per Endpoint
Perbandingan rata-rata *response time*, persentil ke-95 (P95), ukuran rata-rata respons, dan *error rate* untuk setiap endpoint publik ditampilkan pada Tabel 2.

| Endpoint | Ukuran (KB) | Avg 10 VU (ms) | P95 10 VU (ms) | Avg 25 VU (ms) | P95 25 VU (ms) | Avg 50 VU (ms) | P95 50 VU (ms) | Error (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `/` | 52,67 | 1.126,33 | 1.808,81 | 2.750,65 | 5.038,96 | 5.727,90 | 8.441,47 | 0,00 |
| `/perahu` | 23,05 | 939,71 | 1.769,71 | 2.599,61 | 4.588,67 | 5.453,88 | 7.577,11 | 0,00 |
| `/perahu/bintang-tawun` | 48,90 | 1.139,53 | 2.038,53 | 2.866,71 | 5.512,83 | 5.919,46 | 7.999,22 | 0,00 |
| `/destinasi` | 27,50 | 1.256,13 | 2.594,82 | 2.724,67 | 4.434,31 | 5.627,91 | 8.488,09 | 0,00 |
| `/cara-pesan` | 22,62 | 1.175,17 | 2.278,07 | 2.422,48 | 4.648,57 | 5.373,34 | 8.772,81 | 0,00 |
| **`/kondisi-laut-cuaca`** | **160,24** | **2.173,83** | **3.971,80** | **3.947,60** | **7.234,88** | **7.644,39** | **10.078,12** | 0,00 |
| `/tentang-kami` | 26,05 | 1.097,84 | 2.129,59 | 2.598,94 | 4.136,21 | 5.126,63 | 7.269,41 | 0,00 |
| `/kontak` | 26,24 | 1.091,71 | 2.348,08 | 2.690,30 | 4.749,62 | 5.179,95 | 7.916,52 | 0,00 |

![Gambar 2. Perbandingan Rata-rata Response Time per Endpoint](gambar/gambar_2_endpoint_comparison.svg)  
*Gambar 2. Perbandingan rata-rata Response Time per endpoint pada skenario 10, 25, dan 50 VU.*

![Gambar 3. Ukuran Payload vs Rata-rata Response Time pada 50 VU](gambar/gambar_3_payload_vs_latency.svg)  
*Gambar 3. Hubungan ukuran rata-rata respons HTML (KB) terhadap Response Time pada skenario 50 VU.*

### 4.3 Pembahasan
Berdasarkan hasil pada Tabel 1 dan Tabel 2, dapat dianalisis beberapa temuan utama:

1. **Stabilitas & Reliabilitas Tinggi (*Error Rate* 0,00%)**  
   Dari total **2.040 request** pada skenario 10, 25, dan 50 VU, tidak ditemukan satu pun kegagalan (*timeout*, HTTP 429, maupun 5xx). Hal ini menunjukkan server `gilisekotong.com` mampu mempertahankan ketersediaan layanan (*availability*) dengan baik hingga 50 pengguna bersamaan.

2. **Degradasi *Response Time* dan Gejala Saturasi *Throughput***  
   - Saat beban naik **2,5×** (10 VU → 25 VU), rata-rata *response time* meningkat **2,26×** (dari `1.250,03 ms` menjadi `2.825,12 ms`), sedangkan *throughput* naik **1,45×** (`3,77 → 5,46 req/s`).
   - Saat beban kembali naik **2×** (25 VU → 50 VU), rata-rata *response time* naik **2,04×** (`2.825,12 → 5.756,68 ms`), namun *throughput* hanya bertambah **1,15×** (`5,46 → 6,28 req/s`).  
   Pola melandainya *throughput* disertai lonjakan *response time* yang hampir linear dengan jumlah pengguna menunjukkan server mulai mendekati **titik saturasi kapasitas (±6,3 req/s)**, sehingga permintaan tambahan mengalami antrean (*queueing delay*). Nilai **P95** pada ketiga skenario (`2.660,88 ms`, `5.248,72 ms`, dan `9.191,26 ms`) seluruhnya melampaui ambang batas target ideal `2.000 ms`.

3. **Identifikasi *Bottleneck* Utama: Endpoint `/kondisi-laut-cuaca`**  
   Halaman `/kondisi-laut-cuaca` secara konsisten memiliki waktu respons terlambat dan ukuran *payload* terbesar (**160,24 KB**, sekitar 3–7× lebih besar dibandingkan halaman lain yang berkisar `22,62–52,67 KB`). Pada skenario 50 VU, rata-rata waktu respons halaman ini mencapai **`7.644,39 ms`** dengan P95 **`10.078,12 ms`** (>10 detik). Hal ini mengindikasikan adanya beban pemrosesan data atau penyisipan konten/payload HTML yang besar pada halaman tersebut.

4. **Rekomendasi Optimasi**  
   - **Caching halaman & data cuaca**: terapkan *page caching* atau *cache* berkala (misal TTL 5–15 menit) untuk `/kondisi-laut-cuaca` dan halaman informasi statis (`/tentang-kami`, `/cara-pesan`, `/destinasi`, `/kontak`).
   - **Kompresi & optimasi payload**: aktifkan kompresi Brotli/Gzip pada server/CDN (`DNSCloud`) dan kurangi beban HTML/skrip *inline* terutama di `/kondisi-laut-cuaca`.
   - **Peningkatan kapasitas *worker* / *scaling***: apabila situs diproyeksikan menerima lebih dari 50 pengunjung bersamaan pada musim liburan, pertimbangkan penambahan *worker process*, *opcode/object cache*, atau peningkatan spesifikasi server.

---

## 5. KESIMPULAN
Berdasarkan pengujian *Load Testing* terhadap situs `https://gilisekotong.com` pada skenario 10, 25, dan 50 *virtual users* (total 2.040 permintaan GET terhadap 8 halaman publik), diperoleh kesimpulan:
1. Situs memiliki **ketersediaan yang sangat baik** dengan *error rate* **0,00%** di seluruh skenario pengujian.
2. Dari sisi kecepatan respons, performa mengalami **degradasi signifikan seiring kenaikan beban** (*avg response time* `1.250,03 ms` → `2.825,12 ms` → `5.756,68 ms`), dan *throughput* mulai jenuh di kisaran **`6,28 req/s`** pada 50 VU. Nilai P95 pada seluruh skenario melampaui ambang batas ideal `2.000 ms`.
3. Endpoint **`/kondisi-laut-cuaca`** merupakan *bottleneck* utama dengan ukuran rata-rata **`160,24 KB`** dan *response time* P95 mencapai **`10.078,12 ms`** pada 50 VU.

Optimasi prioritas yang direkomendasikan adalah penerapan *caching* berkala pada halaman informasi dan cuaca, pengurangan ukuran *payload*, serta peningkatan kapasitas *concurrency* server menjelang periode trafik wisata tinggi.

---

## DAFTAR PUSTAKA
[1] I. Hamidah, I. Haromain, dan I. M. Drehem, "Evaluasi Pengujian Kinerja Menggunakan JMeter untuk Menunjang Stabilitas Aplikasi Layanan Perbankan pada PT Bank Rakyat Indonesia Tbk," *Journal of Digital Business and Technology Innovation (DBESTI)*, vol. 2, no. 1, hlm. 114–126, 2025.  
[2] H. Setiawan dan D. Enda, "Pengujian Load Testing Website Jurusan Teknik Informatika Politeknik Negeri Bengkalis," *JEKIN (Jurnal Teknik Informatika)*, vol. 5, no. 1, hlm. 1–13, 2024, doi: `10.58794/jekin.v5i1.820`.  
[3] `[Tambahkan referensi tambahan dari folder Pertemuan ke 8 atau Google Scholar sesuai ketentuan minimal pustaka jurnal target]`.
