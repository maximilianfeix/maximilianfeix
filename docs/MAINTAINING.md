# Maintaining this profile

The README is mostly hand-written. A few parts are generated and rewritten between `<!--NAME:start-->` and `<!--NAME:end-->` markers. Don't edit inside the markers; the next run would undo it.

## What updates by itself

| What | Made by | When | Files |
|---|---|---|---|
| The facts line of each project, the three activity numbers, *Latest releases*, the notes on the numbers and the download table | [`profile.yml`](../.github/workflows/profile.yml) runs [`scripts/build_profile.py`](../scripts/build_profile.py) | daily at 05:23 UTC | `data/metrics.json`, `data/downloads.csv`, `assets/stats-*.svg`, `README.md` |
| Link check | [`links.yml`](../.github/workflows/links.yml) | weekly and on README changes | none |
| Tests: markers, local files, alt text, failed fetches, figures match their data | [`tests.yml`](../.github/workflows/tests.yml) | pull requests and pushes to `main` | none |

All but the tests can be started by hand under *Actions → Run workflow*. If a profile run fails, it commits nothing, so the last good files stay in place. If someone pushes while it runs, it starts over from the new version instead of merging.

```
npm, PyPI, GitHub API ─▶ build_profile.py ─▶ data/metrics.json, data/downloads.csv
                                          ├▶ assets/stats-*.svg
                                          └▶ README.md, between the markers
data/figures.json ─▶ render_figures.py (by hand) ─▶ assets/brand/, assets/figures/
assets/projects/src/*.ansi ─▶ render_terminal.py (by hand) ─▶ HTML ─▶ assets/projects/*.png
```

To run it locally:

```sh
pip install -r scripts/requirements.txt
GITHUB_TOKEN=$(gh auth token) EXCLUDE_OWNERS=... python3 scripts/build_profile.py
python3 -m unittest discover -s scripts -p "test_*.py"
```

### The numbers

- **Stars**: the sum over my public, non-fork repositories.
- **Pull requests merged upstream / projects that merged them**: merged pull requests in public repositories owned by someone else. Repositories of my own accounts and organisations (repository variable `PROFILE_EXCLUDE_OWNERS`, comma-separated) and of my employer (`EMPLOYER` in the script) are left out, and so are entries that only list or package my own projects (`awesome` lists and `OWN_LISTINGS` in the script). Private repositories never count, even when the token can see them. The search is paginated up to GitHub's 1,000-result limit; if GitHub reports incomplete results, the README says the figure is a lower bound.
- **Downloads**: see the table in the README. npm and PyPI are 30-day windows, GitHub is all time over the program archives only. A failed fetch keeps the last value with its original date; nothing is ever shown as 0 because a source was down. Next to a project, downloads and stars only appear where `adoption=True` is set in `PROJECTS`; the table lists all of them.

## What I update by hand

How it should look is in [`DESIGN.md`](DESIGN.md).

### Project figures (`assets/figures/`)

The data is in `data/figures.json`; `source` says where each entry comes from. Change the data, never the SVG, then run `python3 scripts/render_figures.py`. The tests fail if the two don't match.

| Figure | How to capture it again |
|---|---|
| plinkfx | `npx plinkfx@<version> render <sound> -o <dir>/<sound>.wav` for each sound, copy the printed LUFS into the JSON, then `render_figures.py --sounds <dir>` |
| hexvero | `npx hexvero@<version> demo` in an empty folder; pick the rows from its output |
| dockdu, spillage | from the terminal captures below |
| proxy-scraper | [`run.json`](https://github.com/maximilianfeix/proxy-scraper/blob/proxy-list/run.json) of one hourly run: `candidates`, the sum of all `checks.confirm` outcomes, `checks.confirm.passed`, `checks.content.passed`. Change the date in the README caption too. |

Captions and `alt` texts in the README repeat these numbers, so update them together.

### The city (`assets/city/`)

Recorded from the published repoville demo, so the picture and the link show the same data. The recording script lives outside this repository and uses the Playwright of a repoville checkout:

```sh
ZOOM_OUT=6 node city-orbit.mjs <frames-dir> day 48
ZOOM_OUT=6 node city-orbit.mjs <frames-dir> night 48
```

It opens `https://maximilianfeix.github.io/repoville/r/maximilianfeix/repoville/?ui=off&quality=high` (`&time=night` for the dark version), zooms out with the mouse wheel and drags the viewer's own orbit controls a few pixels per frame, there and back. Frames are cropped to 2:1 and saved as an animated WebP (880×440, about 1 MB) plus a still JPEG for reduced motion. Set the WebP loop count to 1, so it turns once and stops. When the demo is rebuilt, update the commit, file and line counts in the caption: the commit is in the `site: deploy <sha>` message on repoville's `gh-pages` branch, the counts in the demo's `<meta name="description">`.

### Terminal pictures (`assets/projects/*.png`)

The `.ansi` files in `assets/projects/src/` are the unedited output of these runs:

| Picture | Command | Where |
|---|---|---|
| hexvero | `npx hexvero@0.12.0 demo` | an empty folder |
| spillage | `spillage scan` (0.10.0) on a throwaway home built by `build_home()` from spillage's `docs/make_demo.py`, so only the fake keys of its test suite appear | spillage repo |
| dockdu | `scripts/demo-up.sh`, then `docker run --rm -t -e COLUMNS=92 -v /var/run/docker.sock:/var/run/docker.sock:ro -v /var/lib/docker:/var/lib/docker:ro ghcr.io/maximilianfeix/dockdu:v0.5.0 --top 3`, then `scripts/demo-down.sh` | dockdu repo, Docker Desktop |

`python3 scripts/render_terminal.py` turns them into `build/terminal/<name>.html` (which lines are shown is set in `SHOTS`); screenshot the `#shot` element at device scale 2 to get the PNG. Never run spillage on a real home directory for a picture.

The proxy-scraper picture is a screenshot of the live list on its website (1280 px wide at 2×, the table below "Pick your proxies").

### Kept, but not shown

- **The contribution snake** (`assets/snake/`): GitHub shows the same graph right below the README. [`snake.yml`](../.github/workflows/snake.yml) still works when started by hand; to bring the snake back, add a schedule there and a `<picture>` with the two `github-snake*.svg` files to the README. The `contributions-static-*.svg` files are a still from 27 December 2026 for reduced motion; nothing redraws them any more.
- **Technology icons** (`assets/icons/`), from [tandpfun/skill-icons](https://github.com/tandpfun/skill-icons) at `7f7e691`, MIT licence.

### Featured projects and contributions

Hand-written in the README. Read a pull request before describing it, and link the pull request itself. The facts line under each project is generated: add or remove a project in `PROJECTS` in `scripts/build_profile.py` together with its `<!--FACTS:<slug>:start-->` / `<!--FACTS:<slug>:end-->` markers and its figure. Check a package's registry metadata before adding it: a package with the same name is not proof that it is mine.

Only link public repositories. A private one is a 404 for every visitor and fails the link check.
