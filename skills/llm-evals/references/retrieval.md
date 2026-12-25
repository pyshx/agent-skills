# Evaluate retrieval and grounded answers

Use this when the system looks something up before it answers. Four stages can fail: building the query, retrieving, reranking, and generating. Each can fail alone, and one stage's failure affects the next.

## The rule that saves the most time

Measure retrieval alone, then generation alone. If the needed passage never reached the model, no prompt edit will help.

| | Answer right | Answer wrong |
|---|---|---|
| **Right passage retrieved** | Working | Fix generation |
| **Passage missing** | Lucky, or answered from training data. Will fail nearby | Fix retrieval first |

The order of work:

1. Build a set of queries with the passages that answer them.
2. Measure coverage and ranking.
3. Judge generation separately for faithfulness and relevance.
4. Sort failures with the table above.
5. Treat chunking as something to test, not a constant.

Context windows of 128,000 tokens and more haven't made this obsolete. Retrieval still gives you sources to cite, lower cost, and focused input. The reverse also holds. Don't retrieve everything: context is limited, irrelevant text lowers quality, and every token costs money.

## Common designs

| Design | What it adds | What to evaluate as well |
|---|---|---|
| Two stages | A broad search, then a reranker that reads query and passage together (a cross-encoder or an LLM). It is accurate and slow, so it sees only the candidates | Coverage in stage one. Precision and order in stage two |
| Hybrid | BM25 and embeddings merged with reciprocal rank fusion. A common production default | Whether each side adds hits |
| Late interaction (ColBERT) | Speed and accuracy between embeddings and a reranker | Storage and latency |
| Agent-driven | The model decides when to search, for what, and whether to rephrase and try again | Timing of searches and quality of queries |

## Build the test queries

Each test case pairs a query with the exact passages that answer it. People make the most reliable ones, at the highest cost.

To scale up, have a model take a fact from a passage and write a question that the fact answers. Save the question, answer, and passage. Use the same chunks your index holds, so you know the target.

Simple generated questions are too easy: they need one passage and repeat its words, so keyword search looks brilliant. Make harder ones:

1. Pick a passage with one clear fact, such as the customs deadline for dairy.
2. Find similar passages, by keyword or embedding, that don't contain it: customs deadlines for meat and for plants.
3. Ask for a question that only the first passage answers, phrased with vocabulary from the others.

Then filter. Rate a small batch yourself for realism, use the ratings as examples for a model that rates the rest, and keep the realistic ones. A 1-to-5 scale is fine for this. Keep pass or fail for judging your system's outputs, because people agree on it better.

Synthetic sets flatter you even after filtering. Questions may be too easy, tied to the passage's wording, answerable from a passage you didn't mark, or limited to copying out facts, with nothing that needs judgment or several passages. Check regularly against real logged queries or ones people wrote. If your synthetic scores look excellent and users complain, add 20 to 30 real queries before you conclude anything.

## Choose the metric

Hit rate@k is the easiest place to start. Then match the metric to the query:

| Situation | Metric | Reading |
|---|---|---|
| Is anything useful there? | **Hit rate@k**, also Success@k: share of queries with a relevant passage in the top k | |
| First stage | **Recall@k**: relevant in the top k / all relevant. The default here | A model can skip noise but can't use what is missing. Favour recall over precision |
| How much is noise? | **Precision@k**: relevant in the top k / k | |
| One fact answers it | **MRR@k**: average of 1 / rank of the first relevant passage, or 0 if there is none | Wrong for questions that need several passages |
| Reranking, or passages of unequal value | **NDCG@k**. The default here | Matters because passages differ in usefulness and context gets cut |
| Answer needs two or more passages (multi-hop) or a synthesis | **Recall@k** or **NDCG@k** | |

Set k by query type: 1 or 2 for a single fact, 5 to 10 for a synthesis.

**NDCG** uses graded relevance, such as 0 for useless, 1 for slightly useful, 2 for relevant, and 3 for exactly right:

    DCG@k  = Σ relᵢ / log₂(i + 1)    for ranks i = 1 to k
    NDCG@k = DCG@k / DCG@k of the best possible order

A passage at rank 2 counts for about 63% of its value, at rank 4 it is divided by 2.32 (43%), and at rank 9 it keeps 30%. A score of 1.0 is the ideal order, and 0.5 is about half of what was achievable.

- To compute precision or recall from grades, set a cut-off first, such as "2 or higher is relevant".
- Read NDCG next to recall. A perfect ordering of mediocre passages can beat a list with the best passage buried in it.

**Order affects the answer.** Liu et al. (2024) placed the answer among 20 documents. Accuracy was best when it came first or last and fell by more than 20 points in the worst case when it sat in the middle. Where a passage lands can matter as much as whether it was found, so put the strongest at the edges.

## Tune the chunks

A chunk is the unit you retrieve. Too small splits an idea. Too large dilutes it and wastes tokens. The effect is large, and the best setting depends on your documents and queries.

Compare:

- fixed size with overlap, for example 256 tokens overlapping by 128;
- splits at headings, paragraphs, or changes of topic;
- chunks with the document title and section heading added before embedding.

For size and overlap, run a grid. Rebuild the index for each combination and score them all on the same queries:

| Size / overlap | Recall@5 | NDCG@5 | |
|---|---|---|---|
| 128 / 0 | 0.71 | 0.60 | |
| 256 / 0 | 0.77 | 0.65 | |
| 256 / 128 | 0.84 | 0.72 | best |
| 512 / 256 | 0.75 | 0.63 | |

These figures are invented to show a common pattern: a middle size wins, overlap helps, and larger chunks lose. Run your own.

## Judge the answer

Perfect retrieval doesn't guarantee a good answer. Ask two separate questions.

**Is it faithful?** Every claim must come from the retrieved text, not from what the model learned in training. It can fail in three ways:

| Failure | Meaning |
|---|---|
| Invention | A claim that isn't in the text |
| Omission | Ignores something relevant in the text |
| Distortion | Misstates what the text says |

Give a judge the retrieved text and the answer, and have it check each claim for support.

**Is it relevant?** An answer can be faithful and beside the point. For narrow queries, code can check that the answer mentions the thing asked about. Open questions need a judge.

Fluent text and word overlap with a reference don't show grounding. Correct answers can hide the problem: the model knew the fact, and it will make something up when it doesn't.

**Debugging trick: swap the context.** Replace the retrieved passages with unrelated ones. If the answer stays the same, the model isn't reading them. Then change the prompt ("use only these documents, and say so if they don't contain the answer") before you touch the retriever. This is a tool for investigating, not a metric to run at scale.
