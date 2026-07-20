"""QR გენერატორი — სტატიკური QR კოდების პაკეტი.

Static QR code generator: encodes data directly into the code, so it
never expires. Exposes the generation core plus a CLI and a Tkinter GUI.
"""

from __future__ import annotations

from .core import (
    EC_LEVELS,
    generate_from_csv,
    generate_pdf,
    generate_png,
    generate_svg,
)

__version__ = "0.1.0"

__all__ = [
    "EC_LEVELS",
    "generate_png",
    "generate_svg",
    "generate_pdf",
    "generate_from_csv",
    "__version__",
]
