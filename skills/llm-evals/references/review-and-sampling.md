# Set up human review

Use this to decide which traces people read and to build the screen they read them on. People must keep reviewing a sample, however good the automation is. That is how you find what the checks can't see, and how you keep judges in line with changing standards.

## Choose what to review

| Sample | How | Strength | Blind spot | Starting share |
|---|---|---|---|---|
| **Flagged** | A guardrail fired, or a user complained | Most of them are real problems | Finds only what you already detect | 50% |
| **Uncertain** | Checks disagree or waver | Borderline cases, where a label teaches most. It adapts active learning, which uses one model's doubt, to disagreement between evaluators | Failures that every check misses the same way | 30% |
| **Random** | Uniform draw from production | The only unbiased estimate of overall quality | Rare failures | 20% |

Adjust to the failure rate you know about. Under about 5%, move weight to random and uncertain. Over about 20%, move it to flagged. **Never cut the random share to zero.** Without it, you see only trouble and think the system is worse than it is, and you never meet the failures nobody thought to detect.

Signs of uncertainty:

- it passes some criteria and fails others;
- a judge changes its verdict between runs at a temperature above zero;
- two kinds of evaluator disagree, such as a code check and a judge.

Judges with similar prompts tend to be wrong together, so their agreement means little. Put at least one rule-based check in the pool.

**Read enough.** A glance at five traces after a change won't show subtle problems, which take dozens or hundreds. Some failures happen in under 1% of sessions and still matter a great deal, such as sending one customer's invoice to another. In every session, include random traces that passed every check.

**Group them.** Cluster by metadata (customer type, feature) and by meaning (embeddings with k-means, on inputs or on outputs). Patterns appear that no single trace shows.

## Build the review screen

Spreadsheets fail for complex traces. The reviewer has to parse the JSON, remember the user's requirements, and check the output against both, all in their head. As a rough picture, a trace with a few tool calls and a long reply might take minutes in a row of cells and half a minute on a good screen.

**Start with what you have.** If you already use a tool that shows traces (Langfuse, LangSmith, Braintrust, Phoenix, Helicone, Weave), spend a week in it and note each annoyance. That list is your specification. Once review is routine, don't underrate a custom screen. Views made for your domain, shortcuts, and prompt diffs in place make reviewers faster and more consistent than a generic tool does. If nobody opens it, it is still too much trouble to use.

### Build in this order

1. **Keyboard shortcuts**, before anything else. Next, pass, fail, and defer alone can double the pace, and a fuller set gives two to three times.
2. **Failure tags** as checkboxes, taken from your list of types.
3. **Clusters**, so that similar traces are read together.

### What the screen needs

- **The whole trace**: input, output, tool calls, retrieved text, reasoning. Collapse the minor parts and let a click open them.
- **A clear hierarchy.** Use layout, colour, and spacing so the final output stands out, and highlight what reviewers check: prices, dates, places.
- **One decision at a time.** Show pass, fail, and defer. Show the detailed tags after "fail".
- **A quick overall verdict and a free-text note** for the reasoning and for failures that have no tag yet.
- **Marking in place**: highlight the wrong sentence, or tag the turn that went wrong.
- **Ready-made comments** ("missing surcharge", "too formal") that change with the chosen tag.
- **A visible defer button**, so guesses stay out of the data.
- **Context**: trace ID, customer segment, agent version, automated scores. That is how someone spots that only the new version does this.
- **Filters and search**: version, segment, channel, failure tag, keywords, and search by meaning.
- **Progress by group**, so reviewers know what is left.
- **Actions on many traces at once** for repeated problems. Use them with care.
- **For agents, how it ran**: number, choice, and order of tool calls; how many passages were retrieved, which were used, and at what rank; tokens and cost; time per step. A correct answer that cost ten times too much because of a loop looks fine without these.
- **One click** to add the trace to the golden set or open a filled-in bug report.

A trace can have several tags, so counts by tag can add up to more than the number of traces. Say so on the screen.

### Check it against usability basics

Eight of Nielsen's (1994) heuristics, applied to review:

| Heuristic | Here |
|---|---|
| Visibility of system status | Which trace is open, how many remain, whether the label was saved |
| Match with the real world | The rubric's own words on the buttons |
| User control and freedom | Back, undo, defer. Notes stay editable |
| Consistency and standards | The same layout, terms, and behaviour for every trace |
| Error prevention | Pass and fail look and sit apart. Fail asks for a reason |
| Recognition rather than recall | Failure types and their definitions are on screen |
| Flexibility and efficiency | Shortcuts for regulars, and obvious buttons for newcomers |
| Minimalist design | Input and output dominate. Everything else recedes |

### Let people change their minds

Reviewers learn as they go, and their first twenty labels may not match their last twenty. The EvalGen study (Shankar et al., 2024) documented this. A screen that locks old labels builds the inconsistency into your data. Allow edits, new failure types halfway through, and changes to the rubric.

## Make it routine

- A daily or weekly job draws the sample and notifies reviewers where they already work.
- Safety violations, broken tools, and large regressions alert someone on call at once.
- A dashboard shows the top failure types and where reviewers and judges disagree.
- Results go to two places: failed traces into the golden set, and overturned passes into recalibrating the judge.

Let findings lead straight to a change. DocWrangler (Shankar et al., 2025), a research tool for document processing, shows the source, output, and prompt together, takes light notes, and proposes prompt edits as a diff.
