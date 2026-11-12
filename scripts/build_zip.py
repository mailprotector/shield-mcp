#!/usr/bin/env python3
"""Builds the zip that is uploaded to ChatGPT's plugin directory, and its checksum, in dist/.

The Release workflow runs it after `check.py --release` passes. The zip holds ChatGPT's files
only: its manifest and MCP config, the skills, the images, the README and the LICENSE. Claude's
directory reads its own two files from the repository, so they are left out.

Only a fixed list of paths is packed, so nothing else in the working folder ends up in a
package that strangers will download.
"""

import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ['plugin.json', 'mcp.json', 'README.md', 'LICENSE']
FOLDERS = ['skills', 'assets']
# The same bytes for the same commit, whenever and wherever it is built, so the checksum can be
# reproduced from the tag.
FIXED_TIME = (1980, 1, 1, 0, 0, 0)


def members():
    paths = [ROOT / name for name in FILES]
    for folder in FOLDERS:
        paths += [path for path in (ROOT / folder).rglob('*') if path.is_file()]
    return sorted(path for path in paths if path.is_file() and not path.name.startswith('.'))


def main():
    manifest = json.loads((ROOT / 'plugin.json').read_text(encoding='utf-8'))
    dist = ROOT / 'dist'
    dist.mkdir(exist_ok=True)
    archive = dist / f'{manifest["name"]}-plugin-{manifest["version"]}.zip'

    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as package:
        for path in members():
            name = path.relative_to(ROOT).as_posix()
            entry = zipfile.ZipInfo(name, FIXED_TIME)
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o644 << 16
            package.writestr(entry, path.read_bytes())
            print(f'  {name}')

    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    (dist / f'{archive.name}.sha256').write_text(f'{digest}  {archive.name}\n', encoding='utf-8')
    print(f'{archive.relative_to(ROOT)}: {archive.stat().st_size} bytes, sha256 {digest}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
