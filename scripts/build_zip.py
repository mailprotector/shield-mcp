#!/usr/bin/env python3
"""Builds the zip that is uploaded to ChatGPT's plugin directory, and its checksum, in dist/.

The Release workflow runs it after `check.py --release` passes. The zip holds ChatGPT's manifest
and MCP config from chatgpt/, and the skills, the images, the README and the LICENSE.

Claude's directory reads the claude/ folder as it is and accepts nothing from outside it, so every
file the two packages have in common is kept there, and this script copies it into the zip under
the name ChatGPT expects.

Only the paths listed here are packed, so nothing else in the working folder ends up in a package
that strangers will download.
"""

import hashlib
import json
import sys
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
# Name in the zip: the file in the repository it is read from.
FILES = {
    'plugin.json': 'chatgpt/plugin.json',
    'mcp.json': 'chatgpt/mcp.json',
    'README.md': 'claude/README.md',
    'LICENSE': 'claude/LICENSE',
    'assets/icon.png': 'claude/.claude-plugin/icon.png',
    'assets/logo.png': 'claude/.claude-plugin/icon.png',
}
# Folder in the zip: the folder in the repository whose files go into it.
FOLDERS = {'skills': 'claude/skills'}
# The same bytes for the same commit, whenever and wherever it is built, so the checksum can be
# reproduced from the tag.
FIXED_TIME = (1980, 1, 1, 0, 0, 0)


def members():
    """Each file's name in the zip and the file it is read from, in the order they are packed."""
    sources = {name: ROOT / source for name, source in FILES.items()}
    for name, source in FOLDERS.items():
        folder = ROOT / source
        for path in folder.rglob('*'):
            if path.is_file() and not path.name.startswith('.'):
                sources[f'{name}/{path.relative_to(folder).as_posix()}'] = path
    return dict(sorted(sources.items(), key=lambda member: PurePosixPath(member[0]).parts))


def main():
    manifest = json.loads((ROOT / FILES['plugin.json']).read_text(encoding='utf-8'))
    dist = ROOT / 'dist'
    dist.mkdir(exist_ok=True)
    archive = dist / f'{manifest["name"]}-plugin-{manifest["version"]}.zip'

    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as package:
        for name, path in members().items():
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
