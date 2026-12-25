#!/usr/bin/env python3
"""
Generator grafik SVG publication-ready dari hasil Load Testing JSON.
Zero external dependencies (Python standard library saja).
"""

from __future__ import annotations

import json
from pathlib import Path

BASE_DIR = Path(__file__).parent
OUT_DIR = BASE_DIR.parent / "draft-artikel" / "gambar"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_summary(name: str) -> dict:
    return json.loads((BASE_DIR / name).read_text(encoding="utf-8"))


def svg_header(width: int, height: int) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" '
        f'font-family="Segoe UI, Arial, Helvetica, sans-serif">'
        f'<rect width="100%" height="100%" fill="#ffffff"/>'
    )


def make_chart_1(s10: dict, s25: dict, s50: dict) -> str:
    w, h = 920, 400
    parts = [svg_header(w, h)]
    parts.append(
        '<text x="460" y="30" text-anchor="middle" font-size="16" font-weight="700" fill="#1e293b">'
        'Response Time dan Throughput terhadap Jumlah Virtual Users (VU)</text>'
    )

    vus = [10, 25, 50]
    avgs = [s10["avg_ms"], s25["avg_ms"], s50["avg_ms"]]
    p95s = [s10["p95_ms"], s25["p95_ms"], s50["p95_ms"]]
    rpss = [s10["throughput_rps"], s25["throughput_rps"], s50["throughput_rps"]]

    # Panel kiri: Response Time (Avg & P95)
    lx0, ly0, pw, ph = 72, 62, 360, 265
    y_max = 10000
    parts.append(
        f'<text x="{lx0 + pw/2}" y="52" text-anchor="middle" font-size="13" font-weight="600" fill="#334155">'
        'A. Response Time (ms)</text>'
    )
    for tick in range(0, y_max + 1, 2000):
        y = ly0 + ph - (tick / y_max) * ph
        parts.append(f'<line x1="{lx0}" y1="{y:.1f}" x2="{lx0+pw}" y2="{y:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{lx0-8}" y="{y+4:.1f}" text-anchor="end" font-size="11" fill="#64748b">{tick:,}</text>')

    # Ambang target P95 = 2000 ms
    y_thr = ly0 + ph - (2000 / y_max) * ph
    parts.append(
        f'<line x1="{lx0}" y1="{y_thr:.1f}" x2="{lx0+pw}" y2="{y_thr:.1f}" '
        'stroke="#dc2626" stroke-width="1.5" stroke-dasharray="6,4"/>'
    )
    parts.append(
        f'<text x="{lx0+pw-4}" y="{y_thr-6:.1f}" text-anchor="end" font-size="10" fill="#dc2626" font-weight="600">'
        'Target P95 &lt; 2.000 ms</text>'
    )

    parts.append(f'<line x1="{lx0}" y1="{ly0}" x2="{lx0}" y2="{ly0+ph}" stroke="#475569" stroke-width="1.2"/>')
    parts.append(f'<line x1="{lx0}" y1="{ly0+ph}" x2="{lx0+pw}" y2="{ly0+ph}" stroke="#475569" stroke-width="1.2"/>')

    xs = [lx0 + 60, lx0 + 180, lx0 + 300]
    bw = 36
    for i, vu in enumerate(vus):
        h_avg = (avgs[i] / y_max) * ph
        h_p95 = (p95s[i] / y_max) * ph
        x_avg = xs[i] - bw - 2
        x_p95 = xs[i] + 2
        parts.append(
            f'<rect x="{x_avg}" y="{ly0+ph-h_avg:.1f}" width="{bw}" height="{h_avg:.1f}" rx="3" fill="#2563eb"/>'
        )
        parts.append(
            f'<text x="{x_avg+bw/2}" y="{ly0+ph-h_avg-5:.1f}" text-anchor="middle" font-size="10" fill="#1e3a8a" font-weight="600">'
            f'{avgs[i]:,.0f}</text>'
        )
        parts.append(
            f'<rect x="{x_p95}" y="{ly0+ph-h_p95:.1f}" width="{bw}" height="{h_p95:.1f}" rx="3" fill="#f59e0b"/>'
        )
        parts.append(
            f'<text x="{x_p95+bw/2}" y="{ly0+ph-h_p95-5:.1f}" text-anchor="middle" font-size="10" fill="#92400e" font-weight="600">'
            f'{p95s[i]:,.0f}</text>'
        )
        parts.append(f'<text x="{xs[i]}" y="{ly0+ph+18}" text-anchor="middle" font-size="11" fill="#334155" font-weight="600">{vu} VU</text>')

    # Legend panel kiri
    parts.append(f'<rect x="{lx0+90}" y="{ly0+ph+38}" width="12" height="12" rx="2" fill="#2563eb"/>')
    parts.append(f'<text x="{lx0+108}" y="{ly0+ph+48}" font-size="11" fill="#334155">Avg (ms)</text>')
    parts.append(f'<rect x="{lx0+190}" y="{ly0+ph+38}" width="12" height="12" rx="2" fill="#f59e0b"/>')
    parts.append(f'<text x="{lx0+208}" y="{ly0+ph+48}" font-size="11" fill="#334155">P95 (ms)</text>')

    # Panel kanan: Throughput (req/s)
    rx0 = 515
    ry_max = 8.0
    parts.append(
        f'<text x="{rx0 + pw/2}" y="52" text-anchor="middle" font-size="13" font-weight="600" fill="#334155">'
        'B. Throughput (req/s) &amp; Tren Saturasi</text>'
    )
    for tick in [0, 2, 4, 6, 8]:
        y = ly0 + ph - (tick / ry_max) * ph
        parts.append(f'<line x1="{rx0}" y1="{y:.1f}" x2="{rx0+pw}" y2="{y:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{rx0-8}" y="{y+4:.1f}" text-anchor="end" font-size="11" fill="#64748b">{tick:.0f}</text>')

    parts.append(f'<line x1="{rx0}" y1="{ly0}" x2="{rx0}" y2="{ly0+ph}" stroke="#475569" stroke-width="1.2"/>')
    parts.append(f'<line x1="{rx0}" y1="{ly0+ph}" x2="{rx0+pw}" y2="{ly0+ph}" stroke="#475569" stroke-width="1.2"/>')

    rxs = [rx0 + 60, rx0 + 180, rx0 + 300]
    pts = []
    for i, rps in enumerate(rpss):
        y = ly0 + ph - (rps / ry_max) * ph
        pts.append(f"{rxs[i]:.1f},{y:.1f}")
    parts.append(
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="#0d9488" stroke-width="3" stroke-linecap="round"/>'
    )
    for i, rps in enumerate(rpss):
        y = ly0 + ph - (rps / ry_max) * ph
        parts.append(f'<circle cx="{rxs[i]:.1f}" cy="{y:.1f}" r="6" fill="#0d9488" stroke="#ffffff" stroke-width="2"/>')
        parts.append(
            f'<text x="{rxs[i]:.1f}" y="{y-12:.1f}" text-anchor="middle" font-size="11" font-weight="700" fill="#115e59">'
            f'{rps:.2f} req/s</text>'
        )
        parts.append(f'<text x="{rxs[i]}" y="{ly0+ph+18}" text-anchor="middle" font-size="11" fill="#334155" font-weight="600">{vus[i]} VU</text>')

    parts.append(
        f'<text x="{rx0 + pw/2}" y="{ly0+ph+48}" text-anchor="middle" font-size="11" fill="#64748b">'
        'Error Rate: 0,00% pada seluruh skenario (2.040 request)</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def make_chart_2(s10: dict, s25: dict, s50: dict) -> str:
    routes = list(s50["by_route"].keys())
    w, h = 920, 470
    parts = [svg_header(w, h)]
    parts.append(
        '<text x="460" y="30" text-anchor="middle" font-size="16" font-weight="700" fill="#1e293b">'
        'Perbandingan Rata-rata Response Time per Endpoint (10, 25, dan 50 VU)</text>'
    )

    x0, y0, pw, ph = 185, 62, 680, 345
    x_max = 9000
    for tick in range(0, x_max + 1, 1500):
        x = x0 + (tick / x_max) * pw
        parts.append(f'<line x1="{x:.1f}" y1="{y0}" x2="{x:.1f}" y2="{y0+ph}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{x:.1f}" y="{y0+ph+18}" text-anchor="middle" font-size="11" fill="#64748b">{tick:,} ms</text>')

    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0+ph}" stroke="#475569" stroke-width="1.2"/>')
    row_h = ph / len(routes)
    bh = 10

    for idx, route in enumerate(routes):
        cy = y0 + idx * row_h + row_h / 2
        is_slow = route == "/kondisi-laut-cuaca"
        label_color = "#b91c1c" if is_slow else "#1e293b"
        label_weight = "700" if is_slow else "500"
        parts.append(
            f'<text x="{x0-10}" y="{cy+4:.1f}" text-anchor="end" font-size="11" '
            f'fill="{label_color}" font-weight="{label_weight}">{route}</text>'
        )

        vals = [
            (s10["by_route"][route]["avg_ms"], "#3b82f6", -bh - 1),
            (s25["by_route"][route]["avg_ms"], "#f59e0b", 0),
            (s50["by_route"][route]["avg_ms"], "#ef4444" if is_slow else "#0f766e", bh + 1),
        ]
        for val, color, dy in vals:
            bw_len = (val / x_max) * pw
            y_bar = cy + dy - bh / 2
            parts.append(
                f'<rect x="{x0}" y="{y_bar:.1f}" width="{bw_len:.1f}" height="{bh}" rx="2" fill="{color}"/>'
            )
            if dy == bh + 1:
                parts.append(
                    f'<text x="{x0+bw_len+6:.1f}" y="{y_bar+8.5:.1f}" font-size="10" fill="{color}" font-weight="600">'
                    f'{val:,.0f} ms</text>'
                )

    ly = y0 + ph + 44
    legend = [("10 VU", "#3b82f6"), ("25 VU", "#f59e0b"), ("50 VU", "#0f766e"), ("50 VU (Bottleneck)", "#ef4444")]
    lx = 260
    for text, color in legend:
        parts.append(f'<rect x="{lx}" y="{ly-10}" width="12" height="12" rx="2" fill="{color}"/>')
        parts.append(f'<text x="{lx+18}" y="{ly}" font-size="11" fill="#334155">{text}</text>')
        lx += 110 if "Bottleneck" not in text else 150

    parts.append("</svg>")
    return "\n".join(parts)


def make_chart_3(s50: dict) -> str:
    routes = list(s50["by_route"].keys())
    w, h = 920, 400
    parts = [svg_header(w, h)]
    parts.append(
        '<text x="460" y="30" text-anchor="middle" font-size="16" font-weight="700" fill="#1e293b">'
        'Ukuran Payload (KB) vs Rata-rata Response Time pada Skenario 50 VU</text>'
    )

    x0, y0, pw, ph = 80, 62, 780, 265
    x_max, y_min, y_max = 180.0, 4500.0, 8200.0

    for tick in [5000, 6000, 7000, 8000]:
        y = y0 + ph - ((tick - y_min) / (y_max - y_min)) * ph
        parts.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x0+pw}" y2="{y:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{x0-8}" y="{y+4:.1f}" text-anchor="end" font-size="11" fill="#64748b">{tick:,} ms</text>')
    for tick in range(0, 181, 30):
        x = x0 + (tick / x_max) * pw
        parts.append(f'<line x1="{x:.1f}" y1="{y0}" x2="{x:.1f}" y2="{y0+ph}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{x:.1f}" y="{y0+ph+18}" text-anchor="middle" font-size="11" fill="#64748b">{tick} KB</text>')

    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0+ph}" stroke="#475569" stroke-width="1.2"/>')
    parts.append(f'<line x1="{x0}" y1="{y0+ph}" x2="{x0+pw}" y2="{y0+ph}" stroke="#475569" stroke-width="1.2"/>')

    offsets = {
        "/": (10, -8, "start"),
        "/perahu": (10, 4, "start"),
        "/perahu/bintang-tawun": (10, -8, "start"),
        "/destinasi": (10, -10, "start"),
        "/cara-pesan": (10, 14, "start"),
        "/kondisi-laut-cuaca": (-12, 4, "end"),
        "/tentang-kami": (10, 14, "start"),
        "/kontak": (10, -10, "start"),
    }

    for route in routes:
        st = s50["by_route"][route]
        kb = st["avg_kb"]
        ms = st["avg_ms"]
        cx = x0 + (kb / x_max) * pw
        cy = y0 + ph - ((ms - y_min) / (y_max - y_min)) * ph
        is_slow = route == "/kondisi-laut-cuaca"
        color = "#dc2626" if is_slow else "#2563eb"
        r = 9 if is_slow else 6
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{color}" opacity="0.88" stroke="#ffffff" stroke-width="1.5"/>')
        dx, dy, anchor = offsets.get(route, (8, -6, "start"))
        label = f"{route} ({kb:.1f} KB, {ms:,.0f} ms)" if is_slow else f"{route} ({kb:.1f} KB)"
        parts.append(
            f'<text x="{cx+dx:.1f}" y="{cy+dy:.1f}" text-anchor="{anchor}" font-size="10.5" '
            f'fill="{"#991b1b" if is_slow else "#334155"}" font-weight="{"700" if is_slow else "500"}">{label}</text>'
        )

    parts.append(
        f'<text x="{x0+pw/2}" y="{y0+ph+45}" text-anchor="middle" font-size="11" fill="#475569">'
        'Ukuran Rata-rata Respons HTML (KB)</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    s10 = load_summary("hasil_10vu_summary.json")
    s25 = load_summary("hasil_25vu_summary.json")
    s50 = load_summary("hasil_50vu_summary.json")

    f1 = OUT_DIR / "gambar_1_response_time_throughput.svg"
    f2 = OUT_DIR / "gambar_2_endpoint_comparison.svg"
    f3 = OUT_DIR / "gambar_3_payload_vs_latency.svg"

    f1.write_text(make_chart_1(s10, s25, s50), encoding="utf-8")
    f2.write_text(make_chart_2(s10, s25, s50), encoding="utf-8")
    f3.write_text(make_chart_3(s50), encoding="utf-8")

    print("Charts generated:")
    for f in (f1, f2, f3):
        print(f" - {f} ({f.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
