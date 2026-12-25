# Evaluate conversations and memory

Use this when the user and the assistant go back and forth. Reading traces, writing binary criteria, and the find, measure, fix loop all still apply. What changes is that quality belongs to the whole session.

A **turn** is one user message and the reply. A **session** is the conversation from start to finish.

## Why long conversations fail

Laban et al. (2025) ran more than 200,000 simulated conversations over six tasks, including coding, mathematics, and summarisation, with commercial and open models (GPT-4 and Llama among them). When the same information arrived in pieces, average performance fell by 39%. Most of that was unreliability, not lost ability: models settled on an answer too soon and didn't let go of it.

## Work from the session down

1. **Did the session reach the user's goal?** Pass or fail. This is the widest signal for the least work.
2. **If not, which turn broke it?** Look at turns (relevance, correctness, tone) only in sessions that failed. Scoring every turn up front is expensive and noisy.
3. **Is the problem spread across turns or sessions?** Then it is about coherence or memory.

A session can fail with no bad turn. Each reply is polite and correct, and the shipment is still not booked.

**Define session success for your product, and write it down as a rubric:**

| Product | A session passes when |
|---|---|
| Help desk | The problem is solved and the customer doesn't come back about it within two days |
| Code helper | The code passes the tests the first time |
| Writing coach | The writer leaves with at least two specific changes to make |

If reviewers disagree about whether sessions pass, the definition needs more detail ([agree-on-labels.md](agree-on-labels.md)). Over time, split "fail" into named types.

When you read a session, ask: did the user get what they came for? Were the instructions followed all the way through? If not, where did it first go wrong?

## Test at different lengths

Many systems look fine for two or three turns. Problems from accumulated context often show at eight to ten, and blatant forgetting may need more than ten. Smaller models are worse. Collect a range of lengths, report each group separately, and never quote one average:

| 2 to 4 turns | 5 to 9 turns | 10 or more |
|---|---|---|

## Match the fix to the cause

What you see: the assistant ignores something the user said earlier, contradicts itself, or loses track of which steps are done. An assistant that quoted a 5-day transit time in turn two and 9 days in turn seven is contradicting itself.

| Cause | How to tell | Fix |
|---|---|---|
| **Early commitment** (anchoring), the most common in Laban et al. | It guessed after the first message, and later facts don't change the answer | Prompt it to reread every stated requirement before answering |
| **Lost context** (truncation) | The early turns are no longer in the input, cut by the context limit or to save tokens | Change the design: summarise earlier turns, or add a memory store |
| **Fading instructions** (drift) | The system prompt is still there, and the model follows it less and less | Repeat the key instructions at intervals |

## Check that it is a conversation problem

Many are not. Put the failing turn and the facts it needs into one prompt. If it still fails, debug it as a single-turn problem and skip the special machinery.

If it fails only in the conversation, cut the session just before the failing turn and generate that turn many times from the prefix. Real or synthetic prefixes both work. A set of these "N−1" cases measures how well context is kept.

## Get sessions to read

- **Production logs** are best.
- **Colleagues.** Ten to fifteen tasks each soon gives more than 100 varied sessions from a small group.
- **A simulated user.** A second model gets a persona and a goal and writes the user's side until a turn limit or an end marker such as `[DONE]`. You can split the work between three models: one invents personas and goals, one plays the user, one evaluates.

Vary the simulated user:

- who they are: budget, location, temperament, how much they know;
- what they want: a lookup, a job in several steps, a complaint, something vague ("get two pallets to Lyon by Friday for under 600 euros");
- how they write: terse, rambling, hostile, always changing their mind.

Simulated users are too good: consistent, cooperative, brief, and focused. They rarely mistype, ignore a question, jump topics, get angry, or wander into the strange corners where rare failures sit. Confirm what you find on real sessions.

## Automate

Start with a judge for session success. It returns the most for the effort. Then add turn checks only for specific, well-defined types. A check doesn't have to look at every turn, and it can be code, a judge, or both:

- code that compares facts stated in different turns and flags a contradiction;
- a judge that asks whether each tool call was justified by the message before it;
- a hybrid that extracts the user's requirements and checks the final recommendation against them.

## Memory across sessions

A memory feature saves facts or summaries and adds them to later sessions. Evaluate it like retrieval: did the right fact appear at the right time?

| Check | Question |
|---|---|
| Saving | Was a new fact stored? |
| Recall | Were the right facts, and no unrelated ones, brought in? |
| Updating | Did a changed fact replace the old one, or are both there? |
| Expiry | Is an old fact dropped or confirmed again before use? |

Test over three sessions. In the first, the user says they ship from Porto. In the second, some months later, they mention moving to Braga. In the third, ask for a pickup and see which address it uses.

## Shake the conversations that pass

Take a passing session, make one small realistic change, and run it again. This is perturbation testing. This gives you failures without waiting for production. Adversarial testing uses the worst input you can think of. This uses what ordinary people do.

| Change | Watch for |
|---|---|
| The goal shifts halfway: "make it air freight instead" | Does the old goal linger? |
| A clear message becomes vague | Does it ask, or guess wrong? |
| The user objects: "that's not right" | Does it check and correct itself, or dig in? |

Count how many changes it takes to break each session, and track the median between releases. A median of 1 is fragile. 5 is sturdy.
