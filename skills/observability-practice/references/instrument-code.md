# Instrument code so it can explain itself

Use this when you add or review telemetry in a service: what to record, where to put spans, which signal to use, and how context travels. For the list of fields, see [event-fields.md](event-fields.md). For queues, batch jobs, and functions, see [async-and-batch.md](async-and-batch.md).

## Start before there is a problem

Without instrumentation, debugging means guessing, adding a log line, and waiting for the failure to return. Decide on telemetry while you plan the feature.

- The engineers who write the code write its instrumentation. A platform team supplies libraries, review guidance, and documentation on when and how to do it.
- Treat telemetry as part of the deliverable, like tests. Discuss it in planning, check it in review, and list what was missing after each incident.
- Expect it to change with the code. It is never finished.
- Add instrumentation whenever a change can fail in a new way or alter how fast something feels to a user. A new cache, for example, needs hit or miss, key, and read and write outcomes from its first day.
- Emitting data nobody analyses is wasted work. Know the question each field serves, and see [investigate.md](investigate.md).

## Combine automatic and custom instrumentation

Automatic instrumentation gives you the plumbing: HTTP, database, and RPC calls. Custom instrumentation gives you the meaning. You need both.

- No framework can see your domain. A library sees a 409 response. Only your code knows that the berth was already booked.
- Read what the automatic layer emits, then fill the gaps and remove the noise. Its defaults tend towards too much, and making them sensible is your job.
- Tune per environment. A span for every cache read may help on a laptop and hurt performance and cost in production.
- When a library floods you, drop its spans, sample them, or use a processor that folds them into attributes on the parent.

### How to choose custom instrumentation

1. List the few user journeys that matter most, and start there.
2. Name the failures that only your domain has, and record enough context to fix each.
3. Mark each failure as temporary or permanent, and as something your team can or cannot act on.
4. Ask what you would want to know in an incident: who is affected, which stage failed, which flags were on.
5. Record the circumstances as well as the event: segment, active flags, where the request came from.
6. Put one agreed set of attributes on every business operation, and give people templates for endpoints and background jobs.
7. Watch for hand-made joins. If people keep matching log lines to answer the same question, the field is missing.

Generating telemetry is easy. The skill is choosing what to keep.

## Make one wide event per unit of work

A structured event is a flat set of key-value pairs about one unit of work: inputs, context found on the way, decisions, and outcome.

- Make it as wide as you can. Mature services put hundreds of attributes on their main events, and there is no useful upper limit.
- Put enough on that event to answer common questions without a join.
- Mark it, for example with `main=true`. Then rates and counts are computed over whole units of work. Without the marker, child spans that carry their own status codes distort the numbers.
- In an unfamiliar codebase, count main events grouped by name. That shows what the system does and how often.

The shape you store limits the questions you can ask later. A broad event can become a metric, a log view, or a trace on demand, including percentiles grouped by any field, with no new code and no re-ingestion.

A structured log line and a structured event are the same thing, provided the store treats the fields as fields and not as text.

### If you still write text logs

- Emit key-value or JSON records, not prose. Multi-line messages that need regular expressions are slow to query and break when someone edits the wording.
- Put a request or trace ID on every line, so that all lines for one operation can be filtered together.
- Use one timestamp format and a searchable name field everywhere.

## How a trace is built

A trace is a set of events that share an ID and point to their parents. It is structured logging plus context passed between steps.

| Field | Notes |
|---|---|
| Trace ID | Created by the first span and passed on |
| Span ID | Unique to this span |
| Parent ID | Missing on the root span, which is how you find it |
| Start time and duration | Together they give the timeline |

Those are the required fields. In practice also set the service name, a descriptive span name, and attributes. Anything you would have logged belongs in the attributes.

- Latency adds up through the layers. One slow dependency makes everything above it look slow. A trace shows where it began.
- The familiar waterfall is one drawing of a graph. Other views of the same spans can suit a question better.
- For orientation, record the source file and line on spans. Put the same location in a SQL comment, and keep the normalised query or its fingerprint as an attribute.

Instrumentation shows the system from inside, along the path the user took. Host metrics only show it from outside.

## Decide what deserves a span

Create a span when both are true:

1. the work can noticeably affect latency or failure; and
2. grouping many such spans by name or attribute would show something useful.

| Give it a span | Leave it out |
|---|---|
| Request handler | Private helper function |
| Database query | Each pass of a loop |
| Call to another service or API | Getter or setter |
| Cache lookup | Validation that only uses CPU |
| Publish to or consume from a queue | Code that only calls other instrumented code |
| Validation that performs I/O | |
| Business transaction | |

- The most common beginner's mistake is a span around everything. Design for the queries you will run, and layer detail instead of making one span per function.
- Both extremes fail. Millions of spans in a trace cost money and help no one. One span around an hour of work hides everything.
- If a trace has a hundred spans of 2 ms each, fold them into one span or a few attributes. Use a profiler for that level of detail.
- As a guide, spans should account for time to roughly the nearest 100 ms. A long span with no children is unexplained time, so split it.
- Wrap major steps, remote calls, and expensive computation. Start with automatic RPC spans and add internal ones by hand.
- Follow component and domain boundaries, not team boundaries. Traces drift towards the org chart (Conway's law) unless you resist.

### Roll child work up onto the main event

- Record timings of important steps as attributes on the main event, such as `auth.duration_ms`, even if a child span exists. The small duplication saves a join during an incident.
- For each dependency, record the number of calls and the total time.
- Plot calls per request as a heatmap. Two bands often mean two code paths, and a thin line at the top is a handful of requests making hundreds of calls.

## Choose the signal

| Question | Use |
|---|---|
| Do you need cause and effect, with the full context of one request? | Trace |
| Do you need cheap long-term history or fast alerting? | Metric |
| Is it rare, or needed for audit? | Log or event |

- Start with traces at service boundaries, and add low-dimension metrics at the same points. Derive those metrics from spans in the collector where you can, so there is no second code path.
- That derivation is wrong if spans were sampled at the source first. Emit rate, error, and duration histograms directly on busy endpoints. They are cheap and stay accurate whatever happens to the traces.
- Layering serves different people. Developers add views that sampling does not affect, operators balance cost, and anyone can move from a symptom to a cause.
- Layer signals, but don't record the same fact twice without a reason. Expect different sampling and retention for each.
- Give records with legal or billing weight their own unsampled, event-only pipeline.
- Spans can't answer everything. Blend signals.

### Metrics: know what you lose

- A metric record is a name, a value, a type, tags, and a timestamp rounded to an interval, often 60 seconds. The design goes back to SNMP in 1988, when storage was scarce.
- Aggregation throws away the individual events, so a metric is itself a kind of early sampling. That is sometimes the right trade: cheap to keep, poor for debugging.
- Types combine differently. Counters add up. Gauges keep the last value in the interval, so earlier readings vanish.
- **Never average averages.** Store count and sum, or a histogram. Illustration: one worker ran 10 jobs averaging 900 ms, and another ran 990 jobs averaging 100 ms. Averaging the averages gives 500 ms. The true mean is 108 ms.
- A histogram you did not set up cannot be rebuilt later.
- For percentiles that refresh all the time, use a streaming sketch such as t-digest or HDR histogram for each time bucket, and allow a grace period for late events.
- State type and unit in metadata, and say whether a counter is cumulative or a delta.

## Carry context everywhere

Context is the trace ID plus the current span ID, with optional baggage. It is what turns separate records into one story, so emit metrics and logs while a context is active. Signals without it lose most of their value.

- **Between processes**, use W3C Trace Context. Carry it in HTTP headers, RPC metadata, message envelopes, or environment variables.
- **Inside a process**, use scopes. Anything emitted within a scope inherits its context. Some languages pass it explicitly (Go). Others keep it in thread-local or async-local storage (Python, Ruby, Node.js).
- Metrics recorded inside a span can carry *exemplars*, which are links from a metric point to a real trace.
- Propagation is where most teams get stuck. Build it into the shared service framework, so that a library upgrade is enough.

## Stay independent of the backend

- Write against the OpenTelemetry (OTel) API. Where data goes is configuration, so you can change backends without touching code, or send to two at once to compare tools.
- The API does nothing until an SDK is configured. Shared libraries can call it freely at no cost to users who don't want it.
- Decide about dropping, renaming, and redacting later in the pipeline. Deleting an unneeded field is easy, and recovering one you never collected is impossible.
- Follow OTel semantic conventions. Shared names reduce lock-in, migrations, and cost. See [naming-and-schemas.md](naming-and-schemas.md).
- Use a high-cardinality event store for wide events. Time-series databases break on unbounded labels, and full-text stores need indexes.
- Remember network cost. Self-hosted stores still pay for traffic between zones and regions, and a misconfigured emitter can flood a link. A local collector can buffer detail and send summaries.
- Clever cost controls have a cost too. Engineers lose hours working out why a span was sampled away or how to fit a label budget.

## Turn verbosity up and down

- Control verbose detail with a flag, so a change needs no deploy.
- Do not use observability as line-by-line debug output. It costs too much and still does not show which component is at fault.
- Keep export off the hot path. Recording telemetry must not block the user's work.
