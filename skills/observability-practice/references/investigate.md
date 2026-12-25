# Investigate a problem you have not seen before

Use this when something looks wrong and the cause is unknown. It works for incidents, slow regressions, and "that's odd".

## Work from evidence, not memory

There are two ways to debug. One starts from a guess, based on past failures, and looks for proof. It is fast when the guess is right, fails on anything new, and depends on a few veterans. The other treats every belief as provisional and tests it against data. It can be taught, and the curious newcomer often beats the expert.

Rich data does not save you from the first way. Searching through wide events, or paging through dashboards for a similar shape, is still guessing. So is jumping to the one breakdown that solved last month's problem.

If events carry enough context, begin where requests enter and follow the evidence inwards. You need no prior knowledge of the system.

## The loop

The book credited in SKILL.md calls this the *core analysis loop*. Each pass proposes an explanation, tests it, and narrows the search.

1. **Start from what alerted you.** A customer message, an anomaly, an SLO alert. Write down what it claims.
2. **Confirm the change is real.** Graph it. Find where the curve moves. If it does not move, question the report or your measure.
3. **Find what is different inside the change.**
   - Read a few raw events from the bad area and look for unusual values.
   - Group by common fields such as status, endpoint, build, region, and customer.
   - Filter to one value and see whether the problem gets clearer or disappears.
4. **Decide.** If the evidence explains the change, stop. If not, keep the narrower filter and go back to step 3.

Keep going after the first plausible cause. Many failures need several conditions at once.

### Let the machine do the comparing

Step 3 can be automated without any knowledge of your application:

1. Select the bad events, for example by drawing a box on a latency heatmap.
2. For every field, compare how values are distributed inside and outside the selection.
3. Rank fields by the size of the difference.

Illustration: in a ranked list, `tariff_zone=7` appears in 96% of slow events and 5% of the rest. Every other field differs by a few points. Look there first.

- The output is a list of correlations. A person still decides what caused what.
- If the tool can't do the loop by hand, it can't automate it either. It needs wide events. Metrics carry too few fields, and logs must first be stitched together.
- Practise by hand first, so you learn how a causal field looks when it surfaces.

## Questions that split the search quickly

- Is it spread evenly over users, or only a subset?
- Is it concentrated on some hosts, machine types, or zones? Then suspect infrastructure. Verify it independently and take the evidence to the provider.
- If it follows code or one path, who is affected, and which route did they take?
- Is this normally slow? Slow only when called from here? When it is slow, is it always the same call?
- Which class of cause fits: a bug, a change in how users behave, a database at capacity, a connection limit, a load balancer or configuration error, service discovery, or a mix? List them before you blame the code.
- Are two independent measures of the same thing apart? If the load balancer reports more time than the application does, the difference lies outside your instrumentation.
- Did the instrumentation itself change? That can move a metric with no change in behaviour.

Tools can only point at a cause if build IDs, host groups, versions, and dependency targets were recorded consistently.

## Hand over to the right tool

Observability finds *where*: which component, hop, segment, build, or step corrupted the data. A debugger or profiler finds *why* at the level of a line. Copy the context of a failing request, then reproduce it locally.

Use a profiler when the time goes somewhere before or below your first span.

## Compare honestly

- Compare against a baseline from the same hour and weekday. Traffic has cycles, and a system on a quiet holiday is not a system on a normal Tuesday.
- Expect false trails in noisy, cyclical data. A correlation that repeats is a better clue than one that appears once.
- Use tail percentiles. Averages hide the worst experiences.
- Segment before you judge. A mild rise overall can be a severe one for one group, and the median tells you little about the tail when inputs vary.
- Filter out groups too small to mean anything.

A good first query:

```sql
SELECT endpoint, count(*) AS n,
       quantile(0.95)(duration_ms) AS p95,
       quantile(0.99)(duration_ms) AS p99
FROM events
WHERE main = true AND time > now() - INTERVAL 1 HOUR
GROUP BY endpoint
HAVING n >= 100
ORDER BY p95 DESC
LIMIT 20
```

You can also join events that never shared a trace. An "as of" join matches each crash to the next healthy start of the same service, which gives recovery time per release.

## Runbooks

Keep each one short: owning team, on-call contact, escalation path, what it depends on and what depends on it, and links to a few good starting queries.

- Don't try to list every failure and its fix. The list goes stale, and a wrong runbook is worse than none.
- Good instrumentation documents the system better, because it shows what the author thought mattered along with the live state.
- If a failure returns in exactly the same form, automate the recovery until someone fixes the cause.

## Keep the baseline clean

Fix small anomalies while they are small. If "it always does that" becomes normal, new faults hide in the noise.
