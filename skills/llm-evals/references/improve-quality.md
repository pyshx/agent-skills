# Improve quality

Use this once you know which failure to attack. You need working evaluators and monitoring first, or you can't tell a fix from a setback. Get the quality right, then cut cost, with the same steps: find the biggest driver, make one change, confirm that quality held.

## Try the cheap things first

| Try | Effort | You need | Good for |
|---|---|---|---|
| 1. Edit the prompt | Low | A few failing examples | Missing rules, format, unstated requirements |
| 2. Change the design | Medium | An understanding of the failures | Multi-step reasoning, missing information, complex flows |
| 3. Automatic prompt optimisation (DSPy, TextGrad, OPRO, or a grid over templates) | Medium | 50 or more labelled examples and a scoring function you trust | When editing by hand stops helping |
| 4. Light fine-tuning (LoRA, QLoRA) | High | 50 to 200 or more labelled examples | A narrow, well-defined task that prompting can't fix |
| 5. Full or preference fine-tuning (such as DPO) | High | 500 or more examples or preference pairs | Style, tone, or format over many tasks, when step 4 isn't enough |
| 6. Distillation with a cascade | High | A large labelled set and a strong model to imitate | Lower cost at the same quality, on high-volume work you understand well ([reduce-cost.md](reduce-cost.md)) |

Go down a row only when the one above is used up. The lower rows are harder to debug and maintain.

## Prompt

- **Read the ten worst traces before you build an evaluator**, and ask whether the prompt ever stated what you wanted. As a rule of thumb, about half of early failures end there.
- **Add two or three examples** aimed at failures you have seen. If you have hundreds, use embeddings to fetch the few closest to each request. Don't paste them all in.
- **Never use release test cases as examples.** Scores rise, and new inputs get no better.
- **Give it a role** to steer tone and reasoning on open-ended work.
- **Ask for step-by-step reasoning** on logic and multi-step tasks, with standard models only. On models trained to reason, such as the o-series or DeepSeek R1, that instruction can get in the way. Change the thinking budget.
- **Check every edit on held-out golden cases.**

## Design

- **Split one large call into steps**: read the requirements, look up rates, filter, write the reply. You can then test and debug each one.
- **Work on retrieval first.** In many systems it limits quality more than generation does. Rewrite the query, change the chunking or the number of chunks, or add a light reranker.
- **Condense the context.** Raw event history confuses a model and invites invention. DoorDash reported that giving its support chatbot a structured summary of the case cut hallucinations by about 90% in simulated chats, and that this held in production.
- **Spell out tool arguments.** When a field keeps coming back wrong, give the format and an example in its description: `YYYY-MM-DD`, as in `2031-04-09`.
- **Add quick checks at the exit**, such as a pattern for ID numbers or a parser that rejects invalid SQL.
- **Vote or verify, for high stakes only.** Voting runs the same prompt several times at a temperature above zero and takes the majority, for example 3 of 5. Verifying has a second model check the first. Both multiply cost, and a verifier adds delay. Using them on every request is waste.

## Fine-tuning

Fine-tuning continues a model's training on examples from your task. Consider it when prompts and design have stopped helping.

| Method | What it does |
|---|---|
| LoRA | Trains small low-rank matrices beside the frozen weights. Hours on a single A100 or H100 GPU |
| QLoRA | The same with the base model quantised to 4 bits. A 70B model fits on one 48 GB GPU |
| DPO | Learns from pairs in which one output is preferred |
| KTO | Learns from single outputs marked good or bad |

- Preference methods suit style, tone, and length. They don't repair facts.
- **Do the sums first.** The saving from a smaller model has to exceed the cost of training it, serving it (your own vLLM or TGI, or a hosted service), and maintaining it.
- For failures that are costly or hard to detect, keep a light human review going. It supplies training data and catches what the checks miss.

## Don't stop at the fix

Each improvement changes which failures are left. Refresh stale data, revisit the list of types, add checks for new ones, and keep each fix in the release tests. Even an informal habit adds up: read traces weekly, update the golden set, and repair the worst prompt.
