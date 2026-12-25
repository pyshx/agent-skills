# Change how an organisation learns from production

Use this when tools exist but habits have not changed, or when you lead an observability programme or team.

## See the feedback loops

Software delivery is a system of people and technology, each shaping the other. Improve both together. Eric Trist's work on sociotechnical systems showed that improving one side alone falls short. So include the engineers closest to the problem when you choose tools.

More staff or more tools won't fix slow learning. Heroic effort leaves the system as it was.

A feedback loop needs three parts: sensing, interpreting, and responding. Observability is the sensing. It serves deployments, code review, incidents, and product work alike.

- **Reinforcing loops** amplify. **Balancing loops** stabilise, like a thermostat. Sudden collapses, such as many senior people leaving at once, often come from a reinforcing loop that overwhelms a balancing one.
- What separates growth from decline is whether the system can see trouble in time to pause, fix, and resume.
- **Confidence:** good visibility leads to smaller releases, faster detection, quicker recovery, and more willingness to ship.
- **Learning:** when finding out is easy, people ask more. When it is slow or needs an expert, they stop, and what is known ends up with two or three colleagues. That is a risk.

### How feedback goes wrong

| Fault | What it looks like | Effect |
|---|---|---|
| Incomplete | No error spike, yet one segment got worse or errors were swallowed | You repeat the mistake |
| Late | A complaint after dozens more changes | You can't connect cause and effect |
| Unreliable | Gaps in ingestion | People stop trusting and stop looking |
| Wrong | False alarms, or false calm | Alerts are ignored, or confidence is misplaced |
| Absent | Data exists and no one looks | Superstitions such as "never deploy on Friday" |

The damage builds on itself. When feedback is slow, teams deploy less often, so each deploy is bigger and its feedback is slower still.

- People draw false conclusions from poor signals, and the damage grows. Slow answers discourage releases, and rarer, larger releases get slower answers.
- Companies respond with bigger batches, more approvals, unrealistic test environments, and freezes. That feels safe and hardens over time.
- Patchy coverage can be worse than evenly poor coverage, because people assume they are covered. Cover the whole critical path.
- A trap to break: no precise data, so looking isn't worth it, so nobody improves the data.

### Where to push

Donella Meadows ranked places to intervene in a system. Budgets, targets, and reshuffles are weak. Changing who can see what is strong. Near the top are paradigms, then goals. Below them, in order: the freedom to self-organise, rules, information flows, reinforcing loops, balancing loops.

- Observability works on the last three. It can't supply a missing goal.
- Sensible rules help consistency, for example that teams don't each write a database.
- People often find the right lever and push it the wrong way. They answer risky deploys with approval boards when smaller deploys would help.

Not every organisational debt must be paid. Pay the ones that stop teams shipping quickly and with confidence.

## Find out where you stand

Collect evidence, not opinions or vendors' claims. The credited book has a set of organisational tests by Rick Clark. These checks draw on them and on others in the same book.

| Ask | Worrying answer | Healthy answer |
|---|---|---|
| You merged a change. How do you know it works? | "Someone will tell me" | Live in minutes, with a message linking to the rollout |
| How did Friday's change do? | A ticket arrives in two weeks | The author checked, and can name the effect of their latest change |
| Who can investigate? | The same two or three people, who are tired | 60% to 80% of engineers, unaided |
| How long does an incident take without your best engineer? | Several times as long | About the same |
| What odd behaviour do we just accept? | A long list. Search chat for "it does that sometimes", count reviews with no cause found, and look for runbooks that say "restart" | Few, each understood |
| Can you answer a question no one planned for? | It needs a new index, or a day | Under 60 seconds |
| How does deploying feel? | Freezes, war rooms, juniors kept away | Routine. People fear not knowing, and here they know |
| Can someone hired this year instrument a service and show it in production? | After asking three people | Alone |

Use the results as evidence, not as a score to raise.

## Expect resistance

- Organisations defend themselves: committees that evaluate forever, pilots with no resources, success quietly redefined. Name it when you see it.
- Current vendors will offer an AI feature, a higher tier, or consultants.
- Existing teams may fear for their role or status. Be honest that jobs will change, and show that open-standard skills travel. Ask openly for their expertise and explain where it fits. Never promise that nothing will change.
- Leaders are attached to money already spent. Connect the change to results they already answer for.

## Build support

- One committed ally is worth more than ten polite supporters. Look for people in pain now: on-call staff, support, security, managers who avoid Friday releases.
- Include the veterans early. They know things written nowhere.
- Gather evidence: check results, stories, escalations a week, war-room hours a month, share of bugs found by customers.
- Find a sponsor who owns the pain, has authority, and will still care in the second year. A sponsor without authority is a spectator.
- Argue from risk, ability, and burden, such as the share of time your best people spend in incidents. Don't lead with savings or consolidation, because those projects get cut.
- Open standards keep today's work useful whatever tool comes next.
- AI writes code faster than people instrument it. Without real observability, it makes you more fragile. It amplifies whatever habits you have, as DORA's 2025 research found.

**Ask for a clear mandate:** new services use the new way, new teams join the standard, and old systems move on a published schedule. Pair it with a product people like. Mere compliance invites sabotage.

## Roll out

1. **One area, in depth.** Choose a willing team whose system is neither the most critical nor the most neglected. Going deep changes how people think. More dashboards everywhere does not.
2. **Define pilot success:** questions that used to need a meeting now need one query. Protect the pilot.
3. **Make the easy way the right way.** A few lines should give propagated context and defaults that suit 90% of cases. If it takes a week per service, no one will do it.
4. **Expand steadily.** Instrument new work from the start, then move old systems one domain at a time.
5. **Check again after six months**, in public. Add measures the business understands: time to resolve customers' issues, war-room hours, share of bugs found internally.
6. **Let the people who benefited tell it.** Colleagues believe them more than you.
7. **Celebrate, and keep going.** Sponsors leave, budgets shrink, pilots fail.

Fund it as a lasting ability, not a project with an end. Replace the old budget gradually, for example 10% in the first year and 40% by the third.

You have arrived when war rooms are rare, mysteries get solved, and nobody thinks twice about a Friday deploy.

## Run it as a product

- Engineers are the customers. Measure time to understanding, adoption, satisfaction, and confidence after a deploy, not data volume or standards published.
- Serve everyone who needs answers: developers, on-call, security, support, product, and leaders. Each needs something different. Don't hide the tools from people outside operations.
- Treat complaints and workarounds as feedback.
- Build little. Use OpenTelemetry (OTel) and open source, buy what is common, and write only the integration and the experience. A team that just hosts a pile of tools is an operations team.
- Put wisdom into defaults, templates, and shortcuts. Under heavy change, nobody opens the wiki.
- Two ways to fail: build the platform once and walk away, or rename the operations team and change nothing else.

### What helps adoption

- **Put the link where people already look.** The credited book reports that use of Google's tracing tool grew sharply once pages for on-call engineers linked to it.
- Teach it like a language: tools, repeated training, and prompts at the right moments in development. A wiki page won't do it, and nor will a set of ready-made dashboards nobody asked for.
- Don't wrap or rename the OTel API. Add helpers that combine calls, or re-export it from one package to ease migration.
- Reduce setup to one line in the shared framework, or to a configuration file.
- Keep a record of wins that management sees, and give small rewards.
- Guide people safely. The credit is theirs.

### Staffing

- The team owns the platform, libraries, pipeline configuration, alerting and SLO tooling, standards, vendors, and developer experience. It does not instrument every service itself. Its success is the quality of other teams' telemetry.
- It needs these skills somewhere: delivery pipelines, production experience, developer experience, knowledge of its customers, standards, vendor strategy, and integration.
- Match people to the phase. Simon Wardley's terms are pioneers for the new, settlers for making it solid, and town planners for scale.
- Every company needs at least one person who understands this from first principles.
- Instrumentation loses value once written and needs regular care.

**Signs of success:** incidents shrink, leaders talk in terms of SLOs, and the vocabulary appears in engineering and business documents.

## Make learning routine

- Observability belongs to every developer, not only to SRE or operations.
- Developers should ask product questions too: who uses it, where do they stop, did it do what we meant?
- Make deploy, observe, and learn a routine that happens while intent is fresh. Shipping often sets the pace, and understanding must keep up with it.
- Fast delivery is possible. The team behind Fin, an AI customer-service product, belongs to a company that reported about 180 deploys per workday in January 2026, each taking 12 minutes on average.
- Good engineers understand customers, the running system, and how software gets built and shipped.
- Attention moves to intent, effect, and verification. Expect "almost working" code from agents. Use the speed and contain the damage.
- Small failures caused by fast change, such as creeping cost or slightly wrong results, never trip a monitoring alert. Look for them.
- Match the number of people in an incident to its difficulty. Give clear roles, record it, and let learners watch. About three are enough before they can take part.
- Choose tools that fit your architecture and way of working. If people match IDs and timestamps by hand, the tool does not fit.

## Keep a level head about AI

- Fast change is hard on people. Some feel lost, and others get carried away. Big claims need strong evidence.
- Weavers, scribes, and system administrators went through similar shifts. The early gains were the largest, and progress then became harder. By one estimate, sustaining Moore's law takes about 18 times the research effort it did in the early 1970s.
