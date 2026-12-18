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


def build_payload(course_base36: str, data: str, rollcall_base36: str) -> bytes:
    return (
        b"/j?p=0~\x10"
        + course_base36.encode("ascii")
        + b"!3~"
        + data.encode("ascii")
        + b"!4~\x10"
        + rollcall_base36.encode("ascii")
    )


def main() -> int:
    manifest = json.loads((SAMPLES / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("schema") != 2:
        raise SystemExit(f"unexpected manifest schema: {manifest.get('schema')}")
    encoding = manifest["reencode"]
    if (encoding["version"], encoding["error_correction"]) != (4, "M"):
        raise SystemExit("unexpected re-encode parameters")
    entries = manifest["samples"]
    if len(entries) != 7:
        raise SystemExit(f"expected 7 samples, got {len(entries)}")

    timestamps = []
    for entry in entries:
        course_base36 = entry["course_id_base36"]
        rollcall_base36 = entry["rollcall_id_base36"]
        timestamp = int(entry["data_timestamp_unix"])
        timestamps.append(timestamp)
        data = f"{timestamp}{entry['data_tail_hex']}"
        if data != entry["data"]:
            raise SystemExit(f"{entry['id']}: data is not timestamp + tail")
        if int(course_base36, 36) != entry["course_id"]:
            raise SystemExit(f"{entry['id']}: courseId base36 mismatch")
        if int(rollcall_base36, 36) != entry["rollcall_id"]:
            raise SystemExit(f"{entry['id']}: rollcallId base36 mismatch")
        if course_base36 != course_base36.lower() or rollcall_base36 != rollcall_base36.lower():
            raise SystemExit(f"{entry['id']}: base36 ids must be lowercase")

        payload = build_payload(course_base36, data, rollcall_base36)
        if len(payload) != 65 or payload.hex() != entry["payload_hex"]:
            raise SystemExit(f"{entry['id']}: payload bytes differ from manifest")
        match = PAYLOAD_PATTERN.fullmatch(payload)
        if match is None or [x.decode("ascii") for x in match.groups()] != [
            course_base36,
            str(timestamp),
            entry["data_tail_hex"],
            rollcall_base36,
        ]:
            raise SystemExit(f"{entry['id']}: payload does not round-trip through field parser")
        if datetime.fromtimestamp(timestamp, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") != entry["data_time_utc"]:
            raise SystemExit(f"{entry['id']}: UTC timestamp mismatch")
        if datetime.fromtimestamp(timestamp, UTC_PLUS_8).isoformat() != entry["data_time_utc_plus_8"]:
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
        print(
            f"OK {entry['id']} {entry['data_time_utc_plus_8']} "
            f"course={entry['course_id']} rollcall={entry['rollcall_id']} {entry['image_sha256'][:12]}"
        )

    if timestamps != sorted(timestamps) or len(set(timestamps)) != len(timestamps):
        raise SystemExit("samples are not strictly ascending by payload time")
    print(f"verified {len(entries)} historical samples in chronological order")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
