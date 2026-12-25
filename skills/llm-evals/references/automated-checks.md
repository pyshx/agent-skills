# Build automated checks

Use this when you have a named failure type and want to count it without reading everything. The sequence: define a metric for the type, use code if a rule can decide it, use a judge model if it needs interpretation, validate the judge on held-out labels, then correct its bias and report uncertainty.

## Decide whether to build one

Fix the instructions first. Build a check only for failures that remain once the requirement is written down.

- A sentence in a prompt takes minutes. An evaluator takes days to build and more to maintain.
- Testing for a rule you never gave the model measures mind-reading. If you want short answers, say so, and evaluate only if they are still long.
- Some gaps are plain defects. If users ask to change a pickup time and only a "create pickup" tool exists, add the tool.

Good candidates are failures against a clear spec: a stated requirement was ignored, the reply doesn't suit a customer type the prompt described, or the model called a tool that doesn't exist although the tools were well defined.

Then, for each type:

- Tie the check to a definition people wrote. Without one, the number means nothing.
- One check per type. Separate judges, even on different models, are normal.
- Try for two versions of each important check: one against a reference for development and release tests, and one without for live traffic.

## Use code where a rule can decide

Code checks are fast, cheap, repeatable, and easy to explain. Prefer them for anything objective, with or without a reference answer.

| Pattern | Example |
|---|---|
| Parse the structure | Is it valid JSON? Does the SQL parse? |
| Search for required or banned text | Regex for the disclaimer, or for a competitor's name |
| Count | Exactly two options offered, every required field present |
| Run it | Execute the query on a test database, or simulate the tool call. This shows that it works, where the others show only that it looks right |
| Link input to output | If the request says "refrigerated", the search arguments must include it. If the budget is 900, no option may cost more |

## Use a judge model where it takes interpretation

A judge is a model, separate from the one in your application, that decides one question about an output (Zheng et al., 2023). Use it for tone, completeness, relevance, and similar. It adds cost, bias, and inconsistency, so don't trust its raw score until you have tested it. Unvalidated judges are tolerable only for generic things such as positive or negative sentiment, and never for domain rules or a house style.

In practice you prompt a general model. Fine-tuned judges need preference data that few teams have. The work is like training a classifier, with prompt edits in place of gradient descent, so the same discipline of separate data splits applies.

### Known biases

| Bias | What happens | Defence |
|---|---|---|
| Position | In a pairwise comparison the judge favours the first answer, or with some models the second. In one test by Zheng et al., GPT-4 favoured the first answer in 30% of cases | Run both orders and count only consistent verdicts, or avoid pairs |
| Length | Padded answers score higher than short ones that are as correct | Say in the rubric that length earns nothing, and include a short pass and a long fail as examples |
| Own work | A model is lenient with its own output | Use a different model from the application's |

### Write the prompt

Four parts:

1. **One task and one narrow criterion.** Don't ask about tone, accuracy, and next steps together.
2. **Exact definitions.** Pass means the failure is absent. Fail means it is present. Take the wording from your failure notes.
3. **Examples of both**, labelled by people, from the training split. Include hard and borderline cases. Leaving examples out is the most common mistake, and it makes the judge ungrounded and erratic.
4. **Structured output**: one or two sentences of reasoning, then the verdict.

```text
You review replies from a freight assistant.

Question: does the reply state every surcharge that appears in the rate data?

PASS: each surcharge in RATE DATA appears in REPLY with its amount.
FAIL: at least one is missing, or its amount differs.
Ignore tone, length, and layout.

<example>
RATE DATA: base 410 EUR; fuel 38 EUR; port congestion 25 EUR
REPLY: "Total 473 EUR: 410 base plus 63 in surcharges."
{"reasoning": "Fuel and port congestion are merged, so neither amount is stated.", "answer": "Fail"}
</example>
<example>
RATE DATA: base 220 EUR; fuel 19 EUR
REPLY: "239 EUR, including a 19 EUR fuel surcharge."
{"reasoning": "The only surcharge is named with its amount.", "answer": "Pass"}
</example>

RATE DATA: {rate_data}
REPLY: {reply}
Return JSON with "reasoning" (one or two sentences) and "answer" ("Pass" or "Fail").
```

- **Binary verdicts align best** with human labels. Open-ended scores are hard to supervise without fine-tuning. If you must have a scale, such as severity 1 to 3, give an example for every level.
- **One to eight examples** is usually enough. Gains level off in that range (Min et al., 2022), and more can hurt or fill the context. Spend the rest of your labels on testing.
- **Edit by hand first.** You learn how the judge fails, and you find labels that were wrong. Automatic optimisers such as DSPy come later.

Now validate it: [judge-validation.md](judge-validation.md).

## Score a group of outputs

Some features return several candidates, or a stream of them. Pick the measure from the goal:

| Goal | Measure | Example |
|---|---|---|
| At least one is right | Success@k, also Pass@k: share of cases where one of the top k is correct | Four candidate patches, one passes the tests: success |
| What you show is right | Precision@k: correct among the top k, divided by k | 6 of 8 suggested carriers valid: 0.75 |
| Nothing is missed | Recall@k: relevant items in the top k, divided by all relevant items | 2 of 8 valid carriers shown: 0.25 |
| Meaning matches | Cosine similarity of embeddings, whatever the wording | |
| Variety | Average similarity over chosen pairs. Lower is more varied | |

High precision with low recall means it is right when it answers and leaves a lot out.

    cos(u, v)  = (u · v) / (‖u‖ ‖v‖)
    average    = (1 / |P|) · Σ cos(e_i, e_j)   over the pairs (i, j) in P

Choose the pairs P to match the question. If customers complain that a weekly newsletter repeats itself, compare this issue with the last six, not every issue with every other. Averaging over all pairs hides the near-duplicates. When you do use all pairs, leave out each item's match with itself, which is always 1:

```python
import numpy as np

def mean_pairwise_similarity(E):              # one embedding per row
    E = E / np.linalg.norm(E, axis=1, keepdims=True)
    return (E @ E.T)[np.triu_indices(len(E), k=1)].mean()   # k=1 skips the diagonal
```
