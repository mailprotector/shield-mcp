#!/usr/bin/env python3
"""Prints the section of CHANGELOG.md for the version in the manifest.

The Release workflow passes it to `gh release create` as the release's description, so the
GitHub Release and the portals' release notes have one source. A release candidate tag such as
v1.0.0-rc.1 gets the section of the version it is a candidate for, since the manifest says 1.0.0.

`check.py --release` uses `section` to refuse a version that has no section here.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHANGELOG = 'CHANGELOG.md'
# A version's heading: `## 1.0.0`, with anything after the version, such as a date, allowed.
HEADING = re.compile(r'^## +(\S+).*$', re.MULTILINE)


def section(version):
    """The text under the version's heading, up to the next version's. None when there is no heading."""
    file = ROOT / CHANGELOG
    text = file.read_text(encoding='utf-8') if file.is_file() else ''
    headings = list(HEADING.finditer(text))
    for index, heading in enumerate(headings):
        if heading.group(1) == version:
            end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
            return text[heading.end():end].strip()
    return None


def main():
    version = json.loads((ROOT / 'chatgpt/plugin.json').read_text(encoding='utf-8'))['version']
    notes = section(version)
    if not notes:
        print(f'{CHANGELOG}: no notes for version {version}', file=sys.stderr)
        return 1
    print(notes)
    return 0


if __name__ == '__main__':
    sys.exit(main())
