# Improve performance and infrastructure cost

Use this when a service is slow, a cloud bill is high, or you are choosing where to run something.

## Method

1. **Measure first.** Record speed and cost before you change anything.
2. **Pick the largest item.** Saving 1% of something that is 10% of the total beats saving 5% of something that is 1%.
3. **State a testable hypothesis.** Use traces to test it, and a profiler to see inside a step. Guessing leads people to optimise the wrong line.
4. **Change one thing, and measure again.** A gain may show in a profile and not in traces, or the other way round.
5. **Repeat.** Returns shrink, but gains of 0.5% to 2% compound.

- Skip work whose cost in salaries and lost opportunity exceeds the saving. Still keep guardrails, so waste does not creep in.
- Do it continuously, as part of every engineer's job, with the same tools as operations. A separate team with private knowledge becomes a silo.

## Traces find where, profiles find why

| | Tracing | Profiling |
|---|---|---|
| Scale | Steps of tens of milliseconds and up | Functions and lines |
| Answers | Which step, for whom | Which code, and who calls it |

- A profiler samples call stacks, commonly every 10 ms. More samples give a truer picture.
- Read the result as a flame graph. Look for the most expensive code, your code against library code, and a function's own time against its children's.
- The best targets are mid-cost functions called from many places, and functions near the root that use a lot of time themselves.
- Profile all the time. The problem is often over before you attach a tool. The data repeats, so it compresses well. Buy or adopt a tool, and note that OTel now has a profiling signal.
- It keeps paying off, because new code brings new problems.
- Link profiles to spans or customers. You then learn which work was slow, which customers felt it, and the cause.
- Expose profiling endpoints only on a port the internet cannot reach.

**Patterns to look for**

- Something rebuilt on every request that should be built once, such as a parser, router, or compiled pattern. It may run before your first span, so only a profile or a gap between two measurements shows it.
- One customer's unusual input slowing everyone. The fix may be a cache, or a product change that removes the need for that input.
- One bottleneck in a shared library. A 1% gain there applies across the fleet. Google's fleet-wide profiling work made this case.

## Choose how to run it

| Model | Suits | Watch for |
|---|---|---|
| Own hardware | Large, steady load | Capital and lead time |
| Reserved or committed use | A known minimum load | Paying for what you don't use |
| On-demand virtual machines | Warm state, variable load | Idle time |
| Interruptible machines | Work that can restart | Short notice before removal |
| Elastic containers | Uneven load without managing servers | Higher unit price |
| Functions | Short, spiky work | Cold starts, highest unit price |

Mix them to fit your load, and review the mix with real data.

- Count overlapping spans to find real concurrency, and size capacity from that. Use steady utilisation to decide on commitments.
- Size commitments from your lowest hourly spend. This saves money without touching code.

## Reduce what you use

- **Work faster.** It is the strongest lever for compute. But nothing is saved until the dimension you are *billed* on falls, so find out which one that is.
- **Squeeze.** Cut instances, CPU, and memory step by step until the SLO or the tail starts to suffer.
- **Test old rules of thumb.** Targets of about 40% utilisation with simultaneous multithreading, or 70–80% on Arm, may be out of date. Load the system until latency degrades, and see.
- **Try the newest hardware generation**, including Arm. The book reports about 30% better price-performance per Arm generation. Test to saturation.
- **Match the ratio** of CPU, memory, and storage to the work. Memory-heavy shapes cost extra.
- **Sometimes spend more.** Extra memory or network can finish work soon enough to cost less overall.

### Container clusters

- Use heatmaps for utilisation. A percentile over many different machines hides the ones at 100%.
- Rank services by total use, then by what they reserve and never use. Some slack is healthy, since running out of memory is worse.
- Do the packing arithmetic. Illustration: pods that need 9 CPUs on 16-CPU nodes leave 7 idle on each. At 8 CPUs, two fit.
- Interruptible nodes need a graceful drain and a handler for the termination notice. An autoscaler can choose cheaper shapes. Keep its logs, so you can see why it scaled.
- Run the collector on each node and gather container statistics. Check the size of boot volumes.
- Count the overhead of your own agents for security, logging, and networking.
- During a rollout, old and new instances overlap and totals look inflated. Split by configuration or template hash.

### Functions

- You pay for duration, assigned CPU and memory, cold starts, and calls in and out. Span duration converts directly to money, so chart cost per request.
- Sweep memory sizes. Reduce until duration or out-of-memory errors rise.
- Reading data can cost as much as computing. One vendor found that object-store reads were about a quarter of the cost of its query functions.
- Provisioned concurrency often gives you the drawbacks of both models: you plan capacity *and* pay a premium. Check the numbers first.

## Read the bill like telemetry

- Load the cloud bill as wide events, with each tag as a column. Start from the largest spend, and use tags to charge costs to teams or tenants.
- Look at network paths. Traffic between zones, NAT, and load balancers can cost more than compute.
- Forecast together. Finance has the bill and engineering has the load. Model cost from both.
- For the cost of model calls, see [llm-systems.md](llm-systems.md). For the cost of telemetry itself, see [sampling.md](sampling.md) and [business-case.md](business-case.md).
