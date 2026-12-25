# Fields to put on events

Use this as a checklist when you design the main event for a service, job, or agent step. Take what applies. Field names follow OpenTelemetry conventions where one exists. Check the current conventions before you invent a name.

The best finds come from comparing outliers across fields with many distinct values, so prefer real IDs to categories.

## Where it ran

| Group | Fields | What it answers |
|---|---|---|
| Service | name, environment, owning team, team channel, link to the service catalog | Who owns this, and whom do I ask? |
| Host | instance ID and type, CPU count, memory | Is it one machine or one machine type? |
| Orchestration | container ID, cluster, pod, region, availability zone | Is it one zone? |
| Platform | Compound names split into parts: `worker.7` becomes type `worker`, index `7` | Can I group by the part I need? |

## Which code ran

- **Build:** version, build ID, commit hash, links to the pull request and diff.
- **Deploy:** start time, who or what triggered it, and age. With deployment age on every event, "what shipped in the last 20 minutes?" is one filter.
- **Runtime:** versions of the language, framework, main libraries, and datastores. They tell you who is exposed to an advisory and what an upgrade changed.
- **Feature flags:** every flag evaluated and its value. You can then compare errors with a flag on and off.

During a rollout, group errors by version before you blame the new one. If the *old* version is throwing them, the likely fault is in how it shuts down.

## Who asked

- User ID, account or organisation, team, plan or type, sign-in method, account creation date. This is the most useful custom context there is.
- Check your privacy policy before you send user IDs or emails to an outside vendor. Hashing is covered in [naming-and-schemas.md](naming-and-schemas.md).
- One account can be a tenth or more of revenue or load, and behave unlike all the others. Make its traffic easy to separate.
- When staff act as a user, record both identities. Auditors ask for it.
- Parse the user agent into browser, version, OS, and device when you capture it. Don't leave a string for regular expressions later.
- Make each internal caller identify itself, for example with its service name and version in the user agent.
- Text direction, country, and currency cause many bugs. A country setting is not a physical location.

## What was asked, and what happened

- Method, status, body sizes, and useful headers. Store the route template, and store path and query parameters as separate attributes. `/docks/{dock_id}` groups well, and `/docks/4471` does not.
- Queue length at the moment of submission.
- A hit or miss flag for every shortcut, such as each cache.
- Rate limit, amount used, amount remaining, and reset time.
- Where an uploaded or generated file was stored.
- The vendor's own request or transaction ID, so you can raise a case with them.
- When work can go to one of a few vendors or types, record which. A small overall error rate may be one vendor failing completely.
- The cost of the unit of work, the code location that started it, and the queries it ran. For model calls, include tokens.

## Errors

| Field | Use |
|---|---|
| `error` | True or false on the main event. Your own field; OpenTelemetry's standard one is `error.type`, so set both |
| Type, message, stack trace | Detail for one case |
| `exception.expected` | Your own field. True for noise you can't prevent, such as bots requesting pages that never existed. Filter it out |
| Slug | A fixed, unique string written at each place that raises an error |

The slug must be a literal, never built from a variable. It is then easy to search for in code and safe to group by. A lint rule can enforce this.

Query for errors that have *no* slug. Those are failures nobody planned for.

## State of the process

- Uptime in seconds, plus its base-10 logarithm. The log scale puts the first minutes and the last month on one chart, which exposes restart bugs, leaks, and crash loops.
- When you find a crash loop, group by version next, then look at what was deployed.
- Memory, CPU load, garbage collection, and event-loop lag. Refresh a snapshot about every 10 seconds and copy it onto each event.
- Use those snapshots for debugging only, never for alerts. They exist only when traffic flows, so they are not a fair sample.
- Say whether a counter field is cumulative or a delta, and use the same choice everywhere.

## Fields only you can add

Domain fields are the most valuable on the event, and no framework will add them. For a freight service, those might be the port, carrier, customs status, container class, and number of re-bookings. For a document system: file type, page count, language, and template. For a model call, see [llm-systems.md](llm-systems.md).
