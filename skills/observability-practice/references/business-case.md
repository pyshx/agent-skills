# Make and check the business case

Use this when you ask for budget, defend a bill, or decide whether the investment is working.

## First decide which loop to improve

| | Operations loop | Developer loop |
|---|---|---|
| Starts with | An alert | A change you just shipped |
| Goal | Restore service | Learn whether it worked |
| Strength | A safety net for stability | Compounds over time |
| Limit | Late, and diminishing returns once stable | Needs precise data and habit |
| Suits | Managing as a cost, with a budget | Managing as an investment |

Both matter. Even so, most companies overspend on the first and neglect the second. Between "merged" and "something broke", no one is watching, and speed is lost there.

- Agree on this one question before you compare any tools: is the bottleneck in operations or in developer learning?
- Unstable service points to operations. AI-written code nobody understands, or agents in production, point to developer learning.
- Don't buy a tool for one and expect the other. The commonest waste is an observability price for monitoring results.
- Ignore labels such as "AI observability" and "data observability". Start from the decisions you need to support.
- Judge vendors by their effect on your aims, not by feature lists. What counts is fast, repeated investigation across signals that ties a change to its effect.

## Signs you need it

- Customers find serious bugs first, and small incidents grow.
- Experienced people burn out on debugging by instinct.
- Investigations pile up, and repairs outnumber features.
- People hesitate to ship code that AI wrote.

If operations is working, a team can quickly say what is happening, who is affected, and what restores service fastest.

## Where the value comes from

- **Operations:** more uptime, faster detection and repair, incidents avoided, and fewer people leaving.
- **Developer learning:** the right things built, smaller and safer releases, and less uncertainty. Uncertainty is expensive, and adding people adds coordination, not certainty. Validate each change faster instead.
- Watch what users really do. Several well-known products, Slack and Instagram among them, began as something else and changed because their makers noticed.
- Speed can be revenue. Often-quoted figures: Amazon, 1% of sales per 100 ms; Walmart, up to 2% more conversions per second saved; Staples, 10% more from one second. The original sources are hard to find, so test your own case before you cite them.
- Speak in finance's terms: fully loaded cost, capacity recovered, waste avoided. State the baseline and keep assumptions modest.
- Prevention gets less applause than firefighting, and pays more.

## Cost or investment?

Observability takes on the economics of the code it watches. Around infrastructure it is a cost, so keep it lean. Around code that earns revenue it is an investment. Around internal tooling it multiplies your largest expense, which is engineers.

- Don't manage all of it the same way. Still use sound techniques to limit cost.
- Have it report to engineering leadership and not to IT, because what to record is a product decision.
- If you ban detailed identifiers to trim the bill, you lose the ability you were paying for.

**Spend where it counts.** List what sets you apart, the critical path, and journeys with SLOs. Put rich telemetry there and little elsewhere.

- Use at least two tiers. *High:* wide traces, with tail sampling that keeps most of them. *Low:* health checks and a synthetic test. A middle tier is common.
- Find the point where more spending adds little, and stop there.
- An example of explicit targets, from one vendor's own service: 85% of ordinary queries under 5 seconds, 85% of deep ones under 30 seconds, 99.95% of data queryable within 60 seconds, and 99.99% stored safely.

## Is it working?

| Operations | Developer learning |
|---|---|
| Known causes are identified faster | New questions can be answered |
| Alerts are more often worth acting on | More deploys, each smaller |
| Fewer escalations | More people debug alone |
| Faster recovery | Less time from hypothesis to answer |
| | More problems found internally |

Three measures worth tracking:

1. median time from deploy to a confirmed understanding of its effect on customers;
2. share of serious incidents found by your own telemetry and not by customers;
3. share of deploys whose outcome was checked within a set time.

- Pair internal measures (learning and delivery speed) with external ones (customers and revenue). Uptime alone is too narrow.
- If spending rises and nothing moves, the investment has failed. Change the tool, the instrumentation, or the approach. Better slides won't help.

## When someone wants to cut the bill

Ask "did we buy the right abilities, and do we get a return?", not "can we justify this line?"

- A huge bill usually means a poor fit. A better one may cost less.
- Context: published estimates mostly put observability at 15% to 25% of infrastructure spending, with outliers from 10% to 50%. In one widely repeated Gartner example, a customer's yearly bill grew from $50,000 in 2009 to millions by 2024.
- Simply ingesting less creates blind spots and risk, and often leads to more tools.
- How much of the effort fights fires, and how much prevents them? If alerts are the only way you learn, prevention is failing upstream.
- What does it enable that moves a business measure?
- With enough effort, any data tool can answer anything. The question is the best use of people's time.
- After an incident made worse by poor visibility, write down the full cost, including idle staff, penalties, and lost customers.

## Watch the cost of watching

- Show each team what its telemetry and queries cost. Without that, use grows until someone panics and cuts the valuable parts.
- Give each team a budget, and let it manage itself.
- Look for mismatches: a service that produces half the traces and answers few queries, a dashboard that scans hundreds of gigabytes and has no viewers, a user ID used as a metric label.
- Record value as well. A few thousand dollars of queries that catch one major incident is a bargain.

## Activity is not learning

Take each practice in turn. Which signal tells you what it taught you? When did someone last read that signal?

- Chaos experiments need a way to attribute effects. Flags need someone to validate them. Gradual rollouts need to spot the cohort that got worse. Without that, each adds work and teaches nothing.
- Investments in AI pay off only on top of reliable systems you can observe.
