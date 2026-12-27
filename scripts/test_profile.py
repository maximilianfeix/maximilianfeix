#!/usr/bin/env python3
"""Checks that need no network: python3 -m unittest discover -s scripts -p "test_*.py" """

import csv
import json
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_profile as bp  # noqa: E402
import render_figures as rf  # noqa: E402

README = (bp.ROOT / "README.md").read_text(encoding="utf-8")
NOW = datetime(2026, 12, 28, 5, 23, tzinfo=timezone.utc)


class Readme(unittest.TestCase):
    def test_every_generated_section_has_exactly_one_marker_pair(self):
        for name in [f"FACTS:{p.slug}" for p in bp.PROJECTS] + ["SHIPPED", "STATS", "NUMBERS", "DATA"]:
            self.assertEqual(README.count(f"<!--{name}:start-->"), 1, name)
            self.assertEqual(README.count(f"<!--{name}:end-->"), 1, name)

    def test_replacing_a_section_twice_changes_nothing_more(self):
        once = bp.replace_section(README, "SHIPPED", r"a \1 backslash")
        self.assertEqual(once, bp.replace_section(once, "SHIPPED", r"a \1 backslash"))
        self.assertIn(r"a \1 backslash", once)

    def test_local_files_exist(self):
        refs = re.findall(r'(?:src|srcset)="\./([^"]+)"', README) + re.findall(r"\]\(((?:docs|data)/[^)]+)\)", README)
        self.assertGreater(len(refs), 15)
        for ref in refs:
            self.assertTrue((bp.ROOT / ref).is_file(), ref)

    def test_theme_is_never_combined_with_another_condition(self):
        # For visitors with a fixed theme, GitHub replaces the whole media attribute of such a source,
        # so "(max-width: ...) and (prefers-color-scheme: dark)" would apply at every width.
        for media in re.findall(r'media="([^"]*prefers-color-scheme[^"]*)"', README):
            self.assertRegex(media, r"^\(prefers-color-scheme: (dark|light)\)$")

    def test_every_image_has_alt_text(self):
        for img in re.findall(r"<img[^>]*>", README):
            self.assertRegex(img, r'alt="[^"]{8,}"')


class Metrics(unittest.TestCase):
    def update(self, start: dict, fail: bool = False, value: int = 7) -> tuple[dict, str]:
        """Run update_metrics for one project against a temporary data folder."""
        def fetch(pr):
            if fail:
                raise TimeoutError("down")
            return dict(value=value, start="2026-11-28", end="2026-12-27", label="npm downloads", period="30 days", url="u")
        with tempfile.TemporaryDirectory() as d, mock.patch.multiple(
                bp, METRICS=Path(d) / "m.json", HISTORY=Path(d) / "h.csv", PROJECTS=bp.PROJECTS[:1],
                fetch_version=fetch, fetch_downloads=fetch):
            bp.METRICS.write_text(json.dumps(start), encoding="utf-8")
            m = bp.update_metrics(NOW, [])
            return m, bp.HISTORY.read_text(encoding="utf-8") if bp.HISTORY.exists() else ""

    def test_a_failed_fetch_keeps_the_old_value_and_its_date(self):
        old = {"plinkfx/downloads": dict(value=5, fetched_at="2026-12-01T00:00:00Z", status="ok")}
        m, history = self.update(old, fail=True)
        self.assertEqual(m["plinkfx/downloads"]["value"], 5)
        self.assertEqual(m["plinkfx/downloads"]["fetched_at"], "2026-12-01T00:00:00Z")
        self.assertIn("fetch failed", m["plinkfx/downloads"]["status"])
        self.assertNotIn("value", m["plinkfx/version"])  # never fetched: no figure, not a zero
        self.assertEqual(history, "")

    def test_a_successful_fetch_is_recorded_once(self):
        m, history = self.update({}, fail=False)
        self.assertEqual(m["plinkfx/downloads"]["value"], 7)
        self.assertEqual(len(list(csv.reader(history.splitlines()))), 2)  # header and one row

    def test_a_sudden_zero_does_not_replace_a_figure(self):
        old = {"plinkfx/downloads": dict(value=5, fetched_at="2026-12-01T00:00:00Z", status="ok")}
        m, history = self.update(old, value=0)
        self.assertEqual(m["plinkfx/downloads"]["value"], 5)
        self.assertEqual(history, "")

    def test_a_missing_figure_is_left_out_of_the_facts(self):
        facts = bp.render_facts({}, bp.PROJECTS[0], {})
        self.assertNotRegex(facts, r"\d")


class Figures(unittest.TestCase):
    data = json.loads(rf.SOURCE.read_text(encoding="utf-8"))

    def test_committed_figures_match_their_data(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.multiple(rf, BRAND=Path(d) / "brand", FIGURES=Path(d) / "figures"), \
                mock.patch.object(sys, "argv", ["render_figures.py"]):
            rf.main()
            for folder, real in ((rf.BRAND, "brand"), (rf.FIGURES, "figures")):
                for f in folder.iterdir():
                    self.assertEqual(f.read_bytes(), (bp.ROOT / "assets" / real / f.name).read_bytes(),
                                     f"{f.name}: run scripts/render_figures.py")

    def test_svgs_are_plain_and_small(self):
        for f in (bp.ROOT / "assets").rglob("*.svg"):
            if "snake" in f.parts:
                continue
            body = f.read_text(encoding="utf-8")
            ET.fromstring(body)
            self.assertNotRegex(body, r"<script|<foreignObject|href=")
            self.assertLess(len(body), 100_000, f.name)

    def test_the_numbers_add_up(self):
        d = self.data["dockdu"]
        self.assertAlmostEqual(d["df_mib"] - d["shared_cache_mib"] + d["logs_mib"], d["total_mib"], delta=0.11)
        counts = [s["count"] for s in self.data["proxy-scraper"]["stages"]]
        self.assertEqual(counts, sorted(counts, reverse=True))


if __name__ == "__main__":
    unittest.main()
