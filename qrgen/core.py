"""
QR კოდის გენერაციის ბირთვი (core).

ყველა QR აქ სტატიკურია — მონაცემი პირდაპირ კოდშია ჩაწერილი, ამიტომ არასდროს უქმდება.
GUI და CLI ამ მოდულს იძახებენ.

დაყენება:
    pip install "qrcode[pil]" Pillow
"""

from __future__ import annotations

import csv
import os
import re
from typing import Optional

import qrcode
from qrcode.constants import (
    ERROR_CORRECT_L,
    ERROR_CORRECT_M,
    ERROR_CORRECT_Q,
    ERROR_CORRECT_H,
)
from PIL import Image

# შეცდომის კორექციის დონეები. H = ~30% აღდგენადი — საჭიროა ლოგოსთვის.
EC_LEVELS = {
    "L": ERROR_CORRECT_L,  # ~7%
    "M": ERROR_CORRECT_M,  # ~15%
    "Q": ERROR_CORRECT_Q,  # ~25%
    "H": ERROR_CORRECT_H,  # ~30%
}


def _build_qr(data: str, ec: str, box_size: int, border: int) -> qrcode.QRCode:
    qr = qrcode.QRCode(
        version=None,  # ავტომატური ზომა მონაცემის მიხედვით
        error_correction=EC_LEVELS.get(ec, ERROR_CORRECT_H),
        box_size=box_size,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)
    return qr


def _embed_logo(img: Image.Image, logo_path: str, ratio: float = 0.22) -> Image.Image:
    """ლოგოს ჩასმა QR-ის ცენტრში. ratio = ლოგოს წილი QR-ის სიგანიდან."""
    img = img.convert("RGBA")
    logo = Image.open(logo_path).convert("RGBA")

    qr_w, qr_h = img.size
    target = int(qr_w * ratio)
    logo.thumbnail((target, target), Image.LANCZOS)

    # თეთრი ფონი ლოგოს უკან — სკანირებადობის შესანარჩუნებლად
    pad = int(target * 0.12)
    bg = Image.new("RGBA", (logo.width + 2 * pad, logo.height + 2 * pad), (255, 255, 255, 255))
    bg.paste(logo, (pad, pad), logo)

    pos = ((qr_w - bg.width) // 2, (qr_h - bg.height) // 2)
    img.paste(bg, pos, bg)
    return img


def generate_png(
    data: str,
    filename: str,
    *,
    fill_color: str = "black",
    back_color: str = "white",
    ec: str = "H",
    box_size: int = 10,
    border: int = 4,
    logo_path: Optional[str] = None,
) -> str:
    """ქმნის PNG QR-ს. აბრუნებს შენახული ფაილის გზას."""
    qr = _build_qr(data, ec, box_size, border)
    img = qr.make_image(fill_color=fill_color, back_color=back_color).convert("RGBA")

    if logo_path:
        img = _embed_logo(img, logo_path)

    img.save(filename)
    return filename


def generate_svg(
    data: str,
    filename: str,
    *,
    ec: str = "H",
    box_size: int = 10,
    border: int = 4,
    fill_color: str = "black",
    back_color: str = "white",
    logo_path: Optional[str] = None,
) -> str:
    """ქმნის ფერად ვექტორულ SVG QR-ს (უსასრულოდ მასშტაბირებადი, ბეჭდვისთვის იდეალური).

    ხელით აიგება მატრიცის ბაზაზე, ამიტომ ფერებსაც და ლოგოსაც უჭერს მხარს.
    """
    qr = _build_qr(data, ec, box_size, border)
    matrix = qr.get_matrix()
    n = len(matrix)
    bs = box_size
    size = n * bs

    parts = [
        f'<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 {size} {size}" shape-rendering="crispEdges">',
        f'<rect width="{size}" height="{size}" fill="{back_color}"/>',
    ]

    # მუქი მოდულები ერთ <path>-ად — კომპაქტური და სუფთა ვექტორი
    segments = []
    for r, row in enumerate(matrix):
        for c, cell in enumerate(row):
            if cell:
                segments.append(f"M{c * bs} {r * bs}h{bs}v{bs}h-{bs}z")
    if segments:
        parts.append(f'<path d="{"".join(segments)}" fill="{fill_color}"/>')

    # ლოგო — base64-ად ჩაშენებული, ცენტრში თეთრ ფონზე
    if logo_path:
        import base64
        import mimetypes

        with open(logo_path, "rb") as lf:
            b64 = base64.b64encode(lf.read()).decode("ascii")
        mime = mimetypes.guess_type(logo_path)[0] or "image/png"
        lw = int(size * 0.22)
        pad = int(lw * 0.12)
        box = lw + 2 * pad
        pos = (size - box) // 2
        parts.append(
            f'<rect x="{pos}" y="{pos}" width="{box}" height="{box}" '
            f'rx="{pad}" fill="{back_color}"/>'
        )
        parts.append(
            f'<image x="{pos + pad}" y="{pos + pad}" width="{lw}" height="{lw}" '
            f'href="data:{mime};base64,{b64}" '
            f'preserveAspectRatio="xMidYMid meet"/>'
        )

    parts.append("</svg>")

    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
    return filename


def generate_pdf(
    data: str,
    filename: str,
    *,
    fill_color: str = "black",
    back_color: str = "white",
    ec: str = "H",
    box_size: int = 10,
    border: int = 4,
    logo_path: Optional[str] = None,
) -> str:
    """ქმნის PDF-ს PNG-ის რენდერის ბაზაზე (ფერებსა და ლოგოს უჭერს მხარს)."""
    qr = _build_qr(data, ec, box_size, border)
    img = qr.make_image(fill_color=fill_color, back_color=back_color).convert("RGBA")

    if logo_path:
        img = _embed_logo(img, logo_path)

    # PDF-ს RGBA არ უყვარს — გადავიყვანოთ RGB-ში თეთრ ფონზე
    rgb = Image.new("RGB", img.size, "white")
    rgb.paste(img, mask=img.split()[-1])
    rgb.save(filename, "PDF", resolution=300.0)
    return filename


def _safe_name(text: str, fallback: str) -> str:
    """ტექსტიდან ფაილის უსაფრთხო სახელის გამოტანა."""
    name = re.sub(r"[^A-Za-z0-9_\-]+", "_", text).strip("_")
    return name[:40] or fallback


def generate_from_csv(
    csv_path: str,
    out_dir: str,
    *,
    fmt: str = "png",
    data_col: str = "data",
    name_col: Optional[str] = "name",
    **kwargs,
) -> list[str]:
    """მასობრივი გენერაცია CSV-დან.

    CSV უნდა შეიცავდეს სათაურის მწკრივს, მაგ:
        data,name
        https://example.com,site
        Hello world,greeting

    აბრუნებს შექმნილი ფაილების სიას.
    """
    os.makedirs(out_dir, exist_ok=True)
    created: list[str] = []

    gen = {"png": generate_png, "svg": generate_svg, "pdf": generate_pdf}[fmt]

    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if data_col not in (reader.fieldnames or []):
            raise ValueError(f"CSV-ში არ მოიძებნა სვეტი '{data_col}'. სვეტებია: {reader.fieldnames}")

        for i, row in enumerate(reader, start=1):
            data = (row.get(data_col) or "").strip()
            if not data:
                continue
            raw_name = (row.get(name_col) or "").strip() if name_col else ""
            base = _safe_name(raw_name or data, f"qr_{i}")
            out = os.path.join(out_dir, f"{base}.{fmt}")

            gen(data, out, **kwargs)
            created.append(out)

    return created
