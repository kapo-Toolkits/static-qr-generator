"""ბირთვის ტესტები · tests for qrgen.core."""

from __future__ import annotations

import pytest
from PIL import Image

from qrgen import core


def test_generate_png_creates_valid_image(tmp_path):
    out = tmp_path / "code.png"
    result = core.generate_png("https://example.com", str(out))

    assert result == str(out)
    assert out.exists() and out.stat().st_size > 0
    with Image.open(out) as img:
        assert img.format == "PNG"
        assert img.size[0] > 0


def test_generate_svg_is_vector_with_colors(tmp_path):
    out = tmp_path / "code.svg"
    core.generate_svg("hello", str(out), fill_color="#123456", back_color="#abcdef")

    text = out.read_text(encoding="utf-8")
    assert text.startswith("<?xml")
    assert "<svg" in text and "</svg>" in text
    assert "<path" in text          # dark modules rendered as a path
    assert "#123456" in text        # custom foreground
    assert "#abcdef" in text        # custom background


def test_generate_pdf_has_pdf_header(tmp_path):
    out = tmp_path / "code.pdf"
    core.generate_pdf("print me", str(out))

    assert out.exists()
    assert out.read_bytes().startswith(b"%PDF")


@pytest.mark.parametrize("fmt", ["png", "svg", "pdf"])
def test_generate_from_csv(tmp_path, fmt):
    csv_file = tmp_path / "data.csv"
    csv_file.write_text(
        "data,name\nhttps://example.com,site\nHello world,greeting\n",
        encoding="utf-8",
    )
    out_dir = tmp_path / "out"

    created = core.generate_from_csv(str(csv_file), str(out_dir), fmt=fmt)

    assert len(created) == 2
    names = {p.rsplit("\\", 1)[-1].rsplit("/", 1)[-1] for p in created}
    assert names == {f"site.{fmt}", f"greeting.{fmt}"}
    for p in created:
        assert (out_dir / p.rsplit("\\", 1)[-1].rsplit("/", 1)[-1]).exists()


def test_generate_from_csv_skips_blank_rows(tmp_path):
    csv_file = tmp_path / "data.csv"
    csv_file.write_text("data,name\n,empty\nvalid,ok\n", encoding="utf-8")
    out_dir = tmp_path / "out"

    created = core.generate_from_csv(str(csv_file), str(out_dir), fmt="png")

    assert len(created) == 1


def test_generate_from_csv_missing_column_raises(tmp_path):
    csv_file = tmp_path / "bad.csv"
    csv_file.write_text("url,label\nhttps://x.com,x\n", encoding="utf-8")

    with pytest.raises(ValueError, match="data"):
        core.generate_from_csv(str(csv_file), str(tmp_path / "out"), fmt="png")


def test_safe_name_sanitizes_and_truncates():
    assert core._safe_name("https://example.com/path", "fb").startswith("https")
    assert core._safe_name("", "fallback") == "fallback"
    assert len(core._safe_name("x" * 100, "fb")) <= 40


def test_ec_levels_cover_all_options():
    assert set(core.EC_LEVELS) == {"L", "M", "Q", "H"}
