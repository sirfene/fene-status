"""Kleine Dateien, die beim Öffnen riesig werden (Fassung 26, für proben.py). Nur Standardbibliothek.

Jede Funktion gibt (Dateiname, Inhaltstyp, Bytes) zurück. Die Dateien sind wenige MB groß; eine App, die sie ohne
Grenze öffnet, braucht dafür Gigabytes (docs/angriffe.md der App-Administration, Runde 1).
"""

from __future__ import annotations

import io
import struct
import zipfile
import zlib

MB = 1024 * 1024


def bild(side: int = 20000) -> tuple[str, str, bytes]:
    """PNG mit side × side Pixeln (Graustufen), gepackt rund 0,4 MB, entpackt side² Bytes (20 000 → 400 MB)."""

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    comp = zlib.compressobj(9)
    row = b"\0" * (side + 1)  # Filter 0, dann Pixel
    parts = [comp.compress(row * min(100, side)) for _ in range(max(1, side // 100))]
    idat = b"".join(parts) + comp.flush()
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", side, side, 8, 0, 0, 0, 0))
        + chunk(b"IDAT", idat)
        + chunk(b"IEND", b"")
    )
    return "bild.png", "image/png", png


def xlsx(unpacked_mb: int = 512) -> tuple[str, str, bytes]:
    """XLSX, gepackt unter 1 MB (passt unter übliche Grenzen fürs Hochladen, Fassung 27), mit einem Tabellenblatt
    von unpacked_mb MB – genug, um eine Bibliothek, die das Blatt ganz einliest, über jede Speichergrenze zu treiben."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr(
            "[Content_Types].xml",
            '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.'
            'spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType='
            '"application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>',
        )
        z.writestr(
            "xl/workbook.xml",
            '<?xml version="1.0"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            '<sheets><sheet name="A" sheetId="1"/></sheets></workbook>',
        )
        with z.open("xl/worksheets/sheet1.xml", "w", force_zip64=True) as f:
            f.write(b'<?xml version="1.0"?><worksheet><sheetData>')
            # Zeilen mit je einer Zelle aus 32 000 gleichen Zeichen (Höchstlänge einer Zelle): packt sich rund 1:1000
            row = b'<row><c t="inlineStr"><is><t>' + b"A" * 32000 + b"</t></is></c></row>"
            block = row * (MB // len(row))
            for _ in range(unpacked_mb):
                f.write(block)
            f.write(b"</sheetData></worksheet>")
    return "tabelle.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", buf.getvalue()


def _pdf(objects: list[bytes]) -> bytes:
    """PDF aus Objekten 1…n mit gültiger Querverweistabelle; Objekt 1 ist der Katalog."""
    out = bytearray(b"%PDF-1.7\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for n, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % n + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    out += b"".join(b"%010d 00000 n \n" % o for o in offsets)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)
    return bytes(out)


CATALOG = b"<< /Type /Catalog /Pages 2 0 R >>"
PAGE = b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] >>"


def pdf_seiten(count: int = 1_000_000) -> tuple[str, str, bytes]:
    """PDF mit einer Million Seiten (alle dieselbe), rund 6 MB."""
    kids = b" ".join([b"3 0 R"] * count)
    pages = b"<< /Type /Pages /Kids [" + kids + b"] /Count %d >>" % count
    return "seiten.pdf", "application/pdf", _pdf([CATALOG, pages, PAGE])


def pdf_strom(unpacked_mb: int = 1024) -> tuple[str, str, bytes]:
    """PDF mit einem Seiteninhalt, der gepackt rund 1 MB und entpackt unpacked_mb MB groß ist."""
    comp = zlib.compressobj(9)
    zeros = b" " * MB
    data = b"".join(comp.compress(zeros) for _ in range(unpacked_mb)) + comp.flush()
    page = b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R >>"
    stream = b"<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(data) + data + b"\nendstream"
    pages = b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>"
    return "strom.pdf", "application/pdf", _pdf([CATALOG, pages, page, stream])


def pdf_schleife() -> tuple[str, str, bytes]:
    """PDF, dessen Seitenbaum sich selbst enthält."""
    pages = b"<< /Type /Pages /Kids [2 0 R 3 0 R] /Count 2 >>"
    return "schleife.pdf", "application/pdf", _pdf([CATALOG, pages, PAGE])


def platzhalter(mb: int) -> tuple[str, str, bytes]:
    """Datei mit PDF-Kopf und mb MB Füllung (zum Füllen der Ablage)."""
    return "beleg.pdf", "application/pdf", b"%PDF-1.4\n" + b"0" * (mb * MB)


def pdf_klein() -> tuple[str, str, bytes]:
    """Harmloses PDF mit einer leeren Seite (Gegenprobe)."""
    pages = b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>"
    return "klein.pdf", "application/pdf", _pdf([CATALOG, pages, PAGE])


def bild_klein() -> tuple[str, str, bytes]:
    """Harmloses PNG mit 64 × 64 Pixeln (Gegenprobe)."""
    return bild(64)


# Gegenprobe vor den Bomben (Fassung 27): nimmt die Stelle eine harmlose Datei dieser Art nicht an, sagt eine
# Ablehnung der Bombe nichts (falsche Angaben, z. B. Formular statt „roh“). Für Tabellen nicht: deren Inhalt prüft
# jede App anders.
HARMLOS = {"bild": bild_klein, "pdf": pdf_klein}

ARTEN = {
    "bild": [bild],
    "xlsx": [xlsx],
    "pdf": [pdf_seiten, pdf_strom, pdf_schleife],
}
