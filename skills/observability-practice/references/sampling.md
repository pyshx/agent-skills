# Sample telemetry without losing the truth

Use this when event volume costs too much, or when someone proposes dropping data.

## Principles

- Beyond some size you can't run observability as large as production, and you needn't. Most events are near-identical successes.
- Sampling keeps the full context of each event it keeps. Pre-aggregated metrics keep none. Prefer sampling.
- Keep some ordinary successes. You need them to compare with failures.
- It is one of the strongest cost levers, and it helps small systems too, by reducing both cost and clutter. The book's authors recommend sampling at any scale. Low-volume pipelines can reasonably keep everything until cost says otherwise.
- Decide from business goals which events deserve to be kept.

## Three rules that keep the numbers right

1. **Store the sample rate on every kept event.** A rate of 50 means "this stands for 50". Rates differ between and within services.
2. **Weight when you aggregate.** Count = sum of rates. Sum = sum of value × rate. With one constant rate, multiply totals and leave percentiles as they are.
3. **With mixed rates, weight percentiles too.** Illustration: events of 20 ms (rate 8), 45 ms (rate 1), and 90 ms (rate 3) stand for 12 requests. The plain median is 45 ms. The weighted median is 20 ms.

## When to decide

| | Head sampling | Tail sampling |
|---|---|---|
| Decides | When the trace starts | When the trace is complete |
| Knows | Endpoint, customer | Also status, duration, errors |
| Cost | Very low | Must buffer whole traces, usually in a collector |
| Risk | Misses errors that happen later | Memory and complexity |

- Head sampling at a fixed probability suits only very high volume. Illustration: with 10,000 requests a day and 0.1% failing, a 1% sample sees one failure every ten days or so.
- Tail sampling sees the finished request, so it can drop one that repeats what you already have and keep one that is new.
- You can combine them. Tell later services the head decision and its rate, and let each service also keep surprising traces locally.

**Keep traces whole.** If each service decides at random, you get fragments. Derive the decision from an ID that travels with the request, so everyone reaches the same answer. With consistent decisions, a child sampled at 1 in 500 always has its parent if the parent is kept at 1 in 20.

## Choose a strategy

| Strategy | Good for | Fails when |
|---|---|---|
| Constant rate | Uniform traffic | Errors matter more than successes, one customer dwarfs the rest, or a spike floods the store |
| Rate by key | A few stable categories, such as failures over successes, purchases over status checks, or paid over free | Proportions flip, for example when errors become the majority. Check your assumptions |
| Target rate | A predictable bill | Rare events drown, unless each class has its own target |
| Rate by key and recent volume | Varied traffic. Count each combination over, say, the last 30 seconds. Common ones are sampled hard, rare ones kept | Harder to explain |

The right one depends on the shape of traffic. A front page that is mostly identical requests differs from a backend behind a cache, where nearly every request is unique.

**Target rate:** `rate = max(1, requests in the last minute ÷ (60 × target events per second))`. Recalculate every minute.

**A sensible starting point**

- Errors: keep all.
- Slow requests, for example over 500 ms: 1 in 5.
- Everything else: 1 in 1,000 at high volume.
- Give errors a target rate of their own, or an error storm will flood the store.
- Never keep health checks and keep-alives.

Good keys combine error type, customer or shard, and latency rounded to 100 ms.

## Run it well

- Make rates adjustable at run time, with a flag or central configuration.
- Use a tested library or the OTel samplers, and still understand how they work.
- Missing data frustrates developers more than anything else. Begin by keeping too much, use simple rates, teach people how it works, and send a full copy to cheap storage as a fallback.
- Metrics derived from head-sampled spans are wrong. Emit them before sampling.
- Don't total cost or billing from sampled spans alone. Record those separately.
