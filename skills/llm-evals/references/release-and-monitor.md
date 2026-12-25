# Release changes and watch production

Use this to set up tests that block bad changes, checks on live traffic, and model upgrades. A system that works today can fail with no change on your side: needs shift, data shifts, and providers update models without telling you.

## Two jobs, both needed

| | Release tests (CI) | Production monitoring |
|---|---|---|
| Looks for | Failures you already know | Failures you haven't met |
| Data | A small set chosen around failure types | Live traffic |
| Timing | Before each change ships | All the time |
| Answers | "Did we break something?" | "How good is it really?" |

Neither is enough alone. Production finds new failures, and they become release tests. A green release run means nothing you know about broke. It doesn't estimate quality in production, so don't quote it as if it did.

What makes LLM systems different: small prompt edits have wide effects, providers change models silently, output can be invented, judges drift, and errors build up over steps. Quality has several subjective dimensions, so you need your own evaluators on sampled traffic.

## The golden set

A golden set is a small collection of inputs, chosen by hand, with reference outputs that people agreed on.

**Include:**

- every core feature;
- serious past failures;
- hard cases found by reading traces;
- something for each component and path: each tool, retrieval, each prompt branch.

**Size:** 20 to 50 to begin, 100 to 200 when mature. It isn't a random sample. Each case is there because it protects a behaviour.

**Run it:**

- On every change: prompt, model, tool, retrieval setting. Run all of it, with automated assertions.
- Start assertions from real production inputs, with at least a few criteria for each. Compare with the reference.
- One failed case blocks the merge. Validated judge checks sit at the same gate.
- Output varies, so allow for it. Run cases several times, or rerun a flaky one, and don't use reruns to hide a real failure.
- Run it nightly too, with no code change, to catch a provider's silent update.

**Look after it:**

- Add a case when monitoring confirms a new failure type or edge case, not because data is available.
- Audit it now and then. Retire or replace cases that no longer exercise a live path. A set that stands still while traffic changes protects the past.
- Keep it lean. A bloated suite is slow, costly, and hard to debug.
- **Keep it out of prompts.** A golden case used as an example in the agent's or the judge's prompt no longer tests anything. Store them apart, and run a check on every commit that compares golden inputs with prompt text and fails on overlap.

## Pin versions and upgrade on purpose

Use exact model identifiers for the application and the judge. An alias such as "latest" can change both at once, and then you can't tell which one moved. Reported cases:

- Chen et al. (2024) tracked GPT-4 between March and June 2023. Its accuracy at identifying primes fell from 84% to 51%, with no announcement.
- An alias such as `latest` can change behaviour under you, for example by returning tool calls as plain text. Teams that pinned a dated version aren't affected until they choose to move.
- Voiceflow reported losing about 10 points of intent accuracy when it changed models and kept the prompt.

If release scores move and you changed nothing, suspect the provider. Rerun the golden set against the pinned version.

Don't stay on an old version forever. Set a maximum age, for example six months after a newer version comes out, and upgrade through the same tests as code:

1. Run your current prompts on the new model.
2. Where they pass, remove instructions that were only there to work around the old model. If the simpler prompt does as well, keep it. It costs less, runs faster, and sometimes scores higher.
3. Where they fail, find out whether the model got worse or merely formats things in a way your check dislikes.
4. Read a sample of the new model's output. It will have failures of its own.

## Watch live traffic

**Record for each request:**

- the input, with user and session identifiers and feature flags;
- each model call: prompt, response, reasoning;
- each tool call: name, arguments, response, errors;
- retrieved documents;
- the final output the user saw;
- feedback: ratings, edits, follow-up questions;
- evaluator results.

A trace is one request, a span is one step in it, and a session links the traces of one conversation. For how to collect all this, see the companion skill `observability-practice`.

**Then, each day:**

1. Sample some traffic. Running judges in the background on 1 to 5% is typical, and 1% is a good start.
2. Run about five to seven evaluators, code and judges, each for a known failure type.
3. For each type, report the corrected pass rate with its 95% interval ([judge-validation.md](judge-validation.md)).
4. Put it on a dashboard, and alert when it crosses a threshold.
5. Have a person read some traces, including random ones that nothing flagged. Automation misses subtle and new failures.

**When numbers conflict:** rank them in advance, with safety and correctness first, so that nobody argues it out during an incident. Look at product metrics beside AI metrics, and investigate both the output and the user experience. If engagement drops while evaluator scores stay flat, assume there is a failure you aren't measuring.

## Guardrails

A guardrail runs on the live path and checks every output before the user sees it.

- **It must be quick**: milliseconds, using regex, schema validation, allow and block lists, length and format limits, or a light parser. An LLM judge takes two or three seconds and usually doesn't belong here.
- **It must rarely be wrong.** Before you deploy it, run it on production traces that were fine. It should flag fewer than 1%. One that keeps blocking good output is worse than none.
- **Set the limits that can't be negotiated first** (safety, correctness), then tune the softer ones.

Check in two places: between steps, on tool arguments and intermediate data, and at the end. A sensible first set:

| Guardrail | Example |
|---|---|
| Personal data in the output | Patterns for national ID and payment card numbers. US Social Security numbers group as 3-2-4 digits, and card numbers have 13 to 16. Add a checksum to cut false alarms |
| Valid structure | JSON matches the schema. SQL parses; if not, retry once, then ask the user to rephrase |
| Harmful content | A safety classifier on the reply |
| Injection attempts | A detector on the input |

When one fires, log it, then do one of three things:

- refuse, and return a safe standard reply;
- call the model again;
- switch to a simpler model or a fixed rule.

## Close the loop

1. Deploy and monitor.
2. Notice something new.
3. Read the traces and name the failure.
4. Fix it.
5. Add 5 to 10 cases of it to the golden set, and build a check for it, in code if you can.
6. Confirm that the release tests pass, and redeploy.

For example, monitoring shows more replies that mix up two depots with one name. Reading them gives a new type, "wrong depot". You add seven cases, a code check against the depot list, and a prompt line that lists depots with their cities. The rate falls, and the check stays.
