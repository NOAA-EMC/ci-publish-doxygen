from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


class VersionLinksTest(unittest.TestCase):
    def test_pep440_order(self):
        tags = [
            "v1.0.0.dev1",
            "v1.0.0a1",
            "v1.0.0a2",
            "v1.0.0b1",
            "v1.0.0rc1",
            "v1.0.0rc2",
            "v1.0.0rc10",
            "v1.0.0",
            "v1.0.0.post1",
            "v1.0.0+build.2",
            "v1.0.0+build.10",
            "v1.10.0",
            "v2.0.0",
        ]
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory)
            (site / "latest").mkdir()
            (site / "latest" / "index.html").write_text('<div class="contents">')
            for tag in reversed(tags):
                (site / tag).mkdir()
                (site / tag / "index.html").touch()
            subprocess.run(
                [sys.executable, str(Path(__file__).with_name("update-doc-versions.py")), str(site)],
                check=True,
            )
            content = (site / "latest" / "index.html").read_text()

        links = re.findall(r'href="\.\./([^/]+)/index\.html"', content)
        self.assertEqual(
            links,
            [
                "v2.0.0",
                "v1.10.0",
                "v1.0.0.post1",
                "v1.0.0+build.10",
                "v1.0.0+build.2",
                "v1.0.0",
                "v1.0.0rc10",
                "v1.0.0rc2",
                "v1.0.0rc1",
                "v1.0.0b1",
                "v1.0.0a2",
                "v1.0.0a1",
                "v1.0.0.dev1",
            ],
        )

    def test_invalid_pep440_versions_are_ignored(self):
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory)
            (site / "latest").mkdir()
            (site / "latest" / "index.html").write_text('<div class="contents">')
            for name in ("v1.0.0-alpha.beta", "v1.0.0"):
                path = site / name
                path.mkdir()
                (path / "index.html").touch()
            subprocess.run(
                [sys.executable, str(Path(__file__).with_name("update-doc-versions.py")), str(site)],
                check=True,
            )
            content = (site / "latest" / "index.html").read_text()

        self.assertEqual(
            re.findall(r'href="\.\./([^/]+)/index\.html"', content),
            ["v1.0.0"],
        )

    def test_existing_directory_layouts_and_duplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory)
            (site / "latest").mkdir()
            (site / "latest" / "index.html").write_text('<div class="contents">')
            for name in (
                "ver-3.5.0",
                "3.5.0",
                "v3.5.0",
                "v2.0.0",
                "previous_versions/v1.9.0",
                "previous_versions/v1.8.0",
            ):
                path = site / name
                path.mkdir(parents=True)
                (path / "index.html").touch()
            (site / "ver-4.0.0").mkdir()
            subprocess.run(
                [sys.executable, str(Path(__file__).with_name("update-doc-versions.py")), str(site)],
                check=True,
            )
            content = (site / "latest" / "index.html").read_text()

        self.assertEqual(
            re.findall(r'href="\.\./([^"]+)/index\.html">([^<]+)</a>', content),
            [
                ("ver-3.5.0", "v3.5.0"),
                ("v2.0.0", "v2.0.0"),
                ("previous_versions/v1.9.0", "v1.9.0"),
                ("previous_versions/v1.8.0", "v1.8.0"),
            ],
        )


if __name__ == "__main__":
    unittest.main()
