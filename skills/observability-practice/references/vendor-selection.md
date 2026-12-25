# Choose a vendor, run a trial, and migrate

Use this when you lead the selection or replacement of an observability tool. The same method works for model providers and evaluation platforms.

This is engineering work. You use influence without authority, inside your company and with the vendor, and a good relationship can change what the vendor builds. Treat it with the rigour of a production system.

## 1. Set up

- Read your purchasing policy, find a colleague who knows the process, and learn from them.
- Security, legal, and architecture reviews will each stall unless someone pushes. Assume that is you. Report progress often.
- Settle scope, success criteria, and sponsor first.
- Get scope right. Too small, and you repeat the work. Too large, and it sinks under old commitments and growing demands.
- Find out who can sign and who holds the budget. They may differ. Learn what that person cares about, and keep each layer between you informed.
- You will need support from leaders *and* from engineers by the end.

**Which situation are you in?**

| Situation | Approach |
|---|---|
| Engineers want change, leaders are content | Recruit two or three teams, run a trial, and measure time and money saved |
| Leaders want fewer tools and lower cost | Choose one platform, and prepare a repeatable migration |
| You need abilities nobody has proven | Explore openly, and test whether any tool copes |

**Move instrumentation to OpenTelemetry (OTel) before you compare tools.** You then instrument once, and each trial is a configuration change.

## 2. Bring people with you

| Group | Cares about | What works |
|---|---|---|
| Engineers | Their own problem | Show the tool solving it. Start where it hurts most |
| Managers | Direction, opportunity cost, adoption | A plan and short written updates |
| Finance | Predictability, return | Business results, such as fewer customer incidents. Rough estimates are fine |
| Security | Data handling, access, retention, regulation | Ask for their help early. Rules often allow more than people assume, given evidence |
| Procurement | A good deal, done properly | Treat them as allies. Never go around them |

- For each person, learn their needs, limits, and history.
- When you hear "they won't allow it", find "them" and ask.
- Your sponsor will present this without you, so the document must stand alone. Polish it, lead with results, and list each concern with its answer.
- **Credibility** comes from claims that prove true. Be cautious, and don't speak for others.
- **Trust** comes from acting in other people's interests first. Learn their goals, fix something that has annoyed them for months, and do the dull work. Without shared benefit you are only asking a favour.
- Share bad news and frightening numbers immediately, above all if you caused them. Surprises kill deals.
- Silence isn't agreement. Ask for objections, early and often.
- Some colleagues' identity or territory is tied to the old tool. Ask for their advice, and look for outcomes that help them.

## 3. Deal with vendors

- Assume their interests differ from yours. They help while the sale moves forward.
- **A good sign:** they help you test the hard cases. **A bad sign:** they steer you to sample data, avoid weak spots, or spread doubt about competitors. Check their claims.
- If you have doubts, find reference customers yourself.
- Be a customer worth keeping. Beware of deals squeezed to the last cent on either side, and of tension between those who pay and those who use.
- You can influence a roadmap through size or name, shared goals, joint work, technical credibility, and formal commitments. Informal channels help too. A migration a vendor needs from you must be in your teams' goals, or it won't happen.
- An SLA is a binding contract on quality, availability, duties, and remedies. Negotiate it early, with stakeholders. It matters even when trust is high, because people leave.

## 4. Run the trial

A trial should put your worst real problems under real load. It is not a tour of features.

**Agree in writing first**

- the pain, and the events that led here;
- specific, measurable success, covering function, architecture, and budget, accepted by someone close to the money;
- the questions you must be able to answer, not the solutions you expect, plus workflows that lose data or lag today;
- what is in and out of scope;
- a promise to act on the results and not reopen the debate on feelings.

Then:

- Set an end date and assign people, yours and the vendor's.
- Write the requirements yourself, never the vendor.
- Describe jobs to be done, not a copy of the old tool. Separate users from gatekeepers, and watch for requirements planted to exclude someone.
- Score options by weight. A strength that serves a fifth of your needs shouldn't win.
- Instrument to show each tool at its best. How well it can be instrumented is part of the product.
- Coach the trial teams, and check that they send real, representative load.
- Run it beside the old tool, with two exporters.
- **Test the price.** Send a representative sample, and scale it up. List prices mean little. Find a customer of similar size. Learn their real price, and how many engineers they need to keep it down.
- Win supporters by solving their worst problems in production.
- Keep a list of wins: waste found, money saved, bugs caught before customers noticed, faster recovery. Praise people publicly.
- It isn't done until it is signed.

## 5. Migrate

1. **Hand over clearly:** introductions, a path with milestones, and regular check-ins.
2. **Reduce risk** with one case that is manageable but not trivial.
3. **Move the bulk**, and accept some mess.
4. **Tidy up** service by service.

- Models can shrink a migration from months to weeks or days. Practise it as a skill.
- Put milestones into the planning system, or other work will displace them.
- Don't import the old tool's exported configuration. Rebuild from what the business needs.
- Tell stakeholders a simple, linear story, even if the work isn't.
- **Finish.** Savings arrive only when the old tool is switched off, and the last 10% is the hardest. Publish dates for the end of support and deletion.

## 6. Prepare for next time

- Write down what was hard, how good the trial was, who came second, and what still worries you.
- Review the choice at a fixed interval. When cost nears value, look at the market and test in parallel.
- Regulated companies must review anyway. Record now what that will need.
