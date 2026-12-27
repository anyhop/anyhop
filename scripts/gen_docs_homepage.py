#!/usr/bin/env python3
"""Generate the MkDocs homepage (docs/index.md) from README.md.

Prepends the page metadata and rewrites internal doc links,
``](docs/foo.md)`` -> ``](foo.md)``, because the generated page already lives
inside docs/.
"""

from __future__ import annotations

import sys

# Tab title and meta description for the docs homepage. The visible heading
# stays the README's own "# anyhop".
_HOME_META = """---
title: "anyhop — several VPN exits at once"
description: "anyhop keeps several VPN exits live and routes each connection by rule — domain, IP range, or a default you choose. CLI, web UI, REST API."
---

"""


def generate(readme: str) -> str:
    return _HOME_META + readme.replace("](docs/", "](")


def main() -> None:
    readme_path, out_path = sys.argv[1], sys.argv[2]
    with open(readme_path, encoding="utf-8") as f:
        readme = f.read()
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(generate(readme))


if __name__ == "__main__":
    main()
