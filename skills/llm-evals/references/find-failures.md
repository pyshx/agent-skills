# Find out how it fails

Use this when you don't yet have a list of your system's own failure types, or the list is old. You will read traces, take notes, group the notes, and count.

The result is a failure taxonomy: a list of named failure types with definitions, examples, and first counts. Everything later depends on it: which checks you build, which fixes you try, and the words the team uses.

There are several good ways to do this and many bad ones. The method below adapts grounded theory from social science (Glaser and Strauss; Strauss and Corbin), in which categories come from the data.

## 1. Collect traces

Start with about 100. The real signal to stop is that new traces no longer show new kinds of failure, which researchers call saturation. A simple app gets there fast. An agent with many tools needs more.

**Use production traffic if you have any.** Unrepresentative data is the most common mistake here: you find nothing serious, or problems no user has.

- Cover features and input types. With a small set, sample at random. With a large one, group by keyword or embedding and sample from each group.
- Alongside the general sample, add traces where someone probably had a bad time:
  - a thumbs-down;
  - the same request reworded again and again;
  - a session that ends with the user going elsewhere, such as phoning the office.
- Ask domain experts which requests are hard. They often know before the data shows it.

**Keep the whole record**: every model message or step, every tool call, every tool input and output, and the final response. An observability tool, logs, a JSON file, or a spreadsheet with a row per trace will do.

One trace is one of many possible runs. When a failure looks intermittent, run the same input several times and estimate how often it happens.

### No production traffic yet

Make inputs, run the application on them end to end, and read what comes out. Don't ask a model for "50 freight questions". You get the same few, reworded, and the gaps stay hidden. Vary the inputs on purpose:

1. **Choose dimensions**: ways in which requests differ and where failure is likely. Get them from product managers, user feedback, your own use, or a few recruited testers. Three quite different ones are enough to start. Add more later.

   | Dimension | Example values |
   |---|---|
   | Task | New quote, change a booking, track a parcel, dispute a fee |
   | Shipper | First-time sender, export clerk, warehouse manager |
   | Situation | Clear, underspecified, out of scope |

2. **Write about 20 combinations by hand**, one value from each dimension: *(change a booking, export clerk, underspecified)*. This builds your own feel for the domain. If you get stuck, ask an expert or look at real requests. An alternative is 10 to 20 carefully written cases that you enrich over time.
3. **Scale up with a model in two separate prompts.** The first produces new, distinct combinations. The second turns one combination into one realistic message.
4. **Throw out weak ones.** Delete and regenerate anything stilted or off target. Aim for about 100 good, varied inputs.
5. **Predict before you run.** Write down what you expect to happen and to break. The surprises show your hidden assumptions.

## 2. Read and take free notes

This step is called open coding: labelling what you see with no preset categories.

Read each trace from start to end as the user. Did they get what they needed, and was it a decent experience? Don't score single steps. A sensible step can still lead to a wrong result, and the cause often sits well before the symptom.

| Trace | What happened | First thing that went wrong | Acceptable? |
|---|---|---|---|
| q-014 | Asked for refrigerated transport, got standard rates | dropped the refrigeration requirement when searching rates | no |
| q-022 | Tracking lookup timed out, reply says "in transit" | ignored a tool error and made up a status | no |
| q-031 | "Just the cheapest price please", got nine paragraphs | long answer to a request for one number | no |
| q-037 | Pickup booked for Tuesday without asking | booked before the user confirmed | no |
| q-040 | Quote for Newcastle, Australia; user meant the UK | guessed between two places with one name | no |

- **Note the first failure in the trace.** One early error causes many later ones, and fixing it often clears them. Listing every symptom slows you down. With practice you can note them all.
- **Write a short, plain, lowercase note** that a colleague can understand without opening the trace.
- **Notice, don't explain.** Leave causes, fixes, and grouping for later.
- **Judge acceptable or not.** The binary choice makes you decide, even on borderline cases. A 1-to-5 (Likert) scale without a detailed rubric adds noise and disagreement at this stage.
- **If you can feel a problem but can't name it**, borrow a known failure type as a lens for a moment: unsupported claims, a bad join in a query, a conflict with policy. Don't force traces to fit.
- **People do this step.** A model can't supply the judgment or taste.
- **Domain experts take part.** Annotators with no context produce shallow or wrong labels. If the tool puts experts off, build a simpler one ([review-and-sampling.md](review-and-sampling.md)).

**When to stop.** You have at least 20 traces with problems, and new kinds have stopped appearing. If you have read 70 and the last 25 all fit types you already have, you are probably done. Expect two or three rounds of reading and relabelling. Stop too soon and you miss types. Go on long after and you waste time.

## 3. Group the notes into failure types

This is axial coding: merging free notes into a set of distinct, recurring types.

- Work upward from the notes. Don't start from textbook labels ("hallucination", "verbosity") or the metrics a vendor ships. They skip what is particular to your product.
- Split by cause and fix, not by resemblance. Inventing a carrier's transit time and claiming a booking that was never made are both fabrications. One needs better grounding and the other needs a check on the tool result.
- Give each type a short title, a one-line definition, and a few example traces.

A model can help here, after people have taken the notes. Give it the raw notes and traces, ask for titled groups with one-line definitions, and tell it not to add failures that aren't in the notes. Then rename, merge duplicates, and split mixed groups yourself. Never ask a model to propose the list from nothing. You get generic categories, and can spend months building checks for the wrong things.

## 4. Label and count

You need the annotated traces and the list of types. Go back over the traces and mark each type 1 (present) or 0 (absent). If a model does the marking, check its work and sharpen definitions that confused it.

    prevalence of a type = traces showing it / all traces read

With 40 traces, and 6 that dropped a stated requirement, the prevalence is 15%. That describes this sample. It isn't a target or a benchmark for anyone else. Use a pivot table or a few lines of pandas, and slice by dimension to choose what to fix first.

**First-failure notes undercount late problems.** To judge a fix for a type that shows up near the end of a trace, go back and mark every instance of that type, not every type.

You should end up with annotated traces, a list of types, and first counts.

## 5. Keep the list alive

- Merge, split, and redefine as edge cases turn up. If you freeze the list early, your checks settle around an incomplete picture.
- Repeat with fresh traces after a fix, after growth, or when people use the product in a new way. The value is in the current system. Re-reading an old dataset adds little.
- Test each refinement on the cases that prompted it and on held-out ones.

Next: fix anything the prompt never asked for, then build checks for what remains ([automated-checks.md](automated-checks.md)).
