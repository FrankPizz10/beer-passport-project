"""Tests for the Batch 1 artwork inventory scanner.

All fixtures are small synthetic images generated in this file. No real
artwork, no network, no files outside the temporary scan root.
"""
import json
import os
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import artwork_inventory as inv


# ---------------------------------------------------------------------------
# Synthetic image generators (headers only need to be honestly parseable)
# ---------------------------------------------------------------------------

def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)


def make_png(width=4, height=3, color_type=6, trns=False):
    ihdr = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
    raw = b"".join(b"\x00" + b"\x7f" * (width * channels) for _ in range(height))
    parts = [b"\x89PNG\r\n\x1a\n", _png_chunk(b"IHDR", ihdr)]
    if trns:
        parts.append(_png_chunk(b"tRNS", b"\x00\x00"))
    parts.append(_png_chunk(b"IDAT", zlib.compress(raw)))
    parts.append(_png_chunk(b"IEND", b""))
    return b"".join(parts)


def make_jpeg(width=640, height=480):
    app0 = b"\xff\xe0" + struct.pack(">H", 16) + b"JFIF\x00" + b"\x00" * 9
    sof = (
        b"\xff\xc0" + struct.pack(">H", 17) + b"\x08"
        + struct.pack(">HH", height, width) + b"\x03" + b"\x00" * 9
    )
    return b"\xff\xd8" + app0 + sof + b"\xff\xd9"


def make_gif(width=10, height=10, transparent=False):
    header = b"GIF89a" + struct.pack("<HH", width, height) + b"\x00\x00\x00"
    gce = b""
    if transparent:
        gce = b"\x21\xf9\x04\x01\x00\x00\x00\x00"
    return header + gce + b"\x3b"


def make_webp_vp8x(width=100, height=50, alpha=True):
    flags = 0x10 if alpha else 0x00
    payload = (
        bytes([flags]) + b"\x00\x00\x00"
        + (width - 1).to_bytes(3, "little")
        + (height - 1).to_bytes(3, "little")
    )
    chunk = b"VP8X" + struct.pack("<I", len(payload)) + payload
    return b"RIFF" + struct.pack("<I", 4 + len(chunk)) + b"WEBP" + chunk


def make_webp_vp8l(width=17, height=9, alpha=True):
    bits = (width - 1) | ((height - 1) << 14) | ((1 if alpha else 0) << 28)
    payload = b"\x2f" + bits.to_bytes(4, "little")
    chunk = b"VP8L" + struct.pack("<I", len(payload)) + payload
    return b"RIFF" + struct.pack("<I", 4 + len(chunk)) + b"WEBP" + chunk


def make_bmp(width=8, height=8, bpp=32):
    dib = struct.pack("<IiiHH", 40, width, height, 1, bpp) + b"\x00" * 24
    header = b"BM" + struct.pack("<IHHI", 14 + len(dib), 0, 0, 14 + len(dib))
    return header + dib


class ScannerTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "vault"
        self.root.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, relative, data: bytes) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def scan(self, annotations=None):
        return inv.scan(self.root, annotations or {})


class TestParsing(ScannerTestCase):
    def test_supported_formats_dimensions_and_alpha(self):
        self.write("a.png", make_png(4, 3, color_type=6))       # RGBA
        self.write("b.png", make_png(4, 3, color_type=2))       # RGB opaque
        self.write("c.png", make_png(4, 3, color_type=2, trns=True))
        self.write("d.jpg", make_jpeg(640, 480))
        self.write("e.gif", make_gif(10, 10, transparent=True))
        self.write("f.gif", make_gif(10, 10, transparent=False))
        self.write("g.webp", make_webp_vp8x(100, 50, alpha=True))
        self.write("h.webp", make_webp_vp8l(17, 9, alpha=False))
        self.write("i.bmp", make_bmp(8, 8, bpp=32))
        self.write("j.bmp", make_bmp(8, 8, bpp=24))

        manifest, report = self.scan()
        by_name = {a["file_name"]: a for a in manifest["assets"]}
        self.assertEqual(report["summary"]["errors"], 0)
        self.assertEqual(len(by_name), 10)

        self.assertTrue(by_name["a.png"]["alpha_channel"])
        self.assertFalse(by_name["b.png"]["alpha_channel"])
        self.assertTrue(by_name["c.png"]["alpha_channel"])
        self.assertEqual((by_name["d.jpg"]["width"], by_name["d.jpg"]["height"]),
                         (640, 480))
        self.assertFalse(by_name["d.jpg"]["alpha_channel"])
        self.assertTrue(by_name["e.gif"]["alpha_channel"])
        self.assertFalse(by_name["f.gif"]["alpha_channel"])
        self.assertEqual((by_name["g.webp"]["width"], by_name["g.webp"]["height"]),
                         (100, 50))
        self.assertTrue(by_name["g.webp"]["alpha_channel"])
        self.assertEqual((by_name["h.webp"]["width"], by_name["h.webp"]["height"]),
                         (17, 9))
        self.assertFalse(by_name["h.webp"]["alpha_channel"])
        self.assertTrue(by_name["i.bmp"]["alpha_channel"])
        self.assertFalse(by_name["j.bmp"]["alpha_channel"])
        # Transparency is never asserted without measuring pixels.
        for asset in manifest["assets"]:
            self.assertIsNone(asset["transparent_pixels"])

    def test_no_inference_from_filename(self):
        self.write("Scene - Daytona - Night (Gold on Navy).png", make_png())
        manifest, _ = self.scan()
        asset = manifest["assets"][0]
        self.assertIsNone(asset["candidate_role"])
        self.assertIsNone(asset["variant_theme"])
        self.assertEqual(asset["kind"], "unknown")
        self.assertEqual(asset["rights_status"], "unknown")
        self.assertEqual(asset["status"], "unreviewed")

    def test_extension_mismatch_reported_content_wins(self):
        self.write("actually-a-png.jpg", make_png())
        manifest, _ = self.scan()
        asset = manifest["assets"][0]
        self.assertEqual(asset["format"], "png")
        self.assertIn("extension_mismatch", asset)


class TestErrorsAndOrdering(ScannerTestCase):
    def test_corrupt_and_unsupported_reported_not_fatal(self):
        self.write("good.png", make_png())
        self.write("corrupt.png", b"\x89PNG\r\n\x1a\n" + b"\x00" * 4)
        self.write("notes.txt", b"hello")
        self.write("vector.svg", b"<svg xmlns='http://www.w3.org/2000/svg'/>")
        manifest, report = self.scan()
        self.assertEqual(len(manifest["assets"]), 1)
        error_names = {e["file_name"] for e in manifest["errors"]}
        self.assertEqual(error_names, {"corrupt.png", "notes.txt", "vector.svg"})
        self.assertEqual(report["summary"]["errors"], 3)

    def test_nested_paths_stable_sorted_order(self):
        self.write("z/last.png", make_png())
        self.write("a/first.png", make_png(5, 5))
        self.write("a/nested/mid.png", make_png(6, 6))
        self.write("top.png", make_png(7, 7))
        manifest, _ = self.scan()
        paths = [a["relative_path"] for a in manifest["assets"]]
        self.assertEqual(paths, sorted(paths))
        self.assertIn("a/nested/mid.png", paths)

    def test_deterministic_output(self):
        self.write("x.png", make_png())
        self.write("y.jpg", make_jpeg())
        first_manifest, first_report = self.scan()
        second_manifest, second_report = self.scan()
        encode = lambda payload: json.dumps(payload, indent=2, sort_keys=True)
        self.assertEqual(encode(first_manifest), encode(second_manifest))
        self.assertEqual(encode(first_report), encode(second_report))

    def test_symlink_outside_root_not_read(self):
        outside = Path(self._tmp.name) / "outside.png"
        outside.write_bytes(make_png())
        try:
            os.symlink(outside, self.root / "escape.png")
        except OSError:
            self.skipTest("symlinks unavailable")
        self.write("inside.png", make_png(9, 9))
        manifest, _ = self.scan()
        self.assertEqual([a["file_name"] for a in manifest["assets"]],
                         ["inside.png"])
        self.assertEqual(len(manifest["errors"]), 1)
        self.assertIn("outside the scan root", manifest["errors"][0]["error"])


class TestDuplicatesAndAnnotations(ScannerTestCase):
    def test_duplicate_bytes_reported_not_merged(self):
        data = make_png()
        self.write("one.png", data)
        self.write("copy/two.png", data)
        manifest, report = self.scan()
        self.assertEqual(len(manifest["assets"]), 2)
        self.assertEqual(report["summary"]["duplicate_groups"], 1)
        group = report["duplicate_groups"][0]
        self.assertEqual(group["paths"], ["copy/two.png", "one.png"])
        # Same content, same stable ID; both entries remain in the manifest.
        ids = {a["asset_id"] for a in manifest["assets"]}
        self.assertEqual(len(ids), 1)

    def test_annotation_merge_and_missing_metadata(self):
        self.write("scene.png", make_png())
        manifest, report = self.scan()
        asset_id = manifest["assets"][0]["asset_id"]
        self.assertEqual(report["summary"]["unassigned_roles"], 1)
        self.assertEqual(report["summary"]["incomplete_metadata"], 1)

        annotations = {
            asset_id: {
                "candidate_role": "scene",
                "variant_theme": "night",
                "kind": "individual",
                "proposed_slot": "collection_card.scene",
                "group_id": "scene:example",
                "provenance": {"source_id": "synthetic-1", "source_url": None},
                "rights_status": "owned",
                "status": "candidate",
                "notes": "synthetic fixture",
            }
        }
        manifest, report = self.scan(annotations)
        asset = manifest["assets"][0]
        self.assertEqual(asset["candidate_role"], "scene")
        self.assertEqual(asset["rights_status"], "owned")
        self.assertEqual(report["summary"]["unassigned_roles"], 0)
        self.assertEqual(report["summary"]["incomplete_metadata"], 0)
        # Grouped with only a night variant: pairing gap is reported.
        self.assertEqual(len(report["unpaired_day_night_groups"]), 1)
        self.assertEqual(
            report["unpaired_day_night_groups"][0]["variants_present"], ["night"]
        )

    def test_day_night_pair_complete_when_both_grouped(self):
        self.write("day.png", make_png(4, 3))
        self.write("night.png", make_png(5, 3))
        manifest, _ = self.scan()
        ids = {a["file_name"]: a["asset_id"] for a in manifest["assets"]}
        annotations = {
            ids["day.png"]: {"group_id": "scene:example", "variant_theme": "day"},
            ids["night.png"]: {"group_id": "scene:example",
                               "variant_theme": "night"},
        }
        _, report = self.scan(annotations)
        self.assertEqual(report["unpaired_day_night_groups"], [])

    def test_rename_keeps_annotation_changed_bytes_orphans_it(self):
        path = self.write("before.png", make_png())
        manifest, _ = self.scan()
        asset_id = manifest["assets"][0]["asset_id"]
        annotations = {asset_id: {"candidate_role": "scene"}}

        path.rename(self.root / "after.png")
        manifest, report = self.scan(annotations)
        self.assertEqual(manifest["assets"][0]["candidate_role"], "scene")
        self.assertEqual(report["orphaned_annotations"], [])

        (self.root / "after.png").write_bytes(make_png(9, 9))
        manifest, report = self.scan(annotations)
        self.assertIsNone(manifest["assets"][0]["candidate_role"])
        self.assertEqual(report["orphaned_annotations"], [asset_id])

    def test_likely_sheet_is_suggestion_only(self):
        self.write("Glassware - Full Set Sheet.png", make_png(800, 600))
        self.write("wide.png", make_png(2240, 1136))
        manifest, report = self.scan()
        suggested = {s["relative_path"]
                     for s in report["likely_sheets_suggestions"]}
        self.assertEqual(
            suggested, {"Glassware - Full Set Sheet.png", "wide.png"})
        for asset in manifest["assets"]:
            self.assertEqual(asset["kind"], "unknown")


class TestCli(ScannerTestCase):
    def test_invalid_root_exit_code(self):
        code = inv.main([
            "scan", str(self.root / "does-not-exist"),
            "--out", str(Path(self._tmp.name) / "m.json"),
        ])
        self.assertEqual(code, 2)

    def test_root_must_be_directory(self):
        file_path = self.write("a.png", make_png())
        code = inv.main([
            "scan", str(file_path),
            "--out", str(Path(self._tmp.name) / "m.json"),
        ])
        self.assertEqual(code, 2)

    def test_writes_only_to_supplied_destinations(self):
        self.write("a.png", make_png())
        out_dir = Path(self._tmp.name) / "out"
        out_dir.mkdir()
        code = inv.main([
            "scan", str(self.root),
            "--out", str(out_dir / "manifest.json"),
            "--report", str(out_dir / "report.json"),
        ])
        self.assertEqual(code, 0)
        self.assertEqual(
            sorted(p.name for p in out_dir.iterdir()),
            ["manifest.json", "report.json"],
        )
        # The scan root itself is untouched.
        self.assertEqual([p.name for p in self.root.iterdir()], ["a.png"])

    def test_invalid_annotations_exit_code(self):
        self.write("a.png", make_png())
        bad = Path(self._tmp.name) / "bad.json"
        bad.write_text(json.dumps(
            {"schema_version": 1,
             "annotations": {"sha256:0123456789abcdef": {"bogus": 1}}}
        ))
        code = inv.main([
            "scan", str(self.root),
            "--out", str(Path(self._tmp.name) / "m.json"),
            "--annotations", str(bad),
        ])
        self.assertEqual(code, 2)


class TestExamples(unittest.TestCase):
    def test_example_files_are_synthetic_and_well_formed(self):
        examples = Path(__file__).parent.parent / "examples"
        manifest = json.loads(
            (examples / "manifest.example.json").read_text())
        self.assertEqual(manifest["schema_version"], 1)
        required = {
            "asset_id", "relative_path", "file_name", "byte_size", "format",
            "width", "height", "alpha_channel", "transparent_pixels",
            "sha256", "candidate_role", "variant_theme", "kind",
            "proposed_slot", "group_id", "provenance", "rights_status",
            "status", "notes",
        }
        for asset in manifest["assets"]:
            self.assertTrue(required.issubset(asset.keys()))
            self.assertIn("synthetic", asset["relative_path"])
        annotations = json.loads(
            (examples / "annotations.example.json").read_text())
        self.assertEqual(annotations["schema_version"], 1)
        for key, value in annotations["annotations"].items():
            self.assertTrue(
                key.startswith("sha256:") or len(key) == 64)
            self.assertTrue(set(value).issubset(set(inv.ANNOTATION_FIELDS)))


if __name__ == "__main__":
    unittest.main()
