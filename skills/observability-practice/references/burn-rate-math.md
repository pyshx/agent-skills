# Calculate error budgets and burn alerts

Use this when you configure an SLO alert, choose windows, or explain why one fired.

## Budget

- Allowed bad events = expected events × (1 − target). Remaining = allowed − already bad. At zero you are out of compliance.
- In time terms, 99.9% allows about 8 h 46 min a year or 43 min 50 s a month.
- A stricter target leaves less time to react. Aim to act well before zero.
- When it runs out, move effort from features to stability. Forecasting is kinder to a team than heroics.

## Window

- **Use a sliding window.** A calendar window resets overnight and leaves you with no data. Users do not forget an outage because a new month began, or because they got a refund.
- **Use 30 days** unless you have a reason not to. Seven or fourteen days are shorter than customers' memory and planning cycles. With 90 days, you could spend nearly the whole budget in one day and still pass, and an old incident lingers for months.
- With a sliding window, a slow steady burn may never empty the budget, and a medium dip is paid back after a quiet period.

## Kinds of alert

| Alert | Fires when | Verdict |
|---|---|---|
| Budget empty | Nothing is left | Simple, but too late |
| Remaining below X% | For example 30% left | Crude. It only moves the finish line and causes early feature freezes |
| Relative burn | Bad events arrive faster than the budget allows | Good default |
| Predictive burn | A forecast says the budget will run out within a set time | Best warning. Needs two windows |

## Relative burn

`burn rate = bad events in the window ÷ bad events the budget allows for that window`

The thresholds below are one simple scheme:

| Rate | Meaning | Action |
|---|---|---|
| 1× | Exactly on budget | None |
| 2×, sustained | Too fast | Ticket |
| 4× or more | Much too fast | Page |

*Illustration.* A booking API serves 6 million requests a month at a 99.5% target, so 30,000 may fail. A 30-day month has 720 hours, which allows about 42 failures an hour. A 4× alert fires at about 167 failures in an hour, and a 20× alert at about 833.

Because the rate is measured against the whole period's expected volume, one failure in 20 requests at 4 a.m. does not wake anyone. A plain "error rate above 0.5%" rule would. The cost is that a real, total outage at a quiet hour is also slower to alert.

**The error-ratio version.** Google's *Site Reliability Workbook* compares the error rate of actual traffic in the window with the allowed rate, over a long and a short window that must both exceed the limit. For a 99.9% target over 30 days it suggests:

| Burn rate | Long window | Short window | Action |
|---|---|---|---|
| 14.4× | 1 hour | 5 minutes | Page |
| 6× | 6 hours | 30 minutes | Page |
| 1× | 3 days | 6 hours | Ticket |

It reacts faster at quiet hours, but a service with little traffic can page on a single failure. Pick the version that fits your traffic.

## Predictive burn

You need a **baseline window** (recent data) and a **lookahead window** (how far to forecast).

- Keep them within the same order of magnitude. Predicting 3 days from 15 minutes flaps. Predicting 1 hour from 3 days reacts too slowly.
- **Forecast at most about 4× the baseline** unless you correct for daily and weekly cycles. One hour predicts four, and six hours predict a day.
- Match urgency to the forecast. On course to miss a monthly target slightly means tomorrow morning. On course for a serious miss within the hour means a page.
- Run a short and a long alert together, and act on whichever fires. They use different baselines, so the order can look odd.
- Hourly windows catch sudden breaks but are too noisy for planning. Use windows of days to set priorities.
- Prediction helps up to about 99.95%. Above that, there is so little budget that alerts mostly report what has happened.

### Extrapolate the rate, not the count

Counting failures and stretching them forward breaks when traffic varies.

*Illustration.* A service expects 150,000 events a month at 99%, so the budget is 1,500. In two quiet hours, 40 of 80 requests fail.

- Linear: 40 in 2 hours is 480 in a day. That looks tolerable.
- Proportional: half of requests are failing, and 6,000 are expected in the next day. That is 3,000 failures, twice the monthly budget. Page now.

### Ignore or include history

**Short-term** alerts use only the baseline and assume no earlier errors. They are cheap. With the budget above, 5 failures in 6 hours projects to 20 a day, which is fine. A steady 60 a day would use the budget in 25 days.

**Context-aware** alerts include what is already spent, so the same error is more urgent with 10% left than with 90%. They cost more to compute. Choose on that basis.

Context-aware calculation:

1. Shorten the lookback by the lookahead. For a 30-day window and 3-day lookahead, add up the last 27 days.
2. Take the failure rate from the baseline, here the last day.
3. Apply it to the traffic expected in the next 3 days.
4. Alert if past plus projected failures reach the budget.

*Illustration.* The last 27 days had 135,000 events and 900 failures. The last day had 5,000 events and 250 failures. Three more days like it add 15,000 events and 750 failures. The total is 1,650 failures against a budget of 1,500, so it alerts.

**Cache the running totals.** Recomputing the full window on each evaluation is expensive. The credited book reports one vendor paying thousands of dollars a day to evaluate small SLO datasets this way, against tens of dollars for users' own queries.

## Count events, not minutes

- An SLI like "P95 under 300 ms for each minute" marks a whole minute bad when only a few requests were slow. At 99.99% you have about 4.4 minutes a month, so one bad minute spends almost a quarter of it. An event-based SLI charges you only for the slow requests.
- With metrics collected every five minutes, one bad reading breaks a four-nines target.
- Partial failures are far more common than total ones. If 1% of requests fail on a 99.99% service, you have about 7 hours before the monthly budget is gone. That is as long as a complete outage of a 99% service would last. Event counting shows you that time.
- If you must use time slices, reduce the damage with synthetic probes that trigger automatic recovery and, at high volume, the instantaneous failure percentage.
- You can compute SLO data from raw events, but not the reverse. Keep raw events so that you can change an SLI and backfill it.

A person needs around 3 minutes just to acknowledge a page and log in. Very strict targets need automatic recovery.

## When a burn alert fires

1. Classify it: a slow steady burn (normal wear), repeated bursts, or one incident. Compare it with earlier periods.
2. Plot the rolling 30-day result for each of the last 90 days. A cliff and a slope point to different failures.
3. Pull the failing events and follow [investigate.md](investigate.md).
