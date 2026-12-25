# Build a system you can evaluate

Use this when you write the first prompt, add a tool, or give a model more freedom. Each part you add brings its own failures, so design each one to be checked by itself.

## Add complexity one part at a time

Start with one model call. Add conversation, retrieval, tools, or a loop only when needed, and evaluate the failures each addition brings.

Decide early how much the model controls, from the task and the cost of a mistake. A fixed sequence of steps has a small set of outcomes. A model that chooses its next action and when to stop has a far larger one, and all of it has to be evaluated.

## Leave exact work to ordinary software

- Arithmetic: code totals the surcharges.
- Lookups with an official answer: query the system of record.
- Reformatting and normalising dates, units, and phone numbers: a library does it.

## Write the prompt in sections

| Section | Contents |
|---|---|
| Role | Who the model is acting as, to anchor the domain |
| Goal | The task and what counts as success |
| Rules | What it must do and must not do |
| Context | The source material it needs. Without it, the model guesses |
| Reasoning | A request for brief reasoning, where a hard task benefits. Models trained to reason don't need "think step by step", and forcing it can hurt. Add it only with evidence |
| Output format | The exact structure that the next program or person consumes |
| Examples | A few short input and output pairs that show format, style, and detail |
| Delimiters | Headings, tags, or fences that keep instructions, data, and examples apart |

Say what to do when a request is ambiguous: ask a clarifying question, or infer within limits you set. If you leave it open, you can't tell a bug from a choice.

Treat the prompt as code:

- Use a template with slots filled at run time, kept in its own file or config and in version control.
- Change the section that owns the behaviour. Don't stack notes at the end.
- Tag or hash each version. On every trace, record the prompt version, model version, and enough of the input's identity to find it again, within your data policy. Then you can tell a prompt change from a model change or a shift in traffic.
- Pin the exact model version, and treat an upgrade as a change to measure.

## Make runs repeatable

Set the temperature to zero to reduce variation when you evaluate. If you don't, or if the model doesn't support it, sample each case several times and report a confidence interval. Even at zero, don't assume identical output.

## Conversations

- Messages carry a role and content. `system` holds lasting behaviour, `user` the request, `assistant` the model's earlier replies, and `tool` the results of calls. A single call needs a user message and, optionally, a system message.
- For several turns, send the history, whole or carefully selected, with user and assistant messages alternating. When a conversation goes strange, check the order and assignment of roles first.
- Test your choices: how much history you keep, what happens near the context limit, and whether answers stay consistent across turns. See [conversations.md](conversations.md).

## Retrieval

Retrieval-augmented generation finds relevant items in a corpus and puts them in the prompt next to the query. The result depends on two things you must judge separately: what was found, and how it was used.

| Method | Strength | Weakness |
|---|---|---|
| Keyword ranking such as BM25 | Fast, and you can see why something matched. Good when vocabulary is stable | Misses paraphrases |
| Embeddings, compared by cosine similarity (−1 to +1, for nonzero vectors) | Finds the same meaning in different words | Harder to explain, and can miss exact codes |
| Hybrid, for example merged by reciprocal rank fusion | Catches both | More parts to run and tune |

Start with keywords as a baseline you can read. Move to embeddings or a hybrid when it misses evidence you know exists. For a real corpus use a production index, not the in-memory loop from the prototype. See [retrieval.md](retrieval.md).

## Tools

A tool is a function or endpoint you describe to the model. The model asks for a call, and your runtime executes it and returns the result. Describe each tool with:

- a clear function name;
- one short, exact sentence on what it does;
- a JSON schema with types and required fields;
- input assumptions and edge cases, such as "weight in kilograms" or "postcode format depends on the country".

In the prompt, list the tools, when to use each, and how its result should appear in the answer. Before you ask the model to go on, append both its call and the matching result to the messages.

Validate every model-produced argument at the tool's edge. Before a tool may change data or act outside your system, review the security consequences. You can offer retrieval as a tool that returns documents. Keep its own quality checks if you do.

**Model Context Protocol (MCP).** Servers describe their tools, arguments, and authentication, and clients discover and call them.

- Definitions can change under you. Re-run compatibility checks when a server adds, removes, or edits a tool.
- Check that the model can use only what its task allows. If a server offers forty tools and the quoting agent needs two, assert that every call is to one of the two.

## Loops and groups of agents

In a loop, the model looks at the state, picks an action, sees what happened, and decides whether to act again or finish.

- Set a hard limit on steps. Pick it from the task. A small assistant might get eight.
- Add timeouts too. A step limit doesn't stop one step from hanging.
- ReAct (Yao et al., 2023) alternates choosing, acting, and observing. Current tool-calling APIs give you that structure without a special prompt. If you do write the loop in the prompt, define the permitted actions, how to stop, how each observation informs the next step, and a final-answer format that can't be confused with an action.
- With several agents, evaluate each alone, then the information passed between them, then whether the whole makes sense to the user.
