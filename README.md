<img src="./assets/posters/header.webp" alt="Maximilian Feix" width="100%">

I'm an application development apprentice at Hetzner in Germany. In my own time I build open-source developer tools and fix bugs in other people's.

**[Portfolio](https://maximilianfeix.github.io)** · **[Contact](#contact)** · The city above is code: [walk around in it](https://maximilianfeix.github.io/repoville/r/maximilianfeix/repoville/)

<p align="center">
  <a href="https://github.com/maximilianfeix/plinkfx"><img src="./assets/posters/plinkfx.svg" alt="plinkfx: game sounds, written as code. Below, the waveform of an explosion." width="418"></a>
  <a href="https://github.com/maximilianfeix/hexvero"><img src="./assets/posters/hexvero.svg" alt="hexvero: see what changed inside an Electron app. Below, checkUpdate added and openInShell removed." width="418"></a>
  <a href="https://github.com/maximilianfeix/dockdu"><img src="./assets/posters/dockdu.svg" alt="dockdu: find where Docker's disk space went. On one demo host docker counts 388 MiB, dockdu 463 MiB." width="418"></a>
  <a href="https://github.com/maximilianfeix/proxy-scraper"><img src="./assets/posters/proxy-scraper.svg" alt="proxy-scraper: public proxies, tested every hour. Below, 221 dots, one of them solid: about one candidate in 221 passed." width="418"></a>
  <a href="https://github.com/maximilianfeix/spillage"><img src="./assets/posters/spillage.svg" alt="spillage: find API keys in your coding agents' logs. Below, a blacked-out fake key." width="418"></a>
  <a href="https://github.com/maximilianfeix/repoville"><img src="./assets/posters/repoville.webp" alt="repoville: your repository as a city. The picture shows the code of repoville itself." width="418"></a>
</p>

Also: [howmuchai](https://github.com/maximilianfeix/howmuchai) counts commits signed by AI coding agents, [shortfree](https://github.com/maximilianfeix/shortfree) lists short domains nobody has registered, [RepoAtlas](https://github.com/maximilianfeix/repoatlas) draws the architecture of a TypeScript repository, [AxonPHPCLI](https://github.com/maximilianfeix/AxonPHPCLI) sets up CI for PHP projects.

## Fixes in other projects

<!--STATS:start-->
**36 of my pull requests** have been merged into **7 projects** that other people maintain. Five of the fixes, all with tests:
<!--STATS:end-->

- **[HKUDS/DeepTutor](https://github.com/HKUDS/DeepTutor/pull/1626)**: answering a quiz card no longer triggers a search that fails
- **[MakazhanAlpamys/Soup](https://github.com/MakazhanAlpamys/Soup/pull/1410)**: PPO training no longer crashes before its first step
- **[semantica-agi/semantica](https://github.com/semantica-agi/semantica/pull/1828)**: links between decisions made through the MCP server survive a restart
- **[intuit/stunt-double](https://github.com/intuit/stunt-double/pull/75)**: a mock factory that fails now raises an error instead of being skipped
- **[IlyaP358/fluxcast](https://github.com/IlyaP358/fluxcast/pull/164)**: installed Wi-Fi tools are found on Debian and Ubuntu

<details>
<summary><b>How the projects work, current versions and sources of the numbers</b></summary>

<br>

**[plinkfx](https://github.com/maximilianfeix/plinkfx)** Each sound is a short list of numbers that a 3 kB Web Audio player turns into audio. The tests measure the loudness of every sound (ITU-R BS.1770) against a target for its category and compare its samples with a stored hash. The poster shows the explosion from version 0.3.0.

<!--FACTS:plinkfx:start-->
TypeScript · [v0.3.0 on npm](https://www.npmjs.com/package/plinkfx) · 24,189 npm downloads in 30 days · 181 stars · **[Listen in the browser](https://maximilianfeix.github.io/plinkfx/)**
<!--FACTS:plinkfx:end-->

**[hexvero](https://github.com/maximilianfeix/hexvero)** Reads the packaged files of both builds without running them: IPC channels, the preload bridge, window settings, network hosts. Runs as a CLI, a CI gate and an MCP server. The poster shows two of the changes from `npx hexvero demo`, version 0.12.0.

<!--FACTS:hexvero:start-->
TypeScript · [v0.12.0 on npm](https://www.npmjs.com/package/hexvero) · **[Example report](https://maximilianfeix.github.io/hexvero/demo/)**
<!--FACTS:hexvero:end-->

**[dockdu](https://github.com/maximilianfeix/dockdu)** Adds up images, volumes, build cache and container logs, and shows which cache is shared with images, so a prune may not free it. A single Go binary that never deletes anything. The poster shows one demo host, version 0.5.0; the dockdu total is a lower bound.

<!--FACTS:dockdu:start-->
Go · [v0.5.0 on GitHub](https://github.com/maximilianfeix/dockdu/releases/tag/v0.5.0) · **[How it measures](https://github.com/maximilianfeix/dockdu#how-it-measures)**
<!--FACTS:dockdu:end-->

**[proxy-scraper](https://github.com/maximilianfeix/proxy-scraper)** Tests up to 150,000 public HTTP and SOCKS proxies per run, about once an hour, and publishes how every check ended, failures included. Comes as a list, a Python API and a CLI. The poster shows the run of 27 December 2026, 18:23 UTC: 679 of 150,000 candidates passed, about one in 221.

<!--FACTS:proxy-scraper:start-->
Python · [v1.34.1 on PyPI](https://pypi.org/project/proxy-scraper-cli/) · 1,302 PyPI downloads in 30 days · 113 stars · **[Live proxy list](https://proxy-scraper.de/)**
<!--FACTS:proxy-scraper:end-->

**[spillage](https://github.com/maximilianfeix/spillage)** Reads the logs of 14 coding agents, scrubs keys from text logs, and installs hooks for Claude Code, Codex and Gemini CLI that block new leaks. Python standard library only, no network access. The key on the poster is a fake from the test suite.

<!--FACTS:spillage:start-->
Python · [v0.10.0 on PyPI](https://pypi.org/project/spillage/) · **[spillage website](https://maximilianfeix.github.io/spillage/)**
<!--FACTS:spillage:end-->

**[repoville](https://github.com/maximilianfeix/repoville)** Folders are districts, and each file is a building that grows with its line count. TypeScript and Three.js. The posters use the colours of the sky in the header. The sky in the header is painted; the city is a screenshot of the [demo](https://maximilianfeix.github.io/repoville/r/maximilianfeix/repoville/).

**Latest releases**

<!--SHIPPED:start-->
- [proxy-scraper v1.34.1](https://github.com/maximilianfeix/proxy-scraper/releases/tag/v1.34.1), 27 Dec 2026
- [plinkfx v0.3.0](https://github.com/maximilianfeix/plinkfx/releases/tag/v0.3.0), 15 Nov 2026
- [howmuchai v0.1.0](https://github.com/maximilianfeix/howmuchai/releases/tag/v0.1.0), 2 Nov 2026
<!--SHIPPED:end-->

<!--NUMBERS:start-->
<sub>As of 29 Dec 2026 (downloads fetched 29 Dec 2026), public repositories only. Pull requests to my own or my employer's repositories, and 8 that only list or package my projects, are not counted.</sub>
<!--NUMBERS:end-->

<!--DATA:start-->
| Figure | Value | Window | Definition | Source | Fetched |
|---|---|---|---|---|---|
| plinkfx · npm downloads | 24,189 | 2026-11-28 – 2026-12-27 | Sum of the daily npm downloads of this package in the 30-day window npm reports; packages it depends on are not added. | [api.npmjs.org/downloads/range/last-month/plinkfx](https://www.npmjs.com/package/plinkfx) | 29 Dec 2026 |
| hexvero · npm downloads | 1,058 | 2026-11-28 – 2026-12-27 | Sum of the daily npm downloads of this package in the 30-day window npm reports; packages it depends on are not added. | [api.npmjs.org/downloads/range/last-month/hexvero](https://www.npmjs.com/package/hexvero) | 29 Dec 2026 |
| dockdu · GitHub downloads | 78 | all time | Sum of download_count of the 32 program archives (one per OS and CPU) across all 8 releases; checksums and other files are not counted. Homebrew cask installs fetch these archives and are included; go install, container image pulls and git clones are not. | [GitHub API, releases and assets of maximilianfeix/dockdu (all pages)](https://github.com/maximilianfeix/dockdu/releases) | 29 Dec 2026 |
| proxy-scraper · PyPI downloads | 1,302 | 2026-11-29 – 2026-12-28 | Sum of the daily PyPI downloads without mirrors (pypistats.org, from PyPI's public BigQuery data) over the 30 days up to the last day with figures. | [pypistats.org/api/packages/proxy-scraper-cli/overall?mirrors=false](https://pypistats.org/packages/proxy-scraper-cli) | 29 Dec 2026 |
| spillage · PyPI downloads | 42 | 2026-11-27 – 2026-12-26 | Sum of the daily PyPI downloads without mirrors (pypistats.org, from PyPI's public BigQuery data) over the 30 days up to the last day with figures. | [pypistats.org/api/packages/spillage/overall?mirrors=false](https://pypistats.org/packages/spillage) | 29 Dec 2026 |
<!--DATA:end-->

A failed fetch keeps the last valid figure with its original date; it never shows up as zero. Each successful fetch is appended to [`data/downloads.csv`](data/downloads.csv). A download is not a user or a unique install. How this profile is built: [`docs/MAINTAINING.md`](docs/MAINTAINING.md).

</details>

## Contact

Questions, bug reports and ideas for working together are welcome in the [proxy-scraper discussions](https://github.com/maximilianfeix/proxy-scraper/discussions) or as an issue on any project.
