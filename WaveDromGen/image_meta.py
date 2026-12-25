# coding=utf-8
"""Embed and extract WaveJSON metadata in exported PNG and SVG images."""
from __future__ import annotations

import re
import struct
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

from .model import DocumentError, WaveDocument

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PNG_METADATA_KEY = "WaveJSON"
SVG_METADATA_NS = "https://github.com/Nymph-K/wavedromgen"
SUPPORTED_IMAGE_SUFFIXES = (".png", ".svg")

_FALLBACK_KEYS = ("wavejson", "wavedrom", "json", "description", "comment")


def is_image_path(path: str | Path) -> bool:
    return Path(path).suffix.lower() in SUPPORTED_IMAGE_SUFFIXES


def _looks_like_wavejson(text: str) -> bool:
    stripped = (text or "").strip()
    if not stripped or not stripped.startswith("{"):
        return False
    try:
        parsed = WaveDocument.parse_json_text(stripped)
    except DocumentError:
        return False
    return isinstance(parsed, dict) and "signal" in parsed


# ----------------------------------------------------------------------
# PNG metadata (tEXt / iTXt / zTXt)
# ----------------------------------------------------------------------
def embed_wavejson_in_png_image(image, json_text: str, *, software: str = "") -> None:
    """Attach WaveJSON text metadata to a ``QImage`` before saving as PNG."""
    image.setText(PNG_METADATA_KEY, json_text)
    if software:
        image.setText("Software", software)


def _iter_png_text_chunks(raw: bytes) -> list[tuple[str, str]]:
    """Read PNG ``tEXt``, ``zTXt`` and ``iTXt`` chunks without decoding pixels."""
    if not raw.startswith(PNG_SIGNATURE):
        return []
    chunks: list[tuple[str, str]] = []
    offset = len(PNG_SIGNATURE)
    length_total = len(raw)
    while offset + 12 <= length_total:
        chunk_len = struct.unpack(">I", raw[offset : offset + 4])[0]
        chunk_type = raw[offset + 4 : offset + 8]
        data_start = offset + 8
        data_end = data_start + chunk_len
        if data_end + 4 > length_total:
            break
        data = raw[data_start:data_end]
        offset = data_end + 4
        if chunk_type == b"tEXt":
            nul = data.find(b"\x00")
            if nul > 0:
                key = data[:nul].decode("latin-1", errors="replace")
                val_bytes = data[nul + 1 :]
                try:
                    value = val_bytes.decode("utf-8")
                except UnicodeDecodeError:
                    value = val_bytes.decode("latin-1", errors="replace")
                chunks.append((key, value))
        elif chunk_type == b"zTXt":
            nul = data.find(b"\x00")
            if nul > 0 and nul + 2 <= len(data):
                key = data[:nul].decode("latin-1", errors="replace")
                method = data[nul + 1]
                if method == 0:
                    try:
                        decompressed = zlib.decompress(data[nul + 2 :])
                        try:
                            value = decompressed.decode("utf-8")
                        except UnicodeDecodeError:
                            value = decompressed.decode("latin-1", errors="replace")
                        chunks.append((key, value))
                    except zlib.error:
                        pass
        elif chunk_type == b"iTXt":
            nul = data.find(b"\x00")
            if nul > 0 and nul + 3 <= len(data):
                key = data[:nul].decode("latin-1", errors="replace")
                comp_flag = data[nul + 1]
                comp_method = data[nul + 2]
                rest = data[nul + 3 :]
                lang_end = rest.find(b"\x00")
                if lang_end >= 0:
                    rest = rest[lang_end + 1 :]
                    trans_end = rest.find(b"\x00")
                    if trans_end >= 0:
                        text_bytes = rest[trans_end + 1 :]
                        if comp_flag == 1 and comp_method == 0:
                            try:
                                text_bytes = zlib.decompress(text_bytes)
                            except zlib.error:
                                continue
                        value = text_bytes.decode("utf-8", errors="replace")
                        chunks.append((key, value))
        elif chunk_type == b"IEND":
            break
    return chunks


def extract_wavejson_from_png(path: str | Path) -> str | None:
    """Extract embedded WaveJSON text from a PNG file, if present."""
    raw = Path(path).read_bytes()
    entries = _iter_png_text_chunks(raw)
    if not entries:
        return None
    for key, value in entries:
        if key == PNG_METADATA_KEY and value.strip():
            return value
    for wanted in _FALLBACK_KEYS:
        for key, value in entries:
            if key.strip().lower() == wanted and _looks_like_wavejson(value):
                return value
    for _key, value in entries:
        if _looks_like_wavejson(value):
            return value
    return None


# ----------------------------------------------------------------------
# SVG metadata (<metadata><wavedromgen:wavejson>...)
# ----------------------------------------------------------------------
def _escape_cdata(text: str) -> str:
    return text.replace("]]>", "]]]]><![CDATA[>")


def embed_wavejson_in_svg_text(svg_text: str, json_text: str) -> str:
    """Inject a ``<metadata>`` block carrying ``json_text`` into SVG XML."""
    block = (
        f'<metadata><wavedromgen:wavejson xmlns:wavedromgen="{SVG_METADATA_NS}">'
        f"<![CDATA[{_escape_cdata(json_text)}]]></wavedromgen:wavejson></metadata>"
    )
    existing = re.compile(
        r"<metadata>\s*<wavedromgen:wavejson\b.*?</wavedromgen:wavejson>\s*</metadata>",
        re.DOTALL,
    )
    if existing.search(svg_text):
        return existing.sub(lambda _: block, svg_text, count=1)
    desc_end = re.search(r"</desc\s*>", svg_text, re.IGNORECASE)
    if desc_end is not None:
        pos = desc_end.end()
        return svg_text[:pos] + "\n" + block + svg_text[pos:]
    svg_open = re.search(r"<svg\b[^>]*>", svg_text, re.IGNORECASE | re.DOTALL)
    if svg_open is not None:
        pos = svg_open.end()
        return svg_text[:pos] + "\n" + block + svg_text[pos:]
    return svg_text + "\n" + block


def embed_wavejson_in_svg_file(path: str | Path, json_text: str) -> None:
    file_path = Path(path)
    svg_text = file_path.read_text(encoding="utf-8")
    updated = embed_wavejson_in_svg_text(svg_text, json_text)
    file_path.write_text(updated, encoding="utf-8", newline="\n")


def extract_wavejson_from_svg_text(svg_text: str) -> str | None:
    """Extract embedded WaveJSON text from SVG XML."""
    try:
        root = ET.fromstring(svg_text)
    except ET.ParseError:
        return None
    for elem in root.iter():
        local = elem.tag.rsplit("}", 1)[-1].lower()
        if local == "wavejson":
            text = (elem.text or "").strip()
            if text:
                return elem.text or ""
    for elem in root.iter():
        local = elem.tag.rsplit("}", 1)[-1].lower()
        if local == "script" and (elem.attrib.get("type", "").strip().lower() == "wavedrom"):
            text = (elem.text or "").strip()
            if _looks_like_wavejson(text):
                return text
        if local in ("metadata", "desc"):
            text = (elem.text or "").strip()
            if _looks_like_wavejson(text):
                return text
    return None


def extract_wavejson_from_svg(path: str | Path) -> str | None:
    svg_text = Path(path).read_text(encoding="utf-8-sig")
    return extract_wavejson_from_svg_text(svg_text)


# ----------------------------------------------------------------------
# Unified reader
# ----------------------------------------------------------------------
def extract_wavejson_from_image(path: str | Path) -> str | None:
    """Read embedded WaveJSON text from a PNG or SVG image file."""
    file_path = Path(path)
    raw_head = file_path.read_bytes()[:16]
    if raw_head.startswith(PNG_SIGNATURE) or file_path.suffix.lower() == ".png":
        return extract_wavejson_from_png(file_path)
    if file_path.suffix.lower() == ".svg" or b"<svg" in raw_head.lower() or b"<?xml" in raw_head.lower():
        return extract_wavejson_from_svg(file_path)
    return None
