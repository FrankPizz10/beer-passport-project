#!/usr/bin/env python3
"""Local artwork vault inventory scanner (Batch 1).

Scans a user-provided local directory of exported artwork and writes a
deterministic, machine-readable manifest plus a findings report. Local only:
no network calls, no Drive access, and output is written only to the exact
local destinations supplied on the command line.

The scanner records facts it can measure (path, size, format, dimensions,
alpha-channel presence, SHA-256). It never infers ownership, approval, role,
or object mappings from a filename. Reviewer knowledge lives in a separate
annotations file keyed by stable asset ID (derived from the content hash) or
full SHA-256, so renames keep their annotations and changed bytes are
detected as orphaned annotations.

Standard library only. Image metadata comes from header parsing; pixels are
never decoded, so transparent-pixel presence is reported as not measured.

Exit codes:
  0  scan completed (per-file problems are reported inside the outputs)
  2  invalid input (missing root, unreadable annotations, unwritable output)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import struct
import sys
from pathlib import Path

TOOL_NAME = "artwork-inventory"
TOOL_VERSION = "0.1.0"
SCHEMA_VERSION = 1

SUPPORTED_FORMATS = ("png", "jpeg", "gif", "webp", "bmp")

# Fields a reviewer may supply through the annotations file. The scanner
# fills every one of these with a neutral default and never guesses.
ANNOTATION_FIELDS = (
    "candidate_role",
    "variant_theme",
    "kind",
    "proposed_slot",
    "group_id",
    "provenance",
    "rights_status",
    "status",
    "notes",
)

ANNOTATION_DEFAULTS = {
    "candidate_role": None,
    "variant_theme": None,
    "kind": "unknown",
    "proposed_slot": None,
    "group_id": None,
    "provenance": {"source_id": None, "source_url": None},
    "rights_status": "unknown",
    "status": "unreviewed",
    "notes": None,
}


class ScanInputError(Exception):
    """Invalid user input; maps to exit code 2."""


class ImageParseError(Exception):
    """A single file could not be parsed; reported, never fatal."""


# --------------------------------------------------------------------------
# Image header parsing (stdlib only, no pixel decoding)
# --------------------------------------------------------------------------

def parse_png(data: bytes) -> tuple[int, int, bool]:
    if len(data) < 8 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ImageParseError("not a PNG signature")
    pos = 8
    width = height = None
    alpha = False
    seen_ihdr = False
    while pos + 8 <= len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        chunk_type = data[pos + 4:pos + 8]
        chunk_data = data[pos + 8:pos + 8 + length]
        if len(chunk_data) < length:
            raise ImageParseError("truncated PNG chunk")
        if chunk_type == b"IHDR":
            if length < 13:
                raise ImageParseError("short IHDR chunk")
            width, height = struct.unpack(">II", chunk_data[:8])
            color_type = chunk_data[9]
            # Color types 4 (gray+alpha) and 6 (RGBA) carry an alpha channel.
            alpha = color_type in (4, 6)
            seen_ihdr = True
        elif chunk_type == b"tRNS":
            # Transparency chunk: alpha information exists even without a
            # dedicated alpha channel.
            alpha = True
        elif chunk_type == b"IDAT":
            break
        pos += 12 + length
    if not seen_ihdr or width is None or height is None:
        raise ImageParseError("PNG has no readable IHDR")
    return width, height, alpha


def parse_jpeg(data: bytes) -> tuple[int, int, bool]:
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        raise ImageParseError("not a JPEG signature")
    pos = 2
    sof_markers = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                   0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ImageParseError("corrupt JPEG marker stream")
        marker = data[pos + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        (length,) = struct.unpack(">H", data[pos + 2:pos + 4])
        if length < 2 or pos + 2 + length > len(data):
            raise ImageParseError("truncated JPEG segment")
        if marker in sof_markers:
            if length < 7:
                raise ImageParseError("short JPEG SOF segment")
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height, False
        if marker == 0xDA:  # start of scan: no SOF found before image data
            break
        pos += 2 + length
    raise ImageParseError("JPEG has no SOF segment")


def parse_gif(data: bytes) -> tuple[int, int, bool]:
    if len(data) < 13 or data[:6] not in (b"GIF87a", b"GIF89a"):
        raise ImageParseError("not a GIF signature")
    width, height = struct.unpack("<HH", data[6:10])
    # Graphic Control Extension: 21 F9 04 <packed> ... ; packed bit 0 is the
    # transparent-color flag. This is a byte scan, so a coincidental match
    # inside image data is possible; it records alpha presence only.
    alpha = False
    idx = data.find(b"\x21\xf9\x04")
    while idx != -1:
        if idx + 4 < len(data) and data[idx + 3] & 0x01:
            alpha = True
            break
        idx = data.find(b"\x21\xf9\x04", idx + 1)
    return width, height, alpha


def parse_webp(data: bytes) -> tuple[int, int, bool]:
    if len(data) < 21 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        raise ImageParseError("not a WebP signature")
    chunk = data[12:16]
    if chunk == b"VP8X":
        if len(data) < 30:
            raise ImageParseError("truncated VP8X chunk")
        flags = data[20]
        alpha = bool(flags & 0x10)
        width = int.from_bytes(data[24:27], "little") + 1
        height = int.from_bytes(data[27:30], "little") + 1
        return width, height, alpha
    if chunk == b"VP8L":
        if len(data) < 25 or data[20] != 0x2F:
            raise ImageParseError("corrupt VP8L header")
        bits = int.from_bytes(data[21:25], "little")
        width = (bits & 0x3FFF) + 1
        height = ((bits >> 14) & 0x3FFF) + 1
        alpha = bool((bits >> 28) & 0x01)
        return width, height, alpha
    if chunk == b"VP8 ":
        # Lossy bitstream: 3-byte frame tag, 3-byte start code, then
        # 14-bit width and height with 2-bit scale each.
        if len(data) < 30 or data[23:26] != b"\x9d\x01\x2a":
            raise ImageParseError("corrupt VP8 header")
        width = struct.unpack("<H", data[26:28])[0] & 0x3FFF
        height = struct.unpack("<H", data[28:30])[0] & 0x3FFF
        return width, height, False
    raise ImageParseError(f"unsupported WebP chunk {chunk!r}")


def parse_bmp(data: bytes) -> tuple[int, int, bool]:
    if len(data) < 26 or data[:2] != b"BM":
        raise ImageParseError("not a BMP signature")
    (dib_size,) = struct.unpack("<I", data[14:18])
    if dib_size >= 40:
        if len(data) < 30:
            raise ImageParseError("truncated BMP header")
        width, height = struct.unpack("<ii", data[18:26])
        (bpp,) = struct.unpack("<H", data[28:30])
        return abs(width), abs(height), bpp == 32
    if dib_size == 12:  # BITMAPCOREHEADER
        width, height = struct.unpack("<HH", data[18:22])
        (bpp,) = struct.unpack("<H", data[24:26])
        return width, height, bpp == 32
    raise ImageParseError(f"unsupported BMP DIB header size {dib_size}")


PARSERS = {
    "png": parse_png,
    "jpeg": parse_jpeg,
    "gif": parse_gif,
    "webp": parse_webp,
    "bmp": parse_bmp,
}

EXTENSION_FORMATS = {
    ".png": "png",
    ".jpg": "jpeg",
    ".jpeg": "jpeg",
    ".gif": "gif",
    ".webp": "webp",
    ".bmp": "bmp",
}


def detect_format(data: bytes) -> str | None:
    """Detect format by magic bytes, never by filename."""
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if data[:2] == b"\xff\xd8":
        return "jpeg"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    if data[:2] == b"BM":
        return "bmp"
    return None


# --------------------------------------------------------------------------
# Scanning
# --------------------------------------------------------------------------

def iter_files(root: Path):
    """Yield (absolute_path, relative_posix_path) in stable sorted order.

    Symlinked directories are not descended. Files are yielded even when
    they are symlinks; the caller decides whether the target stays inside
    the root.
    """
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames.sort()
        # Do not descend into symlinked directories.
        dirnames[:] = [
            d for d in dirnames if not os.path.islink(os.path.join(dirpath, d))
        ]
        for name in sorted(filenames):
            absolute = Path(dirpath) / name
            relative = absolute.relative_to(root).as_posix()
            yield absolute, relative


def asset_id_for(sha256_hex: str) -> str:
    """Stable manifest ID derived from content, so renames keep identity."""
    return "sha256:" + sha256_hex[:16]


def scan_file(absolute: Path, relative: str, root_real: Path) -> dict:
    """Return one manifest entry (asset or error) for a single file."""
    base = {"relative_path": relative, "file_name": absolute.name}
    try:
        real = absolute.resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        return {**base, "error": f"unresolvable path: {exc.strerror or exc}"}
    if root_real not in real.parents and real != root_real:
        return {**base, "error": "resolves outside the scan root; not read"}
    try:
        data = absolute.read_bytes()
    except OSError as exc:
        return {**base, "error": f"unreadable: {exc.strerror or exc}"}

    sha256_hex = hashlib.sha256(data).hexdigest()
    fmt = detect_format(data)
    if fmt is None:
        return {
            **base,
            "byte_size": len(data),
            "sha256": sha256_hex,
            "error": "unsupported format (no known raster signature)",
        }
    try:
        width, height, alpha = PARSERS[fmt](data)
    except ImageParseError as exc:
        return {
            **base,
            "byte_size": len(data),
            "sha256": sha256_hex,
            "detected_format": fmt,
            "error": f"corrupt or unreadable {fmt}: {exc}",
        }

    entry = {
        **base,
        "asset_id": asset_id_for(sha256_hex),
        "byte_size": len(data),
        "format": fmt,
        "width": width,
        "height": height,
        "alpha_channel": alpha,
        # Pixels are never decoded, so this is honestly not measured.
        "transparent_pixels": None,
        "sha256": sha256_hex,
    }
    expected = EXTENSION_FORMATS.get(absolute.suffix.lower())
    if expected is not None and expected != fmt:
        entry["extension_mismatch"] = (
            f"extension suggests {expected}, content is {fmt}"
        )
    for field in ANNOTATION_FIELDS:
        default = ANNOTATION_DEFAULTS[field]
        entry[field] = dict(default) if isinstance(default, dict) else default
    return entry


def load_annotations(path: Path | None) -> dict:
    """Load and lightly validate the reviewer annotations file."""
    if path is None:
        return {}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ScanInputError(f"cannot read annotations: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ScanInputError(f"annotations are not valid JSON: {exc}") from exc
    if not isinstance(raw, dict) or not isinstance(raw.get("annotations"), dict):
        raise ScanInputError(
            "annotations file must be an object with an 'annotations' object"
        )
    if raw.get("schema_version") != SCHEMA_VERSION:
        raise ScanInputError(
            f"annotations schema_version must be {SCHEMA_VERSION}"
        )
    for key, value in raw["annotations"].items():
        if not isinstance(value, dict):
            raise ScanInputError(f"annotation {key!r} must be an object")
        unknown = set(value) - set(ANNOTATION_FIELDS)
        if unknown:
            raise ScanInputError(
                f"annotation {key!r} has unknown fields: {sorted(unknown)}"
            )
    return raw["annotations"]


def apply_annotations(assets: list[dict], annotations: dict) -> list[str]:
    """Merge annotations into assets; return orphaned annotation keys.

    Keys match by asset_id (sha256:<16 hex>) or full SHA-256. A rename keeps
    the hash, so annotations survive it. Changed bytes change the hash, so
    the old annotation matches nothing and is reported as orphaned instead
    of being silently applied to different content.
    """
    matched: set[str] = set()
    for asset in assets:
        for key in (asset["asset_id"], asset["sha256"]):
            if key in annotations:
                matched.add(key)
                for field, value in annotations[key].items():
                    asset[field] = value
    return sorted(set(annotations) - matched)


def build_report(assets: list[dict], errors: list[dict],
                 orphaned: list[str]) -> dict:
    """Findings report. Heuristics are labeled as suggestions only."""
    by_hash: dict[str, list[str]] = {}
    for asset in assets:
        by_hash.setdefault(asset["sha256"], []).append(asset["relative_path"])
    duplicate_groups = [
        {"sha256": sha, "paths": sorted(paths)}
        for sha, paths in sorted(by_hash.items())
        if len(paths) > 1
    ]

    likely_sheets = []
    for asset in assets:
        reasons = []
        if "sheet" in asset["file_name"].lower():
            reasons.append("filename contains 'sheet' (heuristic)")
        width, height = asset["width"], asset["height"]
        if width >= 1600 and height > 0 and width / height >= 1.8:
            reasons.append("very wide large image (heuristic)")
        if reasons and asset["kind"] == "unknown":
            likely_sheets.append(
                {"relative_path": asset["relative_path"], "reasons": reasons}
            )

    incomplete = []
    for asset in assets:
        missing = []
        if asset["candidate_role"] is None:
            missing.append("candidate_role")
        if asset["rights_status"] == "unknown":
            missing.append("rights_status")
        if asset["status"] == "unreviewed":
            missing.append("status")
        if asset["provenance"].get("source_id") is None and \
                asset["provenance"].get("source_url") is None:
            missing.append("provenance")
        if missing:
            incomplete.append(
                {"relative_path": asset["relative_path"], "missing": missing}
            )

    # Day/Night pairing is only checked where a reviewer explicitly grouped
    # assets with group_id; nothing is paired by filename guessing.
    groups: dict[str, set] = {}
    for asset in assets:
        if asset["group_id"]:
            groups.setdefault(asset["group_id"], set()).add(
                asset["variant_theme"]
            )
    unpaired_groups = [
        {"group_id": group_id, "variants_present": sorted(
            v for v in variants if v is not None)}
        for group_id, variants in sorted(groups.items())
        if not {"day", "night"}.issubset(variants)
    ]

    return {
        "schema_version": SCHEMA_VERSION,
        "summary": {
            "assets": len(assets),
            "errors": len(errors),
            "duplicate_groups": len(duplicate_groups),
            "unassigned_roles": sum(
                1 for a in assets if a["candidate_role"] is None
            ),
            "incomplete_metadata": len(incomplete),
            "orphaned_annotations": len(orphaned),
        },
        "errors": errors,
        "duplicate_groups": duplicate_groups,
        "likely_sheets_suggestions": likely_sheets,
        "incomplete_metadata": incomplete,
        "unpaired_day_night_groups": unpaired_groups,
        "orphaned_annotations": orphaned,
    }


def scan(root: Path, annotations: dict) -> tuple[dict, dict]:
    """Scan root and return (manifest, report). Pure read of the root."""
    if not root.exists():
        raise ScanInputError(f"scan root does not exist: {root}")
    if not root.is_dir():
        raise ScanInputError(f"scan root is not a directory: {root}")
    root_real = root.resolve()

    assets: list[dict] = []
    errors: list[dict] = []
    for absolute, relative in iter_files(root):
        entry = scan_file(absolute, relative, root_real)
        if "error" in entry:
            errors.append(entry)
        else:
            assets.append(entry)
    assets.sort(key=lambda a: a["relative_path"])
    errors.sort(key=lambda e: e["relative_path"])

    orphaned = apply_annotations(assets, annotations)
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "tool": {"name": TOOL_NAME, "version": TOOL_VERSION},
        "supported_formats": list(SUPPORTED_FORMATS),
        "assets": assets,
        "errors": errors,
    }
    report = build_report(assets, errors, orphaned)
    return manifest, report


def write_json(path: Path, payload: dict) -> None:
    """Deterministic JSON: sorted keys, fixed indent, trailing newline."""
    text = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    try:
        path.write_text(text, encoding="utf-8")
    except OSError as exc:
        raise ScanInputError(f"cannot write output {path}: {exc}") from exc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME,
        description="Inventory a local artwork directory into a manifest "
                    "and findings report. Local only, no network.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    scan_parser = sub.add_parser("scan", help="scan a local directory")
    scan_parser.add_argument("root", type=Path,
                             help="local directory containing exported artwork")
    scan_parser.add_argument("--out", type=Path, required=True,
                             help="manifest JSON destination (explicit local path)")
    scan_parser.add_argument("--report", type=Path, default=None,
                             help="optional findings report JSON destination")
    scan_parser.add_argument("--annotations", type=Path, default=None,
                             help="optional reviewer annotations JSON")
    args = parser.parse_args(argv)

    try:
        annotations = load_annotations(args.annotations)
        manifest, report = scan(args.root, annotations)
        write_json(args.out, manifest)
        if args.report is not None:
            write_json(args.report, report)
    except ScanInputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    summary = report["summary"]
    print(
        f"scanned {summary['assets']} assets, {summary['errors']} errors, "
        f"{summary['duplicate_groups']} duplicate groups, "
        f"{summary['unassigned_roles']} unassigned roles"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
