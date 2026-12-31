# agent-skills

Agent Skills I use for everyday development. Each skill is a directory with a `SKILL.md`, so it works with Claude Code, Codex, and any agent that reads the Agent Skills format. They can also be installed as one Claude Code plugin.

## Skills

| Skill | What it does |
|---|---|
| `verification-record` | Before work is reported done or a PR opens, write a record of each check run (with evidence), each check not run (with the reason and what would make it possible), and the remaining risk. A bundled script lints the record, and another lists the checks that keep going unrun across records |
| `delegated-work` | Own a delegated task from a rough request to verified delivery: ask the decision-changing questions early, keep working on what does not depend on the answers, and surface only the decisions that need the requester |
| `stacked-prs` | Split a large change into stacked PRs, cascade merges down the stack after a base PR is squash-merged, and keep a verification record for each layer |
| `eval-review` | Turn local CSV, JSON, or JSONL evaluation results into one offline HTML page: compare models, decide which candidates can ship, share an experiment result, label items by hand, or triage feedback |
| `session-retrospective` | Run a Keep / Problem / Try retrospective at the end of a session, flag problems that recur across past retrospectives and verification records, and turn each into a mechanism, memory, doc, or skill |
| `shared-doc-writing` | Write documents meant to get a reaction (proposals, design docs, PR descriptions, READMEs, specs): decide the reader, lead with the conclusion, separate verified facts from assumptions. Includes rules for Japanese prose |
| `explain-diff-html` | When a unit of code change is finished, produce a self-contained interactive HTML page that explains it |
| `explain-diff-notion` | Explain a code change as a Notion page to share with a team. Needs the Notion MCP tools |
| `notion-writing` | Write a Notion page for other people: prose first, native charts for amounts, and small interactive HTML blocks beside the text they explain. Needs the Notion MCP tools |
| `mathland` | On request, build an interactive tool (stepper, trace viewer, time scrubber, command center) driven by real system state, so you understand a system by driving it. The idea is Seymour Papert's "Mathland", as applied to code by Geoffrey Litt in "Understanding is the new bottleneck" |
| `web-research` | Look up external facts (library usage, versions, config keys, pricing, news) instead of answering from memory, and cite sources |
| `open-in-editor` | Open a file from the current Git worktree in VS Code or Cursor, in that worktree's window |
| `session-cleanup` | Claude Code desktop app only: classify unarchived sessions, archive finished ones, and report the rest (Japanese) |
| `no-slop` | Catch design-level slop that line-level cleanup misses: code a dependency or the repo already provides, error handling that hides failures or fails open, wrong-era idioms, leftover scaffolding, placeholder helpers. A bundled script scans the lines a branch adds |
| `secure-change` | Security rules for changes that touch reach, identity, permissions, secrets, data, untrusted input, the supply chain, or detection: secure defaults, handling findings, and the security rows for plans, verification, review, and rollout |
| `research-depth` | Do research like a good PhD student: pick one idea and push it past the edge of what is known instead of spreading effort across shallow directions |
| `arch-diagram` | Draw architecture and system diagrams for slides or posts with diagkit: declare the grid layout and wiring in YAML and the generator enforces the visual rules (one stroke width, colors from a style's tokens, orthogonal wires). Five styles (openai, slide, tailscale, claude, modal), swappable with `--style`, each with a light and a dark theme (`--theme dark`); PNG and PDF export through marp-cli |
| `llm-evals` | Measure and improve the quality of LLM products: find failures by reading traces, agree on labels, build code checks and validated LLM judges, test retrieval, agents, and conversations, and run evals in CI and production |
| `observability-practice` | Make production software explainable: design wide events and traces, investigate incidents, set SLOs and burn-rate alerts, control telemetry cost, choose storage and vendors, and observe LLM systems |

## Install

Install every skill for Claude Code, Codex, and Pi with [`npx skills`](https://github.com/vercel-labs/skills):

```
npx skills add pyshx/agent-skills -g -a claude-code -a codex -a pi -s '*' -y
```

Run the same command again to update. It also adds new skills. Set `DISABLE_TELEMETRY=1` to turn off the tool's usage data.

To choose skills:

```
npx skills add pyshx/agent-skills --list
npx skills add pyshx/agent-skills --skill verification-record
```

### As a Claude Code plugin

The plugin has the same skills, invoked as `pyshx:<skill-name>`. Use the plugin or `npx skills`, not both, or each skill appears twice.

```
/plugin marketplace add pyshx/agent-skills
/plugin install pyshx@pyshx-agent-skills
```

## Skills I use from elsewhere

These are not mine, so they are not in this repository. Install them from their sources.

| Skill | Source | License |
|---|---|---|
| `anatomy` | [wheresryan22/anatomy](https://github.com/wheresryan22/anatomy) | MIT |
| `neuro-symbolic-reasoning` | [sundial-org/skills](https://github.com/sundial-org/skills) | none stated |
| `sol` | Ships with [solstone](https://github.com/solpbc/solstone) | AGPL-3.0 |
| pstack | [pyshx/pstack-claude](https://github.com/pyshx/pstack-claude) | MIT |

## Development

- Skills live in `skills/<name>/`. Eval suites live in `evals/<name>/`, so installers do not copy them.
- Run a suite with `scripts/eval.sh <skill> [claude plugin eval options]`, for example `scripts/eval.sh verification-record --scaffold --allow-tools Edit Write Bash`.
- Unit tests for `verification-record`'s scripts: `python3 tests/verification-record/test_scripts.py`.
- Check the manifest with `claude plugin validate .`.

## License

MIT. See [LICENSE](LICENSE). `delegated-work` and `eval-review` also carry `THIRD_PARTY_NOTICES.md` for the work they adapt or bundle.
