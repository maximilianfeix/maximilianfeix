<h1>
<picture>
  <source media="(max-width: 1011px) and (prefers-color-scheme: dark)" srcset="./assets/brand/banner-dark-narrow.svg">
  <source media="(max-width: 1011px)" srcset="./assets/brand/banner-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/brand/banner-dark.svg">
  <img src="./assets/brand/banner-light.svg" alt="Maximilian Feix. Developer tools that show their evidence." width="100%">
</picture>
</h1>

I'm an application development apprentice at Hetzner in Germany and an open-source maintainer. In my own time I build command-line tools that answer concrete questions: what changed between two releases, where Docker's disk space went, which public proxies work. They show what they checked, and say so when they couldn't find out. I also make plinkfx, a sound library for games.

[Projects](#projects) · [Upstream contributions](#upstream-contributions) · [Portfolio](https://maximilianfeix.github.io) · [Contact](#contact)

## Projects

### [plinkfx](https://github.com/maximilianfeix/plinkfx)

Game sound effects written as code. Each sound is a short list of numbers that a 3 kB Web Audio player turns into audio, so a game ships no sound files. The tests measure the loudness of every sound (ITU-R BS.1770) against a target for its category and compare its samples with a stored hash.

<picture>
  <source media="(max-width: 1011px) and (prefers-color-scheme: dark)" srcset="./assets/figures/plinkfx-dark-narrow.svg">
  <source media="(max-width: 1011px)" srcset="./assets/figures/plinkfx-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/figures/plinkfx-dark.svg">
  <img src="./assets/figures/plinkfx-light.svg" alt="Waveforms of five plinkfx sounds with their measured loudness: coin −16.1 LUFS, jump −16.1, laser −15.8, explosion −17.0, step-wood −20.4." width="100%">
</picture>

<sub>Five of the sounds, rendered with version 0.3.0, and their maximum momentary loudness. Closer to zero is louder; footsteps are quieter on purpose.</sub>

<!--FACTS:plinkfx:start-->
TypeScript · [v0.3.0 on npm](https://www.npmjs.com/package/plinkfx) · 22,808 npm downloads in 30 days · 181 stars · **[Listen in the browser](https://maximilianfeix.github.io/plinkfx/)**
<!--FACTS:plinkfx:end-->

### [hexvero](https://github.com/maximilianfeix/hexvero)

Compares two builds of an Electron app and lists what changed: IPC channels, the preload bridge, window settings, network hosts. It reads the packaged files without running them and gives the file and line for each change. It runs as a CLI, a CI gate and an MCP server.

<picture>
  <source media="(max-width: 1011px) and (prefers-color-scheme: dark)" srcset="./assets/figures/hexvero-dark-narrow.svg">
  <source media="(max-width: 1011px)" srcset="./assets/figures/hexvero-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/figures/hexvero-dark.svg">
  <img src="./assets/figures/hexvero-light.svg" alt="hexvero comparing builds 1.4.0 and 1.5.0 of an example app. Added: preload member notesdesk.checkUpdate and network host updates.notesdesk.example. Removed: preload member notesdesk.openInShell. Changed: nodeIntegration from true to false. Unknown: IPC channel shell:open." width="100%">
</picture>

<sub>From <code>npx hexvero demo</code>, version 0.12.0. Build 1.5.0 has a channel name that could not be resolved, so <code>shell:open</code> is reported as unknown, not as removed.</sub>

<!--FACTS:hexvero:start-->
TypeScript · [v0.12.0 on npm](https://www.npmjs.com/package/hexvero) · **[Example report](https://maximilianfeix.github.io/hexvero/demo/)**
<!--FACTS:hexvero:end-->

### [dockdu](https://github.com/maximilianfeix/dockdu)

Shows where Docker's disk space went, including the container logs that <code>docker system df</code> leaves out, and which build cache is shared with images, so a prune may not free it. A single Go binary that never deletes anything.

<picture>
  <source media="(max-width: 1011px) and (prefers-color-scheme: dark)" srcset="./assets/figures/dockdu-dark-narrow.svg">
  <source media="(max-width: 1011px)" srcset="./assets/figures/dockdu-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/figures/dockdu-dark.svg">
  <img src="./assets/figures/dockdu-light.svg" alt="One demo host, two totals. docker system df: 387.5 MiB, of which 140.7 MiB is build cache already counted in the images. dockdu: 462.9 MiB, including 216.1 MiB of container logs that df does not show." width="100%">
</picture>

<sub>One demo host, measured with version 0.5.0. The dockdu total is a lower bound.</sub>

<!--FACTS:dockdu:start-->
Go · [v0.5.0 on GitHub](https://github.com/maximilianfeix/dockdu/releases/tag/v0.5.0) · **[How it measures](https://github.com/maximilianfeix/dockdu#how-it-measures)**
<!--FACTS:dockdu:end-->

### [proxy-scraper](https://github.com/maximilianfeix/proxy-scraper)

Collects public HTTP and SOCKS proxies, tests up to 150,000 of them per run and publishes only those that pass, about once an hour. Each run also publishes how every check ended, failures included. Comes as a list, a Python API and a CLI.

<picture>
  <source media="(max-width: 1011px) and (prefers-color-scheme: dark)" srcset="./assets/figures/proxy-scraper-dark-narrow.svg">
  <source media="(max-width: 1011px)" srcset="./assets/figures/proxy-scraper-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/figures/proxy-scraper-dark.svg">
  <img src="./assets/figures/proxy-scraper-light.svg" alt="One proxy-scraper run as 1,000 dots, one per 150 candidates. Of 150,000 candidates, 5,058 answered as a proxy, 2,024 passed a second request and 679 returned the test page unaltered." width="100%">
</picture>

<sub>The run of 27 December 2026, 18:23 UTC. One dot is 150 candidates, and each count includes the ones after it.</sub>

<!--FACTS:proxy-scraper:start-->
Python · [v1.34.0 on PyPI](https://pypi.org/project/proxy-scraper-cli/) · 1,182 PyPI downloads in 30 days · 113 stars · **[Live proxy list](https://proxy-scraper.de/)**
<!--FACTS:proxy-scraper:end-->

### [spillage](https://github.com/maximilianfeix/spillage)

Coding agents keep their conversations on disk unencrypted, including any API keys that appear in them. spillage finds those keys in the logs of 14 agents, scrubs them from text logs, and installs hooks for Claude Code, Codex and Gemini CLI that block new leaks. Python standard library only, no network access.

<picture>
  <source media="(max-width: 1011px) and (prefers-color-scheme: dark)" srcset="./assets/figures/spillage-dark-narrow.svg">
  <source media="(max-width: 1011px)" srcset="./assets/figures/spillage-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/figures/spillage-dark.svg">
  <img src="./assets/figures/spillage-light.svg" alt="Three fake keys found by spillage: a GitHub token pasted into a prompt in Claude Code, a Stripe secret key printed by a tool in Claude Code, and an Anthropic API key printed by a tool in Codex CLI." width="100%">
</picture>

<sub>Fake keys from the test suite in a throwaway home directory, version 0.10.0.</sub>

<!--FACTS:spillage:start-->
Python · [v0.10.0 on PyPI](https://pypi.org/project/spillage/) · **[spillage website](https://maximilianfeix.github.io/spillage/)**
<!--FACTS:spillage:end-->

### [repoville](https://github.com/maximilianfeix/repoville)

Turns a Git repository into a city: folders are districts, and each file is a building that grows with its line count. This is repoville's own code. [Walk around in it](https://maximilianfeix.github.io/repoville/r/maximilianfeix/repoville/).

<a href="https://maximilianfeix.github.io/repoville/r/maximilianfeix/repoville/">
  <picture>
    <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="./assets/city/city-night.jpg">
    <source media="(prefers-reduced-motion: reduce)" srcset="./assets/city/city-day.jpg">
    <source media="(prefers-color-scheme: dark)" srcset="./assets/city/city-night.webp">
    <img src="./assets/city/city-day.webp" alt="The repoville repository rendered as a voxel city by repoville itself. Opens the interactive city." width="100%">
  </picture>
</a>

<sub>Commit [`1557ddf`](https://github.com/maximilianfeix/repoville/commit/1557ddf5eb1f25352efa4875f63562629674b7dd), 16 October 2026: 137 files, 10,819 lines. TypeScript and Three.js.</sub>

### More

- [howmuchai](https://github.com/maximilianfeix/howmuchai) counts the recent commits and pull requests in a repository that carry an AI coding agent's signature.
- [shortfree](https://github.com/maximilianfeix/shortfree) lists unregistered domains of up to four characters. Names of up to three characters are checked every day and verified over RDAP, four-character names weekly and in DNS only. Written in Go.
- [RepoAtlas](https://github.com/maximilianfeix/repoatlas) draws the architecture of a TypeScript repository. Every connection links to the import behind it.
- [AxonPHPCLI](https://github.com/maximilianfeix/AxonPHPCLI) inspects a PHP project and generates its CI pipeline.

<details>
<summary>Uncut output: hexvero, dockdu, spillage and the proxy list</summary>

<br>

<img src="./assets/projects/hexvero.png" alt="Terminal output of npx hexvero demo: interfaces, preload bridge members, IPC channels and window settings that changed between notesdesk 1.4.0 and 1.5.0, each with file and line." width="100%">

<img src="./assets/projects/dockdu.png" alt="Terminal output of dockdu 0.5.0 on the demo setup: docker system df reports 387.5 MiB, container logs on disk add 216.1 MiB, Docker resources in total 462.9 MiB." width="100%">

<img src="./assets/projects/spillage.png" alt="Terminal output of spillage scan on a throwaway home directory with fake keys: 3 secrets spilled, with the place, the way each one got there and a link to rotate it." width="100%">

<img src="./assets/projects/proxy-scraper.jpg" alt="The live proxy list on the website: filters for protocol, country and stability above a table of checked proxies." width="100%">

</details>

## Upstream contributions

Fixes I wrote for projects other people maintain, each merged with tests:

- **[HKUDS/DeepTutor #1626](https://github.com/HKUDS/DeepTutor/pull/1626)**: answering a quiz card with "A" searched the knowledge base for "A", which the search backend rejected. Such turns now skip that search.
- **[MakazhanAlpamys/Soup #1410](https://github.com/MakazhanAlpamys/Soup/pull/1410)**: PPO training crashed before its first step, and a training set that was too small made it hang. Training now starts, and a set that is too small gives a clear error.
- **[semantica-agi/semantica #1828](https://github.com/semantica-agi/semantica/pull/1828)**: links between decisions made through its MCP server were lost on restart because only memory was updated. They are now saved, and rolled back if saving fails.
- **[intuit/stunt-double #75](https://github.com/intuit/stunt-double/pull/75)**: when a mock factory raised an exception, the error was only logged and the call treated as not mocked. It now surfaces as an error.
- **[IlyaP358/fluxcast #164](https://github.com/IlyaP358/fluxcast/pull/164)**: on Debian and Ubuntu, <code>iw</code> and <code>wpa_cli</code> were reported missing although installed, because <code>/usr/sbin</code> is not on a normal user's PATH. They are now looked up there too.

## What I work with

- **Languages:** TypeScript (plinkfx, hexvero, repoville), Python (proxy-scraper, spillage), Go (dockdu, shortfree), PHP (AxonPHPCLI)
- **Backend and networking:** concurrent network checks with asyncio, HTTP, SOCKS and TLS, DNS and RDAP, the Docker Engine API, MCP servers
- **Delivery:** GitHub Actions, Docker images, releases to npm, PyPI and Homebrew, tests on Linux, macOS and Windows
- **Security:** static analysis of Electron apps, secret detection, CodeQL and OpenSSF Scorecard

## Activity

<!--STATS:start-->
<picture>
  <source media="(max-width: 1011px) and (prefers-color-scheme: dark)" srcset="./assets/stats-dark-narrow.svg">
  <source media="(max-width: 1011px)" srcset="./assets/stats-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/stats-dark.svg">
  <img src="./assets/stats-light.svg" alt="361 stars on my repositories, 36 pull requests merged upstream, 7 projects that merged them." width="100%">
</picture>
<!--STATS:end-->

<!--NUMBERS:start-->
<sub>As of 27 Dec 2026 (downloads fetched 27 Dec 2026), public repositories only. Pull requests to my own or my employer's repositories, and 8 that only list or package my projects, are not counted.</sub>
<!--NUMBERS:end-->

### Latest releases

<!--SHIPPED:start-->
- [plinkfx v0.3.0](https://github.com/maximilianfeix/plinkfx/releases/tag/v0.3.0), 15 Nov 2026
- [proxy-scraper v1.34.0](https://github.com/maximilianfeix/proxy-scraper/releases/tag/v1.34.0), 12 Nov 2026
- [howmuchai v0.1.0](https://github.com/maximilianfeix/howmuchai/releases/tag/v0.1.0), 2 Nov 2026
<!--SHIPPED:end-->

<details>
<summary>Download figures: definition, window, source, fetch date</summary>

<br>

<!--DATA:start-->
| Figure | Value | Window | Definition | Source | Fetched |
|---|---|---|---|---|---|
| plinkfx · npm downloads | 22,808 | 2026-11-27 – 2026-12-26 | Sum of the daily npm downloads of this package in the 30-day window npm reports; packages it depends on are not added. | [api.npmjs.org/downloads/range/last-month/plinkfx](https://www.npmjs.com/package/plinkfx) | 27 Dec 2026 |
| hexvero · npm downloads | 972 | 2026-11-27 – 2026-12-26 | Sum of the daily npm downloads of this package in the 30-day window npm reports; packages it depends on are not added. | [api.npmjs.org/downloads/range/last-month/hexvero](https://www.npmjs.com/package/hexvero) | 27 Dec 2026 |
| dockdu · GitHub downloads | 78 | all time | Sum of download_count of the 32 program archives (one per OS and CPU) across all 8 releases; checksums and other files are not counted. Homebrew cask installs fetch these archives and are included; go install, container image pulls and git clones are not. | [GitHub API, releases and assets of maximilianfeix/dockdu (all pages)](https://github.com/maximilianfeix/dockdu/releases) | 27 Dec 2026 |
| proxy-scraper · PyPI downloads | 1,182 | 2026-11-27 – 2026-12-26 | Sum of the daily PyPI downloads without mirrors (pypistats.org, from PyPI's public BigQuery data) over the 30 days up to the last day with figures. | [pypistats.org/api/packages/proxy-scraper-cli/overall?mirrors=false](https://pypistats.org/packages/proxy-scraper-cli) | 27 Dec 2026 |
| spillage · PyPI downloads | 42 | 2026-11-27 – 2026-12-26 | Sum of the daily PyPI downloads without mirrors (pypistats.org, from PyPI's public BigQuery data) over the 30 days up to the last day with figures. | [pypistats.org/api/packages/spillage/overall?mirrors=false](https://pypistats.org/packages/spillage) | 27 Dec 2026 |
<!--DATA:end-->

A failed fetch keeps the last valid figure with its original date; it never shows up as zero. Each successful fetch is appended to [`data/downloads.csv`](data/downloads.csv). A download is not a user or a unique install. How this profile is built: [`docs/MAINTAINING.md`](docs/MAINTAINING.md).

</details>

## Contact

Questions, bug reports and ideas for working together are welcome in the [proxy-scraper discussions](https://github.com/maximilianfeix/proxy-scraper/discussions) or as an issue on any project.
