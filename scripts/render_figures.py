#!/usr/bin/env python3
"""Draw one poster per featured project.

Every poster shows data its project really produced. The data is in data/figures.json, each entry
with its source; how to capture it again is in docs/MAINTAINING.md. Nothing here uses the network,
and the same input always gives the same files:

    python3 scripts/render_figures.py                   # writes assets/posters/*.svg
    python3 scripts/render_figures.py --sounds <dir>    # first re-read the waveforms from <dir>/<sound>.wav

The header and the repoville poster contain a screenshot; scripts/render_scenes.py makes those.
"""

from __future__ import annotations

import argparse
import array
import json
import sys
import wave
from html import escape
from pathlib import Path

from build_profile import ROOT, write

SOURCE = ROOT / "data" / "figures.json"
POSTERS = ROOT / "assets" / "posters"
W, H, PAD, LEFT = 420, 300, 5, 24
INK = "#14172F"


# ---------------------------------------------------------------- typesetting
# Text is shaped with HarfBuzz and written out as outlines, so the panel looks the
# same everywhere: GitHub serves SVGs as images, which can't load web fonts reliably.

FONTS = ROOT / "fonts"
_faces: dict = {}


def _face(name: str):
    if name not in _faces:
        import uharfbuzz as hb
        from fontTools.ttLib import TTFont
        data = (FONTS / f"{name}.ttf").read_bytes()
        font = hb.Font(hb.Face(data))
        tt = TTFont(FONTS / f"{name}.ttf")
        _faces[name] = (font, tt.getGlyphSet(), tt["head"].unitsPerEm, tt.getGlyphOrder())
    return _faces[name]


def text_width(s: str, font: str, size: float, tracking: float = 0) -> float:
    return _shape(s, font, size, tracking)[1]


def _shape(s: str, font: str, size: float, tracking: float):
    import uharfbuzz as hb
    hbfont, _, upem, order = _face(font)
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(hbfont, buf, {"kern": True, "liga": True})
    scale = size / upem
    glyphs, x = [], 0.0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        glyphs.append((order[info.codepoint], x + pos.x_offset * scale, pos.y_offset * scale))
        x += pos.x_advance * scale + tracking
    return glyphs, x - tracking if glyphs else 0.0


def text(s: str, x: float, y: float, font: str, size: float, fill: str,
         anchor: str = "start", tracking: float = 0) -> str:
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    _, glyphset, upem, _ = _face(font)
    glyphs, width = _shape(s, font, size, tracking)
    x0 = x - {"start": 0, "middle": width / 2, "end": width}[anchor]
    scale = size / upem
    pen = SVGPathPen(glyphset, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for name, gx, gy in glyphs:
        glyphset[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x0 + gx, y - gy)))
    d = pen.getCommands()
    return f'<path fill="{fill}" d="{d}"><title>{escape(s)}</title></path>' if d else ""


DISPLAY, SANS, MONO = "Geist-SemiBold", "Geist-Regular", "GeistMono-Regular"


# ---------------------------------------------------------------- posters

def rect(x: float, y: float, w: float, h: float, fill: str = INK, extra: str = "") -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"{extra}/>'


def poster(name: str, claim: str, colour: str, label: str, art: list[str]) -> str:
    """A coloured card: name, one sentence, one drawing that may run off the edges."""
    head = [text(name, LEFT, 56, DISPLAY, 38, INK, tracking=-1.1), text(claim, LEFT, 86, SANS, 17, INK)]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-PAD} {-PAD} {W + 2 * PAD} {H + 2 * PAD}" '
            f'width="{W + 2 * PAD}" height="{H + 2 * PAD}" role="img" aria-label="{escape(label)}">\n'
            f'<clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath>\n<g clip-path="url(#card)">\n'
            + "\n".join([rect(0, 0, W, H, colour), *head, *art]) + "\n</g>\n</svg>\n")


def plinkfx(d: dict, colour: str):
    """The explosion sound."""
    s = next(s for s in d["sounds"] if s["name"] == "explosion")
    step, mid, half = (W - LEFT) / len(s["peaks"]), 196, 96
    top = [f"{LEFT + i * step:.1f},{mid - max(hi, 0.02) * half:.1f}" for i, (_, hi) in enumerate(s["peaks"])]
    low = [f"{LEFT + i * step:.1f},{mid - min(lo, -0.02) * half:.1f}" for i, (lo, _) in enumerate(s["peaks"])]
    return "Game sounds, written as code.", [f'<polygon points="{" ".join(top + low[::-1])}" fill="{INK}"/>']


def hexvero(d: dict, colour: str):
    """One member that was added between two builds, one that was removed."""
    added, removed = (next(r["name"].split(".")[-1] for r in d["rows"] if r["sign"] == s) for s in "+−")
    return "See what changed inside an Electron app.", [
        rect(LEFT, 124, W, 64), text(f"+ {added}", LEFT + 20, 165, MONO, 25, colour),
        rect(LEFT + 1.5, 205.5, W, 61, "none", f' stroke="{INK}" stroke-width="3"'), text(f"− {removed}", LEFT + 20, 245, MONO, 25, INK)]


def dockdu(d: dict, colour: str):
    """The same disk, counted by docker system df and by dockdu, on one scale."""
    k = (W - 2 * LEFT) / d["total_mib"]
    out = []
    for y, name, mib in ((124, "docker", d["df_mib"]), (204, "dockdu", d["total_mib"])):
        ink = INK if name == "docker" else colour
        out.append(rect(LEFT, y, mib * k, 64, INK, ' fill-opacity="0.22"' if name == "docker" else ""))
        out.append(text(name, LEFT + 20, y + 40, MONO, 20, ink))
        out.append(text(f"{mib:.0f} MiB", LEFT + mib * k - 18, y + 40, MONO, 20, ink, anchor="end"))
    return "Find where Docker's disk space went.", out


def proxy_scraper(d: dict, colour: str):
    """As many dots as it takes to find one candidate that passed."""
    per_hit = round(d["stages"][0]["count"] / d["stages"][-1]["count"])
    cols = 24
    pitch = (W - 2 * LEFT) / cols
    out = []
    for i in range(per_hit):
        x, y = LEFT + (i % cols + 0.5) * pitch, 122 + (i // cols + 0.5) * pitch
        hit = i == 4 * cols + 16
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{12 if hit else 3.6}" fill="{INK}"'
                   + (f' stroke="{colour}" stroke-width="5"/>' if hit else ' fill-opacity="0.35"/>'))
    return "Public proxies, tested every hour.", out


def spillage(d: dict, colour: str):
    """A key the way spillage prints it: only the first characters."""
    key = d["found"][-1]["key"].rstrip("…")
    return "Find API keys in your coding agents' logs.", [
        text(key, LEFT, 211, MONO, 46, INK), rect(LEFT + text_width(key, MONO, 46) + 12, 160, W, 72)]


# the colours of the sky in the header, from the horizon up
DRAW = {"plinkfx": (plinkfx, "#FFC46B"), "hexvero": (hexvero, "#F7936F"), "dockdu": (dockdu, "#EB8FA6"),
        "proxy-scraper": (proxy_scraper, "#BE9BE6"), "spillage": (spillage, "#929DF2")}


# ---------------------------------------------------------------- waveforms

def read_peaks(path: Path, per_second: int = 230) -> tuple[float, list]:
    """Lowest and highest sample per slice of a 16-bit mono WAV, as fractions of full scale."""
    with wave.open(str(path)) as w:
        if (w.getnchannels(), w.getsampwidth()) != (1, 2):
            raise SystemExit(f"{path}: expected 16-bit mono")
        rate, samples = w.getframerate(), array.array("h", w.readframes(w.getnframes()))
    if sys.byteorder == "big":
        samples.byteswap()
    seconds = len(samples) / rate
    n = max(1, round(seconds * per_second))
    size = len(samples) / n
    slices = [samples[int(i * size):int((i + 1) * size)] for i in range(n)]
    return round(seconds, 3), [[round(min(s) / 32768, 3), round(max(s) / 32768, 3)] for s in slices]


def compact(value, indent: int = 0) -> str:
    """JSON with one line per row or sound; plain json.dumps would give every waveform sample its own line."""
    pad = " " * (indent + 2)
    if isinstance(value, dict) and indent < 4:
        return "{\n" + ",\n".join(f"{pad}{json.dumps(k)}: {compact(v, indent + 2)}" for k, v in value.items()) + f"\n{pad[2:]}}}"
    if isinstance(value, list) and value and isinstance(value[0], dict):
        return "[\n" + ",\n".join(pad + json.dumps(v, ensure_ascii=False) for v in value) + f"\n{pad[2:]}]"
    return json.dumps(value, ensure_ascii=False)


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--sounds", type=Path, help="folder with <sound>.wav files rendered by plinkfx")
    args = ap.parse_args()
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    if args.sounds:
        for s in data["plinkfx"]["sounds"]:
            s["seconds"], s["peaks"] = read_peaks(args.sounds / f'{s["name"]}.wav')
        write(SOURCE, compact(data) + "\n")
    POSTERS.mkdir(parents=True, exist_ok=True)
    for slug, (draw, colour) in DRAW.items():
        claim, art = draw(data[slug], colour)
        write(POSTERS / f"{slug}.svg", poster(slug, claim, colour, f"{slug}. {claim}", art))
    return 0


if __name__ == "__main__":
    sys.exit(main())
