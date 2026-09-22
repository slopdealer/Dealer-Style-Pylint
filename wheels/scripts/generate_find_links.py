#!/usr/bin/env python3
"""Generate a static pip --find-links page for the wheel directory."""

from __future__ import annotations

import hashlib
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
OUTPUT = ROOT / "find-links" / "index.html"


def main() -> None:
    wheels = sorted(DIST.glob("*.whl"))
    if len(wheels) != 2:
        raise SystemExit(f"expected exactly two wheels, found {len(wheels)}")
    links = []
    for wheel in wheels:
        digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
        name = escape(wheel.name)
        links.append(
            f'    <a href="../dist/{name}#sha256={digest}" '
            f'data-requires-python="&gt;=3.10.0">{name}</a><br>'
        )
    document = (
        "<!doctype html>\n"
        '<html lang="en">\n'
        "  <head>\n"
        '    <meta charset="utf-8">\n'
        "    <title>Pylint league wheels</title>\n"
        "  </head>\n"
        "  <body>\n"
        "    <h1>Pylint league wheels</h1>\n"
        + "\n".join(links)
        + "\n  </body>\n</html>\n"
    )
    OUTPUT.write_text(document, encoding="utf-8")
    print(OUTPUT)


if __name__ == "__main__":
    main()
