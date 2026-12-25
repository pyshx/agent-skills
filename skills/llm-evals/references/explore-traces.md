# Explore a large set of traces

Use this when you have more traces than you can read and want to know where to look. The approach is Tukey's exploratory data analysis: plot, group, filter, and read, to form ideas. Confirming an idea with a model and a significance test comes afterwards and is a separate job.

**A chart, a cluster, or a correlation is a reason to open traces. It is never the finding.**

Work in a loop: form a rough idea, pick a slice, read it, then sharpen the idea or drop it. You will drop most of them.

## Look at the numbers

- For each trace, compute turns, latency, tool calls, tokens in and out, sentiment, customer segment, and time of day.
- Plot each one as a histogram or box plot. See whether it has one peak, two, or a long tail. Two peaks usually mean two populations, so split them and look at each.
- Cross-tabulate context against outcome: complaints by segment, version, hour, or session length.
- Check correlations between measures, such as tool calls with latency or with complaints.

**Outliers.** Use one of:

| Rule | Flags | Good for |
|---|---|---|
| Interquartile range | Below Q1 − 1.5·IQR or above Q3 + 1.5·IQR, where IQR = Q3 − Q1 | Skewed measures, which most of these are |
| Percentile | The top and bottom 1% | A fixed reading budget |

## Read in slices

Filter to something interesting (complaints, more than five turns, one tool) and read 20 in a row. You will see repetition that you'd miss reading one now and then.

Always read a random sample as well. Clusters, outliers, and search hits are all unusual by design, and they skew your picture.

## Cluster

- **Cluster the outputs, not only the inputs.** Inputs usually sort into topics you knew about. Outputs can show a habit, such as a large group of replies that all open by restating the question.
- **Don't trust the label.** A cluster that a tool calls "impatient customers" may turn out to be people whose tracking number was rejected.
- **A useless clustering tells you something**: the embedding doesn't capture the difference you care about, or that difference isn't the main one in the data.
- **If you cluster on features a model extracted**, check them on a small hand-labelled set first. Below 90% accuracy, use rules or label by hand.

**Before a cluster becomes a failure type:**

1. Read 20 of its traces.
2. Write a criterion you can test.
3. Check that it holds for 70 to 80% of the cluster. If not, the cluster is a mixture: split it or look again.

## Go from one bad trace to all of them

Search by meaning expands one or two known failures to the whole population, so you can see how common they are and who is affected. Start from the bad trace and take its nearest neighbours, or write a sentence that describes the failure and search with that.

Being about the same subject isn't failing in the same way. Two traces can be neighbours because both mention pallets. Measure the search's precision and recall on a small labelled set. If they are poor, change the threshold or the embedding model. If the failure doesn't show in the raw text at all, have a model extract a yes-or-no feature or a one-line summary for each trace, and embed that.

## Use a coding assistant well

Give it a folder with the traces as JSON or JSONL, a short description of the application and fields, and the relevant code.

- Early on, ask for many charts at once and look at the few that are interesting. Most won't be.
- Let it search the files directly while they fit in its context, typically up to a few thousand short traces. For tens of thousands, or long traces, build an index or use embeddings.
- Let it find, count, plot, and summarise. Don't let it decide why. Ask for a cause and you get a confident, plausible story, which isn't evidence.

## Test the cause

**Look for a third factor.** Traces with many tool calls may fail more only because hard requests need more calls. Split by the likely confounders (difficulty, segment, time of day) and see whether the pattern holds inside each group.

**Then change one thing**: one prompt line, tool, or parameter. Compare the failure rate on the golden set before and after. Until you do that, every cause is a guess.
