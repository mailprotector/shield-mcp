# Changelog

## 1.1.2

- ChatGPT's connection file now names Shield's MCP server as the OAuth resource, which ChatGPT's sign-in needs. Nothing changes in how the plugin works.

## 1.1.1

- ChatGPT's connection file now states Shield's two sign-in addresses, which ChatGPT's plugin upload requires. Nothing changes in how the plugin works.

## 1.1.0

- See your contacts, the senders you have trusted or silenced. Change where a contact's mail goes, or remove one.
- See your risk levels, which set how risky Shield rates each thing it finds in a message, and change or reset them. Which ones you can change depends on the experience level your administrator has given you.
- With Shield Pro: see or change your VIP Pass address, and create, change or burn burner addresses.
- With Shield Pro: lock a message in your Lockbox, or unlock one. Unlocking is for 4 hours unless you ask for permanent, and it needs a connection you approved with MFA.
- Four new permissions cover contacts, and VIP Pass and burner addresses. To approve them on a connection you already have, reconnect Shield in Claude. In ChatGPT, remove Shield and add it again.

## 1.0.2

- Ask where the links in a message go. Your assistant tells you before it has Shield check them, which is now a step of its own with a new tool, `xray_links_analyze`.
- Reading Shield's findings on a message no longer starts that check.

## 1.0.1

The README has a setup section that links to the setup guide. What the plugin does is the same as in 1.0.0.

## 1.0.0

The first release of Mailprotector Shield for ChatGPT and Claude. Connect your Shield account and work with your email through a conversation with your assistant.

- Catch up on your Security Briefing: the mail Shield filtered away from you in the last 30 days, and what you haven't reviewed yet.
- Search your received and sent mail from the last 60 days: by sender or recipient, subject, words in the message, attachments, where the message is now and when it arrived.
- Ask why Shield filtered a message. Your assistant explains X-ray's findings in plain language.
- Read what a message says, including one Shield is holding in Jail, before you decide what to do with it.
- Trust senders you want to hear from, and silence the ones you don't.
- Unsubscribe from mailings you no longer want.
- Move any message to your inbox, Junk, Jail, Archive or Trash, and mark Security Briefing mail reviewed.
- Deliver or discard email you sent that Shield is holding.
- Go through the mail waiting in your Bundler: mark it done, put it back, or move it to your inbox. Set when Shield reminds you about it. Bundler is part of Shield Pro.
- See what Shield caught for you over the last 7 or 30 days: threats by risk level, the time that saved you, and mail from senders you trusted or silenced.
- Find out who is tracking your email: the trackers Shield removed and the senders who used them.
- See and change your Shield preferences: where low and moderate risk mail is delivered, the folder for mail from new senders, where silenced senders' mail goes, Noise Cancellation, your time zone and more.
- See and change your Security Briefing preferences, such as when your notifications arrive.

When you connect, you choose which permissions to grant. Your assistant works only with your own email and preferences in Shield.
