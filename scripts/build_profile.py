#!/usr/bin/env python3
"""Build the dynamic parts of the profile.

- assets/stats-*.svg: three numbers about my public work
- data/metrics.json: the last valid value of every version and download figure, with source and fetch time
- data/downloads.csv: one dated row per successful download fetch, so growth can be shown later
- README.md: the facts line of each project, the latest releases and the notes on the numbers,
  between their markers

The banner and the project figures are drawn by scripts/render_figures.py from data/figures.json.

Only public data is used. Runs in GitHub Actions (see .github/workflows/profile.yml),
works locally too: `pip install -r scripts/requirements.txt`, then
`GITHUB_TOKEN=$(gh auth token) EXCLUDE_OWNERS=… python3 scripts/build_profile.py`.

Rules for the numbers: a failed fetch never becomes 0 and never overwrites the last valid value,
which keeps the time it was fetched; download figures are fetched at most once per REFRESH.
Anything else that fails stops the run, so the files from the last good run stay in place.
"""

from __future__ import annotations

import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path

USER = "maximilianfeix"
SKIP_REPOS = {"community-content", USER}
# Accounts and organisations of my own (set as the repository variable PROFILE_EXCLUDE_OWNERS,
# comma-separated): pull requests there are not contributions to other people's projects.
OWN = {USER} | {o.strip().lower() for o in os.environ.get("EXCLUDE_OWNERS", "").split(",") if o.strip()}
EMPLOYER = {"hetzneronline"}  # pull requests there are part of the job, not of this figure
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
METRICS = DATA / "metrics.json"
HISTORY = DATA / "downloads.csv"
REFRESH = timedelta(hours=12)  # npm and PyPI publish daily figures; shorter than a day, so a run by hand doesn't make the daily one skip
# Releases from these repositories can appear under "Latest releases"
SHIPPED_FROM = ["plinkfx", "hexvero", "proxy-scraper", "spillage", "dockdu", "repoville", "howmuchai",
                "shortfree", "repoatlas"]
# Merged there, but only to list or package a project of my own; "awesome" lists are recognised by name
OWN_LISTINGS = {"up-for-grabs/up-for-grabs.net", "conda-forge/staged-recipes"}


@dataclass
class Project:
    slug: str
    title: str
    channel: str  # npm | pypi | github
    package: str  # registry name, or a regex for the release files that are the program itself
    language: str
    link: tuple[str, str]  # where to look next: (text, URL)
    adoption: bool = False  # show downloads and stars next to the project; the table lists every download figure


# Package names checked against the registry metadata (repository link, provenance of the
# latest upload pointing to this repository's release workflow), not just by name.
PROJECTS = [
    Project("plinkfx", "plinkfx", "npm", "plinkfx", "TypeScript",
            ("Listen in the browser", "https://maximilianfeix.github.io/plinkfx/"), adoption=True),
    Project("hexvero", "hexvero", "npm", "hexvero", "TypeScript",
            ("Example report", "https://maximilianfeix.github.io/hexvero/demo/")),
    # the four GoReleaser archives per release; checksums.txt and anything else is left out
    Project("dockdu", "dockdu", "github", r"dockdu_\d+\.\d+\.\d+_(darwin|linux|windows)_(amd64|arm64)\.(tar\.gz|zip)",
            "Go", ("How it measures", "https://github.com/maximilianfeix/dockdu#how-it-measures")),
    Project("proxy-scraper", "proxy-scraper", "pypi", "proxy-scraper-cli", "Python",
            ("Live proxy list", "https://proxy-scraper.de/"), adoption=True),
    Project("spillage", "spillage", "pypi", "spillage", "Python",
            ("spillage website", "https://maximilianfeix.github.io/spillage/")),
]


class NoData(Exception):
    """The source answered, but has no figure for this package (yet)."""


def request(url: str, accept: str = "application/json"):
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": f"{USER}-profile"})
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com"):
        req.add_header("Authorization", f"Bearer {token}")
    for wait in (2, 8, None):  # a short outage should not cost a whole day
        try:
            return urllib.request.urlopen(req, timeout=30)
        except urllib.error.HTTPError as e:
            if wait is None or e.code not in (429, 500, 502, 503, 504):
                raise
        except (urllib.error.URLError, TimeoutError):
            if wait is None:
                raise
        time.sleep(wait)
    raise AssertionError("unreachable")


def get(url: str):
    with request(url, "application/vnd.github+json") as resp:
        return json.load(resp)


def get_pages(url: str) -> list:
    """Every page of a GitHub list endpoint, following the Link header."""
    out = []
    while url:
        with request(url, "application/vnd.github+json") as resp:
            out.extend(json.load(resp))
            links = resp.headers.get("Link", "")
        url = next((part.split(";")[0].strip(" <>") for part in links.split(",") if 'rel="next"' in part), "")
    return out


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def day(dt: datetime) -> str:
    return f"{dt.day} {dt:%b %Y}"  # strftime's %-d does not exist on Windows


def fmt_day(ts: str) -> str:
    return day(parse(ts))


def write(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- versions and downloads

def fetch_version(pr: Project) -> dict:
    if pr.channel == "npm":
        with request(f"https://registry.npmjs.org/{pr.package}") as resp:
            v = json.load(resp)["dist-tags"]["latest"]
        return dict(value=v, source=f"registry.npmjs.org/{pr.package} (dist-tag latest)",
                    url=f"https://www.npmjs.com/package/{pr.package}")
    if pr.channel == "pypi":
        with request(f"https://pypi.org/pypi/{pr.package}/json") as resp:
            v = json.load(resp)["info"]["version"]
        return dict(value=v, source=f"pypi.org/pypi/{pr.package}/json", url=f"https://pypi.org/project/{pr.package}/")
    rel = get(f"https://api.github.com/repos/{USER}/{pr.slug}/releases/latest")
    return dict(value=rel["tag_name"].lstrip("v"), source=f"GitHub API, latest release of {USER}/{pr.slug}",
                url=rel["html_url"])


def fetch_downloads(pr: Project) -> dict:
    if pr.channel == "npm":
        # rolling window: the 30 days up to the last day npm has published figures for
        try:
            with request(f"https://api.npmjs.org/downloads/range/last-month/{pr.package}") as resp:
                d = json.load(resp)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise NoData("npm has no download figures for this package yet") from None
            raise
        if "error" in d:
            raise NoData(d["error"])
        return dict(value=sum(x["downloads"] for x in d["downloads"]), start=d["start"], end=d["end"],
                    label="npm downloads", period="30 days",
                    definition="Sum of the daily npm downloads of this package in the 30-day window npm reports; "
                               "packages it depends on are not added.",
                    source=f"api.npmjs.org/downloads/range/last-month/{pr.package}",
                    url=f"https://www.npmjs.com/package/{pr.package}")
    if pr.channel == "pypi":
        # pypistats' own "last_month" figure does not match any window (it reported 0 for a package with
        # 478 downloads that week), so the window is summed here from the daily figures.
        with request(f"https://pypistats.org/api/packages/{pr.package}/overall?mirrors=false") as resp:
            days = {x["date"]: x["downloads"] for x in json.load(resp)["data"] if x["category"] == "without_mirrors"}
        if not days:
            raise NoData("pypistats has no figures for this package yet")
        end = max(date.fromisoformat(d) for d in days)
        start = end - timedelta(days=29)
        total = sum(n for d, n in days.items() if start <= date.fromisoformat(d) <= end)
        first = min(date.fromisoformat(d) for d in days)
        younger = f" The package's figures start on {first.isoformat()}." if first > start else ""
        return dict(value=total, start=start.isoformat(), end=end.isoformat(), label="PyPI downloads",
                    period="30 days",
                    definition="Sum of the daily PyPI downloads without mirrors (pypistats.org, from PyPI's "
                               "public BigQuery data) over the 30 days up to the last day with figures." + younger,
                    source=f"pypistats.org/api/packages/{pr.package}/overall?mirrors=false",
                    url=f"https://pypistats.org/packages/{pr.package}")
    pattern = re.compile(pr.package)
    total, files, releases = 0, 0, get_pages(f"https://api.github.com/repos/{USER}/{pr.slug}/releases?per_page=100")
    for rel in releases:
        if rel["draft"]:
            continue
        for asset in get_pages(f"https://api.github.com/repos/{USER}/{pr.slug}/releases/{rel['id']}/assets?per_page=100"):
            if pattern.fullmatch(asset["name"]):
                total += asset["download_count"]
                files += 1
    if not files:
        raise NoData("no release files match the program-file pattern")
    return dict(value=total, start=None, end=None, label="GitHub downloads", period="all time",
                definition=f"Sum of download_count of the {files} program archives (one per OS and CPU) across "
                           f"all {len(releases)} releases; checksums and other files are not counted. "
                           "Homebrew cask installs fetch these archives and are included; go install, "
                           "container image pulls and git clones are not.",
                source=f"GitHub API, releases and assets of {USER}/{pr.slug} (all pages)",
                url=f"https://github.com/{USER}/{pr.slug}/releases")


def load_metrics() -> dict:
    try:
        return json.loads(METRICS.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def update_metrics(now: datetime, log: list) -> dict:
    """Refresh what is due. On failure the last valid entry stays as it is, with its own fetch time."""
    m = load_metrics()
    for pr in PROJECTS:
        for kind, fetch in (("version", fetch_version), ("downloads", fetch_downloads)):
            key = f"{pr.slug}/{kind}"
            old = m.get(key, {})
            if kind == "downloads" and old.get("status") == "ok" and now - parse(old["fetched_at"]) < REFRESH:
                continue  # fresh enough; a failed or empty fetch is retried on the next run
            try:
                new = fetch(pr)
                if kind == "downloads" and new["value"] == 0 and old.get("value"):
                    raise NoData("the source reported 0 after a higher figure")
            except NoData as e:
                old.update(last_attempt=iso(now), status=f"no data: {e}")
                m[key] = old
                log.append(f"{key}: no data ({e})")
                continue
            except Exception as e:  # network, rate limit, changed format: keep the last valid value
                old.update(last_attempt=iso(now), status=f"fetch failed: {type(e).__name__}")
                m[key] = old
                log.append(f"{key}: fetch failed ({type(e).__name__}: {str(e)[:120]})")
                continue
            m[key] = {**new, "fetched_at": iso(now), "last_attempt": iso(now), "status": "ok"}
            if kind == "downloads":
                append_history(now, pr, m[key])
    write(METRICS, json.dumps(m, indent=2, sort_keys=True) + "\n")
    return m


def append_history(now: datetime, pr: Project, d: dict) -> None:
    new = not HISTORY.exists()
    with HISTORY.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["fetched_at", "project", "source", "package", "period", "window_start", "window_end", "value"])
        w.writerow([iso(now), pr.slug, pr.channel, pr.package if pr.channel != "github" else f"{USER}/{pr.slug}",
                    d["period"], d["start"] or "", d["end"] or "", d["value"]])


def valid(m: dict, key: str) -> dict | None:
    e = m.get(key)
    return e if e and "value" in e else None


REGISTRY = {"npm": "npm", "pypi": "PyPI", "github": "GitHub"}


def render_facts(m: dict, pr: Project, stars: dict) -> str:
    """One line under a project: language, release, adoption where it says something, where to look next."""
    out = [pr.language]
    version, downloads = valid(m, f"{pr.slug}/version"), valid(m, f"{pr.slug}/downloads")
    if version:
        out.append(f"[v{version['value']} on {REGISTRY[pr.channel]}]({version['url']})")
    if pr.adoption and downloads:
        out.append(f"{downloads['value']:,} {downloads['label']} "
                   + ("in 30 days" if downloads["period"] == "30 days" else "in total"))
    if pr.adoption and pr.slug in stars:
        out.append(f"{stars[pr.slug]:,} stars")
    out.append(f"**[{pr.link[0]}]({pr.link[1]})**")
    return " · ".join(out)


def render_data(m: dict) -> str:
    rows = ["| Figure | Value | Window | Definition | Source | Fetched |", "|---|---|---|---|---|---|"]
    missing = []
    for pr in PROJECTS:
        e = valid(m, f"{pr.slug}/downloads")
        status = m.get(f"{pr.slug}/downloads", {}).get("status", "")
        if not e:
            missing.append(f"**{pr.title}**: {status or 'not fetched yet'}")
            continue
        window = f"{e['start']} – {e['end']}" if e["start"] else "all time"
        stale = "" if status == "ok" else f" (last attempt: {status})"
        rows.append(f"| {pr.title} · {e['label']} | {e['value']:,} | {window} | {e['definition'].replace('|', '/')} | "
                    f"[{e['source']}]({e['url']}) | {fmt_day(e['fetched_at'])}{stale} |")
    out = "\n".join(rows)
    if missing:
        out += "\n\nNo figure shown for " + "; ".join(missing) + "."
    return out


# ---------------------------------------------------------------- activity and releases

@dataclass
class Profile:
    stars: int = 0
    prs: int = 0  # merged in other people's public repositories, list entries left out
    list_prs: int = 0  # merged elsewhere, but only to list or package my own projects
    repos: int = 0  # distinct other people's public repositories with such a PR
    repo_stars: dict = field(default_factory=dict)  # repository name -> stars
    search_complete: bool = True
    shipped: list = field(default_factory=list)
    now: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


def collect() -> Profile:
    p = Profile()
    repos = [r for r in get_pages(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
             if not r["fork"] and not r["private"] and r["name"] not in SKIP_REPOS]
    p.repo_stars = {r["name"]: r["stargazers_count"] for r in repos}
    p.stars = sum(p.repo_stars.values())

    latest: dict = {}
    for name in SHIPPED_FROM:
        if name not in p.repo_stars:  # renamed, or no longer public: a dead link helps nobody
            continue
        for rel in get_pages(f"https://api.github.com/repos/{USER}/{name}/releases?per_page=100"):
            if rel["draft"] or rel["prerelease"] or not rel["published_at"]:
                continue
            if not re.match(r"v?\d+\.\d", rel["tag_name"]):  # rolling data releases are not versions
                continue
            if name not in latest or rel["published_at"] > latest[name][0]:
                latest[name] = (rel["published_at"], name, rel["tag_name"], rel["html_url"])
    p.shipped = sorted(latest.values(), reverse=True)[:3]  # the newest release of the three latest projects

    # merged pull requests in other people's public repositories
    seen_prs: set = set()
    per_repo: dict = {}
    query = f"is:pr+is:merged+author:{USER}+-user:{USER}"
    for page in range(1, 11):  # the search API stops at 1,000 results
        res = get(f"https://api.github.com/search/issues?q={query}&per_page=100&page={page}")
        if res.get("incomplete_results"):
            p.search_complete = False
        for pr in res["items"]:
            name = pr["repository_url"].split("/repos/", 1)[1]
            if name.split("/")[0].lower() in OWN | EMPLOYER or pr["html_url"] in seen_prs:
                continue
            seen_prs.add(pr["html_url"])
            per_repo.setdefault(name, []).append(pr)
        if len(res["items"]) < 100:
            break
    if res["total_count"] > 1000:
        p.search_complete = False
    for name, prs in per_repo.items():
        try:
            repo = get(f"https://api.github.com/repos/{name}")
        except urllib.error.HTTPError as e:
            if e.code in (404, 451):  # not public (any more); a 403 can be a rate limit and stops the run
                continue
            raise
        if repo["private"] or repo.get("visibility", "public") != "public":
            continue  # a token can see private repositories; they never count here
        if "awesome" in repo["name"].lower() or name in OWN_LISTINGS:
            p.list_prs += len(prs)
            continue
        p.prs += len(prs)
        p.repos += 1

    return p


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


# ---------------------------------------------------------------- stats panel

# GitHub's own ink colours and one accent, a petrol cyan. See docs/DESIGN.md.
THEMES = {
    "light": dict(ink="#1F2328", muted="#59636E", mid="#8C959F", faint="#D1D9E0", accent="#0B7285"),
    "dark": dict(ink="#F0F6FC", muted="#9198A1", mid="#7D8590", faint="#3D444D", accent="#5CC8DB"),
}
DISPLAY, SANS, MONO = "Geist-SemiBold", "Geist-Regular", "GeistMono-Regular"


def fmt_int(n: int) -> str:
    return f"{n:,}"


def tiles(p: Profile) -> list[tuple[str, str]]:
    return [(fmt_int(p.stars), "stars on my repositories"),
            (fmt_int(p.prs), "pull requests merged upstream"),
            (fmt_int(p.repos), "projects that merged them")]


def svg(w: float, h: float, label: str, body: list[str]) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w:g}" height="{h:g}" '
            f'role="img" aria-label="{escape(label)}">\n' + "\n".join(body) + "\n</svg>\n")


def render_stats(p: Profile, theme: str, narrow: bool = False) -> str:
    """Three columns on wide screens, three rows on phones (assets/stats-*-narrow.svg)."""
    c = THEMES[theme]
    out = []
    for i, (value, label) in enumerate(tiles(p)):
        if narrow:
            y = i * 52
            out.append(text(value, 0, y + 36, DISPLAY, 38, c["ink"], tracking=-1.2))
            out.append(text(label, 92, y + 35, SANS, 17, c["muted"]))
        else:
            x = i * 300
            out.append(text(value, x, 46, DISPLAY, 50, c["ink"], tracking=-1.6))
            out.append(text(label, x, 78, SANS, 17, c["muted"]))
    w, h = (400, 152) if narrow else (880, 88)
    return svg(w, h, ", ".join(f"{v} {l}" for v, l in tiles(p)) + ".", out)


def render_stats_picture(p: Profile) -> str:
    alt = ", ".join(f"{v} {l}" for v, l in tiles(p)) + "."
    return f"""<picture>
  <source media="(max-width: 1011px) and (prefers-color-scheme: dark)" srcset="./assets/stats-dark-narrow.svg">
  <source media="(max-width: 1011px)" srcset="./assets/stats-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/stats-dark.svg">
  <img src="./assets/stats-light.svg" alt="{escape(alt)}" width="100%">
</picture>"""


def render_shipped(p: Profile) -> str:
    if not p.shipped:
        return "_No releases yet._"
    return "\n".join(f"- [{repo} {tag}]({url}), {fmt_day(when)}" for when, repo, tag, url in p.shipped)


def render_numbers_note(p: Profile, m: dict) -> str:
    fetched = [parse(e["fetched_at"]) for k, e in m.items() if k.endswith("/downloads") and "value" in e]
    since = f"downloads fetched {day(max(fetched))}" if fetched else "no download figures yet"
    partial = "" if p.search_complete else " The PR search reported incomplete results, so the PR numbers are a lower bound."
    return (f"<sub>As of {day(p.now)} ({since}), public repositories only. Pull requests to my own or my employer's "
            f"repositories, and {p.list_prs} that only list or package my projects, are not counted.{partial}</sub>")


def replace_section(text: str, name: str, body: str) -> str:
    pattern = re.compile(rf"(<!--{re.escape(name)}:start-->).*?(<!--{re.escape(name)}:end-->)", re.S)
    if not pattern.search(text):
        raise SystemExit(f"marker {name} missing in README.md")
    return pattern.sub(lambda mt: f"{mt.group(1)}\n{body}\n{mt.group(2)}", text)


def main() -> int:
    DATA.mkdir(exist_ok=True)
    p = collect()
    log: list = []
    m = update_metrics(p.now, log)
    for theme in THEMES:
        write(ROOT / "assets" / f"stats-{theme}.svg", render_stats(p, theme))
        write(ROOT / "assets" / f"stats-{theme}-narrow.svg", render_stats(p, theme, narrow=True))

    readme = ROOT / "README.md"
    body = readme.read_text(encoding="utf-8")
    for pr in PROJECTS:
        body = replace_section(body, f"FACTS:{pr.slug}", render_facts(m, pr, p.repo_stars))
    body = replace_section(body, "SHIPPED", render_shipped(p))
    body = replace_section(body, "STATS", render_stats_picture(p))
    body = replace_section(body, "NUMBERS", render_numbers_note(p, m))
    body = replace_section(body, "DATA", render_data(m))
    write(readme, body)

    print(f"stars={p.stars} prs={p.prs} repos={p.repos} list_prs={p.list_prs} "
          f"search_complete={p.search_complete} shipped={[s[1] + ' ' + s[2] for s in p.shipped]}")
    for key in sorted(m):
        e = m[key]
        print(f"- {key}: {e.get('value', '—')} ({e.get('status')}, fetched {e.get('fetched_at', 'never')})")
    for line in log:
        print(f"- {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
