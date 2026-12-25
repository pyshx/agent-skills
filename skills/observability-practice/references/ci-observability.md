# Trace builds and delivery pipelines

Use this when builds are slow, flaky, or expensive, or when a team wants a safe first project in observability.

## Why start here

- Every build has a person waiting, so slow or failed runs waste salaries as well as compute. Volume is low, so you can trace everything within a free tier or a small self-hosted setup. Few uses of observability pay back sooner.
- CI (turning source into an artifact) and CD (rolling it out) are production systems with developers as customers. "It's green" is not enough. If they are down, you can't ship.
- Data replaces folklore such as "ignore that test", and it moves the talk with leaders from feelings to evidence.
- Teams that can check code as fast as models write it have an advantage. Even so, there is a limit of roughly a dozen changes per developer per day, after which review becomes a formality.

## Model it as a trace

| CI concept | Trace concept |
|---|---|
| Workflow run | Trace |
| Job | Span under the root |
| Step | Child span |
| Step output | Logs attached to the step |

1. Begin with each job's start, end, and result. That is enough to know what is normal for each job and which ones are unreliable.
2. Always record repository and branch. A slow test on a branch hurts one person. On main it hurts everyone.
3. Use your CI system's OTel export if it has one. Otherwise, emit from the first and last steps you control.
4. Know how long the top-level steps take before you instrument small ones. A one-second command doesn't matter while another job blocks for two hours.
5. Take the simplest instrumentation that exists, and write spans by hand only when it hides something you need.
6. Add your own fields: artifact size, bytes from cache, cache hit, and progress on code clean-ups, such as files left to convert.

**Tooling details**

- `otel-cli exec` wraps a shell step in a span. Across machines, pass the trace context explicitly, because environment variables and local files do not travel.
- Set `TRACEPARENT` so that BuildKit's spans join your trace.
- Don't wrap a tool that already exports OTel, such as the Docker CLI. You would record it twice.

Split responsibility: developers own what happens inside jobs, and the platform team owns orchestration, such as batching and conditional tests. Add complexity only for large savings.

## What to measure

| Measure | Why |
|---|---|
| Total wait, from push to a verified result | It is what the developer feels |
| Typical success rate and duration | Your first informal SLO, and it catches regressions |
| How often a rerun of the same code succeeds | The flake rate |
| Failures on the main branch | Whether checks before merge work |
| P90 against P50 | What flakes and retries cost |
| Usage against the provider contract | Avoids unused commitment and surprise bills |

**Set a build SLO.** In one published example, the target is that 95% of builds finish within 15 minutes. That still allows people to drift to other work. Below 6 or 7 minutes, they stay with the build.

Keep a long history. Build time creeps up too slowly for anyone to notice, and it can double within a year.

## Make it faster

1. **Draw the job graph as a trace and find the critical path.** Speeding up anything else changes nothing. One slow early job delays everything after it and hides its results.
2. **Serial steps set the floor** (Amdahl's law), no matter how much you run in parallel.
3. **Find what limits each job:** CPU, memory, disk operations, or network. Match traces with host metrics.
4. **Test by experiment.** More cores help a compiler that runs in parallel and do nothing for a single-threaded bundler or a job waiting on uploads. Tools differ in how well they parallelise.
5. **Look for data movement.** Passing gigabytes between steps can take longer than the tests. Avoid moving it before you try to compress it.
6. **Balance parallel shards** so that none finishes last by far. After each win, look again, because small steps such as test database setup may now be on the critical path.
7. **Cache what is deterministic.** If the same inputs always give the same bytes, reuse is safe. Persist toolchain caches keyed by their inputs. Clean rebuilds are reproducible but slow.
8. **Pay a small fixed cost to remove a variable one.** Caching package downloads costs a few seconds each run and removes the occasional very slow fetch.

## Deal with flaky runs

- Ask first whether it is a real failure or an infrastructure failure. Predictable runs make that answerable.
- A flaky test may be a real bug that will reach users. Tests are your first model of production.
- Retries hide failures. The median stays flat while the tail can double. Judge from data over many runs.
- Packing more work on a machine saves money and increases contention, which causes flakes. Decide how much your team will tolerate, and make tests robust to timing so you can pack more.
- Dedicated short-lived machines often cost less once you count retries, investigation, and waiting.
- More people and more coding agents mean more runs, and so more failures to sort.
- Record operating-system limits too. Open files, socket buffers, and shared memory all run out. Collect cgroup metrics, so you can also see the containers that tests depend on.
