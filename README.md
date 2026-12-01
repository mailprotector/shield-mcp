# Mailprotector Shield for ChatGPT and Claude

Shield protects your inbox from threats and unwanted noise while giving you control over the
email you want. Now you can work with Shield through a conversation with your AI assistant.

Catch up on your Security Briefing or ask why Shield held an email. Read what a message says and
explore security findings in plain language to help you decide what to do next. Trust senders
you want to hear from, silence those you don’t, and unsubscribe from unwanted mail.

You can also review held sent email, manage messages, and adjust your Shield preferences without
leaving the conversation. Ask what Shield caught for you over the last week or month, and find
out who is tracking your email.

Connect your Shield account and choose the permissions you grant. Your assistant works with your
own email and preferences, and Shield’s existing approval requirements still apply.

Requires a Shield account.

## Status

In development. The plugin isn't listed in ChatGPT's or Claude's directory yet. Install steps
will be added before the first listing.

## What's in the plugin

- **A connection to Shield's MCP server** at `https://mcp.shield.security/mcp`. You sign in to
  Shield in your browser and approve what the assistant may do. Nothing is installed on your
  computer.
- **One skill**, [`skills/shield/SKILL.md`](skills/shield/SKILL.md). It explains Shield's terms
  to the assistant and how to handle common requests with Shield's tools.

The plugin contains no Shield code and no credentials.

## What you can ask

- "What's in my Security Briefing?"
- "Why did Shield hold the email from Acme?"
- "What does that email actually say?"
- "Release that one." / "Move those three to junk."
- "Trust this sender." / "Silence them." / "Unsubscribe me."
- "Is Shield holding anything I sent?"
- "What has Shield caught for me this month?"
- "Who is tracking my email?"
- "Send my briefing notifications at 8 and 4 on weekdays."

## What the assistant can do

The assistant works only on the mail and preferences of the person who connected the account.

| Tool | What it does | Changes anything? |
| --- | --- | --- |
| `profile_show` | Shows the account the connection acts as and what it may do | No |
| `security_briefing_list` | Lists the mail in your Security Briefing: received mail, or sent mail Shield is holding | No |
| `xray_show` | Shows Shield's findings on one email: checks, decision, links, files, headers, timeline | No |
| `xray_message_show` | Shows the text of one email, with each link given as its text and the host it goes to | No |
| `overview_stats_show` | Shows your numbers for the last 7 or 30 days: threats by risk level, time saved, mail from trusted and silenced senders | No |
| `blocked_trackers_list` | Lists the trackers Shield removed from your mail and the senders who used them | No |
| `security_briefing_preferences_show` | Shows your Security Briefing preferences | No |
| `security_briefing_review` | Marks emails in the briefing reviewed | Yes |
| `security_briefing_move` | Moves emails, or releases them from Jail | Yes |
| `security_briefing_trust_sender` | Trusts a sender, so their mail is delivered | Yes |
| `security_briefing_silence_sender` | Silences a sender, so their mail stays out of your inbox | Yes |
| `security_briefing_unsubscribe` | Sends the sender's own one-click unsubscribe request | Yes, and it contacts the sender |
| `security_briefing_resolve_held` | Delivers or discards mail you sent that Shield is holding | Yes |
| `security_briefing_preferences_update` | Changes your Security Briefing preferences | Yes |

The skill tells the assistant to say what a change will affect and wait for your yes before it
makes one.

## Permissions

When you connect, Shield shows which of these the assistant is asking for, and you approve them:

| Permission | Allows |
| --- | --- |
| `email:read` | Listing your mail, reading Shield's findings on it, and seeing your numbers and blocked trackers |
| `email:content` | Reading the full text of an email |
| `email:write` | Moving and releasing mail, changing senders, unsubscribing |
| `preferences:read` | Reading your Security Briefing preferences |
| `preferences:write` | Changing them |

Delivering held sent mail also needs a connection you approved with MFA. Releasing a high-risk
email from Jail can need an administrator's approval, as it does in Shield.

You can disconnect an assistant at any time under Connected apps on the Security page in Shield.

## Your data

The plugin sends requests only to `https://mcp.shield.security`. The assistant receives what the
tools return about your own mail: senders, recipients, subjects, a preview of each email,
Shield's findings, counts of what Shield did with your mail and, when asked for, links, file
names and headers. If you approve `email:content`, the assistant can also read the text of an
email, with each link given as its text and the host it goes to. No tool returns the contents of
an attached file. `security_briefing_unsubscribe` makes Shield send an unsubscribe request to an
address the sender published in the email.

Mailprotector's [privacy policy](https://mailprotector.com/privacy/) and
[terms](https://mailprotector.com/terms/) apply. More about Shield:
https://mailprotector.com/products/shield/

## Repository layout

| Path | For |
| --- | --- |
| `skills/shield/SKILL.md` | The skill, used by both assistants |
| `.claude-plugin/plugin.json`, `.mcp.json` | Claude's plugin manifest and MCP server config |
| `plugin.json`, `mcp.json` | ChatGPT's plugin manifest and MCP server config |
| `assets/` | The icon and logo shown in the two directories |
| `scripts/check.py` | Checks these files against what the two directories accept |
| `scripts/build_zip.py` | Builds the zip that is uploaded to ChatGPT's directory |
| `CHANGELOG.md` | What changed in each version; the portals' release notes come from it |

Every pull request runs `python3 scripts/check.py`. A version tag such as `v1.0.0` runs
`python3 scripts/check.py --release`, builds the zip and attaches it to a GitHub Release with its
SHA-256 checksum. A release candidate tag such as `v1.0.0-rc.1` does the same as a pre-release,
and reports listing fields that are not filled in yet as warnings instead of failing. Both scripts
need only Python 3 and run the same way on your own computer.

## Support

https://support.mailprotector.com/hc/en-us

## License

Copyright 2026 Mailprotector. The files in this repository are licensed under the
[Apache License, Version 2.0](LICENSE).

The license covers these files only. It grants no rights to the Shield or Mailprotector names
and logos, and no access to Shield, which requires an account.
