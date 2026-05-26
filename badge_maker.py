"""Generate a printable PDF of employee badges from a CSV.

CSV format (with or without header):
    name,number
    John Smith,12345
    Jane Doe,67890

Usage:
    python badge_maker.py employees.csv
    python badge_maker.py employees.csv -o badges.pdf
"""

import argparse
import csv
import sys
from pathlib import Path

from reportlab.graphics.barcode import code128
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas


PAGE_W, PAGE_H = LETTER

# Badge cell sized to fit a standard horizontal ID-badge holder window
# (CR80 = 3.375" x 2.125"). Trim along the border line and drop into
# the holder. Tweak these two values if your holder is a different size.
BADGE_W = 3.4 * inch
BADGE_H = 2.15 * inch

COLS, ROWS = 2, 4
GRID_W = COLS * BADGE_W
GRID_H = ROWS * BADGE_H
MARGIN_X = (PAGE_W - GRID_W) / 2
MARGIN_Y = (PAGE_H - GRID_H) / 2

LABEL = "Job Link"  # change to "JobLink" if you prefer one word


def read_badges(csv_path: Path) -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = []
    with csv_path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if not row or all(not c.strip() for c in row):
                continue
            if len(row) < 2:
                raise ValueError(f"Row {i + 1} needs at least two columns: {row!r}")
            name, number = row[0].strip(), row[1].strip()
            if i == 0 and name.lower() in {"name", "employee"} and not number.isdigit():
                continue
            rows.append((name, number))
    if not rows:
        raise ValueError("No badge rows found in CSV.")
    return rows


def draw_badge(c: canvas.Canvas, x: float, y: float, name: str, number: str) -> None:
    # Faint border = cut guide
    c.setStrokeColorRGB(0.85, 0.85, 0.85)
    c.setLineWidth(0.5)
    c.rect(x, y, BADGE_W, BADGE_H)

    cx = x + BADGE_W / 2

    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(cx, y + BADGE_H - 0.35 * inch, name)

    c.setFont("Helvetica", 12)
    c.drawCentredString(cx, y + BADGE_H - 0.7 * inch, LABEL)

    barcode_h = 0.7 * inch
    barcode_y = y + 0.2 * inch
    barcode = code128.Code128(number, barHeight=barcode_h, barWidth=1.2)
    bw = barcode.width
    max_w = BADGE_W - 0.3 * inch
    if bw > max_w:
        scale = max_w / bw
        c.saveState()
        c.translate(cx - (bw * scale) / 2, barcode_y)
        c.scale(scale, 1.0)
        barcode.drawOn(c, 0, 0)
        c.restoreState()
    else:
        barcode.drawOn(c, cx - bw / 2, barcode_y)


def build_pdf(badges: list[tuple[str, str]], out_path: Path) -> None:
    c = canvas.Canvas(str(out_path), pagesize=LETTER)
    per_page = COLS * ROWS
    for i, (name, number) in enumerate(badges):
        slot = i % per_page
        col = slot % COLS
        row = slot // COLS
        x = MARGIN_X + col * BADGE_W
        y = PAGE_H - MARGIN_Y - (row + 1) * BADGE_H
        draw_badge(c, x, y, name, number)
        if slot == per_page - 1 and i < len(badges) - 1:
            c.showPage()
    c.save()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv", type=Path, help="CSV with name,number per row")
    ap.add_argument("-o", "--out", type=Path, default=Path("badges.pdf"))
    args = ap.parse_args()

    if not args.csv.exists():
        print(f"CSV not found: {args.csv}", file=sys.stderr)
        return 1

    badges = read_badges(args.csv)
    build_pdf(badges, args.out)
    print(f"Wrote {len(badges)} badge(s) to {args.out.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
