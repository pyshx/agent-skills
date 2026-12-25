# Name telemetry and enforce a schema

Use this when several teams or agents emit telemetry, when dashboards disagree, or when you plan a migration.

## Why it matters

Different names for the same thing slow people down in an incident. They mislead AI tools more, because a model picks one of several similar fields and sounds sure about it. Treat consistency and documentation as requirements.

An observability team's most lasting product is a shared language: local terms mapped to the terms the industry uses. The shared semantic conventions may be the most valuable part of OpenTelemetry (OTel) for that reason. They provide vocabulary (standard names) and grammar (dotted namespaces, families of related keys, and requirement and stability levels).

## Naming rules

1. Put the broadest term first and narrow from there: `shipment.customs.status`. Use dots between levels and snake_case within one.
2. Reuse an OTel name and its ready-made instrumentation if they exist. Define your own only for your domain.
3. Name the roles, not the transport: client and server, or producer and consumer. Protocols get replaced, and roles last.
4. Make names descriptive and easy to group. Replace IDs with placeholders (`GET /docks/{dock_id}`) and keep the value in an attribute.
5. Use the same metric name for the same thing in every service. Put type and unit in metadata: `request.duration`, not `request.duration_ms`. On plain event attributes with no unit metadata, a unit suffix is a sensible exception.
6. Never mix units under one key.
7. Never create keys at runtime. `score_2026_12_25` makes a new column every day. Keep the key fixed and put the changing part in the value.
8. Put company-wide identifiers near the top: `acme.order.id`, not `acme.billing.order.id`. OpenTelemetry suggests a reverse-domain prefix, such as `com.acme.order.id`; this guide uses the short form to save space. If each service has its own version, queries across services silently miss rows.
9. Reserve a company namespace for owners, business units, and cost centres.
10. Use the same key and the same values on every signal. Metrics must not carry high-cardinality keys. Give the metric a low-cardinality sibling such as region or tier.
11. Describe every derived field. A field called `is_slow` with no description will be read as a cause, or as a feature flag, when it is only a threshold on duration.

## Treat the schema like an API contract

Keep a text file, versioned next to the code, that lists what a service emits. It serves people, linters, code generators, auditors, and AI assistants.

- Start from the questions people will ask. Make common ones cheap and reliable, and leave enough variety for the ones you can't predict.
- Check it at build time and at run time. OTel Weaver, for example, can validate emitted telemetry and generate helper code.
- Fail the build on unregistered attributes. Let the pipeline drop unknown ones.
- Run the same check in a local hook, so that developers and coding agents catch mistakes before review.
- Schemas make change safe. A pipeline processor can translate old names to new ones before they reach alerts and dashboards.
- A query-time expression such as `COALESCE(order.id, order_id)` covers the period when both names exist.

### Bringing order to an existing system

1. Sample what is emitted now.
2. Convert it to one OTel-compatible form.
3. Make the resulting schema the source of truth, in version control.
4. Compare telemetry before and after each step (see [ai-for-observability.md](ai-for-observability.md)).

"Schemas are too heavy for us" usually points to an incentive problem. A service team sees one service, while the platform team pays for all the data. Billing teams directly for telemetry tends to create resentment. Make the good path the easy one.

## Agree on meaning as well as names

A system can be technically healthy and still wrong. Every request returns 200 in 90 ms, and the invoices are incorrect. Infrastructure tools do not see this, because the failure is in the meaning. A second form of it is two dashboards that measure "active customer" differently and disagree.

Frank Chen's chapter in the book credited in SKILL.md treats this as an **ontology**: a written list of the things in your domain, how they relate, and what must always be true of them. Semantic conventions put it into practice.

**How to write one**

1. Agree on everyday terms with engineering, operations, and the business: available, user, incident, uptime, done.
2. Name the core objects: the input, the rules applied to it, the output, and any proposal made by a model. Treat the proposal as untrusted until it is checked.
3. Write the invariants, which are statements that must hold for every output.

Example for a payroll run:

| Invariant | Check |
|---|---|
| Coverage | Every worked hour falls under exactly one pay rule, with no gaps or overlaps |
| Arithmetic | The total equals the sum of the lines, within 0.01 |
| Determinism | The same inputs and rule version give the same output hash |

A broken invariant means the system is broken, even if nothing raised an exception. Assert invariants at run time and record which one failed.

**Record where every output came from**

- Store the input ID and the version of the logic in the output's own metadata. Version the rules themselves, so that any result can be reproduced.
- Put identity, versions, invariant results, and (for AI steps) model and prompt version on every event.
- You can then answer "did this change because the input changed, or because we shipped a new rule?" You can also match jumps in cost or output to one or the other.
- For support questions about an old result, replay it with the exact rule version that produced it.

**Use one check in both places.** The assertion that blocks a pull request should be the same query that opens an incident in production, and it should emit the same JSON. Then a fix to the build is a fix to the system. Attach dashboards to domain objects, not to servers.

Watch signals in this order: first, are outputs structurally sound? Second, is the logic stable against a baseline or a parallel run, and do rankings drift? Third, are AI proposals being accepted, and do evaluations pass?

## Sensitive identifiers

- Protect in layers: hash at the source, filter in the SDK, and use allowlists and redaction in the collector. Don't rely on one.
- Hash an ID the same way across the company. People can still correlate records, and the hash does not raise the data's sensitivity the way the raw value would.
- If staff sometimes need the original, provide an internal, access-controlled, scriptable lookup.

For regulated settings, see [regulated-environments.md](regulated-environments.md).
