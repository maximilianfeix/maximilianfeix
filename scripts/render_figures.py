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


def poster(name: str, claim: tuple[str, str], colour: str, label: str, art: list[str]) -> str:
    """A coloured card with the name on top; the art may run off its edges."""
    head = [text(name, LEFT, 49, DISPLAY, 32, INK, tracking=-0.8)]
    head += [text(line, LEFT, 76 + i * 21, SANS, 16, INK) for i, line in enumerate(claim)]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-PAD} {-PAD} {W + 2 * PAD} {H + 2 * PAD}" '
            f'width="{W + 2 * PAD}" height="{H + 2 * PAD}" role="img" aria-label="{escape(label)}">\n'
            f'<clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath>\n<g clip-path="url(#card)">\n'
            + "\n".join([rect(0, 0, W, H, colour), *head, *art]) + "\n</g>\n</svg>\n")


def plinkfx(d: dict, colour: str):
    """Three sounds on one time and one amplitude scale."""
    sounds = [s for s in d["sounds"] if s["name"] in ("coin", "laser", "explosion")]
    per_second, mid, half, x, art = 150, 182, 84, float(LEFT), []
    for s in sounds:
        step = s["seconds"] * per_second / len(s["peaks"])
        top = [f"{x + i * step:.1f},{mid - max(hi, 0.012) * half:.1f}" for i, (_, hi) in enumerate(s["peaks"])]
        low = [f"{x + i * step:.1f},{mid - min(lo, -0.012) * half:.1f}" for i, (lo, _) in enumerate(s["peaks"])]
        art.append(f'<polygon points="{" ".join(top + low[::-1])}" fill="{INK}"/>')
        art.append(text(s["name"], x, 277, MONO, 15, INK))
        x += max(s["seconds"] * per_second, 46) + 20
    return ("Game sound effects written as code,", "so a game ships no audio files."), "Waveforms of the sounds coin, laser and explosion.", art


def hexvero(d: dict, colour: str):
    """The change list between two builds, one bar per change."""
    a, b = d["builds"]
    art, y = [], 122
    for r in d["rows"][:4]:
        solid, tone = r["sign"] in "+~", INK
        if solid:
            art.append(rect(LEFT, y, W, 34))
            tone = colour
        else:
            dash = ' stroke-dasharray="6 5"' if r["sign"] == "?" else ""
            art.append(rect(LEFT + 1, y + 1, W, 32, "none", f' stroke="{INK}" stroke-width="2"{dash}'))
        art.append(text(r["sign"], LEFT + 14, y + 23, MONO, 18, tone))
        art.append(text(r["name"], LEFT + 40, y + 22.5, MONO, 16, tone))
        y += 42
    return ("What changed between two builds", "of an Electron app, with file and line."), f"Changes between builds {a} and {b} of an example app.", art


def dockdu(d: dict, colour: str):
    """The same disk, counted by docker system df and by dockdu, on one scale."""
    k = (W - 2 * LEFT) / d["total_mib"]
    base = (d["images_mib"] + d["volumes_mib"]) * k
    art = []
    for y, name, total in ((126, "docker system df", d["df_mib"]), (208, "dockdu", d["total_mib"])):
        art += [text(name, LEFT, y + 14, MONO, 15, INK), text(f"{total:.1f} MiB", W - LEFT, y + 14, MONO, 15, INK, anchor="end"),
                rect(LEFT, y + 24, base - 3, 40, INK, ' fill-opacity="0.28"')]
    art.append(rect(LEFT + base + 1, 151, d["shared_cache_mib"] * k - 2, 38, "none", f' stroke="{INK}" stroke-width="2" stroke-dasharray="6 5"'))
    art.append(rect(LEFT + base, 232, d["logs_mib"] * k, 40))
    art.append(text("container logs", LEFT + base + 12, 257, SANS, 16, colour))
    art.append(text("counted twice", LEFT + base + 9, 175, SANS, 15, INK))
    return ("Where Docker's disk space went,", "including what docker system df misses."), (
        f'docker system df says {d["df_mib"]:.1f} MiB, dockdu {d["total_mib"]:.1f} MiB.'), art


def proxy_scraper(d: dict, colour: str):
    """1,000 dots for the candidates of one run; the solid ones passed every check."""
    first, last = d["stages"][0]["count"], d["stages"][-1]["count"]
    cols, pitch = 50, 7.5
    good = round(last / first * 1000)
    # spread the survivors over the field; they have no real position
    solid = {(137 + i * 211) % 1000 for i in range(good)}
    small, big = [], []
    for i in range(1000):
        x, y, r = LEFT + (i % cols + 0.5) * pitch, 112 + (i // cols + 0.5) * pitch, 5.2 if i in solid else 2.4
        (big if i in solid else small).append(f"M{x - r:.1f} {y:.1f}a{r} {r} 0 1 0 {2 * r:.1f} 0a{r} {r} 0 1 0 {-2 * r:.1f} 0")
    art = [f'<path fill="{INK}" fill-opacity="0.3" d="{"".join(small)}"/>',
           f'<path fill="{INK}" stroke="{colour}" stroke-width="3" d="{"".join(big)}"/>',
           text(f"{first:,} candidates", LEFT, 285, MONO, 15, INK), text(f"{last:,} passed", W - LEFT, 285, MONO, 15, INK, anchor="end")]
    return ("Checks public proxies every hour", "and publishes only what works."), f"One run: {first:,} candidates, {last:,} passed.", art


def spillage(d: dict, colour: str):
    """The keys spillage found, blacked out the way it prints them."""
    art = []
    for i, r in enumerate(d["found"]):
        y = 122 + i * 57
        end = LEFT + text_width(r["key"].rstrip("…"), MONO, 27)
        art += [text(r["key"].rstrip("…"), LEFT, y + 29, MONO, 27, INK), rect(end + 7, y + 4, W, 34)]
    return ("Finds the API keys your coding agents", "left behind in their logs."), "Three fake keys, blacked out after their first characters.", art


DRAW = {"plinkfx": (plinkfx, "#FFC44D"), "hexvero": (hexvero, "#FF8A6B"), "dockdu": (dockdu, "#86BDFF"),
        "proxy-scraper": (proxy_scraper, "#6FD9AE"), "spillage": (spillage, "#C3AEFF")}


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
        claim, label, art = draw(data[slug], colour)
        write(POSTERS / f"{slug}.svg", poster(slug, claim, colour, f'{slug}. {" ".join(claim)} {label}', art))
    return 0


if __name__ == "__main__":
    sys.exit(main())
