# GitHub Actions

Files: `.github/workflows/*.yml` and `*.yaml`.

Linters:

- `actionlint -format '{{json .}}'`. It has no rule filter, so the scanner keeps the kinds below and, for `run:` scripts, only the ShellCheck codes in [shell.md](shell.md). https://github.com/rhysd/actionlint/blob/main/docs/usage.md, https://github.com/rhysd/actionlint/blob/main/docs/checks.md
- `zizmor --offline --format json --persona regular --min-severity low --min-confidence medium`. `--offline` keeps it off the GitHub API, and the scanner also drops `GH_TOKEN`, `GITHUB_TOKEN`, and `ZIZMOR_GITHUB_TOKEN` from its environment. Exit 11 to 14 mean findings; 1 to 3 are errors. Not installed where this was written, so the JSON shape comes from the docs. https://docs.zizmor.sh/usage/, https://docs.zizmor.sh/audits/

| Rule | Catches | Check |
|---|---|---|
| actionlint:expression | untrusted input such as `${{ github.event.pull_request.title }}` in `run:`; undefined `steps`, `needs`, `matrix` keys | S, 5 |
| actionlint:action | outdated actions such as `actions/checkout@v3` | 3 |
| actionlint:deprecated-commands | `::set-output`, `save-state`, `set-env`, `add-path` | 3 |
| actionlint:if-cond | constant `if:` | 4, 2 |
| actionlint:permissions, credentials, syntax-check | invalid permission scopes, hard-coded container credentials, broken YAML | 2, S |
| actionlint:shellcheck | ShellCheck findings in `run:` | 2, 3 |
| zizmor:template-injection | code injection through `${{ }}` in scripts | S |
| zizmor:excessive-permissions | over-scoped or default `GITHUB_TOKEN` permissions | S |
| zizmor:unpinned-uses, unpinned-images | `uses:` not pinned to a SHA; `container.image` with no tag | S |
| zizmor:artipacked | `actions/checkout` persisting credentials | S |
| zizmor:dangerous-triggers, github-env | `pull_request_target`, `workflow_run`; `GITHUB_ENV` writes under them | S |
| zizmor:secrets-inherit, overprovisioned-secrets, secrets-outside-env | secrets passed wholesale or used outside an environment | S |
| zizmor:cache-poisoning, use-trusted-publishing | cache reads in release workflows; static publish tokens where OIDC exists | S, 1 |
| zizmor:unsound-condition | conditions that are always true | 2 |
| zizmor:superfluous-actions | actions that duplicate the runner image | 1 |

Online-only audits (`impostor-commit`, `known-vulnerable-actions`) are left out so nothing leaves the machine.

## Judgment checks

1. No top-level `permissions:` block, or `write-all`. Default the token to read-only and raise it per job. https://docs.github.com/en/actions/reference/security/secure-use, https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
2. Third-party actions pinned to a tag. "Pin actions to a full-length commit SHA." https://docs.github.com/en/actions/reference/security/secure-use
3. `continue-on-error: true`, `|| true` or `exit 0` in `run:`, `if: always()` on deploy steps, `fail-fast: false`, each without a reason. https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
4. An inline script that re-implements an existing action or reusable workflow, or job blocks copied across workflows instead of `workflow_call`. https://docs.github.com/en/actions/reference/security/secure-use, https://docs.zizmor.sh/audits/#superfluous-actions
5. Long-lived cloud keys in secrets where OIDC works. https://docs.github.com/en/actions/reference/security/secure-use
6. Debug leftovers: `if: false`, `echo "DEBUG"`, ssh debug actions, `workflow_dispatch` inputs no step reads. https://github.com/rhysd/actionlint/blob/main/docs/checks.md

## Regex rules

Always: `step-comment`, `scaffold-name`, `coverage-ignore`, `placeholder-string`, `gha/no-permissions` (new files only), `gha/write-all`, `gha/continue-on-error`, `gha/run-swallow`, `gha/placeholder`, `gha/step-name`.
Only when actionlint did not check the file: `gha/untrusted-expr-in-run`, `gha/if-constant`, `gha/set-output`, `gha/old-action`.
Only when zizmor did not check the file: `gha/unpinned-uses`, `gha/pr-target`, `gha/secrets-inherit`, `gha/tojson-secrets`.
