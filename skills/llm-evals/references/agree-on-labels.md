# Get labels people agree on

Use this when more than one person decides what passes, when labels look inconsistent, or before labels are used to validate a judge. Failure counts, judges, and product decisions all inherit the noise in the labels.

## Choose who decides

**One accountable expert** is often best in small and medium organisations. Disagreements end quickly, and the expert becomes invested in the product. (Shankar and Husain's nickname for the role is "benevolent dictator".) It works when:

- people trust this person and accept the verdict as final;
- the criteria fall within their expertise;
- one person can handle the volume.

What matters is whether the organisation will delegate the authority. Headcount is a weak guide, though small companies find it easier. Pick the person who really knows: a pharmacist for a medicines assistant, a senior dispatcher for freight, a head of support for a help desk, a founder for a founder's product. Two common errors are developers appointing themselves in a team that has a real expert, and choosing a handy manager with no domain authority. A solo developer is the expert by default and has to check assumptions with real users. A senior leader in the role has to judge by user needs, not personal taste.

**Several annotators** are worth the cost when:

- no one person understands the whole domain;
- stakeholders dispute the criteria;
- you must show that the process was rigorous and unbiased.

In a larger organisation, draw them from engineering, product, legal, and support. Some companies go further. Notion has been described as having about 70 engineers who work with evals, plus specialist roles for data and model behaviour.

Even one expert benefits from the written rubric below. Reading traces brings out preferences they couldn't have listed in advance.

## Run the labelling

The goal is that different people, applying the same rubric, reach the same pass or fail.

1. **Pick two or more annotators** with relevant knowledge or a stake in the result. Agree on roles and scope.
2. **Draft one rubric per criterion**: a working definition plus pass and fail examples, taken from your failure notes. Put the effort in here. A vague rubric with no examples frustrates people and ruins the first round.
3. **Choose 20 to 50 shared traces**, representative, with borderline cases included on purpose.
4. **Label separately.** Nobody discusses a trace until everyone has finished. Otherwise you measure how well people follow each other, not how clear the rubric is.
5. **Compute agreement for each criterion.**
6. **Meet about the disagreements**, one criterion at a time.
7. **Edit the rubric.**
8. **Repeat with new traces** until each criterion that matters is good enough.
9. **Publish** the final rubric, the edge cases, the reasons for decisions, and the agreed labels as a gold set.

Annotators can label several criteria in one pass to save time. Never pool the agreement. One combined number hides which rubric is broken.

Use pass or fail until a mature product has a concrete need for a finer ranking. Expect factual criteria to agree better than tone, fit, or appropriateness. One team might see κ of 0.78 on "cites the right tariff" and 0.35 on "sounds like us", and only the second needs work.

## Measure agreement

Raw agreement is matching labels divided by all labels. It misleads because people also agree by luck, and more so as the product improves and most items pass.

| Share of passes, both raters | Agreement expected by chance |
|---|---|
| 50% | 50% |
| 90% | 0.9² + 0.1² = 82% |
| 95% | 0.95² + 0.05² ≈ 90.5% |

So 87% raw agreement on a system that passes 90% of the time is barely better than luck. Use a statistic that corrects for chance:

| Your setup | Statistic |
|---|---|
| Two raters, categories, both labelled everything | Cohen's κ (Cohen, 1960) |
| Three or more raters, categories | Fleiss's κ: average agreement per item against the overall label mix |
| Ordered ratings | Weighted κ. With quadratic weights on a 5-point scale, 1 against 5 costs 16 times as much as 1 against 2. Plain κ treats 4 against 5 as badly as 1 against 5 |
| Missing labels, any number of raters, or any scale (binary, ordinal, interval, ratio) | Krippendorff's α = 1 − observed disagreement / expected disagreement |

### Cohen's κ

    κ = (Po − Pe) / (1 − Pe)

    Po = matching labels / all items
    Pe = P(A passes)·P(B passes) + P(A fails)·P(B fails)

Worked example, 120 invented traces: both pass 84, only A passes 12, only B passes 8, both fail 16.

    Po = (84 + 16) / 120 = 0.833
    A passes 96/120 = 0.800, B passes 92/120 = 0.767
    Pe = 0.800·0.767 + 0.200·0.233 = 0.660
    κ  = (0.833 − 0.660) / (1 − 0.660) = 0.51

83% sounds good. 0.51 says the rubric needs work.

```python
def cohens_kappa(a, b):
    if len(a) != len(b):
        raise ValueError("raters must label the same items")
    if not a:
        return 1.0  # convention: nothing to disagree about
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in set(a) | set(b))
    if pe == 1.0:  # both raters used one identical label throughout
        if po == 1.0:
            return 1.0
        raise ValueError("kappa undefined: chance agreement is 1")
    return (po - pe) / (1 - pe)
```

### Read the number

1 is perfect, 0 is what chance gives, and below 0 means systematic disagreement, for example two people reading the rubric in opposite ways.

| κ | Landis and Koch (1977) label |
|---|---|
| below 0 | Poor |
| 0.00 to 0.20 | Slight |
| 0.21 to 0.40 | Fair |
| 0.41 to 0.60 | Moderate |
| 0.61 to 0.80 | Substantial |
| 0.81 to 1.00 | Almost perfect |

| Purpose | κ to aim for, per criterion |
|---|---|
| Still editing the rubric | About 0.5 |
| Trusting labels in general, or validating a judge | At least 0.6 |
| Training a model, or reporting to a regulator | At least 0.7 |
| Very subjective criteria | About 0.4 can still mean something |

For α the bar is stricter: 0.80 or more is reliable, and 0.67 to 0.80 supports only tentative conclusions.

- **If κ is well under 0.6, stop labelling.** More labels from an unclear rubric are more noise. Read the disagreements and fix the rubric.
- **Human agreement is roughly the ceiling for a judge.** If experts reach 0.65 with each other, don't expect a model to track them much better.
- **Don't use κ to score a judge against gold labels.** κ compares equals. With gold labels, one side is right by definition, so this is a classification problem. Use true positive and true negative rates ([judge-validation.md](judge-validation.md)).

## Hold a useful disagreement meeting

You are fixing the rubric for next time. You aren't deciding who was right last time.

**Prepare**: agreement per criterion, a list of disputed traces with everyone's labels and notes, and a moderator who didn't label.

**For each disputed trace**, spend about five minutes, then park it for follow-up. Let each person explain without interruption. A disagreement is a finding about the rubric, not a contest. Answer three questions:

1. How did each person read it?
2. Which word, phrase, or gap in the rubric let them differ?
3. What text would have made them agree?

Stay on one criterion. Tone and factual accuracy need separate discussions.

**Then repair the rubric:**

| Problem | Repair | Example |
|---|---|---|
| A vague or overloaded word | Define it, and state the line between pass and fail | "Promptly" becomes "in the first two sentences" |
| An unusual case | Add it as a pass or fail example | A reply that gives the price in the wrong currency but labels it correctly: pass |
| Mixed cases that keep coming back | Add a decision rule | One wrong surcharge fails the quote, even if the total is right |
| People agree on half of it | Split the criterion | "Relevant and well framed" becomes two rubrics |
| Real ambiguity | Say so, and add a tiebreaker | If the delay is implied but not stated, pass |

- Disagreement that won't go away means the criterion is badly defined or people want different things. Both are worth knowing. Take it to the project lead or senior expert for a ruling, and write the ruling into the rubric.
- Voting settles one label and tells you nothing about why people differed. A 3-to-2 vote doesn't improve a rubric. Use it only to finish labels once the rubric is stable.
- Record every rubric change with its reason.

## Watch for drift

- **Standards move as people learn.** Shankar et al. (2024) observed reviewers changing their criteria as they saw more output, and called it criteria drift. That isn't a fault. Not knowing about it is.
- **One person can label the same trace differently on another day.**
- **Over hundreds of traces, people get stricter or more lenient** through fatigue, new context, or habit.
- **Check for it.** Keep an anchor set of 10 to 15 traces labelled early. Relabel it now and then, compare, and recalibrate if it has moved.
- **Don't let annotators consult the same model.** Their agreement rises because the model agrees with itself.

## Keep the gold set

Store the gold labels, rubrics, and decision log even after automated checks take over. You will need them to validate judges, fine-tune models, answer auditors, and understand old decisions when the rubric changes again. They are what connects human judgment to automated measurement. You are done when a new annotator can apply the rubric without help.
