#!/usr/bin/env python3
"""Generate and verify the all-zero placeholder QR shown in this repository.

The payload is fixed in code: it is a format schematic, never a valid issued
attendance token. Dependencies: qrcode[pil], zxing-cpp.
"""
from __future__ import annotations

from pathlib import Path

import qrcode
import zxingcpp
from PIL import Image
from qrcode.constants import ERROR_CORRECT_M

REPO_ROOT = Path(__file__).resolve().parents[1]
OUTPUT = REPO_ROOT / "assets" / "rollcall-qr-template-zero.png"


def zero_template_payload() -> bytes:
    """Return the 65-byte template: 15 fixed bytes + 50 zero placeholders."""
    payload = (
        b"/j?p=0~"
        + b"\x10"
        + b"0000"
        + b"!3~"
        + b"0000000000"  # 10 digits: Unix epoch zero
        + b"0" * 32      # 32 hex chars: 16-byte (128-bit) zero placeholder
        + b"!4~"
        + b"\x10"
        + b"0000"
    )
    if len(payload) != 65:
        raise AssertionError(f"template length is {len(payload)}, expected 65")
    return payload


def main() -> None:
    payload = zero_template_payload()
    qr = qrcode.QRCode(
        version=4,
        error_correction=ERROR_CORRECT_M,
        box_size=18,
        border=4,
    )
    qr.add_data(payload, optimize=1)
    qr.make(fit=True)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    image = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    image.save(OUTPUT, format="PNG", optimize=True)

    results = [r for r in zxingcpp.read_barcodes(Image.open(OUTPUT).convert("RGB")) if r.valid]
    if len(results) != 1 or bytes(results[0].bytes) != payload:
        raise RuntimeError("generated PNG did not round-trip to the fixed zero template")
    print(f"wrote {OUTPUT} ({image.width}x{image.height}); decoded 65 bytes match the zero template")


if __name__ == "__main__":
    main()
