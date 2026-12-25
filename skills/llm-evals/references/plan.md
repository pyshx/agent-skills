# Plan an evaluation

Use this before you choose a metric. It covers what to decide, which kind of problem you have, and which kind of evaluation answers it.

Examples in this guide come from an invented product: an assistant that quotes and books freight shipments. Its numbers are illustrations unless a source is named.

## Decide what good means

- Write the success definition in the product's words first ("the quote uses a carrier that accepts lithium batteries"), then look for a metric.
- Split "good" into separate things a reviewer can see. A quote can have the right price and still be rude, omit the customs fee, or bury a deadline. Give each dimension its own evaluation.
- The team that ships the application owns the success definition, the metrics, and the monitoring. No model provider or leaderboard can own them for you.
- Ask domain experts and users what a correct answer looks like. Don't infer it from the prompt.
- Expect the definition to change. People discover what they want by looking at real output, so look early for undecided questions: how much detail, which format, what must be left out.
- Choose measures that someone can read and act on. If a score drops and nobody can say what to fix, replace the score.
- Mix methods. In the freight case, code can check that a quote respects the weight limit and pickup window, and a logistics expert has to judge whether the explanation is clear and useful.

Product managers belong in this work alongside engineers. Reading failures, writing rubrics, and deciding priorities are product decisions as much as technical ones.

## Why ordinary tests are not enough

An LLM feature has loose requirements and subjective, open-ended output, and the same input can give a different answer on the next run. Unit tests, accuracy, and F1 still help but leave most of that uncovered. You need two kinds of evidence: reading to find out how it fails, and counting to find out how often.

Evaluate at both ends of a release:

- **Before launch**, to catch problems before users meet them.
- **After launch**, continuously, because real inputs shift and people do things you did not predict.

A handful of runs proves nothing in either direction. Three lucky answers hide a broken system, and three bad ones condemn a good one.

## Set the rigor by the stakes

| Situation | Enough for now |
|---|---|
| Early prototype, cheap mistakes | Quick informal checks that steer the next change |
| Production, or a claim you will defend | Written rubrics, planned sampling, measured uncertainty |
| Costly mistakes, or users who can't spot them | More labels, tighter thresholds, human review, and a rehearsal of the common high-consequence questions before launch |

Liability is real. In *Moffatt v. Air Canada* (British Columbia Civil Resolution Tribunal, February 2024, about events in late 2022), a website chatbot told a customer he could book first and apply for the bereavement fare afterwards, within 90 days of the ticket being issued. That was not the policy. The tribunal held the airline responsible. A pre-launch pass over the top policy questions is cheap next to that.

## What evaluation results are for

- Detect errors and enforce safety limits. Trust should rest on evidence.
- Watch quality in the background for drift and slow decline.
- Guard the live path: block, retry, or fall back when an output breaks a rule you set in advance.
- Supply material for improvement: failures become candidate training labels, prompt examples, or the reason to change the architecture.
- Compare model versions before you migrate.

## Find out which gap you have

When something goes wrong, name the gap before you propose a fix. "The model is bad" is not a diagnosis.

| Gap | You have it when | What to do |
|---|---|---|
| **You haven't seen enough** | The team can't describe the real inputs, or how the system behaves on them | Read more traces before you change anything. Characterise the variety of inputs and the pattern of successes and failures at scale by sampling, grouping, and automation. Nobody has to read every output |
| **You didn't say it** | The requirement is missing or unclear in the prompt, tool definition, schema, or logic | Write it down: structure, content, level of detail, edge cases. Test it on representative inputs |
| **You said it, and it still fails** | The instruction is explicit, and errors persist on varied data | Measure how often. If the rate is above what users can live with, try targeted examples, then better context, then fine-tuning, or take the job away from the model |

Shankar et al. (2025), building on Norman's work on interface design, call these the gulfs of comprehension, specification, and generalization. The names are useful shorthand in a team.

How to use the table:

- **The deciding question** is whether the effective prompt, as actually sent, states the requirement. If it doesn't, you have the second gap. If it does, and errors recur, you have the third.
- **Don't design for a tidy imagined input.** Freight requests arrive as forwarded chains, half-translated, with weights in three units. Run on new varied data, not only the fixtures that worked.
- **Some errors remain** even with a clear spec and a strong model. Only real variation exposes them.
- **Take authoritative values from their source.** If the shipper's account number is in the request header, read the header. Don't ask a model to find it in the text.
- **Fix the second gap first.** A reply that is too long because nobody asked for a short one needs an instruction ("at most two options, one line each"), not an evaluator.
- **Check whether users can close a gap themselves.** Programmers can specify, inspect, and test a result. Someone booking their first shipment can't. When users can't state a critical requirement or notice an error, have the product ask a specific question.

## The working loop

1. **Find.** Read traces of real inputs and outputs, record the distinct ways they fail, and group them. The aim is to identify, not to count. This mainly closes the first gap, and it turns up the other two.
2. **Measure.** For failures that survive a clear spec, estimate frequency with code checks or validated LLM judges, and decide whether the rate is acceptable.
3. **Fix.** Pick the repair that matches the gap, compare it with a baseline, and keep it only if it helps.
4. **Go round again.** Take the result into the next reading session, and adjust the rigor to what you found.

Pair automatic scores with human judgment at every step, and keep the data close to actual use. You need a prototype first, even a rough one. There is nothing to analyse until something runs. Contradictory answers, irrelevant retrieved text, and uneven quality are good first things to look at.

## Choose the kind of evaluation

**Is it good enough, or which is better?** An absolute evaluation asks whether one configuration clears a stated bar. A comparative one picks between configurations. Get one working reliably before you compare several.

| Comparison | How | Use for |
|---|---|---|
| Pairwise | Run both variants on the same input. A person or model picks the better one on a stated criterion | Cheap early choices |
| Ranking | Order three or more outputs per input, then combine the ranks across inputs into a score per system | Choosing among several candidates |
| A/B test | Random assignment of live traffic, with proper statistics | Production changes with a user impact you can measure |

**Do you have a known right answer?**

| | With a reference | Without a reference |
|---|---|---|
| Compares output to | Labelled truth: a field, a class, a record, an ideal response | Stated criteria: format, completeness, factual support |
| Scored by | Exact match, normalised match, overlap, semantic similarity | Code rules or an LLM judge |
| Best at | Development and release checks | Live traffic and unlabelled data |
| Weakness | Punishes a valid answer that differs from the key | Needs criteria you have validated |

- Use a single gold answer as the standard only when there is one correct answer. "Quote reference FQ-2207" has one. A polite explanation of a delay has thousands.
- With no labelled data, start without references. That is where most teams begin.
- Build a starter set of about 50 to 100 human-labelled outputs as soon as you can. Labels made while reading traces count, so it costs little extra. The set lets you test a judge, notice when something that used to work breaks, and see progress over months.
- As tasks get longer and take more steps, invest in more references. Unaided judges do poorly on long multi-step work.

## Choose a model

- Build a prototype with each candidate on your task and your data, then evaluate each against your requirements. Never pick from public benchmark scores alone.
- Provider scores approximate general ability in question answering, coding, reasoning, bias, and safety. Use a public benchmark only where its task overlaps yours.
- Evaluation means different things at different stages of a model's life. Don't carry one stage's numbers to another.

| Stage | What is measured | What it tells you about your product |
|---|---|---|
| Pretraining (the bill often runs to hundreds of millions of dollars) | How well it predicts the next token of unseen text, and how that loss shrinks as data and compute grow | How well it learned language patterns. Nothing about usefulness for your task |
| Post-training | How it behaves with users after training on curated demonstrations, then on preferences. Newer recipes add DPO, rewards for each reasoning step, or reinforcement learning against checkable answers (RLVR) | The method shapes the errors. Preference training can teach a model to sound sure |
| Your application | Your success criteria on your inputs | What you need |

## Know what will date

The goals above are stable. The techniques change quickly, and written advice, this guide included, can trail practice by six to twelve months. On a schedule, look again at:

- AI help with finding and grouping errors;
- how you sample traces for people to label;
- how you write and validate task-specific judges;
- agents that propose test cases;
- which decisions a person checks or can reverse.

The loop itself carries over to newer systems: intermediate steps of reasoning models, groups of cooperating agents, reward models that score each step, and agents that run for hours. Learn it before the advanced techniques.

## Vocabulary

| Term | Meaning |
|---|---|
| Application and agent | The application is the whole product: interface, data, queues. The agent is the part driven by a model, from one call to a loop with tools. Diagnose them separately. A wrong tool choice is an agent failure. A database outage, broken page, or slow response is an application failure |
| Agentic system | One in which the model chooses the next action from what it knows so far, calls tools, and repeats until it is done |
| Query | The raw input: from a person, a scheduled job, another system, or an API caller |
| Trace | The full ordered record of one request: every model message, tool call, tool result, and the final response |
| Evaluator | An automated check, by code or by a judge model, that scores traces without a person |
| Token | The smallest piece of text a model reads or writes, about a word or part of one. APIs usually bill for tokens in and out |
| Perplexity | How surprised a model is by text it has not seen: the exponential of its mean negative log-likelihood per token. Lower is better |
| Hallucination | Output presented as fact with no support in the input |
