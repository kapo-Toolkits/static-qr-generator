"""
QR კოდის გენერატორი — დესკტოპ აპლიკაცია (Tkinter).

ფუნქციები:
  • ტექსტი/ბმული → QR (სტატიკური, არასდროს უქმდება)
  • ფერების მორგება (წინა და ფონი)
  • ლოგო ცენტრში
  • ცოცხალი გადახედვა
  • ექსპორტი PNG / SVG / PDF ფორმატებში
  • მასობრივი გენერაცია CSV-დან

გაშვება:
    python app.py
"""

from __future__ import annotations

import os
import tempfile
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox, ttk

from PIL import Image, ImageTk

from . import core as qr_core


class QRApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("QR გენერატორი — სტატიკური (არ უქმდება)")
        self.geometry("760x560")
        self.minsize(720, 520)

        self.fill_color = tk.StringVar(value="#000000")
        self.back_color = tk.StringVar(value="#ffffff")
        self.ec_level = tk.StringVar(value="H")
        self.logo_path = tk.StringVar(value="")
        self._preview_img = None  # ref-ის შესანახად, რომ GC-მ არ წაშალოს

        self._build_ui()
        self._render_preview()

    # ---------- UI ----------
    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=12)
        root.pack(fill="both", expand=True)

        left = ttk.Frame(root)
        left.pack(side="left", fill="both", expand=True)

        right = ttk.Frame(root, width=300)
        right.pack(side="right", fill="y", padx=(12, 0))

        # --- შემავალი მონაცემი ---
        ttk.Label(left, text="ტექსტი ან ბმული:").pack(anchor="w")
        self.text = tk.Text(left, height=5, wrap="word")
        self.text.insert("1.0", "https://example.com")
        self.text.pack(fill="x", pady=(2, 10))
        self.text.bind("<KeyRelease>", lambda e: self._render_preview())

        # --- ფერები ---
        colors = ttk.LabelFrame(left, text="ფერები", padding=8)
        colors.pack(fill="x", pady=4)
        self._color_row(colors, "წინა ფერი:", self.fill_color)
        self._color_row(colors, "ფონის ფერი:", self.back_color)

        # --- ლოგო ---
        logo = ttk.LabelFrame(left, text="ლოგო (არასავალდებულო)", padding=8)
        logo.pack(fill="x", pady=4)
        ttk.Entry(logo, textvariable=self.logo_path).pack(side="left", fill="x", expand=True)
        ttk.Button(logo, text="არჩევა", command=self._pick_logo).pack(side="left", padx=4)
        ttk.Button(logo, text="წაშლა", command=self._clear_logo).pack(side="left")

        # --- შეცდომის კორექცია ---
        ec = ttk.LabelFrame(left, text="შეცდომის კორექცია", padding=8)
        ec.pack(fill="x", pady=4)
        for lvl, desc in [("L", "~7%"), ("M", "~15%"), ("Q", "~25%"), ("H", "~30% (ლოგოსთვის)")]:
            ttk.Radiobutton(ec, text=f"{lvl} {desc}", value=lvl,
                            variable=self.ec_level,
                            command=self._render_preview).pack(side="left", padx=4)

        # --- ექსპორტის ღილაკები ---
        export = ttk.Frame(left)
        export.pack(fill="x", pady=(12, 0))
        ttk.Button(export, text="შენახვა PNG", command=lambda: self._save("png")).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(export, text="შენახვა SVG", command=lambda: self._save("svg")).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(export, text="შენახვა PDF", command=lambda: self._save("pdf")).pack(side="left", expand=True, fill="x", padx=2)

        ttk.Separator(left).pack(fill="x", pady=10)
        ttk.Button(left, text="მასობრივი გენერაცია CSV-დან…", command=self._batch).pack(fill="x")

        # --- გადახედვა ---
        ttk.Label(right, text="გადახედვა").pack(anchor="w")
        self.preview = ttk.Label(right, relief="solid", borderwidth=1)
        self.preview.pack(pady=6)
        ttk.Label(right, text="PNG/PDF — რასტრი (ფერი+ლოგო).\nSVG — ვექტორი (ფერი+ლოგო),\nუსასრულოდ მასშტაბირებადი.",
                  foreground="#666", justify="left").pack(anchor="w")

    def _color_row(self, parent, label, var) -> None:
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=2)
        ttk.Label(row, text=label, width=12).pack(side="left")
        swatch = tk.Label(row, textvariable=var, width=10, relief="solid", borderwidth=1)
        swatch.pack(side="left", padx=4)

        def update_swatch(*_):
            swatch.config(bg=var.get())
        var.trace_add("write", update_swatch)
        update_swatch()

        ttk.Button(row, text="არჩევა",
                   command=lambda: self._pick_color(var)).pack(side="left")

    # ---------- actions ----------
    def _pick_color(self, var) -> None:
        chosen = colorchooser.askcolor(color=var.get())[1]
        if chosen:
            var.set(chosen)
            self._render_preview()

    def _pick_logo(self) -> None:
        path = filedialog.askopenfilename(
            title="აირჩიე ლოგო",
            filetypes=[("სურათები", "*.png *.jpg *.jpeg *.gif *.bmp")],
        )
        if path:
            self.logo_path.set(path)
            if self.ec_level.get() != "H":
                self.ec_level.set("H")  # ლოგო ფარავს ცენტრს — H აუცილებელია
            self._render_preview()

    def _clear_logo(self) -> None:
        self.logo_path.set("")
        self._render_preview()

    def _get_data(self) -> str:
        return self.text.get("1.0", "end").strip()

    def _render_preview(self) -> None:
        data = self._get_data()
        if not data:
            self.preview.config(image="", text="(ცარიელია)")
            return
        try:
            tmp = os.path.join(tempfile.gettempdir(), "qrgen_preview.png")
            qr_core.generate_png(
                data, tmp,
                fill_color=self.fill_color.get(),
                back_color=self.back_color.get(),
                ec=self.ec_level.get(),
                box_size=8,
                logo_path=self.logo_path.get() or None,
            )
            img = Image.open(tmp)
            img.thumbnail((280, 280))
            self._preview_img = ImageTk.PhotoImage(img)
            self.preview.config(image=self._preview_img, text="")
        except Exception as e:  # noqa: BLE001
            self.preview.config(image="", text=f"შეცდომა:\n{e}")

    def _save(self, fmt: str) -> None:
        data = self._get_data()
        if not data:
            messagebox.showwarning("ცარიელი", "ჯერ შეიყვანე ტექსტი ან ბმული.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=f".{fmt}",
            filetypes=[(fmt.upper(), f"*.{fmt}")],
        )
        if not path:
            return
        try:
            if fmt == "png":
                qr_core.generate_png(data, path,
                                     fill_color=self.fill_color.get(),
                                     back_color=self.back_color.get(),
                                     ec=self.ec_level.get(),
                                     logo_path=self.logo_path.get() or None)
            elif fmt == "svg":
                qr_core.generate_svg(data, path,
                                     fill_color=self.fill_color.get(),
                                     back_color=self.back_color.get(),
                                     ec=self.ec_level.get(),
                                     logo_path=self.logo_path.get() or None)
            elif fmt == "pdf":
                qr_core.generate_pdf(data, path,
                                     fill_color=self.fill_color.get(),
                                     back_color=self.back_color.get(),
                                     ec=self.ec_level.get(),
                                     logo_path=self.logo_path.get() or None)
            messagebox.showinfo("შესრულდა", f"შენახულია:\n{path}")
        except Exception as e:  # noqa: BLE001
            messagebox.showerror("შეცდომა", str(e))

    def _batch(self) -> None:
        csv_path = filedialog.askopenfilename(
            title="აირჩიე CSV (სვეტებით: data,name)",
            filetypes=[("CSV", "*.csv")],
        )
        if not csv_path:
            return
        out_dir = filedialog.askdirectory(title="აირჩიე შესანახი საქაღალდე")
        if not out_dir:
            return
        fmt = self._ask_format()
        if not fmt:
            return
        try:
            kwargs = dict(ec=self.ec_level.get(),
                          fill_color=self.fill_color.get(),
                          back_color=self.back_color.get(),
                          logo_path=self.logo_path.get() or None)
            created = qr_core.generate_from_csv(csv_path, out_dir, fmt=fmt, **kwargs)
            messagebox.showinfo("შესრულდა", f"შეიქმნა {len(created)} QR კოდი:\n{out_dir}")
        except Exception as e:  # noqa: BLE001
            messagebox.showerror("შეცდომა", str(e))

    def _ask_format(self) -> str | None:
        win = tk.Toplevel(self)
        win.title("ფორმატი")
        win.transient(self)
        win.grab_set()
        ttk.Label(win, text="აირჩიე ექსპორტის ფორმატი:", padding=10).pack()
        choice = {"v": None}

        def pick(f):
            choice["v"] = f
            win.destroy()

        row = ttk.Frame(win, padding=10)
        row.pack()
        for f in ("png", "svg", "pdf"):
            ttk.Button(row, text=f.upper(), command=lambda f=f: pick(f)).pack(side="left", padx=4)
        win.wait_window()
        return choice["v"]


def main() -> None:
    """GUI entry point (`qr-gui` console script)."""
    QRApp().mainloop()


if __name__ == "__main__":
    main()
