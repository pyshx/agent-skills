# Alert on user pain with SLOs

Use this to replace noisy alerts, define service level objectives (SLOs), or roll them out. For the arithmetic of burn alerts, see [burn-rate-math.md](burn-rate-math.md).

## Decide whether an alert should exist

Keep an alert only if both are true:

1. it reliably shows that users are having a worse time; and
2. someone can work out what to do, methodically, without inspired guessing.

Google's SRE guidance adds that an alert should be urgent, new, and need thought. If the response is always the same, automate it.

Delete the rest. If that feels impossible, the obstacle is cultural, and it needs a leader's support.

| Common alert | Problem | Do this |
|---|---|---|
| CPU, memory, or thread count over a limit | A possible cause, weakly tied to user pain | Delete it, or keep it as context |
| A failure that heals itself | Wakes people for nothing | Review it in working hours |
| One more alert after each incident | Alerts pile up and nobody tunes them | Prune old and flapping alerts each time |
| Any alert people acknowledge without reading | It trains them to miss the real one. Diane Vaughan named this *normalisation of deviance* | Delete or fix it this week |

Tools that group and suppress noisy alerts treat the symptom. Fix what the alerts are based on.

**Thresholds still have a place** for conditions you know about, which reliably lead to user pain, and which have a clear action. Typical examples: disk 95% full, queue 70% full, a certificate expiring in 10 days, errors above 10% for 5 minutes.

## Why thresholds fail elsewhere

- They mix the symptom with an assumed cause.
- Fixed numbers mean different things at different volumes. Ten slow users matter at 3 a.m. and are noise at midday. P95 jumps about when traffic is low.
- Time buckets are coarse. If the P95 for five minutes is over the line, all five minutes count as bad, so you get false alarms, missed problems, and little to go on.
- They fire late, after the effect is large. The trigger may be an old change that a new condition exposed.
- Failure modes multiply with each component. You can't write a check for every one, and an alert per past outage is a race you lose. In distributed systems, expect the unexpected failure. Detect it by its symptom, and debug from there.
- Synthetic probes miss failures that emerge only from real use.

## Build a good SLO

**Terms**

- **SLI:** the measure. It labels each event good or bad.
- **SLO:** the internal target for the share of good events over a window. Set it stricter than any contract (SLA), so you get a warning first.
- **Error budget:** the bad events the target allows. Each bad event spends some, and spending too fast raises an alert.

**Rules**

1. Base it on a critical user journey, not on a system metric.
2. Count events, not minutes. Event-based SLIs are more precise and separate a widespread fault from a scattered one.
3. First decide which events qualify, then which are good. Good means correct *and* fast. A successful response that took too long is bad.
4. Return `null` for events that don't qualify, `true` for good, and `false` for bad. Target and window belong to the SLO, not to the SLI expression.
5. Count each unit once. In traces, qualify on the root or server span.
6. Exclude health checks and synthetic traffic.
7. Use the simplest expression that works. Name the journey and what success means in positive terms, and describe the qualifying rule and the criterion.

Example for a library's loan desk:

```
name:     Members can renew a loan within 2 seconds
qualify:  main = true AND route = "/loans/{id}/renew" AND NOT synthetic
good:     status < 400 AND duration_ms <= 2000
window:   30 days, rolling
target:   99.5%
```

## Set the target

- Agree on it with engineering, operations, and product. How it should perform is the hard question. The query is the easy part.
- "Whatever we do today" is a poor target. It then alerts on deviation from habit and not on harm.
- Translate each option into time and money, and ask what one nine more or less would change.

| Target | Bad time per month | Per year |
|---|---|---|
| 99.9% | about 44 min | about 8 h 46 min |
| 99.95% | about 22 min | about 4 h 23 min |
| 99.99% | about 4.4 min | about 53 min |
| 99.999% | about 26 s | about 5 min 15 s |

- Don't promise more than your providers commit to.
- Match the target to what the team can really do. Above 99.99%, people are too slow and recovery must be automatic.
- Before launch, estimate from load tests. Recalibrate once real users arrive.

## Draft with a model, decide with people

Language models remove the blank page and can bring you most of the way.

- Give them the query grammar and documentation. Strong hosted models with extended reasoning tend to do better at structured authoring than small local ones, which are fine for exploring ideas.
- Check for the usual subtle errors: a missing filter, the wrong error field, invalid query syntax.
- Test the draft on real or realistic telemetry and review it like a pull request. The model drafts, and people own it.
- Keep queries, dashboards, and SLOs as code. Keep the prompts that work in version control too, so every team gets the same standard and SREs are not a bottleneck.
- For reviews, ask the model to check name, description, period, target rate, and SLI name and expression, then return an equivalent, simpler version as JSON with an explanation.

## What an SLO alert does and doesn't tell you

It says that users are being hurt. It does not say why, and that separation is what keeps the signal clean.

So an SLO needs debuggable systems behind it. Without them, you have an alert no one can act on.

With event-based SLIs, go from the alert to the exact events that failed and look for what they share: customer, build, dependency, zone. Check that your tool can do this in both directions.

## Roll SLOs out

1. **Fix telemetry first.** Standardised, high-cardinality events pay for themselves even if you stop there. If most of the effort goes into cleaning data, the foundation is missing. A small in-house package that extends the OTel SDK with your domain names saves weeks of field mapping.
2. **Pick fewer than five journeys** that together touch most important dependencies.
3. **Choose the right first team.** Not the best one, which already balances risk and speed. Go where systems are critical, stress is high, or stakeholders have lost trust.
4. **Give the budget consequences.** If running out changes no priorities, the SLO is decoration. It needs real traffic and an operating model that uses it.
5. **Build confidence before you remove old alerts.** Shared standards and trust in the new signals come first.
6. **Improve as you go.** Many teams with rough SLOs do better than one expert team with perfect ones. If the tool can recompute history after an edit, mistakes are cheap.
7. **Review regularly**, and in time define SLOs when each component is designed.

As a reference point, the book reports a large bank reaching a first usable set in about 12 weeks and coverage of hundreds of journeys in about 18 months.

If people open the observability tool only during incidents, you are getting too little from it or paying too much.

## Let agents maintain the alerts

An agent can compare alert rules with incident history, show which alerts match user pain and which fire with no action, propose thresholds from observed baselines, and do it continuously. It can also draft SLOs from real data and flag ones that are drifting towards a breach.
