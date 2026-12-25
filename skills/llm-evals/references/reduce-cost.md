# Reduce cost and latency

Use this when quality is good enough and measured. Change one thing at a time, and confirm with your evaluators that quality held.

## Simple savings

- **Match the model to the task.** Send simple high-volume work (sentiment, field extraction, basic intent) to a small model, and complex reasoning or high-stakes steps to a large one.
- **Send and request fewer tokens.** Shorten instructions, retrieve only as many passages as help, ask for concise answers, and prefer a compact format such as YAML to prose or JSON where the consumer allows. If many calls read the same long document, have a cheap model summarise it once.
- **Batch what can wait**: nightly evaluation, backlog summaries, release scoring. OpenAI's Batch API, for example, returns results within 24 hours at half price. Never batch something a user is waiting for.

## Prompt caching

A transformer keeps a key and a value vector for each token it has read. Keys let later tokens find the relevant earlier ones, and values carry their content. Providers can reuse this stored work between requests that start with exactly the same tokens. Anthropic's 2024 announcement put cache reads at 10% of the normal input price and latency savings on long prompts at up to 85%. Prices and rules differ by provider, and writing to a cache may cost extra, so check.

- Put everything constant first: instructions, schema, examples. Put the request last.
- Keep the constant part identical to the byte. One customer name, timestamp, or extra space near the top spoils the cache from there on.

## Cascades

A cascade tries a cheap model (the **proxy**) first and passes on to an expensive one (the **oracle**) only when the proxy is unsure. The oracle is your best current system. It doesn't have to be perfect.

It pays at volume. A judge that costs $0.03 per trace, on 5,000 traces a day, costs $150 a day. A proxy at a tenth of the price that settles 80% of them brings that to about $45: $15 for the proxy on every trace, plus $30 for the oracle on the remaining 1,000.

The **target** is the lowest share of cascade answers that must match the oracle's, for example 95%. The proxy has to return a verdict and a confidence you can put a threshold on.

### Get a confidence score

| Task | Signal |
|---|---|
| Two possible answers | **Log probabilities.** Convert both answers' values with `exp()`, divide each by their sum, and use the larger |
| Open-ended | **A stated score**, in structured output |

A logprob is the natural logarithm of a token's probability. It is never above 0, and closer to 0 means more likely: 0.90 is about −0.10, and 0.01 is about −4.60. APIs usually return the 5 to 20 most likely tokens. A split of 0.90 to 0.10 is confident. 0.55 to 0.45 is a coin toss. Not every API exposes logprobs. A single token's value also says nothing about a long answer, and no API gives you a probability for the whole response.

For open-ended output, enforce a strict schema:

```json
{
  "strict": true,
  "schema": {
    "type": "object",
    "properties": {
      "answer": {"type": "string"},
      "confidence": {"type": "integer", "minimum": 0, "maximum": 10}
    },
    "required": ["answer", "confidence"],
    "additionalProperties": false
  }
}
```

**Don't believe either number as it stands.** Confidence is noisy, and small models are often too sure. Tuning a model on human feedback tends to make its token probabilities less reliable as confidence, and asking it to state a confidence often works better (Tian et al., 2023). Calibrate first.

### Find the threshold

Calibrate against agreement between proxy and oracle, not against human labels. The cascade promises to match the oracle. Whether the oracle is right is a separate evaluation.

On held-out examples:

1. run the proxy, and keep its answer and confidence;
2. run the oracle;
3. mark whether they match;
4. sort by proxy confidence, highest first;
5. compute the running match rate from the top;
6. take the confidence at the last position where that rate still meets the target.

```python
def cascade_threshold(confidence, matches, target):
    """Return the lowest confidence to accept, or None to send everything to the oracle."""
    rows = sorted(zip(confidence, matches), key=lambda r: -r[0])
    threshold, hits = None, 0
    for i, (c, ok) in enumerate(rows, 1):
        hits += ok
        tied = i < len(rows) and rows[i][0] == c     # decide only at the end of a tie
        if not tied and hits / i >= target:
            threshold = c
    return threshold
```

Live, accept the proxy's answer when its confidence is at or above the threshold, and otherwise ask the oracle. If confidence doesn't separate good answers from bad, no threshold qualifies and everything goes to the oracle. You save nothing and break nothing. For open-ended answers, decide whether two answers match with a trusted judge or people. String comparison rejects valid rewordings. Check the threshold on fresh data, because a small calibration set can flatter it.

### Latency

An escalated request waits for both models. On average:

    mean latency = proxy time + (1 − share settled by proxy) · oracle time

This beats calling the oracle directly once the settled share exceeds proxy time / oracle time. As a cautious planning figure, look for the proxy to settle 70 to 80%. Watch the slowest requests too, because they get slower.

### Variations

- **More than two models**: chain them from cheapest to oracle, with a threshold calibrated for each.
- **Change the task, not only the model** (task cascades, Shankar et al., 2026): ask a simpler question first, and send the full prompt only on escalation.

## Routing

A router looks at the request and picks one model. There is no first attempt to wait for, and no second chance if it picks badly. RouteLLM (Ong et al., 2024), trained on human preferences from Chatbot Arena, reported up to 85% lower cost on MT-Bench at 95% of GPT-4's quality. You can combine them: route the obvious requests, and use a cascade for the unclear middle.

## Distillation

A large teacher model labels your unlabelled inputs, and a small student is fine-tuned on those labels. Ordinary fine-tuning uses labels from people.

- Don't expect the student to match the teacher. It inherits the teacher's inventions, and it is less well calibrated on rare or shifted inputs.
- Evaluate it on the golden set and live, and compare its failure types with the teacher's. New ones may appear.
- It makes sense at volumes that justify running your own serving. Below that, use a cascade.
