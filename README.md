# QR გენერატორი · Static QR Generator

<p>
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
pip install -r requirements.txt
```

### გაშვება

**დესკტოპ აპი:**
```bash
python app.py
```

**ბრძანების ხაზიდან:**
```bash
python cli.py "https://example.com" -o site.png
python cli.py "Hello" -o code.svg --format svg
python cli.py "Visit" -o card.pdf --format pdf --logo logo.png
python cli.py --csv sample.csv --out-dir output --format png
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
pip install -r requirements.txt
```

### Run

**Desktop app:**
```bash
python app.py
```

**Command line:**
```bash
python cli.py "https://example.com" -o site.png
python cli.py "Hello" -o code.svg --format svg
python cli.py "Visit" -o card.pdf --format pdf --logo logo.png
python cli.py --csv sample.csv --out-dir output --format png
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

## 📁 პროექტის სტრუქტურა · Project structure
```
qr_core.py       — გენერაციის ბირთვი · generation core (PNG/SVG/PDF/logo/CSV)
app.py           — Tkinter დესკტოპ აპი · desktop app
cli.py           — ბრძანების ხაზის ინტერფეისი · command-line interface
sample.csv       — ნიმუში მასობრივი გენერაციისთვის · batch-generation sample
requirements.txt — დამოკიდებულებები · dependencies
```

## 📦 დამოკიდებულებები · Dependencies
- [`qrcode[pil]`](https://pypi.org/project/qrcode/) — QR კოდის აგება
- [`Pillow`](https://pypi.org/project/Pillow/) — გამოსახულების დამუშავება
- `tkinter` — GUI-სთვის (Python-ის სტანდარტულ ბიბლიოთეკაშია)

## 📄 ლიცენზია · License
[MIT](LICENSE)
