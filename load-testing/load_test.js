import http from 'k6/http';
import { check, sleep, group } from 'k6';

/**
 * Load Testing Script - https://gilisekotong.com
 * Mode: Load Testing (bertahap: 10 -> 25 -> 50 Virtual Users)
 *
 * Cara menjalankan (setelah mendapat izin pemilik website):
 *   k6 run load_test.js
 *
 * Untuk export hasil ke JSON/CSV:
 *   k6 run --out json=hasil_k6.json load_test.js
 *   k6 run --out csv=hasil_k6.csv load_test.js
 *
 * Untuk uji smoke cepat (1 VU, 1 iterasi):
 *   k6 run --vus 1 --iterations 1 load_test.js
 */

export const options = {
  stages: [
    // Skenario 1: Beban ringan (10 VU)
    { duration: '15s', target: 10 },
    { duration: '45s', target: 10 },

    // Skenario 2: Beban normal-ramai (25 VU)
    { duration: '20s', target: 25 },
    { duration: '60s', target: 25 },

    // Skenario 3: Beban puncak wajar (50 VU)
    { duration: '30s', target: 50 },
    { duration: '60s', target: 50 },

    // Ramp-down
    { duration: '15s', target: 0 },
  ],
  thresholds: {
    http_req_failed: ['rate<0.01'],       // Error rate < 1%
    http_req_duration: ['p(95)<2000'],    // 95% request < 2 detik
  },
  userAgent: 'UBG-RPL-LoadTest-Academic/1.0 (GiliSekotong QA Research)',
};

const BASE_URL = 'https://gilisekotong.com';

// Hanya halaman publik read-only (GET). Tidak menyentuh /masuk atau /pesanan.
const PUBLIC_ROUTES = [
  '/',
  '/perahu',
  '/perahu/bintang-tawun',
  '/destinasi',
  '/cara-pesan',
  '/kondisi-laut-cuaca',
  '/tentang-kami',
  '/kontak',
];

export default function () {
  group('Alur Kunjungan Publik GiliSekotong', () => {
    for (const route of PUBLIC_ROUTES) {
      const res = http.get(`${BASE_URL}${route}`, {
        tags: { endpoint: route },
        timeout: '15s',
      });

      check(res, {
        [`${route} status 200`]: (r) => r.status === 200,
        [`${route} body non-empty`]: (r) => r.body && r.body.length > 0,
        [`${route} duration < 3000ms`]: (r) => r.timings.duration < 3000,
      });

      // Think time realistis pengguna (1-2 detik)
      sleep(Math.random() * 1 + 1);
    }
  });
}
