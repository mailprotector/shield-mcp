# Mailprotector Shield

Shield protects your inbox from threats and unwanted noise while giving you control over the
email you want. Now you can work with Shield through a conversation with your AI assistant.

Catch up on your Security Briefing, find a message, or ask why Shield held an email. Read what a
message says and explore security findings in plain language to help you decide what to do next.
Trust senders you want to hear from, silence those you don’t, and unsubscribe from unwanted mail.

You can also review held sent email, go through your bundled mail, manage messages and contacts,
and adjust your Shield preferences and risk levels without leaving the conversation. With Shield
Pro, look after your VIP Pass and burner addresses, and lock sensitive email in your Lockbox. Ask
what Shield caught for you over the last week or month, and find out who is tracking your email.

Connect your Shield account and choose the permissions you grant. Your assistant works with your
own email and preferences, and Shield’s existing approval requirements still apply.

Requires a Shield account.

## Setup

Add Mailprotector Shield from your assistant's plugin directory, then connect your Shield account
when the assistant asks. Shield's sign-in page opens in your browser, and you approve the
permissions there. The [setup guide](https://public.3.basecamp.com/p/w3H6gKEVoZit6hLX6abt375A)
has the steps for each assistant, what to expect and how to disconnect.

## What's in the plugin

- **A connection to Shield's MCP server** at `https://mcp.shield.security/mcp`. You sign in to
  Shield in your browser and approve what the assistant may do. Nothing is installed on your
  computer.
- **One skill**, [`skills/shield/SKILL.md`](skills/shield/SKILL.md). It explains Shield's terms
  to the assistant and how to handle common requests with Shield's tools.

The plugin contains no Shield code and no credentials.

## What you can ask

- "What's in my Security Briefing?"
- "Find the invoice Dana sent me last week."
- "Why did Shield hold the email from Acme?"
- "Where do the links in that email go?"
- "What does that email actually say?"
- "Release that one." / "Move those three to junk."
- "Trust this sender." / "Silence them." / "Unsubscribe me."
- "Who have I silenced?" / "Send Acme's mail to Junk from now on."
- "Is Shield holding anything I sent?"
- "What's waiting in my Bundler?" / "Mark those done."
- "Remind me about bundled mail at 9 on weekdays."
- "What has Shield caught for me this month?"
- "Who is tracking my email?"
- "Where does Shield deliver moderate risk mail?" / "Send it to Junk."
- "Deliver mail from new senders to my Screening folder."
- "Send my briefing notifications at 8 and 4 on weekdays."
- "How risky does Shield rate bulk mail?" / "Set it to low."
- "What's my VIP Pass address?"
- "Make me a burner address for this shop." / "Burn the one I gave that newsletter."
- "Lock that email." / "Unlock it."

## What the assistant can do

The assistant works only on the mail and preferences of the person who connected the account.

| Tool | What it does | Changes anything? |
| --- | --- | --- |
| `profile_show` | Shows the account the connection acts as and what it may do | No |
| `security_briefing_list` | Lists the mail in your Security Briefing: received mail, or sent mail Shield is holding | No |
| `spotlight_search` | Searches your received and sent mail from the last 60 days | No |
| `xray_show` | Shows Shield's findings on one email: checks, decision, links, files, headers, timeline | No |
| `xray_links_analyze` | Has Shield check the links in one email, so `xray_show` can show where each one goes | No, but Shield loads each of the email's links |
| `xray_message_show` | Shows the text of one email, with each link given as its text and the host it goes to | No |
| `overview_stats_show` | Shows your numbers for the last 7 or 30 days: threats by risk level, time saved, mail from trusted and silenced senders | No |
| `blocked_trackers_list` | Lists the trackers Shield removed from your mail and the senders who used them | No |
| `bundler_messages_list` | Lists the mail waiting in your Bundler | No |
| `bundler_schedule_show` | Shows when Shield reminds you about your bundled mail | No |
| `security_briefing_preferences_show` | Shows your Security Briefing preferences | No |
| `preferences_show` | Shows your Shield preferences, such as where risky mail and mail from new senders is delivered | No |
| `new_sender_folders_list` | Lists the folders in your mailbox that mail from new senders can be delivered to | No |
| `contacts_list` | Lists your contacts: the senders you have trusted or silenced | No |
| `contacts_show` | Shows one contact: its addresses, whether it is trusted or silenced, and where its mail goes | No |
| `risk_levels_show` | Shows your risk levels: how risky Shield rates each thing its checks can find in an email | No |
| `vip_pass_show` | Shows your VIP Pass address | No |
| `burners_list` | Lists your burner addresses | No |
| `burners_show` | Shows one burner address: where its mail goes, when it expires and how much it has been used | No |
| `lockbox_list` | Lists the emails locked in your Lockbox | No |
| `security_briefing_review` | Marks emails in the briefing reviewed | Yes |
| `security_briefing_move` | Moves emails in the briefing, or releases them from Jail. Some moves also trust or silence the sender | Yes |
| `spotlight_move` | Moves any of your emails, or releases them from Jail, and leaves the sender as they were | Yes |
| `security_briefing_trust_sender` | Trusts a sender, so their mail is delivered | Yes |
| `security_briefing_silence_sender` | Silences a sender, so their mail stays out of your inbox | Yes |
| `security_briefing_unsubscribe` | Sends the sender's own one-click unsubscribe request | Yes, and it contacts the sender |
| `security_briefing_resolve_held` | Delivers or discards mail you sent that Shield is holding | Yes |
| `bundler_messages_done` | Marks bundled mail done | Yes |
| `bundler_messages_undo` | Puts bundled mail you marked done back in your Bundler | Yes |
| `bundler_messages_move_to_inbox` | Moves bundled mail to your inbox | Yes |
| `bundler_schedule_update` | Changes when Shield reminds you about your bundled mail | Yes |
| `security_briefing_preferences_update` | Changes your Security Briefing preferences | Yes |
| `preferences_update` | Changes your Shield preferences | Yes |
| `contacts_designate` | Trusts or silences one of your contacts by choosing where their mail goes | Yes |
| `contacts_remove` | Removes a contact, so Shield treats the sender as new again | Yes |
| `risk_levels_update` | Changes your risk levels, or one contact's | Yes |
| `risk_levels_reset` | Puts your risk levels, or one contact's, back to Shield's defaults | Yes |
| `vip_pass_update` | Changes your VIP Pass address. Shield keeps the old one as a burner address that sends mail to Trash | Yes |
| `burners_create` | Makes a new burner address | Yes |
| `burners_update` | Changes a burner address: the address itself, its nickname, where its mail goes or when it expires | Yes |
| `burners_burn` | Burns a burner address, so mail sent to it no longer reaches you | Yes, and it can't be undone |
| `lockbox_lock` | Locks an email in your Lockbox, which takes its content out of your mailbox | Yes |
| `lockbox_unlock` | Unlocks an email for 4 hours, or for good when you ask, which puts its content back in your mailbox | Yes |

The skill tells the assistant to say what a change will affect and wait for your yes before it
makes one. It also tells the assistant to say so before it has Shield check an email's links.

The Bundler tools work only when your Shield has bundling, which is part of Shield Pro. The VIP
Pass, burner address and Lockbox tools need Shield Pro too. Which risk levels you can change
depends on the experience level your administrator has given you.

## Permissions

When you connect, Shield shows which of these the assistant is asking for, and you approve them:

| Permission | Allows |
| --- | --- |
| `email:read` | Listing and searching your mail, reading Shield's findings on it, having Shield check an email's links, seeing your numbers and blocked trackers, and listing the emails in your Lockbox |
| `email:content` | Reading the full text of an email |
| `email:write` | Moving and releasing mail, changing senders, unsubscribing, marking bundled mail done, and locking or unlocking an email |
| `preferences:read` | Reading your Shield preferences, your risk levels, your Security Briefing preferences and your Bundler reminder schedule |
| `preferences:write` | Changing them, and listing the mailbox folders that mail from new senders can be delivered to |
| `contacts:read` | Seeing your contacts and whether you trust or silence them. Reading or changing one contact's risk levels needs it too |
| `contacts:write` | Trusting, silencing or removing your contacts |
| `addresses:read` | Seeing your VIP Pass and burner addresses |
| `addresses:write` | Changing your VIP Pass address, and creating, changing or burning your burner addresses |

Shield offers `addresses:read` and `addresses:write` only when you have Shield Pro. If you get
Shield Pro after you connect, connect again to use the VIP Pass and burner address tools.

Delivering held sent mail and unlocking an email also need a connection you approved with MFA.
Releasing a high-risk email from Jail can need an administrator's approval, as it does in
Shield.

A connection you approved before a permission existed doesn't have that permission. In Claude,
reconnect Shield and approve the new list. ChatGPT asks again for the permissions it had when
you added Shield, so there you remove Shield and add it again.

You can disconnect an assistant at any time under Connected apps on the Security page in Shield.

## Your data

The plugin sends requests only to `https://mcp.shield.security`. The assistant receives what the
tools return about your own mail: senders, recipients, subjects, a preview of each email,
Shield's findings, counts of what Shield did with your mail, the summary Shield wrote of a bundled
email and, when asked for, links, file names and headers. It also receives your preferences,
risk levels and reminder schedules, your contacts, and your VIP Pass and burner addresses, and
`new_sender_folders_list` returns the names of the folders in your mailbox. If you approve
`email:content`, the assistant can also read the text of an email, with each link given as its
text and the host it goes to. No tool returns the contents of an attached file.

For an email locked in your Lockbox, the tools return its sender, subject and dates, and leave
out its preview, text, links and files until it is unlocked.

Some tools make Shield contact servers outside Mailprotector. `xray_links_analyze` makes Shield
load each link in an email from Shield's own servers, follow its redirects and look up its host,
as Shield does when you open the email's X-ray page. `security_briefing_unsubscribe` makes Shield
send an unsubscribe request to an address the sender published in the email. When Noise
Cancellation is switched on, which `preferences_update` can do, Shield sends those requests to
silenced senders on its own. Delivering held sent mail with `security_briefing_resolve_held`
sends that mail to its recipients.

Mailprotector's [privacy policy](https://mailprotector.com/privacy/) and
[terms](https://mailprotector.com/terms/) apply. More about Shield:
https://mailprotector.com/products/shield/

## Support

https://support.mailprotector.com/hc/en-us

## License

Copyright 2026 Mailprotector. The plugin is licensed under the
[Apache License, Version 2.0](LICENSE).

The license covers these files only. It grants no rights to the Shield or Mailprotector names
and logos, and no access to Shield, which requires an account.
