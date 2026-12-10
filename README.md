# QR გენერატორი · Static QR Generator

<p>
  <a href="https://github.com/kapo-Toolkits/static-qr-generator/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/kapo-Toolkits/static-qr-generator/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white">
  <img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-green.svg">
  <img alt="Platform" src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey">
</p>

დესკტოპ + CLI აპლიკაცია **სტატიკური** QR კოდების შესაქმნელად — PNG, SVG და PDF ფორმატებში, ფერების, ლოგოსა და მასობრივი გენერაციის მხარდაჭერით.

> A desktop + CLI app for generating **static** QR codes (PNG / SVG / PDF) with custom colors, a center logo, live preview, and CSV batch generation.

---

## 🇬🇪 ქართული

### რატომ „არ უქმდება“?
მონაცემი (ბმული/ტექსტი) პირდაპირ QR-შია ჩაწერილი — გარე სერვისი ან სერვერი არ მონაწილეობს. სანამ ბმული, რომელსაც აკოდირებ, ცოცხალია, QR სამუდამოდ მუშაობს.

### ფუნქციები
- 🎨 ფერების მორგება (წინა / ფონი)
- 🖼️ ლოგო ცენტრში
- 👁️ ცოცხალი გადახედვა (GUI)
- 📦 მასობრივი გენერაცია CSV-დან
- 📄 ექსპორტი: **PNG**, **SVG** (ვექტორი), **PDF**

### დაყენება
```bash
# PyPI-სტილის ინსტალაცია (ქმნის `qr` და `qr-gui` ბრძანებებს)
pip install .

# ან — მხოლოდ დამოკიდებულებები, პაკეტის ინსტალაციის გარეშე
pip install -r requirements.txt
```

### გაშვება

**დესკტოპ აპი:**
```bash
qr-gui              # ინსტალაციის შემდეგ
python -m qrgen.app # ინსტალაციის გარეშე (რეპოს საქაღალდიდან)
```

**ბრძანების ხაზიდან:**
```bash
qr "https://example.com" -o site.png
qr "Hello" -o code.svg --format svg
qr "Visit" -o card.pdf --format pdf --logo logo.png
qr --csv sample.csv --out-dir output --format png

# ინსტალაციის გარეშე იგივე მუშაობს ასე:
python -m qrgen.cli "https://example.com" -o site.png
```

### CSV ფორმატი
სათაურის მწკრივი სავალდებულოა, სვეტებით `data` და `name`:
```csv
data,name
https://example.com,website
Hello world,greeting
```

### შენიშვნები
- **ლოგოსთვის** გამოიყენე შეცდომის კორექცია **H** (~30%) — ცენტრის დაფარვის გამო.
- **SVG** ვექტორულია და **ფერსაც და ლოგოსაც უჭერს მხარს** (ლოგო base64-ად ჩაშენდება). უსასრულოდ მასშტაბირებადია — იდეალური ბანერებისა და ბეჭდვისთვის.
- **PDF** 300 DPI-ზე ინახება — პროფესიონალური ბეჭდვისთვის.

---

## 🇬🇧 English

### Why it never expires
The data (URL/text) is encoded **directly inside** the QR — no external service or redirect server is involved. As long as the link you encode stays alive, the QR works forever.

### Features
- 🎨 Custom colors (foreground / background)
- 🖼️ Center logo embedding
- 👁️ Live preview (GUI)
- 📦 Batch generation from CSV
- 📄 Export to **PNG**, **SVG** (vector), and **PDF**

### Install
```bash
# PyPI-style install (adds the `qr` and `qr-gui` commands)
pip install .

# or — dependencies only, without installing the package
pip install -r requirements.txt
```

### Run

**Desktop app:**
```bash
qr-gui               # after install
python -m qrgen.app  # without install (from the repo root)
```

**Command line:**
```bash
qr "https://example.com" -o site.png
qr "Hello" -o code.svg --format svg
qr "Visit" -o card.pdf --format pdf --logo logo.png
qr --csv sample.csv --out-dir output --format png

# Without installing, the same works via:
python -m qrgen.cli "https://example.com" -o site.png
```

### CSV format
A header row is required, with `data` and `name` columns:
```csv
data,name
https://example.com,website
Hello world,greeting
```

### Notes
- For a **logo**, use error correction **H** (~30%) since it covers the center.
- **SVG** is vector and supports **both color and logo** (the logo is embedded as base64). Infinitely scalable — ideal for banners and print.
- **PDF** is saved at 300 DPI for professional printing.

---

## 🧪 ტესტები · Tests
```bash
pip install .[dev]   # ან: pip install pytest
pytest
```

## 📁 პროექტის სტრუქტურა · Project structure
```
qrgen/
  __init__.py    — საჯარო API · public API (generate_png / svg / pdf / from_csv)
  core.py        — გენერაციის ბირთვი · generation core
  cli.py         — ბრძანების ხაზი · CLI (entry point: `qr`)
  app.py         — Tkinter GUI (entry point: `qr-gui`)
tests/           — pytest ტესტები · pytest tests
sample.csv       — ნიმუში მასობრივი გენერაციისთვის · batch-generation sample
pyproject.toml   — პაკეტის კონფიგურაცია · packaging config
requirements.txt — დამოკიდებულებები · dependencies
```

## 📦 დამოკიდებულებები · Dependencies
- [`qrcode[pil]`](https://pypi.org/project/qrcode/) — QR კოდის აგება
- [`Pillow`](https://pypi.org/project/Pillow/) — გამოსახულების დამუშავება
- `tkinter` — GUI-სთვის (Python-ის სტანდარტულ ბიბლიოთეკაშია)

## 📄 ლიცენზია · License
[MIT](LICENSE)
