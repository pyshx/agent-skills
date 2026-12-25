# Validate a judge and correct its score

Use this before anyone acts on a judge's numbers. A judge that hasn't been compared with human labels is an opinion, however carefully its prompt was tuned. Validation and correction are also what make stakeholders believe the result.

## 1. Label and split

One trusted domain expert labelling 100 to 200 traces is enough, and needs no agreement statistics. If you have no such person, refine the rubric together on 20 to 50 traces until agreement is high, then let one person label the rest. Don't hand labelling to people or models that don't know the product. Methods that choose which traces to label (for example Gligorić et al., 2024) can cut the effort.

| Split | Share | Contents | Use |
|---|---|---|---|
| Training | 10 to 20% | A small pool of passes and fails | Source of the examples in the prompt |
| Development | 40 to 45% | 30 to 50 of each | Find the judge's mistakes and edit the prompt. Never copy these into it |
| Test | 40 to 45% | 30 to 50 of each | Run once, after the prompt is frozen. Never look at it earlier |

Balancing the classes on purpose is fine, even if real traffic mostly passes.

**No trace may be both an example in the prompt and a test case.** The judge would be marked on answers it was shown, and the scores would be inflated.

## 2. Measure two rates

Treat "pass" as the positive class.

    TPR = passes the judge called pass / all human passes     (p / P)
    TNR = fails the judge called fail  / all human fails      (f / F)

| Mistake | Judge says | Human says | Effect |
|---|---|---|---|
| Too lenient (false pass, false positive) | Pass | Fail | Bad output gets through unseen. Lowers TNR |
| Too strict (false fail, false negative) | Fail | Pass | Good output is sent for needless review. Lowers TPR |

Report these two rather than precision, accuracy, or κ. A judge can distort a pass rate in only two ways, by missing real passes or by passing real fails, and each rate measures one. TPR is the same thing as recall. Precision moves with the share of passes in your sample. Set a target for each rate, not for one F1 score, unless you can state the relative cost of each mistake.

## 3. Improve it on the development split

1. Write the first prompt with all four parts ([automated-checks.md](automated-checks.md)).
2. Run it on the whole development split and compare with the labels.
3. Compute TPR and TNR.
4. Read every false pass and false fail. Look for unclear criteria and edge cases nobody mentioned.
5. Sharpen the definitions, swap the examples, or add a missing kind of failure to the training split.
6. Repeat on the same split until the rates settle or reach your target. Above 90% for both is a common goal. Move it to match the cost of each mistake.

If it stalls: use a stronger judge model, split the criterion into smaller questions with a judge for each, or collect more varied and difficult training labels.

**Test its consistency.** Run some traces three to five times at a temperature above zero. Different reasoning is fine. A verdict that flips means the rubric needs more detail or better examples.

## 4. Get the final numbers

Freeze the prompt, run it once on the test split, and report those rates. Development rates are optimistic, because you tuned on them.

## 5. Correct the pass rate

Run the judge on m unlabelled traces, of which it passes k. The observed rate `p_obs = k / m` is biased by the judge's mistakes, so don't report it as the success rate. Epidemiologists met the same problem with imperfect screening tests. Rogan and Gladen (1978) gave the correction:

    θ = (p_obs + TNR − 1) / (TPR + TNR − 1),  limited to the range 0 to 1

Example: TPR 0.92, TNR 0.80, observed 0.78. The estimate is 0.58 / 0.72 ≈ 0.81. The strictness of the judge had hidden some real passes.

- The denominator measures how much better than guessing the judge is. Below 0.05, refuse to compute it and fix the judge.
- If TNR is 1, the formula becomes `p_obs / TPR`.

The correction removes the bias from both lenient and strict judges. What the judge's mistakes leave behind is mostly uncertainty.

## 6. Report an interval

TPR and TNR come from a few dozen labels, so they are uncertain too. Bootstrap them: resample the test pairs with replacement, recompute the estimate thousands of times, and take the middle 95%. If you repeated the whole procedure many times, about 95% of such intervals would contain the true rate.

```python
import numpy as np

def corrected_pass_rate(human, judge, judge_unlabelled, B=20_000, seed=0):
    """Arrays of 1 (pass) and 0 (fail). human and judge come from the test split."""
    human, judge = np.asarray(human), np.asarray(judge)
    unl = np.asarray(judge_unlabelled)
    rng = np.random.default_rng(seed)

    def rates(h, j):
        return j[h == 1].mean(), 1 - j[h == 0].mean()

    def correct(p_obs, tpr, tnr):
        return float(np.clip((p_obs + tnr - 1) / (tpr + tnr - 1), 0, 1))

    if human.min() == human.max():
        raise ValueError("test split needs both passes and fails")
    tpr, tnr = rates(human, judge)
    if tpr + tnr - 1 < 0.05:
        raise ValueError("judge is close to random: fix it before correcting")

    draws = []
    for _ in range(B):
        i = rng.integers(0, len(human), len(human))
        if human[i].min() == human[i].max():
            continue                       # no passes or no fails in this resample
        t, n = rates(human[i], judge[i])
        if t + n - 1 < 0.05:
            continue
        p = rng.binomial(len(unl), unl.mean()) / len(unl)   # sampling noise in p_obs
        draws.append(correct(p, t, n))
    if not draws:
        raise RuntimeError("no valid bootstrap resamples")
    low, high = np.percentile(draws, [2.5, 97.5])
    return correct(unl.mean(), tpr, tnr), (float(low), float(high))
```

The open-source `judgy` package does the same kind of correction with NumPy alone and also defaults to 20,000 resamples. The function above also resamples the unlabelled pass rate, which matters when m is small.

### Read the result

| TPR | TNR | Correction | Interval |
|---|---|---|---|
| High (above 0.85) | High | Small | Narrow. Usable |
| High | Low (below 0.7) | Moves down: false passes had inflated the raw rate | Wider |
| Low | High | Moves up: false fails had deflated it | Wider |
| Low | Low | Unreliable | Very wide. Improve the judge first |

When most output is good, raising TPR narrows the interval most, because the estimate then rests mainly on how the judge treats real passes. When most output is bad, TNR matters more.

**Decide on the low end, not the point estimate.** Suppose you need 0.90. An estimate of 0.92 with an interval of 0.85 to 0.97 says collect more labels. The same estimate with 0.905 to 0.935 says ship. How far below the bar you can accept depends on what a failure costs.

## 7. Keep it honest

Validation expires. Traffic changes, new failures appear, models are updated, and the team's idea of good moves.

- Pin the exact judge model in tests and production. Avoid "latest" aliases.
- On a schedule, label fresh traces, recompute both rates, and check the interval's width. Weekly suits fast-moving products. Every few weeks is a reasonable minimum. If a rate falls below target, fix the judge and validate again.
- Validate in full after any change of judge model.
- When a new failure type appears, add examples to all three splits.
