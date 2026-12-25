# Judge how observable a system is, and choose a data model

Use this when someone asks "are we observable?", when a team is choosing where telemetry should live, or when tools feel expensive and still leave questions open.

## What the word means

- **Observability** is a property of your software, in the same way that reliability is. A system has it to the extent that people can work out what is happening inside from what it emits, including states nobody has seen before. Judge it by what engineers can find out, not by which product is installed or what the vendor calls it.
- The term comes from control theory (Kalman, 1960). A system is observable if its outputs are enough to infer its internal state. The practical consequence is blunt: what you did not record at the time is gone, and no later analysis brings it back.
- Kalman paired observability with controllability. Software engineering has no exact counterpart for the second half, but the pairing is still useful: seeing quickly is wasted if you cannot act quickly, so work on the speed of building and deploying as well as the speed of analysis.
- Laprie's work on dependable computing (1995) lists availability, reliability, maintainability, safety, confidentiality, and integrity. The ability to understand the system deserves a place beside them, because each of the others depends on it when something goes wrong.
- To assess dependability, compare three things: what the system is for, what it does, and how it is built. Count the operators, builders, and users as part of the system.
- No single number captures this. A service can meet its uptime figure while its users are miserable. Dependability today also covers how fast you detect, locate, and explain a problem, at any scale from the whole system down to one network hop.

**Monitoring and observability do different jobs, and you need both.** Monitoring checks conditions you predicted: is it up, is it slow, roughly where. Observability lets you ask why, about conditions you did not predict. Monitoring suits infrastructure you operate. Observability suits code you write and change.

A comparison: a stock count tells a warehouse manager that 40 crates are missing. A scan of every crate at every door tells them which truck took them. The second costs more because it does more, and going without it costs more again on the day you need it.

## Why older approaches stopped being enough

- Systems used to be up or down. Now they mostly degrade in part: some requests, for some users, are slow, and nothing obvious is broken.
- Many services, models, platforms, and agents combine in production, and no one can hold the whole in their head. Debugging by instinct fails, and so do the leaps that experienced people once made between disconnected tools.
- Tools built on predefined metrics and searches need you to know roughly what is wrong before you can look for it. That is circular when the failure is new.
- The hard parts of the job are old ones: linking effects to causes, keeping an accurate mental model, and meeting users' expectations. Faster code generation makes them more urgent, not different. The scarce step is now making sense of the code you have and choosing the next move.
- Agents and other nondeterministic components raise the bar again. They behave differently from run to run, they drift, and the only complete record of what they did is what you instrument.

## Check your own system

Answer from evidence. Try each one on a live question instead of asking people how they feel.

| Question | Weak sign | Strong sign |
|---|---|---|
| Who finds problems first? | Customers write in while dashboards are green | You usually know before they do |
| What happens when one dependency fails? | One fault sets off dozens of alerts and nobody knows where to start | You go straight to the failing hop |
| Where does the route to the cause live? | In the heads of two or three senior people | In fields, saved queries, and links that anyone can follow |
| Who can debug something new? | Only the authors | Any engineer, whatever their tenure |
| Can you explain a state you have never seen without shipping new code? | "Let's add a log line and wait" | Yes, from data already recorded |
| Can you compare any two groups of requests? | Only along a few preset tags | Any build, flag combination, customer, or query, broken down by any field |
| Can you see how people use what you just shipped? | Page views, later, from another team | Follow a request, a session, or a conversation from end to end |
| When an SLO burns, what next? | Open twelve dashboards | Pull the exact failing events and see what they share |
| Can you find outliers of any kind? | Only those someone planned for | Yes, in one or two queries |

If only experts or a lot of manual work can answer these, the data or the tool lacks precision, flexibility, or speed.

## What the data and tool must support

Use this as an acceptance test for any stack, homemade or bought. Drop one and people conclude that observability costs a lot and returns little.

1. **Many fields per event.** Record one wide, structured event per unit of work, with room for hundreds of attributes. The number of fields per event is its *dimensionality*.
2. **Many values per field.** *Cardinality* is the number of distinct values a field can take. A true/false field has 2; a request ID has no limit. IDs of users, builds, commits, containers, and queries are the fields you search and group by most, so they must be welcome.
3. **Raw storage, aggregation at query time.** Every field is quick to filter and group by. No one has to declare a schema or an index before asking.
4. **Movement between scales.** You can go from the whole fleet to one request and back, and view related events as a trace over time.
5. **Open-ended exploration.** The tool helps you form the next question. A fixed wall of charts does not.
6. **Answers in seconds.** Waits of minutes break a train of thought, and people stop asking.

These capabilities matter more than brand. The ideas carry across vendors, though vendors do not support them equally well.

## Why wide events gain value so fast

Each field can be combined with every other field, so the number of questions grows as 2ⁿ − 1.

| Fields | Pairs | All combinations |
|---:|---:|---:|
| 4 | 6 | 15 |
| 8 | 28 | 255 |
| 30 | 435 | about 1.1 billion |

One more field roughly doubles the total. The 30th adds about as many new combinations as the first 29 together. That only works if the fields stay on the same event. Split them across stores and the relationships are lost.

Business analytics learned this about twenty years ago and moved from fixed reports to columnar stores that anyone can slice. Engineering data benefits in the same way.

## Separate signals or one unified record

**Separate signals** ("three pillars") keep metrics, logs, and traces in their own stores. In practice there are more than three: errors, profiles, product analytics, and security events usually get silos of their own.

**The unified model** stores one rich record per unit of work, as a wide "canonical" log line or a trace span, and derives the other views from it.

| | Separate signals | Unified events |
|---|---|---|
| Best for | Infrastructure and third-party software you cannot change | Code you write and own |
| Weak at | Relating signals: people match IDs and timestamps by hand | Basic infrastructure monitoring; keep operations tools for that |
| Storage | The same request saved again in each tool | Saved once |
| Dead ends | Frequent, because relationships were dropped at write time | Rare |

What each signal can tell you about one slow request:

- A metric says that latency rose. It knows nothing about the request.
- Logs hold details, but you rebuild the timeline yourself.
- A trace shows where the time went, and its ID joins the logs to it.

The two models are not blends of each other. Data is either kept together or it is kept apart, so decide per system which one is the source of truth.

The credited book expects separate stores and static dashboards to fade for application code. You will also see version labels: "1.0" for separate stores, "2.0" for one event store, "3.0" for open lakehouse tables. They have become marketing. Ask what the tool can do. Many newer observability products share a design: wide structured events on a columnar engine.

### If you are stuck with separate stores

- Standardise on wide logs *or* traces for your own code, not both. If following requests between services is not a big pain, write one canonical log line per unit of work and pass an ID between services. If it is, choose traces and load them with context.
- For local and agent-driven development, writing spans to a DuckDB file or an Iceberg table gives you fast slicing with almost no setup.

## Mistakes that cannot be undone, or cost the most

- **Bucketing at write time.** Storing "5xx" in place of 502, or a name prefix in place of the name, throws away detail for good.
- **Putting IDs in metric labels.** Each new tag combination is a new time series. One leaked ID can cost five figures in US dollars every week. Put IDs on events.
- **Cutting context to control cost.** Removing cardinality and fields destroys the most useful data first. Sample whole events instead (see [sampling](sampling.md)).
- **Buying more tools.** Ten to twenty tools is common, and each keeps its own copy of the request. Developers get a fragmented view, and finance pays for the copies and for the work of bridging them. The mental load also slows incidents, and leaders rarely see that cost.
- **Choosing by default.** What you record about your own product is a product decision. Most teams never make it. They accept what the infrastructure tooling emits. Choose fields and relationships on purpose, so that future questions stay open.

## What good looks like after a while

Early large-scale event tools, such as Facebook's Scuba, showed the pattern. Investigations became cheap, new problems could be found without knowing the answer in advance, and newcomers could out-debug the people who built the system. Fast answers also lead to deeper questions, so the benefit compounds.

Use telemetry to judge how good the product is for each person, not only to handle incidents. It also lowers maintenance cost, which is most of the cost of software, because running code can tell you what it is doing.

Observability will not repair poor collaboration, missing skills, or unclear goals by itself. It limits how fast every other feedback loop can run, so it is part of most fixes.
