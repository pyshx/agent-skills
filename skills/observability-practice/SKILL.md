---
name: observability-practice
description: Practical guide to understanding software in production. Covers instrumenting code with wide events, spans, and OpenTelemetry; naming and schemas; investigating unknown problems; SLOs, error budgets, and burn alerts; verifying deploys with flags and canaries; tracing CI, async jobs, mobile and web clients, and LLM features; sampling, telemetry pipelines, and columnar storage; performance and cost; and choosing, funding, and rolling out tools. Use when adding or reviewing telemetry, designing spans or attributes, debugging a slow or odd production issue, replacing noisy alerts, writing an SLO, checking whether a release worked, cutting an observability bill, giving an AI agent access to telemetry, comparing vendors, or asking "are we observable?".
---

# Observability practice

Help people understand what their software does in production, including behaviour nobody predicted. The advice applies to any production system. LLM features are one case among many.

## Find the right reference

Read the one file that matches the job. Each stands alone.

| Job | Read |
|---|---|
| **Collect the right data** | |
| Judge a system's observability, choose between unified events and separate signals | [foundations.md](references/foundations.md) |
| Add or review instrumentation, decide on spans, choose a signal, pass context | [instrument-code.md](references/instrument-code.md) |
| Choose fields for an event | [event-fields.md](references/event-fields.md) |
| Trace queues, fan-out, long jobs, serverless, or code you can't change | [async-and-batch.md](references/async-and-batch.md) |
| Name things, enforce a schema, define invariants, protect identifiers | [naming-and-schemas.md](references/naming-and-schemas.md) |
| **Use it** | |
| Debug something unfamiliar, or write a runbook | [investigate.md](references/investigate.md) |
| Fix noisy alerts, define or roll out SLOs | [alerts-and-slos.md](references/alerts-and-slos.md) |
| Calculate budgets, choose burn windows | [burn-rate-math.md](references/burn-rate-math.md) |
| Release a change and confirm its effect, or replace an old system | [ship-and-verify.md](references/ship-and-verify.md) |
| **Special cases** | |
| Slow or flaky builds | [ci-observability.md](references/ci-observability.md) |
| Browsers and mobile apps | [frontend-and-mobile.md](references/frontend-and-mobile.md) |
| Latency, profiling, compute choice, cloud bill | [performance-and-cost.md](references/performance-and-cost.md) |
| Features and agents built on language models | [llm-systems.md](references/llm-systems.md) |
| AI agents that instrument or investigate | [ai-for-observability.md](references/ai-for-observability.md) |
| Regulated or high-security systems | [regulated-environments.md](references/regulated-environments.md) |
| **Run the data platform** | |
| Reduce event volume and keep totals correct | [sampling.md](references/sampling.md) |
| Route, redact, and enrich telemetry centrally | [telemetry-pipelines.md](references/telemetry-pipelines.md) |
| Choose or tune the event store | [storage.md](references/storage.md) |
| **Lead the work** | |
| Build, buy, or adopt open source | [build-or-buy.md](references/build-or-buy.md) |
| Run a vendor trial, contract, and migration | [vendor-selection.md](references/vendor-selection.md) |
| Justify or review spending | [business-case.md](references/business-case.md) |
| Change habits, staff a team, win support | [adoption.md](references/adoption.md) |

## The working loop

Use this for every change, large or small.

1. **Ask first.** What should this change do, for whom, and what would show that it did?
2. **Record it.** Put the answer on one wide event per unit of work, with real IDs, the build, and the active flags.
3. **Ship small.** One change, one owner, behind a flag if it is risky.
4. **Look now.** The author compares the new cohort with the old, within minutes, on the measure from step 1.
5. **Investigate surprises.** Confirm the change is real, compare bad events with good ones across every field, narrow, repeat.
6. **Keep the lesson.** Add a field, a test, a health check, or an SLO.

## Rules that matter most

**Data**

1. Record one wide structured event per unit of work. Derive metrics, logs, and traces from it where you can.
2. Keep high-cardinality fields such as user, build, and request ID. Put them on events, never in metric labels.
3. Aggregate when you query, not when you write. Lost detail can't be recovered.
4. Keep related fields together, and pass trace context across every boundary.
5. Give each failure site a fixed, unique slug.
6. Create a span only for work that affects the result and is useful in groups.
7. Use OpenTelemetry names and APIs. Keep vendor details in configuration.
8. If you sample, store the rate on each event and use it in the arithmetic.

**Practice**

9. Page people for user pain, not for possible causes. Delete alerts no one can act on.
10. Prefer event-based SLOs over a sliding 30-day window.
11. Let the evidence lead. A ranked list of differences shows correlation, and a person decides on cause.
12. "No spike in errors" doesn't prove that a change worked. Compare cohorts.
13. Measure at the point the user feels it, then link that number to detailed spans.
14. Treat model output as a proposal, and check it with deterministic rules.
15. Write down what an AI agent needs to know: topology, names, known faults, and what normal looks like.

**Safety**

16. Keep secrets and personal data out of telemetry. Hash IDs consistently, and store long or sensitive content elsewhere with a reference.
17. Keep the observability system out of production's failure domain.
18. Never let telemetry block user work, and always flush it before a process exits.

## How to answer

- **Reviewing instrumentation:** ask which question each field or span answers. List what is missing, what is noise, and what is misnamed.
- **Helping in an incident:** give the next query and what each outcome would mean. Offer hypotheses as hypotheses.
- **Designing an SLO:** write the qualifying rule, the good-event rule, the target, and the window. Say who must agree.
- **Advising on tools:** start with the problem and the loop to improve. Name products only as examples.
- **Starting from nothing:** pick one important journey, put one wide event on it with the fields in `event-fields.md`, and answer one real question. Expand from there. A CI pipeline is a good low-risk place to practise.
- Numbers marked as illustrations are invented to show the arithmetic. Reported figures show scale, not targets. Check tool settings against current documentation, because they change.

## Credits

This guide was informed by *Observability Engineering*, 2nd edition, by Charity Majors, Liz Fong-Jones, and George Miranda, with Austin Parker (O'Reilly Media, 2026, ISBN 9781098179922): <https://www.oreilly.com/library/view/-/9781098179915/>. Read the book for the full arguments, case studies, and examples.

This is an independent guide. It is not affiliated with or endorsed by the authors or the publisher.

The book includes chapters and sections by guest contributors. Ideas used here come from Jeremy Morrell (wide events), Boris Tane (AI agents), Mat Vine (SLO adoption), the ClickHouse team (storage), Mike Kelly (pipelines), Frank Chen (ontologies), Hugo Santos (CI/CD), Hanson Ho and Matt Klein (mobile), Phillip Carter (LLMs), Kesha Mykhailov (Fin), Rick Clark (organisational change), and Hazel Weakly (observability teams). The sourcing grid draws on a framework by Peter Corless that the book adapts.

Other work named in the references:

- Rudolf Kalman, control theory and observability (1960)
- Jean-Claude Laprie, dependable computing (1995)
- Gene Amdahl, limits of parallel speed-up; Melvin Conway, systems and team structure
- Eric Trist, sociotechnical systems; Donella Meadows, leverage points; Jens Rasmussen, safety boundaries; Diane Vaughan, normalisation of deviance
- Google: *Site Reliability Engineering* and *The Site Reliability Workbook* (alerts and burn rates), the Dapper paper (tracing), and the Google-Wide Profiling paper
- Facebook: Scuba (interactive event analysis)
- *Accelerate* and the DORA research (software delivery)
- Martin Fowler, the strangler fig pattern; Chad Fowler, the deletion test; Simon Wardley, pioneers, settlers, and town planners
