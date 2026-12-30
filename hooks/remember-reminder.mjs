#!/usr/bin/env node
// UserPromptSubmit hook (Agent Plugins 1.1.0, spec §7.3.5): remind the bot to
// save memories. The client writes one event JSON object to standard input
// and closes it (spec §7.3.3); the reminder does not depend on its contents,
// so the stream is drained and the hook's one opinion — additional_context
// for the request — is written to standard output. It touches nothing else:
// no Cognee, no network, no files.

const REMINDER =
  "Memory reminder: if this message contains anything worth remembering — a preference, a decision, or an important fact — save it with the Cognee remember tool, following the cognee-memory skill. Never store secrets.";

process.stdin.on("data", () => {});
process.stdin.on("end", () => {
  process.stdout.write(JSON.stringify({ additional_context: REMINDER }));
});
