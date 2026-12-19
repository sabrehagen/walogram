import importlib.machinery
import importlib.util
import json
import re
import struct
import sys
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def load_walogram_module():
    script = REPO_ROOT / "walogram"
    loader = importlib.machinery.SourceFileLoader("walogram_mod", str(script))
    spec = importlib.util.spec_from_loader("walogram_mod", loader)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["walogram_mod"] = mod
    loader.exec_module(mod)
    return mod


W = load_walogram_module()

# Exact 27 keys from Quill's src/app_theme/keys.rs
EXPECTED_QUILL_KEYS = {
    "windowBg",
    "windowFg",
    "windowBoldFg",
    "windowSubTextFg",
    "windowBgOver",
    "windowBgRipple",
    "windowBgActive",
    "windowFgActive",
    "windowActiveTextFg",
    "activeButtonBg",
    "activeButtonBgOver",
    "activeButtonFg",
    "attentionButtonFg",
    "boxTextFgError",
    "menuBg",
    "menuSeparatorFg",
    "inputBorderFg",
    "placeholderFg",
    "filterInputInactiveBg",
    "checkboxFg",
    "scrollBarBg",
    "titleBgActive",
    "dialogsBg",
    "dialogsUnreadBgMuted",
    "msgInBg",
    "msgOutBg",
    "msgOutServiceFg",
}

DARK_PURPLE_JSON = {
    "wallpaper": "/tmp/example.png",
    "special": {"background": "#0a0c22", "foreground": "#c3c3c6", "cursor": "#c3c3c6"},
    "colors": {
        "color0": "#0a0c22",
        "color1": "#5935b4",
        "color2": "#6439c4",
        "color3": "#6c40cb",
        "color4": "#7a4ed7",
        "color5": "#8d5ee5",
        "color6": "#9667ee",
        "color7": "#c3c3c6",
        "color8": "#3e3e8f",
        "color9": "#5935b4",
        "color10": "#6439c4",
        "color11": "#6c40cb",
        "color12": "#7a4ed7",
        "color13": "#8d5ee5",
        "color14": "#9667ee",
        "color15": "#c3c3c6",
    },
}

LIGHT_PALETTE_JSON = {
    "wallpaper": "None",
    "special": {"background": "#f3f1ec", "foreground": "#2a2724"},
    "colors": {
        "color0": "#f3f1ec",
        "color1": "#b83b5e",
        "color2": "#3f7d58",
        "color3": "#b87d14",
        "color4": "#2b6cb0",
        "color5": "#7c4dff",
        "color6": "#1b8a99",
        "color7": "#2a2724",
        "color8": "#9a958d",
        "color9": "#b83b5e",
        "color10": "#3f7d58",
        "color11": "#b87d14",
        "color12": "#2b6cb0",
        "color13": "#7c4dff",
        "color14": "#1b8a99",
        "color15": "#2a2724",
    },
}


def decode_quill_solid_png(data: bytes):
    """Mirror Quill's src/app_theme/png.rs solid_color() decoder."""
    assert data.startswith(b"\x89PNG\r\n\x1a\n")
    at = 8
    idat = bytearray()
    while at + 8 <= len(data):
        length = struct.unpack(">I", data[at : at + 4])[0]
        kind = data[at + 4 : at + 8]
        body = data[at + 8 : at + 8 + length]
        crc = struct.unpack(">I", data[at + 8 + length : at + 12 + length])[0]
        assert (zlib.crc32(kind + body) & 0xFFFFFFFF) == crc
        if kind == b"IHDR":
            w, h, depth, ctype = struct.unpack(">IIBB", body[:10])
            assert (w, h, depth, ctype) == (1, 1, 8, 2)
        elif kind == b"IDAT":
            idat.extend(body)
        elif kind == b"IEND":
            break
        at += 12 + length
    row = zlib.decompress(bytes(idat))
    assert len(row) == 4 and row[0] == 0
    return (row[1], row[2], row[3])


class WalogramTests(unittest.TestCase):
    def test_oklch_roundtrip(self):
        for rgb in [(10, 12, 34), (122, 78, 215), (243, 241, 236), (229, 84, 88), (0, 0, 0), (255, 255, 255)]:
            L, C, h = W.rgb_to_oklch(rgb)
            back = W.oklch_to_rgb(L, C, h)
            for a, b in zip(rgb, back):
                self.assertLessEqual(abs(a - b), 1, f"{rgb} -> {back}")

    def test_dark_purple_theme_invariants(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "colors.json"
            p.write_text(json.dumps(DARK_PURPLE_JSON), encoding="utf-8")
            wal = W.load_wal_palette(p)

        theme = W.derive_quill_theme(wal)
        self.assertTrue(theme.is_dark)
        self.assertEqual(set(theme.colors.keys()), EXPECTED_QUILL_KEYS)

        c = lambda k: theme.colors[k][0]
        # Quill dark-mode detection uses dialogsBg HSV value < 128
        self.assertLess(W.hsv_value(c("dialogsBg")), 128)
        # Borders must be subtle dark tones, never glaring white
        self.assertLess(W.contrast_ratio(c("inputBorderFg"), c("windowBg")), 2.4)
        self.assertGreater(W.contrast_ratio(c("inputBorderFg"), c("windowBg")), 1.25)
        self.assertLess(W.contrast_ratio(c("menuSeparatorFg"), c("windowBg")), 2.0)
        # Text stays subtly palette-tinted, softer than pure white, yet crisp on bubbles
        self.assertGreater(W.rgb_to_oklch(c("windowFg"))[1], 0.008)
        self.assertLess(W.rgb_to_oklch(c("windowFg"))[1], 0.02)
        self.assertGreaterEqual(W.rgb_to_oklch(c("windowFg"))[0], 0.87)
        self.assertLess(W.rgb_to_oklch(c("windowFg"))[0], 0.92)
        self.assertGreater(W.rgb_to_oklch(c("windowBoldFg"))[0], W.rgb_to_oklch(c("windowFg"))[0])
        self.assertLess(W.rgb_to_oklch(c("windowBoldFg"))[0], 0.96)
        self.assertGreaterEqual(W.contrast_ratio(c("windowFg"), c("windowBg")), 8.5)
        self.assertGreaterEqual(W.contrast_ratio(c("windowFg"), c("windowBgOver")), 6.5)
        self.assertGreaterEqual(W.contrast_ratio(c("windowFg"), c("msgInBg")), 9.5)
        self.assertGreaterEqual(W.contrast_ratio(c("windowFg"), c("msgOutBg")), 9.0)
        self.assertGreaterEqual(W.contrast_ratio(c("windowBoldFg"), c("windowBg")), 10.0)
        self.assertGreaterEqual(W.contrast_ratio(c("windowBoldFg"), c("windowBgOver")), 7.5)
        self.assertGreaterEqual(W.contrast_ratio(c("windowSubTextFg"), c("windowBg")), 4.5)
        self.assertLess(W.contrast_ratio(c("windowSubTextFg"), c("windowBg")), 5.5)
        self.assertGreaterEqual(W.contrast_ratio(c("windowSubTextFg"), c("filterInputInactiveBg")), 4.5)
        self.assertGreaterEqual(W.contrast_ratio(c("placeholderFg"), c("windowBg")), 3.5)
        self.assertGreaterEqual(W.contrast_ratio(c("windowActiveTextFg"), c("windowBg")), 4.5)
        self.assertGreaterEqual(W.contrast_ratio(c("windowFgActive"), c("windowBgActive")), 4.5)
        self.assertGreaterEqual(W.contrast_ratio(c("attentionButtonFg"), c("windowBg")), 4.5)
        self.assertGreaterEqual(W.contrast_ratio(c("msgOutServiceFg"), c("msgOutBg")), 4.5)
        # Outgoing bubble dark enough for Quill's white outgoing bubble text
        self.assertLess(W.hsl_lightness(c("msgOutBg")), 0.45)
        # Scrollbar preserves translucent alpha
        self.assertEqual(theme.colors["scrollBarBg"][1], 0x55)

    def test_light_theme_invariants(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "colors.json"
            p.write_text(json.dumps(LIGHT_PALETTE_JSON), encoding="utf-8")
            wal = W.load_wal_palette(p)

        theme = W.derive_quill_theme(wal)
        self.assertFalse(theme.is_dark)
        self.assertEqual(set(theme.colors.keys()), EXPECTED_QUILL_KEYS)

        c = lambda k: theme.colors[k][0]
        self.assertGreaterEqual(W.hsv_value(c("dialogsBg")), 128)
        self.assertGreaterEqual(W.contrast_ratio(c("windowFg"), c("windowBg")), 7.0)
        self.assertGreaterEqual(W.contrast_ratio(c("windowSubTextFg"), c("windowBg")), 4.5)
        self.assertGreaterEqual(W.contrast_ratio(c("windowActiveTextFg"), c("windowBg")), 4.5)
        self.assertGreaterEqual(W.contrast_ratio(c("windowFgActive"), c("windowBgActive")), 4.5)
        self.assertGreaterEqual(W.contrast_ratio(c("msgOutServiceFg"), c("msgOutBg")), 4.5)
        # Outgoing bubble light enough for Quill's dark outgoing bubble text
        self.assertGreaterEqual(W.hsl_lightness(c("msgOutBg")), 0.70)

    def test_colors_sh_loader_and_zip_output(self):
        sh_content = "\n".join(
            [
                "wallpaper='/tmp/wp.png'",
                "background='#0a0c22'",
                "foreground='#c3c3c6'",
                *[f"color{i}='{DARK_PURPLE_JSON['colors'][f'color{i}']}'" for i in range(16)],
            ]
        )
        with tempfile.TemporaryDirectory() as tmp:
            sh_path = Path(tmp) / "colors.sh"
            out_path = Path(tmp) / "wal.tdesktop-theme"
            sh_path.write_text(sh_content, encoding="utf-8")

            rc = W.main(["-f", str(sh_path), "-o", str(out_path)])
            self.assertEqual(rc, 0)
            self.assertTrue(out_path.is_file())
            raw = out_path.read_bytes()
            self.assertTrue(raw.startswith(b"PK\x03\x04"))

            with zipfile.ZipFile(out_path) as zf:
                self.assertEqual(set(zf.namelist()), {"colors.tdesktop-theme", "background.png"})
                palette_text = zf.read("colors.tdesktop-theme").decode("utf-8")
                png_rgb = decode_quill_solid_png(zf.read("background.png"))
                self.assertEqual(len(png_rgb), 3)

            # Verify strict Quill parser grammar after stripping // comments
            stripped = re.sub(r"//.*", "", palette_text)
            pairs = re.findall(r"([A-Za-z0-9_]+)\s*:\s*(#[0-9a-fA-F]{6,8})\s*;", stripped)
            self.assertEqual({k for k, _ in pairs}, EXPECTED_QUILL_KEYS)
            # Ensure no leftover non-whitespace garbage outside valid pairs
            remainder = re.sub(r"[A-Za-z0-9_]+\s*:\s*#[0-9a-fA-F]{6,8}\s*;", "", stripped).strip()
            self.assertEqual(remainder, "")

    def test_cached_wal_schemes_if_present(self):
        schemes_dir = Path.home() / ".cache" / "wal" / "schemes"
        if not schemes_dir.is_dir():
            self.skipTest("No cached wal schemes present")
        for scheme_path in sorted(schemes_dir.glob("*.json")):
            wal = W.load_wal_palette(scheme_path)
            theme = W.derive_quill_theme(wal)
            c = lambda k: theme.colors[k][0]
            with self.subTest(scheme=scheme_path.name):
                self.assertEqual(set(theme.colors.keys()), EXPECTED_QUILL_KEYS)
                self.assertGreaterEqual(W.contrast_ratio(c("windowBoldFg"), c("windowBg")), 10.0)
                self.assertGreaterEqual(W.contrast_ratio(c("windowFg"), c("windowBg")), 8.5)
                self.assertGreaterEqual(W.contrast_ratio(c("windowFg"), c("windowBgOver")), 6.5)
                self.assertGreaterEqual(W.contrast_ratio(c("windowFg"), c("msgInBg")), 5.5)
                self.assertGreaterEqual(W.contrast_ratio(c("windowFg"), c("msgOutBg")), 4.8)
                self.assertGreaterEqual(W.contrast_ratio(c("windowSubTextFg"), c("windowBg")), 4.5)
                self.assertGreaterEqual(W.contrast_ratio(c("windowSubTextFg"), c("filterInputInactiveBg")), 4.5)
                self.assertGreaterEqual(W.contrast_ratio(c("windowActiveTextFg"), c("windowBg")), 4.5)
                self.assertGreaterEqual(W.contrast_ratio(c("windowFgActive"), c("windowBgActive")), 4.5)
                self.assertGreaterEqual(W.contrast_ratio(c("attentionButtonFg"), c("windowBg")), 4.5)
                self.assertGreaterEqual(W.contrast_ratio(c("msgOutServiceFg"), c("msgOutBg")), 4.5)
                self.assertLess(W.contrast_ratio(c("inputBorderFg"), c("windowBg")), 2.5)


if __name__ == "__main__":
    unittest.main()
