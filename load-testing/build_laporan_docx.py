#!/usr/bin/env python3
"""
Generator laporan akademik UAS Penjaminan Produk Perangkat Lunak (format Universitas Bumigora).
Mengikuti gaya penulisan dan tipografi sinopsis Ahmad Deny Ilhamdi:
- Font Times New Roman 12 pt, spasi 1,5, rata kiri-kanan (justify), indentasi paragraf 1,25 cm.
- Penomoran subbab/tabel/gambar model akademik (1.1., Tabel 1.1, Gambar 3.1).
- Tanpa em dash / en dash pada prosa, kalimat lugas, faktual, dan sesuai data uji asli.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(__file__).resolve().parent
IMG_DIR = ROOT_DIR / "draft-artikel" / "gambar"
IMG_DIR.mkdir(parents=True, exist_ok=True)
OUT_DOCX = ROOT_DIR / "Laporan_UAS_Load_Testing_GiliSekotong.docx"

# Palet akademik tenang (mengikuti gaya tabel sinopsis)
BLACK = RGBColor(0x00, 0x00, 0x00)
GRAY_TEXT = RGBColor(0x40, 0x40, 0x40)
HDR_BLUE = "4F81BD"   # Sama dengan nuansa biru lembut pada Tabel 1.1 sinopsis
ALT_ROW = "F2F5FA"
BORDER_HEX = "808080"
HIGHLIGHT_ROW = "F9EBEB"
OUTLIER_RED = RGBColor(0x8B, 0x26, 0x26)


def load_json(name: str) -> dict:
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def load_elapsed_ms(csv_name: str) -> List[float]:
    vals: List[float] = []
    with (DATA_DIR / csv_name).open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            vals.append(float(row["elapsed_ms"]))
    return vals


def fmt_id(n: float, decimals: int = 2) -> str:
    s = f"{n:,.{decimals}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def generate_academic_charts(s10: dict, s25: dict, s50: dict) -> dict:
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "DejaVu Serif"],
        "axes.edgecolor": "#404040",
        "axes.linewidth": 0.8,
        "figure.facecolor": "#ffffff",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })

    # Warna muted akademik (bukan warna neon default)
    c_blue = "#3B6EA5"
    c_amber = "#C27D2E"
    c_teal = "#2E6F65"
    c_red = "#A63A3A"
    c_grid = "#E5E7EB"

    # --- Gambar 3.1: Response Time & Throughput ---
    f1 = IMG_DIR / "fig1_response_time_throughput.png"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.8, 3.6), dpi=300)
    vus = ["10 VU", "25 VU", "50 VU"]
    x = np.arange(len(vus))
    w = 0.34
    avgs = [s10["avg_ms"], s25["avg_ms"], s50["avg_ms"]]
    p95s = [s10["p95_ms"], s25["p95_ms"], s50["p95_ms"]]
    rpss = [s10["throughput_rps"], s25["throughput_rps"], s50["throughput_rps"]]

    b1 = ax1.bar(x - w / 2, avgs, w, label="Rata-rata (ms)", color=c_blue, zorder=3)
    b2 = ax1.bar(x + w / 2, p95s, w, label="P95 (ms)", color=c_amber, zorder=3)
    ax1.axhline(2000, color=c_red, linestyle="--", linewidth=1.1, label="Batas P95 2.000 ms", zorder=4)
    ax1.set_title("A. Waktu Respons per Skenario", fontsize=10, fontweight="bold", pad=8)
    ax1.set_xticks(x)
    ax1.set_xticklabels(vus, fontsize=9)
    ax1.set_ylabel("Milidetik (ms)", fontsize=9)
    ax1.set_ylim(0, 10800)
    ax1.grid(axis="y", color=c_grid, linewidth=0.6, zorder=0)
    ax1.legend(fontsize=7.8, loc="upper left", frameon=False)
    for bar in list(b1) + list(b2):
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 180, fmt_id(h, 0),
                 ha="center", va="bottom", fontsize=7.5)

    ax2.plot(x, rpss, marker="o", markersize=6.5, linewidth=1.9, color=c_teal, zorder=3)
    ax2.set_title("B. Throughput per Skenario", fontsize=10, fontweight="bold", pad=8)
    ax2.set_xticks(x)
    ax2.set_xticklabels(vus, fontsize=9)
    ax2.set_ylabel("Permintaan per detik (req/s)", fontsize=9)
    ax2.set_ylim(0, 8.0)
    ax2.grid(axis="y", color=c_grid, linewidth=0.6, zorder=0)
    for xi, rps in zip(x, rpss):
        ax2.text(xi, rps + 0.35, f"{fmt_id(rps, 2)} req/s",
                 ha="center", va="bottom", fontsize=8.2)

    fig.tight_layout(w_pad=2.8)
    fig.savefig(f1, dpi=300)
    plt.close(fig)

    # --- Gambar 3.2: Distribusi Boxplot ---
    f2 = IMG_DIR / "fig4_response_distribution.png"
    d10 = load_elapsed_ms("hasil_10vu.csv")
    d25 = load_elapsed_ms("hasil_25vu.csv")
    d50 = load_elapsed_ms("hasil_50vu.csv")
    fig, ax = plt.subplots(figsize=(8.4, 3.6), dpi=300)
    bp = ax.boxplot(
        [d10, d25, d50],
        tick_labels=["10 VU (n=240)", "25 VU (n=600)", "50 VU (n=1.200)"],
        patch_artist=True,
        showfliers=True,
        flierprops={"marker": "o", "markersize": 2.2, "alpha": 0.35, "markerfacecolor": "#606060", "markeredgecolor": "none"},
        medianprops={"color": "#ffffff", "linewidth": 1.5},
    )
    for patch, c in zip(bp["boxes"], [c_blue, c_amber, c_teal]):
        patch.set_facecolor(c)
        patch.set_alpha(0.85)
    ax.axhline(2000, color=c_red, linestyle="--", linewidth=1.1, label="Batas ideal 2.000 ms")
    ax.set_ylabel("Waktu Respons (ms)", fontsize=9.5)
    ax.set_title("Sebaran Waktu Respons Seluruh Sampel pada Tiga Skenario Beban", fontsize=10.5, fontweight="bold", pad=8)
    ax.grid(axis="y", color=c_grid, linewidth=0.6)
    ax.legend(fontsize=8.2, loc="upper left", frameon=False)
    fig.tight_layout()
    fig.savefig(f2, dpi=300)
    plt.close(fig)

    # --- Gambar 3.3: Perbandingan Avg Response Time per Endpoint ---
    f3 = IMG_DIR / "fig2_endpoint_comparison.png"
    routes = list(s50["by_route"].keys())
    y = np.arange(len(routes))
    bh = 0.25
    v10 = [s10["by_route"][r]["avg_ms"] for r in routes]
    v25 = [s25["by_route"][r]["avg_ms"] for r in routes]
    v50 = [s50["by_route"][r]["avg_ms"] for r in routes]
    c50 = [c_red if r == "/kondisi-laut-cuaca" else c_teal for r in routes]

    fig, ax = plt.subplots(figsize=(8.6, 4.4), dpi=300)
    ax.barh(y - bh, v10, bh, label="10 VU", color=c_blue, zorder=3)
    ax.barh(y, v25, bh, label="25 VU", color=c_amber, zorder=3)
    bars50 = ax.barh(y + bh, v50, bh, label="50 VU (merah: paling lambat)", color=c50, zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(routes, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("Rata-rata Waktu Respons (ms)", fontsize=9.5)
    ax.set_xlim(0, 9100)
    ax.grid(axis="x", color=c_grid, linewidth=0.6, zorder=0)
    for r, bar in zip(routes, bars50):
        val = bar.get_width()
        ax.text(val + 110, bar.get_y() + bar.get_height() / 2, f"{fmt_id(val, 0)} ms",
                va="center", fontsize=7.8,
                color=c_red if r == "/kondisi-laut-cuaca" else "#1f2937")
    ax.set_title("Rata-rata Waktu Respons per Halaman Publik", fontsize=10.5, fontweight="bold", pad=8)
    ax.legend(fontsize=8.2, loc="lower right", frameon=False)
    fig.tight_layout()
    fig.savefig(f3, dpi=300)
    plt.close(fig)

    # --- Gambar 3.4: Payload vs Latency (50 VU) ---
    f4 = IMG_DIR / "fig3_payload_vs_latency.png"
    fig, ax = plt.subplots(figsize=(8.4, 3.7), dpi=300)
    # Offset dipilih agar tidak ada label yang bertumpuk maupun memotong sumbu
    offsets = {
        "/": (10, 6, "left"),
        "/perahu": (-6, 12, "right"),
        "/perahu/bintang-tawun": (10, 10, "left"),
        "/destinasi": (8, 12, "left"),
        "/cara-pesan": (-4, -18, "right"),
        "/kondisi-laut-cuaca": (-10, 0, "right"),
        "/tentang-kami": (12, -16, "left"),
        "/kontak": (18, 2, "left"),
    }
    for r in routes:
        st = s50["by_route"][r]
        kb, ms = st["avg_kb"], st["avg_ms"]
        is_slow = r == "/kondisi-laut-cuaca"
        ax.scatter(kb, ms, s=95 if is_slow else 55,
                   color=c_red if is_slow else c_blue, edgecolors="#ffffff", linewidth=1.0, zorder=4)
        dx, dy, ha = offsets.get(r, (8, 6, "left"))
        label = f"{r} ({fmt_id(kb, 1)} KB, {fmt_id(ms, 0)} ms)" if is_slow else f"{r} ({fmt_id(kb, 1)} KB)"
        ax.annotate(label, (kb, ms), xytext=(dx, dy), textcoords="offset points",
                    ha=ha, va="center", fontsize=7.8,
                    fontweight="bold" if is_slow else "normal",
                    color=c_red if is_slow else "#222222")
    ax.set_xlim(4, 175)
    ax.set_ylim(4700, 8150)
    ax.set_xlabel("Ukuran Rata-rata Respons HTML (KB)", fontsize=9.5)
    ax.set_ylabel("Rata-rata Waktu Respons (ms)", fontsize=9.5)
    ax.set_title("Perbandingan Ukuran Halaman HTML dan Waktu Respons pada 50 VU", fontsize=10.5, fontweight="bold", pad=8)
    ax.grid(True, color=c_grid, linewidth=0.6, zorder=0)
    fig.tight_layout()
    fig.savefig(f4, dpi=300)
    plt.close(fig)

    return {"fig1": f1, "fig2": f2, "fig3": f3, "fig4": f4}


# --- Helpers XML python-docx ---
def set_cell_shading(cell, fill_hex: str) -> None:
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_cell_margins(cell, top=65, bottom=65, left=90, right=90) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_fixed_widths(table, col_widths_cm: List[float]) -> None:
    """Memaksa lebar kolom tetap (w:tblLayout fixed + w:tblGrid) agar konsisten di Word & LibreOffice."""
    tbl = table._tbl
    tblPr = tbl.tblPr
    total_dxa = sum(int(round(w * 566.929)) for w in col_widths_cm)

    for tag in ("w:tblW", "w:tblLayout"):
        existing = tblPr.find(qn(tag))
        if existing is not None:
            tblPr.remove(existing)

    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(total_dxa))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)

    tblLayout = OxmlElement("w:tblLayout")
    tblLayout.set(qn("w:type"), "fixed")
    tblPr.append(tblLayout)

    old_grid = tbl.find(qn("w:tblGrid"))
    if old_grid is not None:
        tbl.remove(old_grid)
    new_grid = OxmlElement("w:tblGrid")
    for w in col_widths_cm:
        gridCol = OxmlElement("w:gridCol")
        gridCol.set(qn("w:w"), str(int(round(w * 566.929))))
        new_grid.append(gridCol)
    tblPr.addnext(new_grid)


def set_table_borders(table, color: str = BORDER_HEX, sz: str = "4") -> None:
    table._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    ))


def add_field(paragraph, field_name: str, font_size: float = 10) -> None:
    run = paragraph.add_run()
    run.font.name = "Times New Roman"
    run.font.size = Pt(font_size)
    run.font.color.rgb = BLACK
    run._r.extend([
        parse_xml(rf'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>'),
        parse_xml(rf'<w:instrText {nsdecls("w")} xml:space="preserve"> {field_name} </w:instrText>'),
        parse_xml(rf'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>'),
        parse_xml(rf'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>'),
    ])


def set_tnr(run, size: float = 12, bold: bool = False, italic: bool = False, color: RGBColor = BLACK) -> None:
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color


def add_bab_heading(doc: Document, title: str, page_break_before: bool = False) -> None:
    if page_break_before:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6 if page_break_before else 14)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    set_tnr(r, 13, bold=True)


def add_sub_heading(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_tnr(r, 12, bold=True)


def add_body_p(doc: Document, text: str, indent: bool = True) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent:
        p.paragraph_format.first_line_indent = Cm(1.25)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text)
    set_tnr(r, 12)


def add_numbered_item(doc: Document, num: str, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.75)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.5
    r1 = p.add_run(f"{num}\t")
    set_tnr(r1, 12)
    r2 = p.add_run(text)
    set_tnr(r2, 12)


def add_table_caption(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_tnr(r, 11, bold=True)


def add_figure(doc: Document, img_path: Path, caption: str, width_in: float = 5.9) -> None:
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    p_cap.paragraph_format.line_spacing = 1.15
    r = p_cap.add_run(caption)
    set_tnr(r, 10.5, italic=True, color=GRAY_TEXT)


def add_academic_table(
    doc: Document,
    headers: List[str],
    rows: List[List[str]],
    col_widths_cm: List[float],
    aligns: List[int] | None = None,
    font_size: float = 9.5,
    highlight_rows: set[int] | None = None,
) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    set_table_fixed_widths(table, col_widths_cm)

    hdr_row = table.rows[0]
    hdr_row._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for j, text in enumerate(headers):
        cell = hdr_row.cells[j]
        tcW = cell._tc.get_or_add_tcPr().find(qn("w:tcW"))
        if tcW is not None:
            cell._tc.get_or_add_tcPr().remove(tcW)
        w_el = OxmlElement("w:tcW")
        w_el.set(qn("w:w"), str(int(round(col_widths_cm[j] * 566.929))))
        w_el.set(qn("w:type"), "dxa")
        cell._tc.get_or_add_tcPr().append(w_el)

        set_cell_shading(cell, HDR_BLUE)
        set_cell_margins(cell, top=75, bottom=75, left=70, right=70)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.1
        r = p.add_run(text)
        set_tnr(r, font_size, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

    for i, row_data in enumerate(rows):
        row = table.rows[i + 1]
        row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        is_hl = highlight_rows is not None and i in highlight_rows
        bg = HIGHLIGHT_ROW if is_hl else (ALT_ROW if i % 2 == 1 else "FFFFFF")
        for j, val in enumerate(row_data):
            cell = row.cells[j]
            tcW = cell._tc.get_or_add_tcPr().find(qn("w:tcW"))
            if tcW is not None:
                cell._tc.get_or_add_tcPr().remove(tcW)
            w_el = OxmlElement("w:tcW")
            w_el.set(qn("w:w"), str(int(round(col_widths_cm[j] * 566.929))))
            w_el.set(qn("w:type"), "dxa")
            cell._tc.get_or_add_tcPr().append(w_el)

            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=70, right=70)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = aligns[j] if aligns else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            r = p.add_run(val)
            set_tnr(r, font_size, bold=is_hl, color=OUTLIER_RED if is_hl else BLACK)


def build_docx(charts: dict, smoke: dict, s10: dict, s25: dict, s50: dict) -> None:
    doc = Document()

    # Hapus metadata default generator agar bersih
    props = doc.core_properties
    props.title = "Evaluasi Kinerja Website GiliSekotong.com Menggunakan Metode Load Testing"
    props.author = "Tim Penyusun UAS Penjaminan Produk Perangkat Lunak"
    props.subject = "Laporan UAS Penjaminan Produk Perangkat Lunak"
    props.comments = ""

    # Margin standar akademik Indonesia (kiri 3 cm, atas/kanan/bawah 2,5 cm)
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(2.5)
    sec.different_first_page_header_footer = True

    # Lebar area konten: 21 - 3 - 2,5 = 15,5 cm
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)

    # Nomor halaman di footer tengah untuk halaman isi
    pf = sec.footer.paragraphs[0]
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(pf, "PAGE", 11)

    # ============================================================
    # HALAMAN SAMPUL (GAYA SINOPSIS UNIVERSITAS BUMIGORA)
    # ============================================================
    p_judul = doc.add_paragraph()
    p_judul.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_judul.paragraph_format.space_before = Pt(36)
    p_judul.paragraph_format.space_after = Pt(36)
    p_judul.paragraph_format.line_spacing = 1.35
    r = p_judul.add_run(
        "EVALUASI KINERJA WEBSITE SEWA PERAHU WISATA\n"
        "GILISEKOTONG.COM MENGGUNAKAN METODE\n"
        "LOAD TESTING"
    )
    set_tnr(r, 14, bold=True)

    p_jenis = doc.add_paragraph()
    p_jenis.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_jenis.paragraph_format.space_before = Pt(18)
    p_jenis.paragraph_format.space_after = Pt(18)
    rj = p_jenis.add_run("LAPORAN UJIAN AKHIR SEMESTER\nPENJAMINAN PRODUK PERANGKAT LUNAK")
    set_tnr(rj, 12, bold=True)

    p_dosen = doc.add_paragraph()
    p_dosen.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dosen.paragraph_format.space_before = Pt(28)
    p_dosen.paragraph_format.space_after = Pt(28)
    rd = p_dosen.add_run("Dosen Pembina:\nKartarina, S. Kom., M. Kom")
    set_tnr(rd, 12)

    p_oleh = doc.add_paragraph()
    p_oleh.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_oleh.paragraph_format.space_before = Pt(24)
    p_oleh.paragraph_format.space_after = Pt(8)
    ro = p_oleh.add_run("Disusun Oleh:")
    set_tnr(ro, 12, bold=True)

    p_tim = doc.add_paragraph()
    p_tim.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tim.paragraph_format.space_after = Pt(18)
    p_tim.paragraph_format.line_spacing = 1.35
    rt = p_tim.add_run(
        "[NAMA ANGGOTA 1]  ([NIM 1])\n"
        "[NAMA ANGGOTA 2]  ([NIM 2])\n"
        "[NAMA ANGGOTA 3]  ([NIM 3])"
    )
    set_tnr(rt, 12, bold=True)

    p_obj = doc.add_paragraph()
    p_obj.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_obj.paragraph_format.space_before = Pt(18)
    p_obj.paragraph_format.space_after = Pt(40)
    rob = p_obj.add_run("Objek Pengujian: https://gilisekotong.com")
    set_tnr(rob, 11, italic=True, color=GRAY_TEXT)

    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(110)
    p_inst.paragraph_format.line_spacing = 1.3
    ri = p_inst.add_run(
        "PROGRAM STUDI S1 REKAYASA PERANGKAT LUNAK\n"
        "FAKULTAS TEKNIK\n"
        "UNIVERSITAS BUMIGORA\n"
        "MATARAM\n"
        "2026"
    )
    set_tnr(ri, 12, bold=True)

    # ============================================================
    # BAB I. PENDAHULUAN
    # ============================================================
    add_bab_heading(doc, "BAB I\nPENDAHULUAN", page_break_before=True)

    add_sub_heading(doc, "1.1. Latar Belakang")
    add_body_p(
        doc,
        "Website GiliSekotong (https://gilisekotong.com) adalah layanan informasi dan pemesanan sewa "
        "perahu wisata untuk perjalanan ke 3 Gili di kawasan Sekotong, Lombok. Calon wisatawan membuka "
        "situs ini untuk melihat daftar perahu, detail armada, pilihan destinasi, panduan pemesanan, "
        "serta informasi kondisi laut dan cuaca sebelum berangkat. Ketika banyak pengunjung membuka "
        "halaman secara bersamaan, waktu muat halaman dan ketersediaan server menjadi faktor yang "
        "menentukan apakah informasi tersebut dapat diakses dengan lancar."
    )
    add_body_p(
        doc,
        "Pada mata kuliah Penjaminan Produk Perangkat Lunak, pengujian kinerja dapat dilakukan melalui "
        "tiga model, yaitu Load Testing, Spike Testing, dan Stress Testing. Untuk situs produksi aktif "
        "seperti GiliSekotong, penelitian ini memakai Load Testing karena tujuannya mengukur perilaku "
        "server pada rentang pengunjung normal sampai ramai tanpa sengaja mendorong situs hingga berhenti "
        "beroperasi. Sebelum pengujian dilakukan, tim telah memperoleh izin dari pemilik website."
    )

    add_sub_heading(doc, "1.2. Rumusan Masalah")
    add_body_p(doc, "Berdasarkan latar belakang tersebut, rumusan masalah pada laporan ini adalah:")
    add_numbered_item(doc, "1.", "Berapa waktu respons, throughput, dan error rate website GiliSekotong.com pada skenario beban 10, 25, dan 50 virtual users (VU)?")
    add_numbered_item(doc, "2.", "Halaman publik mana yang memiliki ukuran respons terbesar dan waktu muat paling lambat saat beban meningkat?")
    add_numbered_item(doc, "3.", "Perbaikan teknis apa yang dapat dilakukan pengelola situs berdasarkan hasil pengukuran tersebut?")

    add_sub_heading(doc, "1.3. Batasan Masalah")
    add_numbered_item(doc, "1.", "Pengujian hanya dilakukan terhadap delapan halaman publik bersifat baca (HTTP GET), yaitu /, /perahu, /perahu/bintang-tawun, /destinasi, /cara-pesan, /kondisi-laut-cuaca, /tentang-kami, dan /kontak.")
    add_numbered_item(doc, "2.", "Halaman autentikasi (/masuk), halaman pesanan (/pesanan), dan formulir pengiriman data tidak disentuh agar data produksi tidak berubah.")
    add_numbered_item(doc, "3.", "Beban maksimum pengujian dibatasi pada 50 virtual users bersamaan.")
    add_numbered_item(doc, "4.", "Laporan ini tidak menguji penggunaan CPU dan RAM langsung di dalam server karena akses dilakukan dari sisi klien eksternal.")

    add_sub_heading(doc, "1.4. Tujuan")
    add_numbered_item(doc, "1.", "Mendapatkan angka terukur untuk waktu respons, throughput, dan error rate website GiliSekotong.com pada tiga tingkat beban.")
    add_numbered_item(doc, "2.", "Menemukan halaman yang paling lambat dan membandingkannya dengan ukuran respons HTML yang diterima klien.")
    add_numbered_item(doc, "3.", "Menyusun saran perbaikan teknis yang langsung berkaitan dengan temuan data pengujian.")

    # ============================================================
    # BAB II. LANDASAN TEORI DAN METODOLOGI
    # ============================================================
    add_bab_heading(doc, "BAB II\nLANDASAN TEORI DAN METODOLOGI PENGUJIAN", page_break_before=True)

    add_sub_heading(doc, "2.1. Pengujian Kinerja dan Load Testing")
    add_body_p(
        doc,
        "Pengujian kinerja mengukur kestabilan, kecepatan respons, dan kemampuan sistem dalam melayani "
        "beban kerja tertentu (Hamidah et al., 2025). Salah satu bentuknya adalah Load Testing, yaitu "
        "pengujian untuk melihat cara kerja aplikasi ketika sejumlah pengguna mengaksesnya bersamaan "
        "pada tingkat beban operasional (Setiawan & Enda, 2024). Data yang diambil berupa waktu respons "
        "(rata-rata, minimum, maksimum, persentil ke-90, dan persentil ke-95), throughput dalam satuan "
        "permintaan per detik (req/s), serta error rate dalam persen."
    )
    add_body_p(
        doc,
        "Batas acuan pada laporan ini mengikuti praktik umum pengujian web publik: error rate dijaga di "
        "bawah 1% dan nilai P95 waktu respons diharapkan di bawah 2.000 ms (2 detik). Nilai P95 dipakai "
        "karena angka rata-rata sering menyembunyikan keterlambatan yang dialami sebagian pengunjung."
    )

    add_sub_heading(doc, "2.2. Lingkungan Pengujian")
    add_body_p(
        doc,
        "Pengujian dijalankan pada 25 Desember 2026 sekitar pukul 18.32 sampai 18.39 WITA dari "
        "komputer lokal berbasis Windows memakai skrip Python 3.12 (pustaka standar urllib dan "
        "ThreadPoolExecutor). Rencana uji ekuivalen juga disiapkan dalam format Apache JMeter 5.6.3 "
        "dan Grafana k6 agar pengujian dapat diulang dengan alat lain. Ringkasan konfigurasi tercantum "
        "pada Tabel 2.1."
    )
    add_table_caption(doc, "Tabel 2.1 Konfigurasi Lingkungan Pengujian")
    add_academic_table(
        doc,
        ["Komponen", "Keterangan"],
        [
            ["Alamat Target", "https://gilisekotong.com"],
            ["Server / Proxy", "DNSCloud (HTTPS)"],
            ["Waktu Pengujian", "25 Desember 2026, pukul 18.32 sampai 18.39 WITA"],
            ["Alat Eksekusi", "run_load_test.py (Python 3.12, pustaka standar)"],
            ["Alat Ekuivalen", "gilisekotong_load_test.jmx (JMeter 5.6.3) dan load_test.js (k6)"],
            ["Perangkat & Jaringan", "[Isi spesifikasi CPU/RAM laptop dan kecepatan internet penguji]"],
            ["User-Agent", "UBG-RPL-LoadTest-Academic/1.0 (GiliSekotong QA Research)"],
        ],
        col_widths_cm=[4.8, 10.7],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=10.0,
    )

    add_sub_heading(doc, "2.3. Rancangan Skenario Pengujian")
    add_body_p(
        doc,
        "Sebelum beban utama dijalankan, tim menjalankan smoke test (1 VU, 1 iterasi) untuk memastikan "
        "kedelapan halaman publik dapat dibuka. Setelah itu dilakukan tiga skenario berurutan dengan "
        "jeda acak (think time) 0,5 sampai 1,5 detik antar halaman agar pola akses mendekati cara "
        "pengguna berpindah halaman. Rincian setiap skenario disajikan pada Tabel 2.2."
    )
    add_table_caption(doc, "Tabel 2.2 Rancangan Skenario Load Testing")
    add_academic_table(
        doc,
        ["Skenario", "VU", "Ramp-up (s)", "Loop", "Think Time (s)", "Total Req"],
        [
            ["Smoke Test", "1", "0", "1", "0,2 sampai 0,3", "8"],
            ["Skenario 1", "10", "10", "3", "0,5 sampai 1,5", "240"],
            ["Skenario 2", "25", "20", "3", "0,5 sampai 1,5", "600"],
            ["Skenario 3", "50", "30", "3", "0,5 sampai 1,5", "1.200"],
            ["Jumlah (10 sampai 50 VU)", "", "", "", "", "2.040"],
        ],
        col_widths_cm=[4.8, 1.5, 2.4, 1.6, 2.9, 2.3],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER,
                WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER],
        font_size=9.5,
    )

    # ============================================================
    # BAB III. HASIL PENGUJIAN
    # ============================================================
    add_bab_heading(doc, "BAB III\nHASIL PENGUJIAN", page_break_before=True)

    add_sub_heading(doc, "3.1. Hasil Smoke Test dan Rekapitulasi Skenario Utama")
    add_body_p(
        doc,
        f"Pada smoke test (1 VU, 8 permintaan), seluruh halaman mengembalikan status HTTP 200 dengan "
        f"error rate 0,00%. Total waktu eksekusi {fmt_id(smoke['wall_seconds'])} detik, rata-rata waktu "
        f"respons {fmt_id(smoke['avg_ms'])} ms, paling cepat {fmt_id(smoke['min_ms'])} ms (/kontak), "
        f"dan paling lambat {fmt_id(smoke['max_ms'])} ms (/). Angka tersebut dipakai hanya sebagai "
        f"pengecekan awal konektivitas sebelum pengujian beban."
    )
    add_body_p(
        doc,
        "Rekapitulasi hasil dari tiga skenario beban utama (total 2.040 permintaan) dirangkum pada "
        "Tabel 3.1. Seluruh permintaan berhasil dijawab dengan status HTTP 200 tanpa kegagalan."
    )
    add_table_caption(doc, "Tabel 3.1 Rekapitulasi Hasil Pengujian per Skenario")
    add_academic_table(
        doc,
        ["Skenario", "Total\nReq", "Error\nRate", "Durasi\n(s)", "Throughput\n(req/s)", "Avg\n(ms)", "Min\n(ms)", "Max\n(ms)", "P90\n(ms)", "P95\n(ms)"],
        [
            ["Smoke (1 VU)", "8", "0,00%", fmt_id(smoke["wall_seconds"]), fmt_id(smoke["throughput_rps"]),
             fmt_id(smoke["avg_ms"]), fmt_id(smoke["min_ms"]), fmt_id(smoke["max_ms"]),
             fmt_id(smoke["p90_ms"]), fmt_id(smoke["p95_ms"])],
            ["10 VU", "240", "0,00%", fmt_id(s10["wall_seconds"]), fmt_id(s10["throughput_rps"]),
             fmt_id(s10["avg_ms"]), fmt_id(s10["min_ms"]), fmt_id(s10["max_ms"]),
             fmt_id(s10["p90_ms"]), fmt_id(s10["p95_ms"])],
            ["25 VU", "600", "0,00%", fmt_id(s25["wall_seconds"]), fmt_id(s25["throughput_rps"]),
             fmt_id(s25["avg_ms"]), fmt_id(s25["min_ms"]), fmt_id(s25["max_ms"]),
             fmt_id(s25["p90_ms"]), fmt_id(s25["p95_ms"])],
            ["50 VU", "1.200", "0,00%", fmt_id(s50["wall_seconds"]), fmt_id(s50["throughput_rps"]),
             fmt_id(s50["avg_ms"]), fmt_id(s50["min_ms"]), fmt_id(s50["max_ms"]),
             fmt_id(s50["p90_ms"]), fmt_id(s50["p95_ms"])],
        ],
        col_widths_cm=[2.25, 1.1, 1.15, 1.2, 1.95, 1.55, 1.45, 1.75, 1.55, 1.55],
        font_size=8.2,
    )

    add_figure(
        doc,
        charts["fig1"],
        "Gambar 3.1 Perbandingan waktu respons (rata-rata dan P95) serta throughput pada 10, 25, dan 50 VU.",
        width_in=5.95,
    )
    add_figure(
        doc,
        charts["fig2"],
        "Gambar 3.2 Sebaran waktu respons dari seluruh sampel CSV pada skenario 10, 25, dan 50 VU.",
        width_in=5.85,
    )

    add_sub_heading(doc, "3.2. Hasil Pengukuran per Halaman Publik")
    add_body_p(
        doc,
        "Data pengukuran setiap halaman dipisahkan pada Tabel 3.2 untuk melihat perbedaan waktu muat "
        "dan ukuran dokumen HTML antar halaman. Baris yang diberi warna merah muda menandai halaman "
        "dengan waktu respons paling lambat dan ukuran paling besar."
    )
    add_table_caption(doc, "Tabel 3.2 Hasil Pengukuran per Endpoint Publik (10, 25, dan 50 VU)")
    ep_rows = []
    hl = set()
    for idx, route in enumerate(s50["by_route"].keys()):
        if route == "/kondisi-laut-cuaca":
            hl.add(idx)
        r10, r25, r50 = s10["by_route"][route], s25["by_route"][route], s50["by_route"][route]
        ep_rows.append([
            route,
            fmt_id(r50["avg_kb"]),
            fmt_id(r10["avg_ms"]),
            fmt_id(r10["p95_ms"]),
            fmt_id(r25["avg_ms"]),
            fmt_id(r25["p95_ms"]),
            fmt_id(r50["avg_ms"]),
            fmt_id(r50["p95_ms"]),
            "0,00%",
        ])
    add_academic_table(
        doc,
        ["Endpoint", "Ukuran\n(KB)", "Avg 10 VU\n(ms)", "P95 10 VU\n(ms)", "Avg 25 VU\n(ms)", "P95 25 VU\n(ms)", "Avg 50 VU\n(ms)", "P95 50 VU\n(ms)", "Error"],
        ep_rows,
        col_widths_cm=[3.25, 1.3, 1.6, 1.6, 1.6, 1.6, 1.6, 1.75, 1.2],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 8,
        font_size=8.0,
        highlight_rows=hl,
    )

    add_figure(
        doc,
        charts["fig3"],
        "Gambar 3.3 Rata-rata waktu respons setiap halaman publik pada 10, 25, dan 50 VU.",
        width_in=5.9,
    )
    add_figure(
        doc,
        charts["fig4"],
        "Gambar 3.4 Hubungan ukuran respons HTML (KB) dengan rata-rata waktu respons pada skenario 50 VU.",
        width_in=5.85,
    )

    # ============================================================
    # BAB IV. PEMBAHASAN
    # ============================================================
    add_bab_heading(doc, "BAB IV\nPEMBAHASAN DAN REKOMENDASI", page_break_before=True)

    add_sub_heading(doc, "4.1. Ketersediaan Layanan")
    add_body_p(
        doc,
        "Dari 2.040 permintaan pada skenario 10, 25, dan 50 VU, tidak ditemukan satu pun kegagalan "
        "koneksi, timeout, maupun kode status HTTP 429 atau 5xx. Artinya, pada rentang beban yang "
        "diuji, server GiliSekotong tetap mampu menyelesaikan seluruh permintaan yang masuk tanpa "
        "memutus akses pengunjung."
    )

    add_sub_heading(doc, "4.2. Kenaikan Waktu Respons dan Melandainya Throughput")
    add_body_p(
        doc,
        "Walaupun error rate bernilai 0,00%, waktu respons meningkat hampir sebanding dengan jumlah "
        "pengguna bersamaan. Saat beban dinaikkan dari 10 VU ke 25 VU (2,5 kali), rata-rata waktu "
        "respons naik dari 1.250,03 ms menjadi 2.825,12 ms (2,26 kali), sedangkan throughput naik dari "
        "3,77 req/s menjadi 5,46 req/s (1,45 kali). Saat beban kembali digandakan dari 25 VU ke 50 VU, "
        "rata-rata waktu respons naik menjadi 5.756,68 ms (2,04 kali), tetapi throughput hanya naik "
        "menjadi 6,28 req/s (1,15 kali)."
    )
    add_body_p(
        doc,
        "Pola itu menandakan server mulai mendekati batas kemampuan proses sekitar 6,3 permintaan per "
        "detik sehingga permintaan baru harus mengantre. Selain itu, nilai P95 pada ketiga skenario "
        "(2.660,88 ms, 5.248,72 ms, dan 9.191,26 ms) seluruhnya berada di atas batas acuan 2.000 ms."
    )

    add_sub_heading(doc, "4.3. Halaman Paling Lambat: /kondisi-laut-cuaca")
    add_body_p(
        doc,
        "Tabel 3.2 dan Gambar 3.4 menunjukkan bahwa /kondisi-laut-cuaca selalu menjadi halaman "
        "paling berat. Ukuran respons HTML-nya mencapai 160,24 KB, sedangkan tujuh halaman lainnya "
        "berkisar antara 22,62 KB sampai 52,67 KB. Pada skenario 50 VU, halaman ini mencatat rata-rata "
        "7.644,39 ms dan P95 10.078,12 ms (lebih dari 10 detik). Selisih ukuran HTML dan waktu muat "
        "tersebut membuat /kondisi-laut-cuaca menjadi kandidat utama untuk diperbaiki terlebih dahulu."
    )

    add_sub_heading(doc, "4.4. Ringkasan Temuan dan Saran Perbaikan")
    add_body_p(
        doc,
        "Berdasarkan data pengujian, saran perbaikan disusun secara berurutan menurut dampaknya "
        "pada Tabel 4.1."
    )
    add_table_caption(doc, "Tabel 4.1 Ringkasan Temuan dan Saran Perbaikan Teknis")
    add_academic_table(
        doc,
        ["No", "Temuan", "Bukti Pengukuran", "Saran Perbaikan"],
        [
            ["1", "Ketersediaan stabil", "Error rate 0,00% pada 2.040 req", "Pertahankan dan pantau log error saat musim ramai."],
            ["2", "Halaman /kondisi-laut-cuaca lambat dan besar", "160,24 KB; rata-rata 7.644,39 ms dan P95 10.078,12 ms (50 VU)", "Simpan hasil halaman atau data cuaca ke cache selama 5 sampai 15 menit dan kurangi ukuran HTML."],
            ["3", "Throughput melandai", "5,46 req/s (25 VU) ke 6,28 req/s (50 VU)", "Aktifkan page caching, periksa jumlah worker server, atau tambah kapasitas saat trafik tinggi."],
            ["4", "P95 di atas 2.000 ms", "2.660,88 ms (10 VU), 5.248,72 ms (25 VU), 9.191,26 ms (50 VU)", "Aktifkan kompresi Brotli atau Gzip pada DNSCloud untuk memperkecil transfer HTML."],
        ],
        col_widths_cm=[0.9, 3.6, 4.7, 6.3],
        aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=9.2,
    )

    # ============================================================
    # BAB V. KESIMPULAN DAN SARAN
    # ============================================================
    add_bab_heading(doc, "BAB V\nKESIMPULAN DAN SARAN")

    add_sub_heading(doc, "5.1. Kesimpulan")
    add_numbered_item(doc, "1.", "Pada 2.040 permintaan HTTP GET terhadap delapan halaman publik GiliSekotong.com, error rate tercatat 0,00% pada skenario 10, 25, dan 50 VU.")
    add_numbered_item(doc, "2.", "Rata-rata waktu respons naik dari 1.250,03 ms (10 VU) ke 2.825,12 ms (25 VU) dan 5.756,68 ms (50 VU), sementara throughput melandai di angka 6,28 req/s. Nilai P95 pada ketiga skenario melampaui batas acuan 2.000 ms.")
    add_numbered_item(doc, "3.", "Halaman /kondisi-laut-cuaca memiliki ukuran HTML terbesar (160,24 KB) dan waktu respons tertinggi (rata-rata 7.644,39 ms dan P95 10.078,12 ms pada 50 VU).")

    add_sub_heading(doc, "5.2. Saran")
    add_numbered_item(doc, "1.", "Pengelola website disarankan menambahkan caching berkala pada /kondisi-laut-cuaca, mengaktifkan kompresi Brotli atau Gzip pada proxy DNSCloud, serta meninjau kapasitas server jika pengunjung diproyeksikan melebihi 50 orang bersamaan.")
    add_numbered_item(doc, "2.", "Pengujian lanjutan dapat dilakukan kembali setelah perbaikan diterapkan untuk membandingkan selisih angka sebelum dan sesudah optimasi. Pengujian lonjakan mendadak (Spike Testing) sebaiknya dilakukan di server staging, bukan di server produksi.")

    # ============================================================
    # DAFTAR PUSTAKA
    # ============================================================
    add_bab_heading(doc, "DAFTAR PUSTAKA", page_break_before=True)
    refs = [
        "Hamidah, I., Haromain, I., & Drehem, I. M. (2025). Evaluasi Pengujian Kinerja Menggunakan JMeter untuk Menunjang Stabilitas Aplikasi Layanan Perbankan pada PT Bank Rakyat Indonesia Tbk. Journal of Digital Business and Technology Innovation (DBESTI), 2(1), 114-126.",
        "Setiawan, H., & Enda, D. (2024). Pengujian Load Testing Website Jurusan Teknik Informatika Politeknik Negeri Bengkalis. JEKIN (Jurnal Teknik Informatika), 5(1), 1-13. doi:10.58794/jekin.v5i1.820",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-1.0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.5
        r = p.add_run(ref)
        set_tnr(r, 12)

    # ============================================================
    # LAMPIRAN
    # ============================================================
    add_sub_heading(doc, "Lampiran: Daftar Berkas Pendukung Pengujian")
    add_table_caption(doc, "Tabel L.1 Berkas Skrip dan Data Hasil Pengujian")
    add_academic_table(
        doc,
        ["Nama Berkas", "Isi"],
        [
            ["load-testing/run_load_test.py", "Skrip eksekusi pengujian berbasis Python 3"],
            ["load-testing/load_test.js", "Skrip ekuivalen untuk Grafana k6"],
            ["load-testing/gilisekotong_load_test.jmx", "Test plan ekuivalen untuk Apache JMeter 5.6.3"],
            ["load-testing/hasil_smoke.csv & _summary.json", "Data mentah dan ringkasan smoke test (1 VU)"],
            ["load-testing/hasil_10vu.csv & _summary.json", "Data mentah dan ringkasan skenario 10 VU"],
            ["load-testing/hasil_25vu.csv & _summary.json", "Data mentah dan ringkasan skenario 25 VU"],
            ["load-testing/hasil_50vu.csv & _summary.json", "Data mentah dan ringkasan skenario 50 VU"],
            ["draft-artikel/gambar/fig1..fig4_*.png", "Empat grafik laporan (300 DPI)"],
            ["ringkasan-presentasi/ringkasan_1_lembar_presentasi.html", "Ringkasan satu lembar A4 untuk presentasi UAS"],
        ],
        col_widths_cm=[7.5, 8.0],
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
        font_size=9.5,
    )

    doc.save(str(OUT_DOCX))
    print(f"DOCX saved: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


def main() -> None:
    smoke = load_json("hasil_smoke_summary.json")
    s10 = load_json("hasil_10vu_summary.json")
    s25 = load_json("hasil_25vu_summary.json")
    s50 = load_json("hasil_50vu_summary.json")
    charts = generate_academic_charts(s10, s25, s50)
    build_docx(charts, smoke, s10, s25, s50)


if __name__ == "__main__":
    main()
