# Mailprotector Shield for ChatGPT and Claude

This repository holds the Mailprotector Shield plugin for ChatGPT's and Claude's plugin
directories. The plugin connects an AI assistant to a person's own Shield account, so they can
catch up on their Security Briefing, find a message, or ask why Shield held an email.

[claude/README.md](claude/README.md) is the README that both packages include. It covers what the
plugin does, the tools it uses, the permissions it asks for and the data the assistant receives.

## Repository layout

| Path | For |
| --- | --- |
| `claude/` | Claude's plugin. Claude's directory is given this folder and reads nothing outside it |
| `claude/.claude-plugin/plugin.json`, `claude/.mcp.json` | Claude's plugin manifest and MCP server config |
| `claude/.claude-plugin/icon.png` | The icon. ChatGPT's zip includes it as `assets/icon.png` and `assets/logo.png` |
| `claude/skills/shield/SKILL.md` | The skill, used by both assistants |
| `claude/README.md`, `claude/LICENSE` | The README and license in both packages |
| `chatgpt/plugin.json`, `chatgpt/mcp.json` | ChatGPT's plugin manifest and MCP server config. The rest of ChatGPT's zip comes from `claude/` |
| `scripts/check.py` | Checks these files against what the two directories accept |
| `scripts/build_zip.py` | Builds the zip that is uploaded to ChatGPT's directory |
| `scripts/release_notes.py` | Prints a version's section of `CHANGELOG.md` for the GitHub Release description |
| `CHANGELOG.md` | What changed in each version; the portals' release notes and the GitHub Release description come from it |
| `LICENSE` | The license GitHub shows for the repository, with the same text as `claude/LICENSE` |

Claude's directory treats every file in `claude/` as part of the plugin, so the folder holds only
Markdown, JSON and image files and the license. Every file the two packages have in common is
kept there, and `scripts/build_zip.py` copies it into ChatGPT's zip under the name ChatGPT
expects. `scripts/check.py` fails when another kind of file, or a link, is added to the folder.

Every pull request runs `python3 scripts/check.py`. A version tag such as `v1.0.0` runs
`python3 scripts/check.py --release`, builds the zip and attaches it to a GitHub Release with its
SHA-256 checksum. The release's description is that version's section of `CHANGELOG.md`, and the
check fails when the version has none. A release candidate tag such as `v1.0.0-rc.1` does the
same as a pre-release, and reports listing fields that are not filled in yet as warnings instead
of failing. The scripts need only Python 3 and run the same way on your own computer.

## Try the plugin in Claude Code

From a checkout of this repository, start Claude Code with the plugin's folder:

```sh
claude --plugin-dir claude
```

`claude plugin validate claude` checks that the manifest, the MCP server config and the skill are
well-formed. It doesn't run the directory's own checks.

## Support

https://support.mailprotector.com/hc/en-us

## License

Copyright 2026 Mailprotector. The files in this repository are licensed under the
[Apache License, Version 2.0](LICENSE).

The license covers these files only. It grants no rights to the Shield or Mailprotector names
and logos, and no access to Shield, which requires an account.
