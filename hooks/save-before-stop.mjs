#!/usr/bin/env node
// Stop hook (Agent Plugins 1.1.0, spec §7.3.8): ask the bot to save memories
// before it finishes. The client writes one Stop event JSON object to standard
// input and closes it (spec §7.3.3). If the event says continuation_active is
// true — this work is already fulfilling a continuation an earlier hook
// requested — the hook stays silent, so it can never loop on its own
// continuation. Otherwise it prints the one Stop result the event defines,
// {"decision": "continue", "reason": "..."}: the request to save anything from
// this exchange worth remembering, then finish. It touches nothing else: no
// Cognee, no network, no files.

const REQUEST =
  "Memory reminder: before you finish, save anything from this exchange worth remembering — a preference, a decision, or an important fact — with the Cognee remember tool, following the cognee-memory skill. Never store secrets. If there is nothing worth saving, finish now.";

let input = "";
process.stdin.on("data", (chunk) => (input += chunk));
process.stdin.on("end", () => {
  let event;
  try {
    event = JSON.parse(input);
  } catch {
    event = undefined;
  }
  if (event !== null && typeof event === "object" && event.continuation_active === true) {
    return; // silent: never continue a continuation
  }
  process.stdout.write(JSON.stringify({ decision: "continue", reason: REQUEST }));
});
