# Decide what to build, buy, or adopt

Use this when someone proposes to write an observability tool, self-host one, or sign a contract.

## The real question

It is about where limited engineering time goes. Each hour spent on a tool that doesn't set you apart is an hour not spent on your product.

- Everyone does some of each. Ask which parts, where, and why.
- Teams choose between paying in money and paying in time. In-house work looks free because salaries are already paid. It isn't.
- Upkeep costs far more than building, and that includes code written by AI.
- Observability must stay up when production is down. Don't run it on the same provider, region, and stack without a fallback.
- If 98% to 99.5% availability is truly enough for it, self-hosting open source can cost less.

**Say the biases aloud first.** Engineers like to build, vendors like to sell, and people defend past spending, distrust outside work, and fear lock-in or another painful migration. Let each stakeholder name their real fear.

**Default:** buy or adopt the platform, build the thin layer that joins it to your company, and keep instrumentation and the pipeline in your own hands.

## Sort each component

Ask two questions. Does it bring revenue or market share? Is it common to all companies or unique to yours? Business value is not the same as importance. A password vault is vital and wins no customers.

| | Common need | Unique to you |
|---|---|---|
| **Wins customers** | Discuss it, with the checklist below | Build |
| **Doesn't** | Buy or adopt | Shouldn't exist. Plan its removal |

Two more routes lie between building and buying:

- **Adopt open source.** You can read the code, find deep faults, and contribute fixes. A closed product makes the hardest problems harder to trace.
- **Commission it.** Someone builds it for you, and then it is yours, which is both the benefit and the burden.

The credited book presents grids of this kind by Rick Clark and Peter Corless.

### Checklist for the hard cases

Give the decision to senior engineers who will live with it, not to a manager's decree.

1. **What is the job?** Write it as scenarios with a way to score them, not as a feature list.
2. **Are we really different?** Usually not. Compare with similar companies and list only true differences.
3. **What is the smallest version?** If a product covers 80% to 90%, extend it.
4. **Who is the product manager?** Internal tools need research, iteration, a roadmap, and promotion.
5. **Can we wait** months for it? Usually, value sooner wins.
6. **Who supports it** when its authors leave?

If you build only because each product fell a little short, look at the market again in a year.

### Rules of thumb

- Near the disk, such as databases and file formats, use proven code. Near the user, custom code is normal.

| Kind | Usually |
|---|---|
| Storage and infrastructure | Buy or adopt |
| Workflow and user experience | Build something thin |
| Analysis or decision tools that take over 3 months | Build only with firm product commitment |

- **An instrumentation helper: build.** About 200 lines, three or four functions, automatic standard context, two weeks, owned by a platform team.
- **SLO tooling: buy for about 90%.** Write custom logic only for the three to five odd services. Home-made SLO tools die without steady care.
- **Cost attribution: mostly tags.** Vendor tags cover about 80%. A monthly script can map the bill to teams. Give it an owner.

## Good reasons to build or self-host

You have needs no product meets, you are enormous, observability *is* your business, or rules forbid outside vendors. Most companies that think they are exceptions are not.

**You gain** in-house skill, a tight fit, deep knowledge of the subject, and sometimes savings. Custom fits scale worse than standard interfaces. Sometimes building is simply the only option.

**You take on** support without end, upgrades, and the risk that only its authors use it. A common failure is to ship version one and move on.

Asking an AI to generate your whole platform adds code without quality control, accountability, or governance. The expense is in running, scaling, and changing it.

## Open source is not free

You pay in time to evaluate, integrate, host, and upgrade, and in hiring people who know it. Heidi Waterhouse compares it to a free puppy.

"Source available" is not open source. You can read it, but may not be allowed to change or fix it. Check the licence.

## Work out the full cost

1. Engineers, fully loaded: pay, benefits, recruiting, training, management.
2. Infrastructure, and the people who run it.
3. Lost opportunity. This is usually the largest item. A small team can't match a vendor's hundreds of specialists in a year.
4. Upkeep, every year.
5. Then value the benefits, and compare.

*Illustration.* A vendor quotes $40,000 a month, or $480,000 a year. The "free" option needs $35,000 a month of hardware ($420,000 a year), two engineers at $240,000 each, and one-off recruiting at 20% of salary ($96,000). The first year costs $996,000, about twice the quote.

Visible bills alone are a very poor basis for this decision. Know what your own time costs.

## If you buy

- **You gain** a quick start, a more guided experience, upkeep done by someone else, and access to experts.
- **You risk** never learning the subject, waiting behind other customers for features, and changes you don't control, such as an acquisition, a new direction, or an outage.

### Pricing

- Check that value has grown with the bill. One often-quoted Gartner customer saw costs grow by 40% or more a year for over a decade.
- Avoid prices that hide the total, such as per seat, host, service, or query, and unpredictable metering.
- Model growth in people, hosts, services, and above all queries, which can rise exponentially as the habit spreads.
- Don't accept pricing that punishes curiosity. Support, product, and design should be able to look too.
- Ask for the cost now and in one to two years. Add a margin for mistakes that inflate the bill. Trust only what is in writing, and be careful with a vendor who won't explain how the price grows.
- A vendor has to make a margin. One that loses money on you may not survive.

### Lock-in

- It lives mostly in instrumentation, the most laborious part. Proprietary agents must be replaced when you leave.
- Use plain OTel in applications. Keep vendor details in exporters and collector configuration.
- Use a neutral collector. Add useful fields and drop useless ones there.
- Be wary of a vendor who talks OTel down in a sale.
- Require a good API to configure, manage, and query. The last bits of integration are then cheap.

### An owner is still needed

Someone must join the tool to your engineers. Duties: libraries, naming standards, upgrades, advice on instrumentation, vendor relations, choice of technology, training and sample code, connecting data sources, and reducing friction and cost.

## Match depth to importance

| System | Give it |
|---|---|
| Critical, customer-facing, handles money, or changing fast | Full detail |
| Stable and customer-facing | Traces with tail sampling |
| Internal, low importance | Basic metrics and a synthetic check, perhaps open source |

If all you need is up, down, or slow, the large vendors no longer sell that at a monitoring price. Look at smaller ones or open source.

Reward senior engineers for good decisions and business results, not for the size of what they built.
