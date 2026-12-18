#!/usr/bin/env python3
"""Verify the published historical QR samples against their manifest.

Reads samples/manifest.json and the seven PNGs only; no network access.
Dependencies: Pillow, zxing-cpp.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image
import zxingcpp


ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "samples"
PAYLOAD_PATTERN = re.compile(
    rb"/j\?p=0~\x10([0-9a-z]{4})!3~([0-9]{10})([0-9a-f]{32})!4~\x10([0-9a-z]{4})"
)
UTC_PLUS_8 = timezone(timedelta(hours=8))


def build_payload(short_a: str, timestamp: str, core_hex: str, short_b: str) -> bytes:
    return (
        b"/j?p=0~\x10"
        + short_a.encode("ascii")
        + b"!3~"
        + timestamp.encode("ascii")
        + core_hex.encode("ascii")
        + b"!4~\x10"
        + short_b.encode("ascii")
    )


def main() -> int:
    manifest = json.loads((SAMPLES / "manifest.json").read_text(encoding="utf-8"))
    encoding = manifest["reencode"]
    if (encoding["version"], encoding["error_correction"]) != (4, "M"):
        raise SystemExit("unexpected re-encode parameters")
    entries = manifest["samples"]
    if len(entries) != 7:
        raise SystemExit(f"expected 7 samples, got {len(entries)}")

    for entry in entries:
        short_a = entry["short_a"]
        core_hex = entry["core_hex"]
        short_b = entry["short_b"]
        timestamp = int(entry["payload_timestamp_unix"])
        payload = build_payload(short_a, str(timestamp), core_hex, short_b)
        if len(payload) != 65 or payload.hex() != entry["payload_hex"]:
            raise SystemExit(f"{entry['id']}: payload bytes differ from manifest")
        match = PAYLOAD_PATTERN.fullmatch(payload)
        if match is None or [x.decode("ascii") for x in match.groups()] != [
            short_a,
            str(timestamp),
            core_hex,
            short_b,
        ]:
            raise SystemExit(f"{entry['id']}: payload does not round-trip through field parser")
        if datetime.fromtimestamp(timestamp, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") != entry["payload_time_utc"]:
            raise SystemExit(f"{entry['id']}: UTC timestamp mismatch")
        if datetime.fromtimestamp(timestamp, UTC_PLUS_8).isoformat() != entry["payload_time_utc_plus_8"]:
            raise SystemExit(f"{entry['id']}: UTC+8 timestamp mismatch")

        image_path = SAMPLES / entry["image"]
        raw = image_path.read_bytes()
        if len(raw) != entry["image_bytes"] or hashlib.sha256(raw).hexdigest() != entry["image_sha256"]:
            raise SystemExit(f"{entry['id']}: image hash or size differs from manifest")
        with Image.open(image_path) as image:
            rgb = image.convert("RGB")
            if rgb.size != (encoding["width"], encoding["height"]):
                raise SystemExit(f"{entry['id']}: unexpected image dimensions {rgb.size}")
        results = [
            result
            for result in zxingcpp.read_barcodes(rgb, formats=zxingcpp.BarcodeFormat.QRCode)
            if result.valid
        ]
        if len(results) != 1 or bytes(results[0].bytes) != payload:
            raise SystemExit(f"{entry['id']}: decoded bytes differ from manifest payload")
        print(f"OK {entry['id']} {entry['payload_time_utc_plus_8']} {entry['image_sha256'][:12]}")

    print(f"verified {len(entries)} historical samples")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
