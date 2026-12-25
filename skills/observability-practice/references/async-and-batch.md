# Trace queues, fan-out, long jobs, and functions

Use this when work leaves the simple request-and-response pattern. The rule that holds throughout is to link units of work by ID, and not to force hours of activity into one tree.

## Queues and streams

1. On publish, write the trace context into the message envelope. On consume, read it back.
2. Mark the publishing span as kind `PRODUCER` and the processing span as `CONSUMER`. Record the messaging system, destination, message ID, and the business IDs you search by.
3. Connect consumer to producer with a **span link**, not a parent-child relation. The consumer may run much later, or many times.
4. Carry one stable transaction ID, hashed if sensitive, through every stage. It ties the separate traces into a timeline.

The smallest step you can instrument is rarely the most useful one. Watch the shape of the flow: how long items wait at each stage, and what share succeed there.

**Fleet view.** Single traces do not show whether the whole pipeline is healthy. For that, use metrics:

- Count processed and failed items per stage. Tag them with stage, type, region, and consumer name, never with the transaction ID. Alert on the ratio.
- Keep a histogram of time from publish to process. Attach exemplars so an outlier opens its trace.
- For multi-step workflows, record how many stages each transaction went through when it finishes. Baggage can carry the running count.

## Fan-out and fan-in

Example: a print order starts proofing, plate-making, and paper reservation at once, then waits for all three.

- The root is the request that started the work. It links to each branch, and a final summary span records the combined result.
- Put the alert where the ownership is: on the entry point for the team that answers for the whole result, or on a branch for the team that runs it.

## Jobs that run for hours

- Do not hang every step under one root. Traces with a million children are unusable. Give each stage its own trace and join them with links and a correlation ID.
- Two workable designs: (a) the starter has its own trace and each stage links back to it; (b) one root span waits in memory or in a file, gathers heartbeat and status events, and is written once, when the job ends.
- Never send the same root span again to update it. Most trace stores reject the change or behave unpredictably.
- Report progress during the job with metrics or logs that carry the trace context.
- If you only need to know whether it worked, write one very wide summary event at completion: what succeeded, what failed, and why.

Always flush telemetry before the process exits, and on termination signals. Count jobs started against traces received, so that you can see what you lose.

## Serverless functions

- Prefer custom instrumentation. A single detailed span for each call is better than a deep tree, which costs memory and lengthens cold starts.
- Another design keeps the function stateless: emit small events, and let a collector assemble the spans.
- Platform telemetry often isn't in OTel format. Join it on the invocation ID, in the pipeline, with a federated query, or in a later batch.
- Give initialisation its own span. If the platform freezes idle functions, record running and frozen time separately. Cold starts are billed, so you want to see them.

## Code you can't change

Kernel-level instrumentation with eBPF can produce HTTP and gRPC spans and metrics for legacy or uninstrumented services, and pass context through them. Use it to fill gaps or speed up a start. It does not replace instrumentation in your own code.

It needs elevated permissions and can conflict with other eBPF programs, so review it as you would any privileged agent.
