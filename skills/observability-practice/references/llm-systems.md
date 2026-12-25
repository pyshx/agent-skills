# Observe systems that use language models

Use this for chat features, agents, extraction, or any product where a model produces part of the output. If your real need is to judge output quality (error analysis, graders, datasets), use the companion skill `llm-evals`. This file covers the telemetry around it.

## What is different

- Models are opaque, and fixed sampling settings do not guarantee the same answer twice. Ordinary monitoring can't say why an answer was bad.
- Input is open-ended, and some users will try to break it.
- Models and prompts change fast, and design choices may last under six months. Build to change.
- A quick wrong answer satisfies no one. Older rules linking speed to revenue do not carry over directly. Time to first token still matters.
- In an agent, one failed tool call may not matter. Whether the task was completed does.
- Every call has a visible price. Weigh tokens against user satisfaction.
- A model call is a slow, costly, unreliable dependency. Working on your laptop proves little.

You must observe it in production. Users will do things that no test anticipated. Bring what you learn there back into your evaluations.

## What to record

Follow the OTel GenAI semantic conventions, including in a client you wrote yourself, so your data moves between tools.

| Group | Fields |
|---|---|
| Call | Model, version, sampling settings, input and output tokens, finish reason |
| Your logic | Prompt version, tool or schema version, commit, feature flags |
| Provider | Status, retries, rate-limit state, response time |
| Cache | Cached tokens. Shows both savings to make and caches broken by accident |
| Outcome | Accepted, edited, retried, thumbs up or down |
| Checks | Which rule passed or failed, repair applied |
| Links | Session, task, and user IDs, and the ID of the stored prompt and output |

- **Large or sensitive content:** keep prompts and outputs in a store with proper access control, and put a reference on the span. Leave out binaries. Users will paste private data.
- **Cost:** conventions may not define a cost field. If you calculate it in the query from token counts and a price table, comparisons stay consistent. If you need a live cost SLO, also store it on the trace.
- **Trace the whole path.** Sign-in, databases, tools, and queues around the model matter as much as the call. Agents touch nearly everything.
- Trace by conversation as well as by request.
- Give tools and derived fields clear descriptions. Models read an unexplained `is_priority` and invent a meaning for it. Fix such misreadings in the surrounding code or the prompt.

Once traces hold what went in, what came out, and what failed, most of the work of an evaluation loop is done.

## Two separate goals

1. **Look after the predictable parts:** provider limits, timeouts, tool errors, databases. This is ordinary engineering.
2. **Keep improving the rest:** find weak answers, turn them into test cases, change something, compare.

Looking at errors alone will not improve the experience.

## Connect telemetry to evaluation

An evaluation needs three parts: reference data, something that produces an output, and something that scores it. The score can be pass, fail, or unsure.

- **Question checks** have one known answer and can be matched exactly. **Task checks** score how the work was done: steps, tokens, conclusions reached. They need the telemetry of those steps.
- Real usage shows where users are unhappy. Turn those cases into evaluations, and let the results guide fixes to the code around the model.
- Make it easy to promote a trace to a test case. Tools that share OTel formats let you compare like with like.
- For each new real input: is it worth testing, what would the ideal output be, and if the actual one falls short, write the right one. Repeat, and remove cases that no longer represent usage.
- Expect scores to fall sharply when real cases first arrive. Warn people beforehand.
- Run them on each model release, and replay past sessions when you change a prompt or tool.
- Model-based graders help with pass or fail. Read a sample by hand on a fixed schedule as well. Few habits are worth more, because people notice what graders miss.
- Evaluations cover only the model's slice. They can be excellent while the product is poor.
- Public benchmarks and generic scores for toxicity or hallucination can mislead you about your own product.

## Fix problems in the right place

- Try code before prompts. Repairing a known formatting error in code is cheaper and more reliable than asking the model again. The book reports one feature whose error rate went from about 25% at launch to 14% through such repairs, and below 1% after prompt work. High early error rates are common.
- When the model keeps making the same "mistake", ask whether users want what it is trying to do. Changing the product may let you delete the repair.
- Watch the tools your agents call. An SLO on tool success exposes patterns, such as guessed field names or wrong time ranges, and each pattern becomes an evaluation.

## Guard the output with rules

Put deterministic code before and after the model. The model proposes, and the rules decide.

1. Make the model fill in a structured form, including the effect it predicts.
2. Treat its input and output as untrusted.
3. Check the proposal with your rules engine before anyone sees it or it changes anything. Never execute it directly.
4. Recompute any number it claims. If it says a new route saves 90 minutes and your planner calculates 4, reject it and record the status and reason in fixed fields.

You can't write a test for every possible invention. You can assert, at run time, what must always hold for the output.

**The share of proposals that your rules reject is one of the best signals of model reliability.** Break it down by model, prompt version, and type of input.

**Checks before release**

| Gate | Checks | If it fails, look at |
|---|---|---|
| Structure | Same input gives the same hash, sums agree, nothing missing. Pass or fail | Schema or rule mapping |
| Simulation | The claimed effect, recomputed, agrees within tolerance | The model's reasoning or the inputs |
| Meaning | Explanations score above a floor against ideal examples, for example 0.6 | Prompt or retrieved context |

Run them on fixed reference cases, both ordinary and extreme, with every change. They should be boring and repeatable.

**Close the loop.** Collect the production cases where the model went wrong, remove personal data, add them to the reference set, and block releases until they pass.

## Alert on the experience

- Make the evaluation pass rate one of your SLIs. If it falls sharply, respond as you would to a jump in latency.
- Put provider failures and timeouts in an SLO, not a threshold alert. You can't fix the provider, and brief spikes are normal.
- For speed, use the share of interactions faster than a baseline. Watch the trend over weeks, not each spike.

## Tie it to one outcome

The book's closing case study follows Fin, a customer-service agent, and gives a pattern worth copying:

- **Choose one outcome that defines success** and that relates to what you charge for. If you are paid only when the work succeeds, incentives line up.
- **Improve by many small experiments.** Gains of a fraction of a point add up. Fin reports about one point a month.
- **Measure where the user feels it.** Time to first token at the server is not the time until words appear on screen.
- **Have an end-to-end measure before tuning parts.** Component charts can improve while users notice nothing.
- **Link that measure to detailed spans.** The top number says what, and spans say why. Mark each handover between steps that run side by side, or the critical path stays hidden.
- **Decide on speed against capability** openly, and keep watching. New abilities usually add delay.
- **Try starting model work early**, before other steps finish. Fin cut two seconds from its median this way. Protect such a gain with an SLO, because the next hundred changes will wear it away.
- **Record cost for discarded work.** Early calls whose results are thrown away can emit nothing, so the waste stays invisible until finance finds it. Instrument spending separately from success.
- **Put cost per interaction on the trace, live, with an SLO.** A daily warehouse refresh is too slow for a team that ships all day. Choose a cost that follows the unit you bill.
- **Check the fix with the query finance uses.**
- **Join a customer measure and a business measure in one live dataset**, connected to traces. Many teams stop at pipelines and tools and never reach this step, and then observability looks like pure cost.

Rasmussen's safety model names three limits: acceptable performance, economic failure, and unacceptable workload. Pressure pushes a system towards all of them, so make each one visible. That takes empathy with customers, the business, and the engineers.

The basics are unchanged: instrument well, analyse on purpose, watch what matters, and let feedback compound.
