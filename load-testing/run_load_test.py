#!/usr/bin/env python3
"""
Zero-dependency Load & Smoke Testing Runner untuk https://gilisekotong.com
Menggunakan Python standard library (urllib + ThreadPoolExecutor).

Contoh pemakaian (setelah mendapat izin pemilik website):
  # Smoke test aman (1 VU, 1 kali per halaman)
  python run_load_test.py --smoke

  # Skenario Load Testing bertahap (10, 25, 50 VU)
  python run_load_test.py --vus 10 --loops 3 --ramp-up 10 --output hasil_10vu
  python run_load_test.py --vus 25 --loops 3 --ramp-up 20 --output hasil_25vu
  python run_load_test.py --vus 50 --loops 3 --ramp-up 30 --output hasil_50vu
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import statistics
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List

BASE_URL = "https://gilisekotong.com"
PUBLIC_ROUTES = [
    "/",
    "/perahu",
    "/perahu/bintang-tawun",
    "/destinasi",
    "/cara-pesan",
    "/kondisi-laut-cuaca",
    "/tentang-kami",
    "/kontak",
]
USER_AGENT = "UBG-RPL-LoadTest-Academic/1.0 (GiliSekotong QA Research)"


def percentile(values: List[float], pct: float) -> float:
    if not values:
        return 0.0
    sorted_vals = sorted(values)
    k = (len(sorted_vals) - 1) * (pct / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_vals[int(k)]
    return sorted_vals[f] * (c - k) + sorted_vals[c] * (k - f)


def fetch_route(route: str, timeout: float) -> Dict[str, object]:
    url = f"{BASE_URL}{route}"
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": USER_AGENT})
    start_ts = time.time()
    t0 = time.perf_counter()
    status = 0
    error = ""
    size_bytes = 0
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read()
            status = resp.getcode() or 0
            size_bytes = len(body)
    except urllib.error.HTTPError as exc:
        status = exc.code
        error = f"HTTP {exc.code}"
    except Exception as exc:  # noqa: BLE001
        error = str(exc)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    ok = (200 <= status < 400) and not error
    return {
        "timestamp": round(start_ts, 3),
        "route": route,
        "status": status,
        "ok": ok,
        "elapsed_ms": round(elapsed_ms, 2),
        "size_bytes": size_bytes,
        "error": error,
    }


def run_virtual_user(
    vu_id: int,
    start_delay: float,
    loops: int,
    timeout: float,
    think_min: float,
    think_max: float,
) -> List[Dict[str, object]]:
    if start_delay > 0:
        time.sleep(start_delay)
    results: List[Dict[str, object]] = []
    for loop_idx in range(1, loops + 1):
        for route in PUBLIC_ROUTES:
            rec = fetch_route(route, timeout)
            rec["vu"] = vu_id
            rec["loop"] = loop_idx
            results.append(rec)
            if think_max > 0:
                time.sleep(random.uniform(think_min, think_max))
    return results


def summarize(records: List[Dict[str, object]], wall_seconds: float) -> Dict[str, object]:
    durations = [float(r["elapsed_ms"]) for r in records]
    ok_count = sum(1 for r in records if r["ok"])
    total = len(records)
    err_count = total - ok_count
    err_rate = (err_count / total * 100.0) if total else 0.0
    throughput = (total / wall_seconds) if wall_seconds > 0 else 0.0

    by_route: Dict[str, Dict[str, object]] = {}
    for route in PUBLIC_ROUTES:
        r_recs = [r for r in records if r["route"] == route]
        if not r_recs:
            continue
        r_durs = [float(r["elapsed_ms"]) for r in r_recs]
        r_err = sum(1 for r in r_recs if not r["ok"])
        by_route[route] = {
            "samples": len(r_recs),
            "avg_ms": round(statistics.mean(r_durs), 2),
            "min_ms": round(min(r_durs), 2),
            "max_ms": round(max(r_durs), 2),
            "p95_ms": round(percentile(r_durs, 95), 2),
            "avg_kb": round(statistics.mean([int(r["size_bytes"]) for r in r_recs]) / 1024.0, 2),
            "error_rate_pct": round(r_err / len(r_recs) * 100.0, 2),
        }

    return {
        "base_url": BASE_URL,
        "total_requests": total,
        "success_requests": ok_count,
        "failed_requests": err_count,
        "error_rate_pct": round(err_rate, 2),
        "wall_seconds": round(wall_seconds, 2),
        "throughput_rps": round(throughput, 2),
        "avg_ms": round(statistics.mean(durations), 2) if durations else 0.0,
        "min_ms": round(min(durations), 2) if durations else 0.0,
        "max_ms": round(max(durations), 2) if durations else 0.0,
        "p90_ms": round(percentile(durations, 90), 2),
        "p95_ms": round(percentile(durations, 95), 2),
        "by_route": by_route,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Load Testing Runner untuk GiliSekotong.com")
    parser.add_argument("--smoke", action="store_true", help="Jalankan smoke test ringan (1 VU, 1 loop)")
    parser.add_argument("--vus", type=int, default=10, help="Jumlah Virtual Users (default: 10)")
    parser.add_argument("--loops", type=int, default=3, help="Jumlah iterasi per VU (default: 3)")
    parser.add_argument("--ramp-up", type=float, default=10.0, help="Durasi ramp-up dalam detik (default: 10)")
    parser.add_argument("--timeout", type=float, default=15.0, help="Timeout per request dalam detik")
    parser.add_argument("--think-min", type=float, default=0.5, help="Think time minimum (detik)")
    parser.add_argument("--think-max", type=float, default=1.5, help="Think time maksimum (detik)")
    parser.add_argument("--output", type=str, default="hasil_uji", help="Prefix nama file output (.csv dan .json)")
    args = parser.parse_args()

    if args.smoke:
        vus, loops, ramp_up, think_min, think_max = 1, 1, 0.0, 0.2, 0.3
    else:
        vus, loops, ramp_up, think_min, think_max = (
            args.vus,
            args.loops,
            args.ramp_up,
            args.think_min,
            args.think_max,
        )

    print(f"Target   : {BASE_URL}")
    print(f"Mode     : {'SMOKE' if args.smoke else 'LOAD'} | VU={vus} | Loops={loops} | Ramp-up={ramp_up}s")
    print(f"Total req: {vus * loops * len(PUBLIC_ROUTES)} request GET (halaman publik)")

    all_records: List[Dict[str, object]] = []
    t_start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=vus) as executor:
        futures = []
        for i in range(vus):
            delay = (ramp_up / vus) * i if vus > 1 else 0.0
            futures.append(
                executor.submit(run_virtual_user, i + 1, delay, loops, args.timeout, think_min, think_max)
            )
        for fut in as_completed(futures):
            all_records.extend(fut.result())
    wall_seconds = time.perf_counter() - t_start

    summary = summarize(all_records, wall_seconds)
    out_dir = Path(__file__).parent
    csv_path = out_dir / f"{args.output}.csv"
    json_path = out_dir / f"{args.output}_summary.json"

    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["timestamp", "vu", "loop", "route", "status", "ok", "elapsed_ms", "size_bytes", "error"],
        )
        writer.writeheader()
        writer.writerows(all_records)

    json_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n=== RINGKASAN HASIL ===")
    print(f"Total Request : {summary['total_requests']}")
    print(f"Sukses / Gagal: {summary['success_requests']} / {summary['failed_requests']} (Error: {summary['error_rate_pct']}%)")
    print(f"Durasi Total  : {summary['wall_seconds']} s")
    print(f"Throughput    : {summary['throughput_rps']} req/s")
    print(f"Response Time : avg={summary['avg_ms']} ms | min={summary['min_ms']} ms | max={summary['max_ms']} ms | p90={summary['p90_ms']} ms | p95={summary['p95_ms']} ms")
    print("\nPer Endpoint:")
    print(f"{'Endpoint':<26} {'Samples':>7} {'Avg(ms)':>9} {'P95(ms)':>9} {'Err(%)':>7} {'Size(KB)':>9}")
    for route, stats in summary["by_route"].items():
        print(
            f"{route:<26} {stats['samples']:>7} {stats['avg_ms']:>9.2f} "
            f"{stats['p95_ms']:>9.2f} {stats['error_rate_pct']:>7.2f} {stats['avg_kb']:>9.2f}"
        )
    print(f"\nSaved CSV : {csv_path}")
    print(f"Saved JSON: {json_path}")


if __name__ == "__main__":
    main()
