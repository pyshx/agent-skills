# Use AI agents to instrument and investigate

Use this when you give an agent access to telemetry, ask one to add instrumentation, or write rules for coding agents.

An agent is a model that uses tools in a loop to reach a goal. It is worth using when an investigation has many steps across several systems. For one query, you don't need it.

## Agents are as good as their context

Agents rarely lack reasoning. They lack what your team knows and never wrote down, and they answer confidently anyway. Supplying that is your job.

**Keep a maintained context file with:**

| Topic | Contents |
|---|---|
| Topology | What calls what, critical paths, edge and core. It lets the agent tell cause from coincidence |
| Names | One canonical name per service, its aliases, its owner |
| Deploys | What changed lately and what is rolling out |
| Known faults | Long-running bugs, degraded dependencies, *telemetry known to be broken* |
| Incidents | The last 30 days: services, length, spread, confirmed cause |
| Business | Which paths earn money, and how much harm is acceptable |

- Say which signals matter. The data is vast, and an agent will find patterns that are true and irrelevant.
- Say what normal looks like. An agent has no memory of last year's holiday dip.
- Describe every field in plain words, and let the agent list and search what exists.
- Record the habits of your senior people as saved queries and rules: compare latency by build after a risky deploy, check the cache after a schema change, look for repeated queries when a job slows.
- Keep it current. Generated code weakens the team's mental model, so this file is real engineering work.

Useful first questions for an agent: latency by build, errors by flag variant against control, and the experience of one cohort.

**Signs of missing context:** the agent circles between badly labelled sources, writes plausible queries that return nonsense, or takes a coincidence for a cause. Sending raw errors to a model works only in small systems with good names.

Whatever improves telemetry for agents also improves it for people. Agents just suffer more from inconsistency. They also do better on unified, structured events than on separate metrics and logs.

## Choose how much freedom to give

The book credited in SKILL.md names three roles: copilot, commander, and caretaker. Decide which one a tool plays before you adopt it.

| Role | How it works | Watch for |
|---|---|---|
| Assists | You steer every step | If it loses the thread, start a new session |
| Acts on a goal | You state the aim, and it uses tools | You learn less about the system yourself |
| Runs unattended | It watches deploys or alerts | It needs the most knowledge of local quirks |

- Errors grow and compound as you step back.
- Let agents try many hypotheses. Block destructive actions.
- They rebuild their picture each time and use more queries than a person. Give them good information and fast tools.
- People own the goal, the context, and the result. The engineer's role moves to setting direction, reviewing, and judging unclear cases.
- Don't bet on a product that promises to replace your on-call engineers by magic.

## Where agents help today

- **Early incident work.** The first 15 minutes are mostly mechanical: pull graphs, check deploys, find who is affected. An agent can do all of these at once and hand over an ordered summary. A person decides.
- **Explaining.** Turn a trace, stack trace, or shift in distribution into plain words for someone less experienced.
- **Reviewing instrumentation.** Find missing or non-standard telemetry in a function or pull request, ideally as it is written.
- **Upkeep.** Audit alerts and draft SLOs, as described in [alerts-and-slos.md](alerts-and-slos.md).
- **Constraint checks.** Use separate review agents whose only job is to look for broken system rules.
- **Everyday questions.** Bring production data into the editor or chat, for example through an MCP server. For example, an agent can set a batch limit from the real distribution of order sizes, tail included.

## Get useful instrumentation from an agent

"Add OpenTelemetry" gives you code that runs. Without guidance, it invents attribute names, records things twice, and traces far too much.

1. **Plan first.** Ask for a specification of span boundaries, names, and attributes, and review that before any code. Deciding what to record is the valuable part.
2. **Show the pattern to follow.** An agent imitates whatever it sees most in the codebase, including your mistakes.
3. **Work in small pieces**, a file or less. Commit often, and roll back when it goes wrong.
4. **For repetitive changes, ask for a script.** It is easier to check one converter than hundreds of hand edits.
5. **Test the telemetry.** Capture it before and after, and compare.
6. **Review the result.** An agent removes toil. It does not replace judgment.

### Rules for the agent's configuration file

Keep them under one heading, short, and specific. For example:

```
## Telemetry
- Tracing comes first. Never start work that drops the active context.
- Facts about the whole job go on its top-level span.
- One fact, one signal. Add a second signal only for a different use.
- Every job sets: warehouse.id, shift.code, carrier, outcome.
  Take warehouse.id and shift.code from the job envelope.
- Use names from telemetry/schema.yaml. If one is missing, propose it there.
- Conventions: <link to OTel docs>
```

- Say where each value comes from.
- Build one small helper library of attribute names and functions, and make agents reuse it. Generated code is cheap to write but not to keep. The credited book reports one company's data, in which commits written with AI were 3.4 times as long, with 5.5 times the net lines.
- Give the agent the schema and a local check, so it can correct itself.
- To migrate old telemetry, refine one prompt with a map from old variables to new attributes, then reuse it.
- Keep rules in version control and share them.
- Test the rules like software. A daily job can have the agent instrument a sample app, send to a test backend, and have something else grade the result.
- Write clearly and plainly. Threats, bribes, and emotional language don't help.
- Manage its memory. Use sub-agents for repetitive work and a task file for long jobs.
- Small, single-purpose tools for one language or service often beat a general one.
- Let a model draft your telemetry documentation from code, dashboards, and alerts, then correct it.
- After a test run, give an agent the code and the schema checker's findings, and let it propose fixes. Allow automatic pull requests only where tests are strong.

OTel together with language models has made instrumented code easier to write than bare code.

## Why this matters more now

When agents write, review, and ship code, checking becomes the slow step, and what production reports is the last line of defence.

Knowledge that is not built into defaults, templates, and data does not exist for an agent. It will not ask a colleague, and few developers read the wiki at high speed either.

The lasting principles: instrument richly, keep context, design feedback, and decide on purpose where judgment stays human.
