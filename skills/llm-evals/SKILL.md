---
name: llm-evals
description: Evaluate and improve products built on large language models. Use when defining what good output means, reading traces to find failure types, creating test inputs, writing rubrics, measuring annotator agreement (Cohen's kappa, Krippendorff's alpha), building code checks or LLM judges, validating a judge (train/dev/test splits, TPR/TNR, Rogan-Gladen correction, bootstrap intervals), evaluating conversations, memory, retrieval (RAG), agents, tool calls, long documents, PDFs or prompt injection, setting up golden sets, CI gates, guardrails, drift checks or model upgrades, designing human review and sampling, exploring large sets of traces, or choosing between prompting, redesign, fine-tuning, caching, batching, cascades and routing to improve quality or cut cost.
---

# LLM evals

How to find out how an LLM product fails, measure how often, and make it better. It works for a single prompt, a chatbot, a retrieval system, or an agent, with any model or tool. Products are named only as examples.

## The loop

1. **Find.** Read real traces and name the ways they fail.
2. **Measure.** Count the failures that remain once the instructions are clear.
3. **Fix.** Make the cheapest change that matches the cause, and compare with a baseline.
4. **Repeat.** Each fix changes which failures are left.

Most wasted effort comes from starting at step 2 with somebody else's metrics.

## Where to start

| Your situation | Read |
|---|---|
| New project, or unsure what to evaluate or which model to use | [plan.md](references/plan.md) |
| Writing prompts, tools, or loops | [testable-systems.md](references/testable-systems.md) |
| "It's bad sometimes and we don't know why" | [find-failures.md](references/find-failures.md) |
| People disagree about what passes | [agree-on-labels.md](references/agree-on-labels.md) |
| You know the failure and want to count it | [automated-checks.md](references/automated-checks.md) |
| You have an LLM judge and need to trust its number | [judge-validation.md](references/judge-validation.md) |
| Chat, several turns, or memory | [conversations.md](references/conversations.md) |
| Search or RAG | [retrieval.md](references/retrieval.md) |
| Tools, multi-step agents, or attacks on them | [agents.md](references/agents.md) |
| Long documents, PDFs, or images | [documents-and-images.md](references/documents-and-images.md) |
| Release gates, monitoring, guardrails, or a model upgrade | [release-and-monitor.md](references/release-and-monitor.md) |
| Choosing traces for people to review, or building the screen | [review-and-sampling.md](references/review-and-sampling.md) |
| Thousands of traces and no idea where to look | [explore-traces.md](references/explore-traces.md) |
| You know the failure and want to fix it | [improve-quality.md](references/improve-quality.md) |
| Quality is fine, and it is too slow or expensive | [reduce-cost.md](references/reduce-cost.md) |

If the trouble is that you have no traces, or can't see inside a request, begin with telemetry. The companion skill `observability-practice` covers it.

## First week on an existing product

1. Take about 100 traces, from production if you can.
2. Have someone who knows the domain read them and note the first thing that went wrong in each.
3. Group the notes into named failure types, and count them.
4. For the most common ones, check whether the prompt ever stated the requirement. If not, add it and run again.
5. For what still fails, write a code check, or a judge if code can't decide.
6. Validate any judge on held-out human labels before you quote its number.
7. Put 20 to 50 cases in a golden set that runs on every change.
8. Read a sample each week, and always include some random traces.

## Rules that matter most

**Finding failures**
- Read before you measure, and measure before you change anything.
- Let the failure types come from your traces. Don't start from generic labels or a model's suggestions.
- People take the first notes. A model may help to group them afterwards.
- A missing instruction is a bug in the prompt. Fix it. Don't build an evaluator for it.

**Labels**
- Pass or fail, one criterion at a time.
- One trusted expert beats a committee, if you have one.
- With several annotators, label independently and use a chance-corrected statistic. If κ is well below 0.6, fix the rubric before you label more.

**Checks and judges**
- Use code when a rule can decide, and a judge only when it takes interpretation.
- One judge per failure type, on a different model from the application, with pass and fail examples in the prompt.
- Keep prompt examples, development cases, and test cases apart. Run the test split once.
- Report TPR and TNR on the test split, then a corrected pass rate with an interval. Decide on the low end of the interval.

**Systems**
- Test each stage by itself as well as the whole. Attribute a failure to the first stage that went wrong.
- Judge a model on the input it actually received.
- Pin model versions for the application and the judge.

**Production**
- Passing release tests means nothing known broke. It doesn't measure quality.
- Guardrails are fast, deterministic, and wrong on fewer than 1% of good outputs.
- Never drop the random sample from human review.
- Keep golden cases out of every prompt.

**Improving**
- Prompt first, then design, then automatic optimisation, then fine-tuning.
- Get the quality right before you cut cost.
- Clusters, correlations, and a model's explanations are ideas to test, not causes.

## Numbers to start from

These are starting points. Adjust them to the cost of a mistake.

| What | Start with |
|---|---|
| Traces for a first analysis | About 100; stop when no new failure types appear and at least 20 had problems |
| Dimensions for synthetic inputs | 3, with about 20 combinations written by hand |
| Shared traces for testing a rubric | 20 to 50 |
| κ before you trust labels | 0.6; 0.7 for training data or regulators |
| Labels to validate a judge | 100 to 200, split about 15 / 42 / 42 |
| Each class in the development and test splits | 30 to 50 passes and 30 to 50 fails |
| Examples in a judge prompt | 1 to 8 |
| Judge target | TPR and TNR above 0.9; don't correct if TPR + TNR − 1 is below 0.05 |
| Golden set | 20 to 50, growing to 100 to 200 |
| Live traffic scored by judges | 1 to 5%, with 5 to 7 evaluators |
| Guardrail false alarms | Under 1% |
| Human review mix | 50% flagged, 30% uncertain, 20% random |
| Conversation length groups | 2 to 4, 5 to 9, and 10 or more turns |

## Before you report a result

- [ ] The success criterion is written in the product's terms.
- [ ] The data looks like real use, and you can say how it was sampled.
- [ ] Prompt, model, and data versions are recorded.
- [ ] No test case appears in any prompt.
- [ ] The judge was validated on held-out human labels, with the rates stated.
- [ ] The number has an interval and a baseline.
- [ ] Someone read traces behind the number, including some that passed.
- [ ] You say what wasn't tested.

## Credits

This guide was informed by *Evals for AI Engineers: Systematically Measuring and Improving AI Applications* by Shreya Shankar and Hamel Husain (O'Reilly Media, copyright 2027, ISBN 9798341660724): <https://www.oreilly.com/library/view/-/9798341660717/>. We recommend reading it for the authors' full treatment and examples.

This is an independent guide. It is not affiliated with or endorsed by the authors or the publisher.

The analyse, measure, improve lifecycle and the three gulfs come from Shankar and Husain's work. Other sources credited in the text:

- **Labelling and agreement:** Cohen (1960), "A coefficient of agreement for nominal scales". Fleiss (1971), "Measuring nominal scale agreement among many raters". Krippendorff, *Content Analysis*. Landis and Koch (1977), "The measurement of observer agreement for categorical data". Glaser and Strauss, *The Discovery of Grounded Theory*. Strauss and Corbin (1990), *Basics of Qualitative Research*. Shankar et al. (2024), "Who Validates the Validators?" (EvalGen).
- **Judges:** Zheng et al. (2023), "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena". Rogan and Gladen (1978), "Estimating prevalence from the results of a screening test". Min et al. (2022), "Rethinking the Role of Demonstrations". Gligorić et al. (2024), on choosing which items people label.
- **Conversations, retrieval, agents:** Laban et al. (2025), "LLMs Get Lost In Multi-Turn Conversation". Liu et al. (2024), "Lost in the Middle". Khattab and Zaharia (2020), "ColBERT". Yao et al. (2023), "ReAct". Uber Engineering, on QueryGPT.
- **Production and review:** Chen et al. (2024), "How Is ChatGPT's Behavior Changing over Time?". Nielsen (1994), usability heuristics. Norman (1988), *The Psychology of Everyday Things*. Shankar et al. (2025), on DocWrangler. Tukey (1977), *Exploratory Data Analysis*. *Moffatt v. Air Canada* (2024). Voiceflow, on model migration.
- **Improvement and cost:** Khattab et al., "DSPy". Yuksekgonul et al., "TextGrad". Yang et al., "OPRO". Hu et al., "LoRA". Dettmers et al., "QLoRA". Rafailov et al., "DPO". Ethayarajh et al., "KTO". Tian et al. (2023), on verbalised confidence. Ong et al. (2024), "RouteLLM". Shankar et al. (2026), on task cascades. DoorDash Engineering, on its support chatbot. Anthropic (2024), on prompt caching.
