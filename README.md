# kobaloi-cognee-hooks

An [Agent Plugins](https://github.com/agentplugins/agent-plugins-spec) 1.1.0
plugin that gives [Kobaloi](https://github.com/DamonCRichardson/kobaloi) bots a
Cognee memory skill.

## What it does

The plugin ships one skill, `skills/cognee-memory/SKILL.md`, which turns
Cognee — the self-hosted Cognee MCP server Kobaloi already runs — into the
bot's long-term memory. The skill tells the bot to:

- **use one dataset of its own**, named after the bot itself — its name in
  lowercase followed by `_memory` (a bot named Eris uses `eris_memory`) — and
  pass it on every `remember`, `recall`, and `forget` call, never the server's
  shared default dataset;
- **recall first**, before answering anything that may depend on earlier
  conversations;
- **save** durable facts, decisions, and preferences as complete,
  self-contained sentences;
- **never store secrets** (passwords, API keys, tokens, …);
- **never delete** without the user's explicit yes;
- claim only that a save was queued — `remember` with `background: true`
  returns before the pipeline finishes — and end every answer that recalled or
  queued memory with a short 🧠 line saying what Cognee did.

It uses the tool names and parameters of the self-hosted server
(`remember`, `recall`, `forget`), not Cognee's hosted cloud service.

The plugin contains no `mcp.json`: the Cognee MCP server is part of Kobaloi's
own setup. It does ship two hooks — the reminder and stop hooks below.

## The reminder hook

`hooks.json` registers one `UserPromptSubmit` hook (Agent Plugins 1.1.0,
spec §7.3.5, with no matcher): `hooks/remember-reminder.mjs`, run with
`node`. For every message a user submits, the hook prints the event's
`additional_context` result — a short reminder that if the message contains
anything worth remembering (preferences, decisions, important facts), the bot
should save it with the Cognee `remember` tool, following the `cognee-memory`
skill. Kobaloi folds that context into the bot's context for the message, so
the reminder reaches the bot before it answers.

The hook only prints text: it never contacts Cognee or any network service,
and it expresses no decision — it never denies a request.

## The stop hook

`hooks.json` also registers one `Stop` hook (Agent Plugins 1.1.0, spec
§7.3.8, with no matcher): `hooks/save-before-stop.mjs`, run with `node`. When
the bot has produced its response and would otherwise finish its turn, the
hook asks it to keep working one more step: save anything from this exchange
worth remembering with the Cognee `remember` tool, following the
`cognee-memory` skill, and then finish. Kobaloi honors that request — it
presents the reason to the bot as the instruction for the continued work and
lets the loop take another step.

When the Stop input's `continuation_active` is true — the work is already
fulfilling a continuation an earlier hook requested — the hook prints nothing
and the bot finishes, so the hook can never loop on its own continuation.

Like the reminder hook, it only prints text: it never contacts Cognee or any
network service.

## Layout

```
plugin.json                          Agent Plugins 1.1.0 manifest
hooks.json                           Agent Plugins 1.1.0 hooks: one
                                     UserPromptSubmit handler and one Stop
                                     handler
hooks/remember-reminder.mjs          the reminder hook (Node)
hooks/save-before-stop.mjs           the stop hook (Node)
skills/cognee-memory/SKILL.md        the memory skill
schemas/plugin-1.1.0.schema.json     verbatim copy of the official 1.1.0
                                     manifest schema (Apache-2.0), for
                                     offline validation
schemas/hooks-1.1.0.schema.json      verbatim copy of the official 1.1.0
                                     hooks schema (Apache-2.0)
scripts/validate.py                  runs the checks below
```

## Checks

```sh
python3 scripts/validate.py
```

Validates `plugin.json` against the official Agent Plugins 1.1.0 manifest
schema, `hooks.json` against the official Agent Plugins 1.1.0 hooks schema
(and that its handlers name files this repository contains), and every
`SKILL.md` frontmatter against the Agent Skills specification. Requires
`pyyaml` and `jsonschema`.

## Credits

The skill is adapted from Cognee's own `cognee-memory` skill in
[cognee-integrations](https://github.com/topoteretes/cognee-integrations/blob/main/integrations/grok-bot/skills/cognee-memory/SKILL.md),
Copyright Cognee / topoteretes, licensed under the Apache License 2.0. The
vendored Agent Plugins schemas are likewise Apache-2.0.
