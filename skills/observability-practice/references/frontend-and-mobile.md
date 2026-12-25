# Observe browsers, mobile apps, and other clients

Use this when code runs on devices you do not control.

## What is different

- You don't choose the device, operating system, network, or what else is running. Backend habits need changing.
- A backend's health can be summarised from the duration and errors of its requests. A client has no such natural unit, because use is not linear and success means the person reached a goal.
- You are studying a large population of small, varied systems, not one large system. A finding is true for a cohort, so state its conditions.
- Load from other apps on the device is invisible to you, so some causes will be missing from the data.
- Mobile releases take weeks to reach people. That tempts teams to log everything in advance, just in case.
- Telemetry shares the user's data plan and bandwidth with the app.
- Millions of devices make full-detail collection expensive, so many teams aggregate on the device. That fixes the few dimensions you can slice by.

## Start from the user

Detect harm to users first, then look for the technical cause. The usual order is the reverse, and leads to arguments about whether a slower percentile matters.

- Measure **intent against outcome**: of the people who began a task, how many finished it? Completed uploads divided by attempted uploads says more than startup time.
- Record a workflow as two events with a shared ID: started and finished. You will still have the start if the finish never comes.
- Link any performance claim to something known to matter, such as daily use or revenue.
- Avoid vendors' composite "experience scores" and sentiment analysis. Plain events are less biased.
- Bring product analytics and engineering telemetry together. Otherwise product sees a key figure fall while every engineering chart is green.

## What to capture

- **A workflow you did not instrument does not exist** in your data. Automatic tools cover crashes, startup, and network calls. You must define the start and end of the rest.
- Attach common context to everything: session, user, app version, device class. Add specific context to key flows.
- Capture the awkward dimensions, such as signal strength and temporary state. They often explain the most, and what you do not model stays hidden.
- Collect facts only the client knows, such as the previous screen, on the client.
- Work that hops between threads and components has no shared context. Pass it explicitly, and expect that code to need care.
- Use wide events, so journeys and replays can be derived later.

**Look beyond crashes.** Mature apps are well above 99.9% crash-free, so hangs, repeated angry taps, and abandoned sessions offer more to improve. The server may report four nines while the app cannot parse what it was sent.

## Send it without hurting the user

- Expect bad connections. Write to local storage first, then send in batches.
- Sudden termination is normal. Write telemetry so that it survives.
- Never block the interface thread to store or send telemetry.
- **Loss is biased.** The worst sessions are the most likely to lose their data. Measure the loss, or the numbers will reassure you falsely.

### Record locally, send on demand

Matt Klein's section of the book credited in SKILL.md describes a design for the conflict between wanting everything and paying for it:

1. Record rich events to a fixed-size circular buffer on the device's disk. By default nothing leaves.
2. Keep a control channel, so the server can say what to send, from whom, and when.
3. Compute metrics on the device from those events. The server can switch each metric on or off, with no app update.
4. Send the full buffer when a condition set by the server is met, for one cohort or one user. Illustration: a user opens the seat map, does not choose a seat in 20 seconds, and leaves.

## Analyse by cohort

- Percentiles can stay flat while a small group suffers. If 1% of 20 million users are hit, that is 200,000 people, each fully affected.
- Segment before you decide how serious something is.
- Compare in more than one way, such as new version against old, and this rollout against earlier ones. Each comparison is biased. Early adopters, for example, tend to own better phones.
- Call a difference real only when it is statistically significant after you allow for time of day and season.
- After a drop, ask which cohort fell most, which other measures moved, and what happened just before the failures.
- Look at earlier events in the same session. They often hold the conditions that reproduce the bug, such as an unusual character typed two screens before.

Typical finds: interface bugs that were never logged, input that changed format with no code change, rare errors that hit your heaviest users, and many small faults that add up.

## Keep synthetic tests in their place

Scripted benchmarks give steady results, so they show small regressions. They cover only the flows you scripted, in conditions no user has, and one device represents very few people.

## Goals and habits

- Two goals: find problems nobody expected, which needs breadth, and find the conditions that reproduce them, which needs depth. Diagnostic dumps come second.
- The busiest workflow is not always the one that regresses most or matters most to satisfaction.
- "Our tools are good enough" is the commonest reason client observability stays weak. Little demand leads to few tools, which leads to little demand.
- On-call for a client app is mostly triage, meaning the right problem gets to the right team. A fix takes a release.
