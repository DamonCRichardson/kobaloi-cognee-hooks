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

The plugin contains no `mcp.json` and no hooks: the Cognee MCP server is part
of Kobaloi's own setup, and the plugin only adds the skill.

## Layout

```
plugin.json                          Agent Plugins 1.1.0 manifest
skills/cognee-memory/SKILL.md        the memory skill
schemas/plugin-1.1.0.schema.json     verbatim copy of the official 1.1.0
                                     manifest schema (Apache-2.0), for
                                     offline validation
scripts/validate.py                  runs the checks below
```

## Checks

```sh
python3 scripts/validate.py
```

Validates `plugin.json` against the official Agent Plugins 1.1.0 manifest
schema and every `SKILL.md` frontmatter against the Agent Skills
specification. Requires `pyyaml` and `jsonschema`.

## Credits

The skill is adapted from Cognee's own `cognee-memory` skill in
[cognee-integrations](https://github.com/topoteretes/cognee-integrations/blob/main/integrations/grok-bot/skills/cognee-memory/SKILL.md),
Copyright Cognee / topoteretes, licensed under the Apache License 2.0. The
vendored Agent Plugins schema is likewise Apache-2.0.
