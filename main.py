#!/usr/bin/env python3
"""Validator dan penyalin gambar entry news-image.

Membaca ``image.png`` yang duduk di sebelah skrip ini, memeriksa bahwa
berkas tersebut memang sebuah PNG 1024x1024 yang utuh (tanda tangan,
dimensi, ukuran, dan CRC tiap chunk), lalu menyalin byte-nya tanpa
perubahan ke ``entry.png`` di dalam direktori output.

Keluar dengan kode 1 dan pesan di stderr bila ada satu pun pemeriksaan
yang gagal; keluar 0 bila penyalinan berhasil. Dua kali jalan selalu
menghasilkan byte yang sama karena tidak ada yang diubah atau
dibangkitkan ulang di sini.
"""

import os
import struct
import sys
import zlib

TARGET_WIDTH = 1024
TARGET_HEIGHT = 1024
SIZE_LIMIT = 1048576
SIGNATURE = b"\x89PNG\r\n\x1a\n"
CHUNK_HEADER = 8
CHUNK_TAIL = 4


def abort(message):
    """Cetak alasan kegagalan ke stderr lalu berhenti dengan kode 1."""
    print("error: " + message, file=sys.stderr)
    raise SystemExit(1)


def check_signature(blob):
    """Pastikan 8 byte pertama cocok dengan tanda tangan resmi PNG."""
    if blob[: len(SIGNATURE)] != SIGNATURE:
        abort("image.png is not a PNG file (bad signature)")


def check_size(blob):
    """Pastikan berkas tidak melewati batas 1 MiB."""
    if len(blob) > SIZE_LIMIT:
        abort(
            "image.png is %d bytes, over the 1048576 byte limit" % len(blob)
        )


def walk_chunks(blob):
    """Telusuri semua chunk, periksa CRC, dan kembalikan dimensi IHDR.

    Mengembalikan (lebar, tinggi) dari chunk IHDR. Menolak berkas bila
    ada chunk yang terpotong, CRC-nya tidak cocok, IHDR bukan chunk
    pertama, atau chunk IEND tidak menutup berkas tepat di akhir.
    """
    offset = len(SIGNATURE)
    first = True
    seen_iend = False
    width = None
    height = None

    while offset < len(blob):
        if seen_iend:
            abort("trailing data after IEND chunk")
        if offset + CHUNK_HEADER > len(blob):
            abort("truncated chunk header at offset %d" % offset)

        payload_len = struct.unpack(">I", blob[offset : offset + 4])[0]
        kind = blob[offset + 4 : offset + 8]
        body_start = offset + CHUNK_HEADER
        body_end = body_start + payload_len
        crc_end = body_end + CHUNK_TAIL

        if crc_end > len(blob):
            abort("truncated chunk %r at offset %d" % (kind, offset))

        stored_crc = struct.unpack(">I", blob[body_end:crc_end])[0]
        actual_crc = zlib.crc32(kind + blob[body_start:body_end]) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            abort("CRC mismatch in chunk %r" % kind)

        if first and kind != b"IHDR":
            abort("first chunk is %r, expected IHDR" % kind)
        first = False

        if kind == b"IHDR":
            if payload_len != 13:
                abort("IHDR payload is %d bytes, expected 13" % payload_len)
            width, height = struct.unpack(
                ">II", blob[body_start : body_start + 8]
            )
            bit_depth = blob[body_start + 8]
            color_type = blob[body_start + 9]
            if bit_depth != 8:
                abort("bit depth is %d, expected 8" % bit_depth)
            if color_type not in (2, 6):
                abort("color type is %d, expected 2 or 6" % color_type)

        if kind == b"IEND":
            seen_iend = True
            if crc_end != len(blob):
                abort("IEND is not the final chunk")

        offset = crc_end

    if width is None:
        abort("no IHDR chunk found")
    if not seen_iend:
        abort("no IEND chunk found")
    return width, height


def check_dimensions(width, height):
    """Pastikan dimensi tepat 1024x1024 piksel."""
    if width != TARGET_WIDTH or height != TARGET_HEIGHT:
        abort(
            "image is %dx%d, expected %dx%d"
            % (width, height, TARGET_WIDTH, TARGET_HEIGHT)
        )


def output_dir():
    """Direktori output dari env, atau /output bila tidak diset."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return chosen


def run():
    here = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(here, "image.png")

    try:
        with open(source_path, "rb") as handle:
            blob = handle.read()
    except OSError as exc:
        abort("cannot read image.png: %s" % exc)

    check_size(blob)
    check_signature(blob)
    width, height = walk_chunks(blob)
    check_dimensions(width, height)

    destination = output_dir()
    try:
        os.makedirs(destination, exist_ok=True)
    except OSError as exc:
        abort("cannot create output directory: %s" % exc)

    target_path = os.path.join(destination, "entry.png")
    try:
        with open(target_path, "wb") as handle:
            handle.write(blob)
    except OSError as exc:
        abort("cannot write entry.png: %s" % exc)

    print("entry.png written (%d bytes, %dx%d)" % (len(blob), width, height))
    return 0


if __name__ == "__main__":
    sys.exit(run())
