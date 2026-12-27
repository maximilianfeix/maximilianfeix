#!/usr/bin/env python3
"""Draw the banner, the monogram and one figure per featured project.

Every figure shows data its project really produced. The data is in data/figures.json, each entry
with its source; how to capture it again is in docs/MAINTAINING.md. Nothing here uses the network,
and the same input always gives the same files:

    python3 scripts/render_figures.py                   # writes assets/brand/ and assets/figures/
    python3 scripts/render_figures.py --sounds <dir>    # first re-read the waveforms from <dir>/<sound>.wav

Each figure exists in four versions: light and dark, wide (880 units, desktop) and narrow (400, phones).
"""

from __future__ import annotations

import argparse
import array
import json
import sys
import wave
from pathlib import Path

from build_profile import DISPLAY, MONO, ROOT, SANS, THEMES, svg, text, text_width, write

SOURCE = ROOT / "data" / "figures.json"
BRAND = ROOT / "assets" / "brand"
FIGURES = ROOT / "assets" / "figures"
WIDE, NARROW = 880, 400


def rect(x: float, y: float, w: float, h: float, fill: str, extra: str = "") -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"{extra}/>'


def rule(y: float, width: float, c: dict) -> str:
    return rect(0, y, width, 1, c["faint"])


# ---------------------------------------------------------------- banner and monogram

def monogram(x: float, y: float, h: float, c: dict) -> str:
    """M and F on one shared stem: the right leg of the M is the stem of the F."""
    return (f'<g transform="translate({x:g} {y:g}) scale({h / 100:g})" fill="none" stroke-width="16">'
            f'<path d="M8 100V8L45 62L82 8V100" stroke="{c["ink"]}" stroke-linejoin="bevel"/>'
            f'<path d="M90 8H134M90 54H124" stroke="{c["accent"]}"/></g>')


def banner(c: dict, narrow: bool):
    name, claim = "Maximilian Feix", "Developer tools that show their evidence"
    label = f"{name}. {claim}."
    if narrow:
        return NARROW, 172, label, [monogram(0, 4, 50, c), text(name, -2, 116, DISPLAY, 51, c["ink"], tracking=-2),
                                    text(claim, 0, 152, SANS, 19.5, c["muted"])]
    return WIDE, 136, label, [text(name, -4, 74, DISPLAY, 88, c["ink"], tracking=-3.6),
                              text(claim, 0, 120, SANS, 26, c["muted"], tracking=-0.2),
                              monogram(WIDE - 102, 13, 76, c)]


# ---------------------------------------------------------------- one figure per project

def plinkfx(d: dict, c: dict, narrow: bool):
    """Waveforms on one time and one amplitude scale, with the loudness the test suite checks."""
    width = NARROW if narrow else WIDE
    per_second, gap, half = (170, 24, 40) if narrow else (224, 33, 46)
    out, x, y = [], 0.0, 0.0
    for s in d["sounds"]:
        w = max(s["seconds"] * per_second, 93)  # room for the label under a short sound
        if x + w > width + 1:
            x, y = 0.0, y + 2 * half + 74
        mid, step = y + half, s["seconds"] * per_second / len(s["peaks"])
        top = [f"{x + i * step:.1f},{mid - max(hi, 0.008) * half:.1f}" for i, (_, hi) in enumerate(s["peaks"])]
        bottom = [f"{x + i * step:.1f},{mid - min(lo, -0.008) * half:.1f}" for i, (lo, _) in enumerate(s["peaks"])]
        out.append(f'<polygon points="{" ".join(top + bottom[::-1])}" fill="{c["accent"]}"/>')
        out.append(text(s["name"], x, y + 2 * half + 24, MONO, 15, c["ink"]))
        out.append(text(f'{s["lufs"]:.1f} LUFS'.replace("-", "−"), x, y + 2 * half + 45, MONO, 14, c["muted"]))
        x += w + gap
    label = "Waveforms of five plinkfx sounds with their measured loudness: " + ", ".join(
        f'{s["name"]} {s["lufs"]:.1f} LUFS' for s in d["sounds"]) + "."
    return width, y + 2 * half + 50, label, out


SIGN = {"+": "added", "−": "removed", "~": "changed", "?": "unknown"}


def hexvero(d: dict, c: dict, narrow: bool):
    """What changed between two builds, with what was read on each side."""
    a, b = d["builds"]
    out, label, head = [], [], 28
    width, row_h, xa, xb = (NARROW, 48, 164, 284) if narrow else (WIDE, 36, 480, 680)
    size = 14 if narrow else 15
    out += [text(a, xa, 15, MONO, size, c["muted"]), text(b, xb, 15, MONO, size, c["muted"])]
    for i, r in enumerate(d["rows"]):
        y = head + i * row_h
        mark = c["accent"] if r["sign"] in "+~" else c["muted"]
        base = y + (39 if narrow else 24)  # baseline of the two build columns
        out.append(rule(y, width, c))
        out.append(text(r["sign"], 0, y + (20 if narrow else 24), MONO, 16, mark))
        out.append(text(r["name"], 22, y + (20 if narrow else 24), MONO, 15 if narrow else 16, c["ink"]))
        out.append(text(r["kind"], 22 if narrow else 320, base, SANS, 14 if narrow else 15.5, c["muted"]))
        out.append(text(r["a"], xa, base, MONO, size, c["muted"]))
        out.append(text(r["b"], xb, base, MONO, size, mark))
        label.append(f'{r["kind"]} {r["name"]} {SIGN[r["sign"]]}')
    return width, head + len(d["rows"]) * row_h, f"hexvero comparing {a} with {b}: " + "; ".join(label) + ".", out


def dockdu(d: dict, c: dict, narrow: bool):
    """The same disk, counted by docker system df and by dockdu, on one scale."""
    width = NARROW if narrow else WIDE
    size, small, step = (15, 14, 104) if narrow else (16, 14.5, 104)
    df, own = d["df_mib"], d["total_mib"]
    k = width / max(df, own)
    base = d["images_mib"] + d["volumes_mib"]
    out = []
    for i, (name, total, mib, kind, note) in enumerate([
        ("docker system df", df, d["shared_cache_mib"], "ghost",
         "cache, counted twice" if narrow else "build cache, already counted in the images"),
        ("dockdu", own, d["logs_mib"], "solid", "container logs" if narrow else "container logs, missing from df"),
    ]):
        y, x, w = i * step, base * k, mib * k
        out.append(text(name, 0, y + 16, MONO, size, c["ink"]))
        out.append(text(f"{total:.1f} MiB", width, y + 16, MONO, size, c["ink"], anchor="end"))
        out.append(rect(0, y + 28, x - 2, 30, c["faint"]))
        out.append(text("images and volumes", 0, y + 78, SANS, small, c["muted"]))
        if kind == "ghost":
            out.append(rect(x + 0.75, y + 28.75, w - 1.5, 28.5, "none",
                            f' stroke="{c["muted"]}" stroke-width="1.5" stroke-dasharray="5 4"'))
        else:
            out.append(rect(x, y + 28, w, 30, c["accent"]))
        out.append(text(note, x, y + 78, SANS, small, c["muted"] if kind == "ghost" else c["accent"]))
    label = (f'docker system df reports {df:.1f} MiB, with {d["shared_cache_mib"]:.1f} MiB of build cache that is already '
             f'counted in the images. dockdu reports {own:.1f} MiB, with {d["logs_mib"]:.1f} MiB of container logs that df leaves out.')
    return width, step + 84, label, out


def proxy_scraper(d: dict, c: dict, narrow: bool):
    """1,000 dots for the candidates of one run; a dot gets stronger with every check it passes."""
    width, rows, cols = (NARROW, 20, 50) if narrow else (WIDE, 10, 100)
    pitch = width / cols
    r = pitch * 0.34
    stages = d["stages"]
    left = [round(s["count"] / stages[0]["count"] * 1000) for s in stages[1:]]  # dots still in after each check
    fills = [c["faint"], c["mid"], c["ink"], c["accent"]]
    dots: list = [[] for _ in fills]
    for i in range(1000):
        x, y = (i // rows + 0.5) * pitch, (i % rows + 0.5) * pitch
        dots[sum(i < n for n in left)].append(
            f"M{x - r:.1f} {y:.1f}a{r:.1f} {r:.1f} 0 1 0 {2 * r:.1f} 0a{r:.1f} {r:.1f} 0 1 0 {-2 * r:.1f} 0")
    out = [f'<path fill="{fill}" d="{"".join(group)}"/>' for fill, group in zip(fills, dots)]
    y0 = rows * pitch + 32
    for i, s in enumerate(stages):
        x, y = (0, y0 + i * 26) if narrow else (i * 222, y0)
        out.append(f'<circle cx="{x + 5:g}" cy="{y - 5:.1f}" r="5" fill="{fills[i]}"/>')
        out.append(text(f'{s["count"]:,}', x + 18, y, MONO, 14.5 if narrow else 16, c["ink"]))
        out.append(text(s["label"], x + (92 if narrow else 18), y if narrow else y + 22, SANS, 14.5, c["muted"]))
    per_dot = stages[0]["count"] // 1000
    label = f"One proxy-scraper run, one dot per {per_dot} candidates: " + ", ".join(
        f'{s["count"]:,} {s["label"]}' for s in stages) + "."
    return width, y0 + (26 * 3 + 8 if narrow else 30), label, out


def spillage(d: dict, c: dict, narrow: bool):
    """The keys spillage found in a throwaway home, and how each one got into the log."""
    width, row_h = (NARROW, 50) if narrow else (WIDE, 38)
    out, label = [], []
    for i, r in enumerate(d["found"]):
        y = i * row_h
        if i:
            out.append(rule(y, width, c))
        if narrow:
            out.append(text(r["type"], 0, y + 21, SANS, 15.5, c["ink"]))
            out.append(text(r["key"], width, y + 21, MONO, 14.5, c["accent"], anchor="end"))
            out.append(text(f'{r["how"]}, {r["agent"]}', 0, y + 40, SANS, 14, c["muted"]))
        else:
            key_end = 220 + text_width(r["key"], MONO, 15)
            out.append(text(r["type"], 0, y + 25, SANS, 16, c["ink"]))
            out.append(text(r["key"], 220, y + 25, MONO, 15, c["accent"]))
            out.append(rect(key_end + 6, y + 13, 440 - key_end - 6, 13, c["faint"]))  # the part that stays hidden
            out.append(text(r["how"], 480, y + 25, SANS, 16, c["muted"]))
            out.append(text(r["agent"], width, y + 25, SANS, 16, c["muted"], anchor="end"))
        label.append(f'{r["type"]}, {r["how"]}, {r["agent"]} log')
    return width, len(d["found"]) * row_h, "Fake keys spillage found in agent logs: " + "; ".join(label) + ".", out


DRAW = {"plinkfx": plinkfx, "hexvero": hexvero, "dockdu": dockdu, "proxy-scraper": proxy_scraper, "spillage": spillage}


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
    BRAND.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    for theme, c in THEMES.items():
        for narrow in (False, True):
            suffix = f"{theme}-narrow" if narrow else theme
            write(BRAND / f"banner-{suffix}.svg", svg(*banner(c, narrow)))
            for slug, draw in DRAW.items():
                write(FIGURES / f"{slug}-{suffix}.svg", svg(*draw(data[slug], c, narrow)))
        write(BRAND / f"monogram-{theme}.svg", svg(134, 100, "MF monogram", [monogram(0, 0, 100, c)]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
