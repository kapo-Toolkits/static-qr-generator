"""
QR გენერატორი — ბრძანების ხაზის ინტერფეისი (GUI-ის ალტერნატივა).

მაგალითები:
    python cli.py "https://example.com" -o site.png
    python cli.py "Hello" -o code.svg --format svg
    python cli.py "Visit us" -o card.pdf --format pdf --logo logo.png
    python cli.py --csv data.csv --out-dir output --format png
"""

from __future__ import annotations

import argparse
import sys

# Windows-ის კონსოლი ხშირად cp1252-ია — ქართულის დასაბეჭდად UTF-8-ზე გადავრთოთ
try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

from . import core as qr_core


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="სტატიკური QR კოდის გენერატორი (არ უქმდება).")
    p.add_argument("data", nargs="?", help="ტექსტი ან ბმული")
    p.add_argument("-o", "--output", help="გამომავალი ფაილი")
    p.add_argument("--format", choices=["png", "svg", "pdf"], default="png")
    p.add_argument("--fill", default="black", help="წინა ფერი")
    p.add_argument("--back", default="white", help="ფონის ფერი")
    p.add_argument("--ec", choices=["L", "M", "Q", "H"], default="H", help="შეცდომის კორექცია")
    p.add_argument("--logo", help="ლოგოს ფაილი (PNG/JPG) — ცენტრში ჩაისმება")
    p.add_argument("--csv", help="მასობრივი რეჟიმი: CSV ფაილი (სვეტებით data,name)")
    p.add_argument("--out-dir", default="output", help="საქაღალდე მასობრივი რეჟიმისთვის")
    args = p.parse_args(argv)

    if args.csv:
        kwargs = dict(ec=args.ec, fill_color=args.fill, back_color=args.back, logo_path=args.logo)
        created = qr_core.generate_from_csv(args.csv, args.out_dir, fmt=args.format, **kwargs)
        print(f"შეიქმნა {len(created)} QR კოდი → {args.out_dir}")
        return 0

    if not args.data:
        p.error("საჭიროა ტექსტი/ბმული, ან --csv მასობრივი რეჟიმისთვის.")
    out = args.output or f"qrcode.{args.format}"

    if args.format == "png":
        qr_core.generate_png(args.data, out, fill_color=args.fill,
                             back_color=args.back, ec=args.ec, logo_path=args.logo)
    elif args.format == "svg":
        qr_core.generate_svg(args.data, out, fill_color=args.fill,
                             back_color=args.back, ec=args.ec, logo_path=args.logo)
    else:
        qr_core.generate_pdf(args.data, out, fill_color=args.fill,
                             back_color=args.back, ec=args.ec, logo_path=args.logo)

    print(f"შენახულია: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
