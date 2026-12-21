#!/usr/bin/env python3
"""Checks the plugin's files against what the ChatGPT and Claude directories accept.

The Check workflow runs it on every pull request. The Release workflow runs it with --release,
which adds the checks a package must pass before it is uploaded: nothing left as TODO, every
listing field filled in, every referenced image present, the tag matching the version, and
CHANGELOG.md having notes for that version.

Claude's plugin is the claude/ folder. ChatGPT's is the zip that build_zip.py makes from the two
files in chatgpt/ and from files in claude/.

Standard library only, so it runs on a GitHub-hosted runner and on a laptop with no install.
"""

import argparse
import json
import re
import struct
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

# `python3 -I` leaves the script's own folder off the import path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_zip import members as zip_members
from release_notes import CHANGELOG, section as changelog_section

ROOT = Path(__file__).resolve().parent.parent
CLAUDE_FOLDER = 'claude'
CLAUDE_MANIFEST = f'{CLAUDE_FOLDER}/.claude-plugin/plugin.json'
CLAUDE_MCP = f'{CLAUDE_FOLDER}/.mcp.json'
CLAUDE_SKILLS = f'{CLAUDE_FOLDER}/skills'
CLAUDE_LICENSE = f'{CLAUDE_FOLDER}/LICENSE'
# Claude's directory reads the icon from this place in the plugin's folder.
CLAUDE_ICON = './.claude-plugin/icon.png'
# Claude's directory treats every file in the submitted folder as part of the plugin, and from an
# organization that is not Verified it accepts only Markdown, text, JSON, YAML and images.
CLAUDE_FILE_SUFFIXES = {'.md', '.txt', '.json', '.yaml', '.yml', '.png', '.jpg', '.jpeg', '.gif', '.webp'}
CLAUDE_FILE_NAMES = {'LICENSE'}
# The README both packages use. It is kept in Claude's folder and copied into ChatGPT's zip.
README = f'{CLAUDE_FOLDER}/README.md'
OPENAI_MANIFEST = 'chatgpt/plugin.json'
OPENAI_MCP = 'chatgpt/mcp.json'

NAME = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
SEMVER = re.compile(r'^\d+\.\d+\.\d+$')
# OpenAI's limits on the listing fields under extensions["com.openai"].interface.
INTERFACE_LIMITS = {'displayName': 30, 'shortDescription': 30, 'longDescription': 4000, 'developerName': 80}
INTERFACE_REQUIRED = ['displayName', 'shortDescription', 'longDescription', 'developerName', 'category',
                      'websiteURL', 'supportURL', 'privacyPolicyURL', 'termsOfServiceURL']
# OpenAI rejects any other value as plugin_category_unknown.
CATEGORIES = ['Productivity', 'Creativity', 'Developer Tools', 'Business & Operations', 'Data & Analytics',
              'Communication', 'Education & Research', 'Security', 'Finance', 'Healthcare', 'Travel',
              'Entertainment', 'Other']
IMAGE_FIELDS = ['composerIcon', 'composerIconDark', 'logo', 'logoDark']
# OpenAI shows each brand color on this background and asks for at least 2:1 contrast with it.
BRAND_COLOR_BACKGROUNDS = {'brandColor': '#FFFFFF', 'brandColorDark': '#212121'}
MIN_BRAND_CONTRAST = 2.0
HEX_COLOR = re.compile(r'^#[0-9A-Fa-f]{6}$')
MAX_IMAGE_BYTES = 5 * 1024 * 1024
MIN_README_WORDS = 40
# OpenAI's first review of a plugin with an MCP server needs exactly this many cases of each kind,
# and the portal reads them only from the uploaded zip.
TEST_CASE_COUNTS = {'positive': 5, 'negative': 3}
TEST_CASE_FIELDS = {'positive': ['description', 'prompt', 'tools_triggered', 'expected_behavior'],
                    'negative': ['description', 'prompt']}
MAX_TEST_CASE_DESCRIPTION = 4000
# OpenAI rejects a package with these. Reviewer access is entered in its dashboard.
REVIEW_FORBIDDEN = ['test_credentials', 'reviewer_instructions']
# OpenAI's upload refuses a server that signs in with OAuth unless its auth settings give both of
# these, even when the server publishes them in its OAuth metadata.
OAUTH_TYPES = {'oauth', 'mixed'}
OAUTH_URL_FIELDS = ['authorizationUrl', 'tokenUrl']
# ChatGPT sends the OAuth `resource` parameter only when the auth settings give it, and Shield
# refuses a sign-in whose resource isn't its MCP server.
OAUTH_RESOURCE_FIELD = 'resource'
# The tool table in the README is the list of tools a test case may name.
README_TOOL_ROW = re.compile(r'^\| `([a-z0-9_]+)` \|', re.MULTILINE)

errors = []
warnings = []


def fail(message):
    errors.append(message)


def warn(message):
    warnings.append(message)


def load(path):
    try:
        return json.loads((ROOT / path).read_text(encoding='utf-8'))
    except FileNotFoundError:
        fail(f'{path}: missing')
    except json.JSONDecodeError as error:
        fail(f'{path}: not valid JSON ({error})')
    return {}


def placeholder(value):
    return isinstance(value, str) and (value.strip() == '' or value.startswith('TODO'))


def walk(value, path=''):
    """Yields (path, value) for every string, number and boolean in a JSON document."""
    if isinstance(value, dict):
        for key, child in value.items():
            yield from walk(child, f'{path}.{key}' if path else key)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk(child, f'{path}[{index}]')
    else:
        yield path, value


def check_identity(claude, openai):
    for path, manifest in ((CLAUDE_MANIFEST, claude), (OPENAI_MANIFEST, openai)):
        name, version = manifest.get('name'), manifest.get('version')
        if not isinstance(name, str) or not NAME.match(name) or len(name) > 64:
            fail(f'{path}: name must be lowercase letters, numbers and single hyphens, 64 characters at most')
        if not isinstance(version, str) or not SEMVER.match(version):
            fail(f'{path}: version must look like 1.2.3')
    if claude.get('name') != openai.get('name'):
        fail(f'the two manifests have different names: {claude.get("name")!r} and {openai.get("name")!r}')
    if claude.get('version') != openai.get('version'):
        fail(f'the two manifests have different versions: {claude.get("version")!r} and {openai.get("version")!r}')
    if not openai.get('$schema'):
        fail(f'{OPENAI_MANIFEST}: $schema is required')


def check_links(path, manifest):
    for where, value in walk(manifest):
        key = where.rsplit('.', 1)[-1]
        is_link = key.lower().endswith('url') or key in ('homepage', 'repository')
        if is_link and isinstance(value, str) and not placeholder(value) and not value.startswith('https://'):
            fail(f'{path}: {where} must be an https link')


def check_interface(openai):
    interface = openai.get('extensions', {}).get('com.openai', {}).get('interface', {})
    for field, limit in INTERFACE_LIMITS.items():
        value = interface.get(field)
        if isinstance(value, str) and not placeholder(value) and len(value) > limit:
            fail(f'{OPENAI_MANIFEST}: {field} is {len(value)} characters, and the limit is {limit}')
    category = interface.get('category')
    if category is not None and not placeholder(category) and category not in CATEGORIES:
        fail(f'{OPENAI_MANIFEST}: category {category!r} is not one of OpenAI\'s categories: {", ".join(CATEGORIES)}')
    prompts = interface.get('defaultPrompt', [])
    if len(prompts) > 3:
        fail(f'{OPENAI_MANIFEST}: defaultPrompt has {len(prompts)} prompts, and the limit is 3')
    for prompt in prompts:
        if len(prompt) > 128:
            fail(f'{OPENAI_MANIFEST}: a defaultPrompt is {len(prompt)} characters, and the limit is 128')
    capabilities = interface.get('capabilities', [])
    if len(capabilities) > 20:
        fail(f'{OPENAI_MANIFEST}: capabilities has {len(capabilities)} items, and the limit is 20')
    for capability in capabilities:
        if len(capability) >= 120:
            fail(f'{OPENAI_MANIFEST}: a capability is {len(capability)} characters, and it must be under 120')
    for field, background in BRAND_COLOR_BACKGROUNDS.items():
        color = interface.get(field)
        if color is None or placeholder(color):
            continue
        if not HEX_COLOR.match(color):
            fail(f'{OPENAI_MANIFEST}: {field} must be in the form #RRGGBB')
        elif contrast(color, background) < MIN_BRAND_CONTRAST:
            fail(f'{OPENAI_MANIFEST}: {field} {color} has {contrast(color, background):.2f}:1 contrast against '
                 f'{background}, and OpenAI asks for at least 2:1')
    return interface


def luminance(color):
    """Relative luminance of a #RRGGBB color, as WCAG defines it."""
    channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(first, second):
    lighter, darker = sorted((luminance(first), luminance(second)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def server_urls(path, config):
    urls = set()
    for name, server in config.get('mcpServers', {}).items():
        url = server.get('url', '')
        if not url.startswith('https://'):
            fail(f'{path}: server {name} must have an https url')
        urls.add(url)
    if not urls:
        fail(f'{path}: no MCP server is declared')
    return urls


def check_servers(claude_mcp, openai_mcp):
    if server_urls(CLAUDE_MCP, claude_mcp) != server_urls(OPENAI_MCP, openai_mcp):
        fail(f'{CLAUDE_MCP} and {OPENAI_MCP} name different servers')
    # OpenAI rejects a package with request headers or a client secret in it. The secret, when
    # there is one, is entered in its dashboard.
    for where, value in walk(openai_mcp):
        keys = where.replace('[', '.').split('.')
        if 'clientSecret' in keys or ('headers' in keys and value not in ('', None)):
            fail(f'{OPENAI_MCP}: {where} must not be in the package')
    for name, server in openai_mcp.get('mcpServers', {}).items():
        check_oauth_urls(name, server)


def check_oauth_urls(name, server):
    auth = server.get('extensions', {}).get('com.openai', {}).get('auth') or {}
    if not isinstance(auth, dict) or auth.get('type') not in OAUTH_TYPES:
        return
    for field in [*OAUTH_URL_FIELDS, OAUTH_RESOURCE_FIELD]:
        value = auth.get(field)
        if not isinstance(value, str) or not value:
            fail(f'{OPENAI_MCP}: server {name} signs in with OAuth, so its auth needs {field}')
            continue
        url = urlsplit(value)
        if url.scheme != 'https' or not url.hostname or url.username or url.password or url.fragment:
            fail(f'{OPENAI_MCP}: server {name} auth.{field} must be an https URL with no credentials or fragment')
    resource = auth.get(OAUTH_RESOURCE_FIELD)
    if resource and resource != server.get('url'):
        fail(f'{OPENAI_MCP}: server {name} auth.{OAUTH_RESOURCE_FIELD} must be the same as its url')


def readme_tools():
    readme = ROOT / README
    return set(README_TOOL_ROW.findall(readme.read_text(encoding='utf-8'))) if readme.exists() else set()


def check_review(openai, openai_mcp):
    review = openai.get('extensions', {}).get('com.openai', {}).get('review') or {}
    if not isinstance(review, dict):
        fail(f'{OPENAI_MANIFEST}: review must be an object')
        return
    for field in REVIEW_FORBIDDEN:
        if field in review:
            fail(f'{OPENAI_MANIFEST}: review.{field} must not be in the package')
    cases = review.get('test_cases')
    if cases is None:
        return
    if not isinstance(cases, dict):
        fail(f'{OPENAI_MANIFEST}: review.test_cases must be an object')
        return
    if len(openai_mcp.get('mcpServers', {})) != 1:
        fail(f'{OPENAI_MANIFEST}: review.test_cases needs exactly one server in {OPENAI_MCP}')
    tools = readme_tools()
    for kind, count in TEST_CASE_COUNTS.items():
        listed = cases.get(kind)
        if not isinstance(listed, list) or len(listed) != count:
            found = len(listed) if isinstance(listed, list) else 0
            fail(f'{OPENAI_MANIFEST}: review.test_cases.{kind} has {found} case(s), and OpenAI needs exactly {count}')
            continue
        for index, case in enumerate(listed):
            where = f'review.test_cases.{kind}[{index}]'
            if not isinstance(case, dict):
                fail(f'{OPENAI_MANIFEST}: {where} must be an object')
                continue
            for field in TEST_CASE_FIELDS[kind]:
                value = case.get(field)
                if not isinstance(value, str) or not value.strip():
                    fail(f'{OPENAI_MANIFEST}: {where}.{field} is required')
            description = case.get('description')
            if kind == 'positive' and isinstance(description, str) and len(description) > MAX_TEST_CASE_DESCRIPTION:
                fail(f'{OPENAI_MANIFEST}: {where}.description is {len(description)} characters, '
                     f'and the limit is {MAX_TEST_CASE_DESCRIPTION}')
            triggered = case.get('tools_triggered')
            if kind == 'positive' and isinstance(triggered, str):
                for tool in (name.strip() for name in triggered.split(',')):
                    if tool and tool not in tools:
                        fail(f'{OPENAI_MANIFEST}: {where}.tools_triggered names {tool}, '
                             f'which is not in the tool table in {README}')


def check_skills():
    skills = sorted(path for path in (ROOT / CLAUDE_SKILLS).glob('*') if path.is_dir())
    if not skills:
        fail(f'{CLAUDE_SKILLS}/: no skill found')
    for skill in skills:
        where = f'{CLAUDE_SKILLS}/{skill.name}'
        file = skill / 'SKILL.md'
        if not file.exists():
            fail(f'{where}: SKILL.md is missing')
            continue
        header = re.match(r'^---\n(.*?)\n---\n', file.read_text(encoding='utf-8'), re.DOTALL)
        fields = dict(re.findall(r'^(\w+):\s*(.+)$', header.group(1), re.MULTILINE)) if header else {}
        if fields.get('name') != skill.name:
            fail(f'{where}/SKILL.md: name in the header must be {skill.name!r}')
        description = fields.get('description', '')
        if not description or len(description) > 1024:
            fail(f'{where}/SKILL.md: description is required, 1024 characters at most')


def check_readme():
    readme = ROOT / README
    words = len(readme.read_text(encoding='utf-8').split()) if readme.exists() else 0
    if words < MIN_README_WORDS:
        fail(f'{README}: {words} words, and Claude\'s directory asks for at least {MIN_README_WORDS}')


def check_claude_folder(claude):
    folder = ROOT / CLAUDE_FOLDER
    for path in sorted(folder.rglob('*')):
        name = path.relative_to(ROOT).as_posix()
        if path.is_symlink():
            fail(f'{name}: a link, and Claude\'s directory is given only real files')
        elif path.is_file() and path.name != '.DS_Store':
            if path.suffix.lower() not in CLAUDE_FILE_SUFFIXES and path.name not in CLAUDE_FILE_NAMES:
                fail(f'{name}: Claude\'s directory accepts only Markdown, text, JSON, YAML and image files')
    if 'icon' in claude and claude['icon'] != CLAUDE_ICON:
        fail(f'{CLAUDE_MANIFEST}: icon must be {CLAUDE_ICON}, where Claude\'s directory reads it')
    # GitHub reads the license at the top of the repository, and Claude's directory refuses a
    # plugin folder without one.
    license, copy = ROOT / 'LICENSE', ROOT / CLAUDE_LICENSE
    if not license.is_file() or not copy.is_file():
        fail(f'LICENSE and {CLAUDE_LICENSE}: both are required')
    elif license.read_bytes() != copy.read_bytes():
        fail(f'LICENSE and {CLAUDE_LICENSE} are different, and they must be the same text')


def check_zip_files():
    for name, file in zip_members().items():
        if not file.is_file():
            fail(f'{file.relative_to(ROOT).as_posix()}: missing, and ChatGPT\'s zip gets its {name} from it')


def png_size(data):
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        return None
    return struct.unpack('>II', data[16:24])


def check_image(path, where, reference):
    if not isinstance(reference, str) or not reference.startswith('./'):
        fail(f'{path}: {where} must be a path that starts with ./')
        return
    # Each manifest names an image by its path in its own package: Claude's folder, or the zip.
    if path == CLAUDE_MANIFEST:
        file = ROOT / CLAUDE_FOLDER / reference
    else:
        file = zip_members().get(PurePosixPath(reference).as_posix())
        if file is None:
            fail(f'{path}: {where} points to {reference}, which build_zip.py does not put in the zip')
            return
    if not file.is_file():
        fail(f'{path}: {where} points to {reference}, which is missing')
        return
    data = file.read_bytes()
    if len(data) > MAX_IMAGE_BYTES:
        fail(f'{reference}: larger than 5 MiB')
    size = png_size(data)
    if size and (size[0] != size[1] or size[0] < 48 or size[0] > 4096):
        fail(f'{reference}: {size[0]}x{size[1]}, and it must be square, between 48 and 4096 pixels')


def check_release(claude, openai, interface, tag):
    version = openai.get('version')
    candidate = tag is not None and re.fullmatch(rf'v{re.escape(str(version))}-rc\.\d+', tag)
    if tag is not None and tag != f'v{version}' and not candidate:
        fail(f'the tag is {tag}, and the manifests say version {version} (use v{version} or v{version}-rc.N)')
    # A release candidate is built to try the upload before every listing page exists, so a field
    # still waiting on one is reported without failing. The final tag still requires all of them.
    report = warn if candidate else fail
    for path, manifest in ((CLAUDE_MANIFEST, claude), (OPENAI_MANIFEST, openai)):
        for where, value in walk(manifest):
            if placeholder(value):
                report(f'{path}: {where} is not filled in')
    for field in INTERFACE_REQUIRED:
        if field not in interface:
            fail(f'{OPENAI_MANIFEST}: {field} is required for review')
    if (openai.get('extensions', {}).get('com.openai', {}).get('review') or {}).get('test_cases') is None:
        fail(f'{OPENAI_MANIFEST}: review.test_cases is required for review')
    if 'icon' in claude:
        check_image(CLAUDE_MANIFEST, 'icon', claude['icon'])
    for field in IMAGE_FIELDS:
        if field in interface:
            check_image(OPENAI_MANIFEST, field, interface[field])
    notes = changelog_section(str(version))
    if notes is None:
        fail(f'{CHANGELOG}: no "## {version}" section, and the release\'s description is read from it')
    elif not notes:
        fail(f'{CHANGELOG}: the "## {version}" section is empty, and the release\'s description is read from it')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--release', action='store_true', help='also run the checks a package must pass before upload')
    parser.add_argument('--tag', help='with --release: the git tag, v plus the version, or that plus -rc.N')
    options = parser.parse_args()

    claude, openai = load(CLAUDE_MANIFEST), load(OPENAI_MANIFEST)
    check_identity(claude, openai)
    check_links(CLAUDE_MANIFEST, claude)
    check_links(OPENAI_MANIFEST, openai)
    interface = check_interface(openai)
    openai_mcp = load(OPENAI_MCP)
    check_servers(load(CLAUDE_MCP), openai_mcp)
    check_review(openai, openai_mcp)
    check_skills()
    check_readme()
    check_claude_folder(claude)
    check_zip_files()
    if options.release:
        check_release(claude, openai, interface, options.tag)

    for message in warnings:
        print(f'  - warning: {message}')
    for message in errors:
        print(f'  - {message}')
    kind = 'release checks' if options.release else 'checks'
    print(f'{len(errors)} problem(s) found.' if errors else f'All {kind} passed.')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
