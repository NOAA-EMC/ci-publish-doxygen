import html
from pathlib import Path
import sys

from packaging.version import InvalidVersion, Version

site = Path(sys.argv[1])


root_paths = sorted(
    site.iterdir(),
    key=lambda path: (not path.name.startswith("ver-"), not path.name.startswith("v"), path.name),
)
versions_by_version = {}
for path in root_paths + sorted(site.glob("previous_versions/*")):
    name = path.name.removeprefix("ver-")
    try:
        version = Version(name)
    except InvalidVersion:
        continue
    if (path / "index.html").is_file():
        versions_by_version.setdefault(version, path)

versions = [path for version, path in sorted(versions_by_version.items(), reverse=True)]
links = [
    f'<li><a href="../{html.escape(path.relative_to(site).as_posix(), quote=True)}/index.html">'
    f"v{html.escape(path.name.removeprefix('ver-').removeprefix('v'))}</a></li>"
    for path in versions
]

index = site / "latest" / "index.html"
content = index.read_text(encoding="utf-8")
marker = '<div class="contents">'
if content.count(marker) != 1:
    raise SystemExit("Expected one Doxygen contents section on the latest front page")
section = (
    '\n<section aria-label="Documentation versions">\n'
    "<h2>Documentation versions</h2>\n<ul>\n"
    + "\n".join(links)
    + "\n</ul>\n</section>\n"
)
index.write_text(content.replace(marker, marker + section, 1), encoding="utf-8")
