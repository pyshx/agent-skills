# Ship a change and prove it did what you meant

Use this when you plan, release, or review a change, or when you design a release process.

**The main idea:** production is part of development, and the last stage of testing. A change is finished when you have seen it work there, not when it merges.

A deploy is not a switch from "being built" to "live". Confidence grows in steps, and crossing over should happen daily and be dull.

## The working loop for one change

1. **Before you write it**, answer: "How will I know this is working as intended?" Don't open or approve a pull request without an answer.
2. **While you write it**, add the instrumentation that will answer the question. That records your intent in a form that people and agents can check later.
3. **Merge small.** One coherent change, one author, one deploy.
4. **Get it to production quickly**, behind a flag if it is unfinished or risky.
5. **Look at it yourself, now**, while you remember what you meant. Tickets and chat are weaker records of intent than your memory in the first few minutes. A glance at a general dashboard, or handing it to operations, does not count.
6. **Compare** the new cohort with the old one, on the measure you named.
7. **Record any surprise** as a test, an automatic health check, or a field, so the same failure can't happen twice.

Questions to ask after every deploy: does it match my expectation, what changed against the last version, has anyone used it, and is anything odd?

The first minutes after a change meets real traffic are the best chance to catch a bug. Debugging gets more expensive with every hour and day that pass.

### What counts as proof

- "Errors did not spike" is weak. So is "99.99% before and after". Totals hide small groups that are badly hurt.
- Strong proof compares cohorts on a specific measure. Illustration: for build 812 with the new packing flag on, median pack time fell 18% against the control group, label errors held at 0.2%, and no carrier got slower.
- A narrow comparison can reveal a problem at 1% of traffic that no overall graph would show, such as a slowdown for one customer tier on one endpoint.
- Adding instrumentation does not validate anything. Looking does, and you can only see as much as your context, detail, and comparisons allow.
- Alerts and SLOs catch large problems. Only checking intent catches small shifts in behaviour.
- Agents are good at these repetitive per-deploy checks, which people tend to skip.
- Go back after an hour, a day, and a week. Leaks and drift take time to appear.

You find a needle more easily if you know which needle, when it fell, and where. The change tells you all three. Scanning everything, even with AI, finds little.

## Keep the path to production short

- Track **lead time**: how long a finished change waits before users run it. If you watch one delivery measure, watch this.
- Speed and quality improve together. The *Accelerate* and DORA research found that slow teams fail more often and recover more slowly.
- Deploy each build automatically, at least to a canary or internal environment with real users.
- Treat merge and deploy as one act. Merged code goes out within a set time, so don't merge what shouldn't ship.
- One change per deploy gives it an owner. Tell the author when it goes live, with a link to the rollout.
- Batches cost more than they save. With 20 people's changes in one release, a failure is about 20 times as likely, and everyone rolls back.
- Send out a steady flow of small changes. Finished code that waits goes stale.
- Give the pipeline experienced owners, and make sure everyone can understand and improve it.
- For 30 to 60 minutes after a merge, send production alerts to its author. The aim is ownership, not blame.

**Signs of trouble:** people merge and wait to be paged, roll back by reflex, freeze deploys, or avoid Fridays. They can't tell a regression from ordinary variation. The answer is better visibility and smaller changes, not more approval steps.

Deploying often is not the same as learning quickly. A deploy that nobody observes teaches nothing.

## Separate deploying from releasing

*Deploying* puts code in production. Engineers own it and do it constantly. *Releasing* changes what users see. Product or marketing may own the timing. Feature flags keep the two apart.

- You need flags, and they can start as a database table with two columns.
- Use them to ship unfinished work dark, show it to staff or volunteers, choose by region, plan, or language, and ramp up from 1%.
- A flag is also an instant off switch. That is safer than a rollback path you rarely exercise.
- For a launch at an exact time, flip a flag on code that has already run in production.
- Record flag values on events. The slice you targeted is then the slice you can query.
- Route a small group or a few users to the new path for feedback in minutes.

## Roll out in steps

| Method | How | Trade-off |
|---|---|---|
| Blue-green | Run two full copies and switch traffic | Fast return, double the capacity |
| Canary | A small share first, then the rest | Cheap, but a small sample misses things |
| Rolling | Replace instances a few at a time | No extra capacity, slower to reverse |

A proven sequence, used at large scale since the early 2010s: internal users for a week, 1% of one country, then steady increases with health checks at each step. A failed check reverts the change and returns it to its author. AI tools now make this affordable for small teams.

**What a canary can miss:**

- error rates too small to stand out, and averages that smooth them away;
- limits reached only at high volume, such as a lock that is fine at 5% and fails at 60%;
- a sample that does not resemble the other users;
- cascades, retry storms, and contention in neighbouring services;
- damage your measures do not cover, such as silently corrupted data.

**Automatic rollback** is only as good as the signal that triggers it. Don't automate on a signal you don't trust.

These practices strengthen each other, but only on precise data. On averaged, disconnected signals, they disappoint. Get rich events first.

The usual set of guardrails is flags, progressive delivery, canaries, SLOs, characterisation tests, and automatic rollback. None is new. Few companies have the full set. AI makes them cheaper to build and more necessary.

## Test before production, for the right reasons

Tests stop known problems from returning and give you enough confidence to start checking in production. They can't prove that the system is right. Checking in production adds to them and never replaces them.

| Kind | Best use |
|---|---|
| Unit | Complicated logic that breaks easily |
| Contract | Boundaries between teams, companies, and services |
| Integration | Seams where assumptions are hidden |
| End to end | A few. They are slow and flaky, and an SLO does the same job in production |
| Property, behaviour, and characterisation | Keeping users' expectations stable |

- A large suite of shallow tests costs upkeep and proves little.
- Tests written by the same AI that wrote the code share its mistakes. Test the intent, not the implementation.
- Your suite is good when production only shows you *new* mistakes. Add each one to it.
- Test-driven development checks code against a specification in a controlled setting. Observability-driven development checks it against reality. Use both.

**Everyone tests in production**, whether they admit it or not. Every deploy is a one-time meeting of code, infrastructure, data, traffic, and time. Even a full copy with a day of replayed traffic is not the same event.

A bug found there is not a disgrace. The line between a bug and unexpected behaviour is blurred, and more so with nondeterministic parts.

## Decide how careful to be

Ask what the code is for, and under which constraints, before you judge any practice. Good software does its job, for as long as needed, without waste.

**Find the critical path.** List the parts it includes and the parts it does not. Check that your team and its neighbours agree. Ask of each part, "What happens if this breaks?"

| Part | Treatment |
|---|---|
| Rarely used, unseen, low impact | Quick and simple. Not everything has to be beautiful |
| Rarely noticed but essential, such as payroll or access control | Plain and solid |
| Used constantly, carries the business, users notice every delay | The highest care |

Judge by frequency, importance, visibility, and how far a failure spreads. Anything that can bring down a critical part is critical too, so isolate it.

Repeat the exercise now and then. Throwaway code has a way of becoming essential.

**Slow down near stored data.** Migrations, schema changes, and storage formats may be impossible to undo. Use more human understanding, smaller rollout steps, and closer watching before, during, and after.

### Code to keep, and code to replace

Two maintenance models. The difference is how you change the code, not whether a person or AI wrote it.

| | Durable | Disposable |
|---|---|---|
| How it changes | Small edits to a version known to work | Written again from a specification |
| Why trust it | It has run in production. No test gives as much trust | It passes checks each time |
| Cost | High, because someone must understand every edit | Low, if nothing depends on it |

- Most of the cost of software is upkeep, and the time you expect it to live drives that cost. If code need not last, don't pay for it to last. Take any chance to avoid maintaining something.
- Disposable code that runs in production, such as a migration script, still needs tests and safety checks.
- You often can't tell how long code will live. When a quick tool becomes something people rely on, give it reviews, tests, instrumentation, and an SLO.
- Once users rely on a behaviour, it is a promise. They tolerate only so much change, and a consistent result can matter more to them than a slightly better one.

Readable code used to stand in for maintainable code, because a person had to approve every edit. If parts can be regenerated, judge maintainability by how safely you can change the whole system.

## Replace old systems safely

Editing in place hides history. Old code carries promises nobody wrote down, so start with observation.

- **Capture and replay:** take a snapshot, record a day of real traffic, and replay it against different versions, speeds, and concurrency. Reset between runs.
- **Traffic splitting:** send each request to old and new, return the old answer, and log the differences. If it writes, give the new path its own copy of the data.
- **Strangler fig** (Martin Fowler): wrap the old system behind an interface, move one part at a time, write to the new store, backfill, switch reads, then retire the old one.
- All code becomes legacy. Build in seams where you can observe and replace a part.

### Could you delete it and write it again?

Chad Fowler calls this the deletion test. To replace code safely, you must be able to state:

1. what it must do;
2. which failures are unacceptable;
3. what must always hold;
4. how you would know a new version is right;
5. which odd behaviours are deliberate fixes.

If you can't, the problem is missing evaluation, not the code. Being able to generate a part again is proof that you understand it. Ask what must exist so that this could be replaced safely, and build that. Careful engineering then moves from the code into the system around it.

- Code is one part of the system. Infrastructure, data, users, and builders are the others, and all of them change. Besides, much of what users expect is written nowhere. Until better specifications exist, production telemetry is the closest record.
- New code is safe if contracts are stable, evaluations are strong, monitoring is continuous, and rollback is clear. Unobserved change is the danger, not newness.
- Practise. One team deletes its oldest message-broker node on a schedule every week, which proves it can be rebuilt.
- Trust still grows with time in production, and moving users from old to new while both run remains the hard part, however cheap the code was. Move in small observed steps.
- Borrow from operations and QA: behaviour tests, characterisation tests, replay, and traffic splitting record what the system *does*.

When code is cheap to make, the limit is whether people can still understand the whole. If change outruns understanding, risk builds up out of sight.
