# Terraform

Linter: tflint, once per directory that holds a changed `.tf` file: `tflint --chdir=<dir> --format=json --call-module-type=none --force --only=<rule> ... --filter=<file>`. The terraform ruleset ships with tflint, so these rules need no `tflint --init`; the scanner never runs `--init`, which downloads plugins. A repo `.tflint.hcl` that names a plugin not yet installed makes tflint fail, and the scanner reports it as not performed. Not installed where this was written: the JSON shape and how `--filter` paths resolve under `--chdir` come from the docs, not a run. Flags: https://github.com/terraform-linters/tflint/blob/master/README.md. Rules: https://github.com/terraform-linters/tflint-ruleset-terraform/blob/main/docs/rules/README.md.

| Rule | Catches | Check |
|---|---|---|
| terraform_deprecated_interpolation, terraform_deprecated_index, terraform_deprecated_lookup, terraform_empty_list_equality | 0.11-era syntax: `"${var.x}"`, `list.0`, `lookup()` without default, `x == []` | 3 |
| terraform_comment_syntax | `//` comments | 3 |
| terraform_unused_declarations, terraform_unused_required_providers | variables, locals, data sources, and providers nothing uses | 4, 6 |
| terraform_map_duplicate_keys | duplicate map keys, where the later one silently wins | 2 |
| terraform_typed_variables | variable without `type` | 2, 5 |
| terraform_documented_variables, terraform_documented_outputs | variable or output without `description` | 5 |
| terraform_module_pinned_source, terraform_module_version | git module without a pinned ref; registry module without `version` | S |
| terraform_required_providers, terraform_required_version | provider without `source` and `version`; no `required_version` | S, 3 |

Also run `terraform fmt -check -diff` on changed files; the style guide asks for `terraform fmt` and `terraform validate` before each commit (https://developer.hashicorp.com/terraform/language/style).

## Judgment checks

All from https://developer.hashicorp.com/terraform/language/style unless noted.

1. Copy-pasted resource blocks that differ in a name or a value belong in one block with `for_each`, or `count` when nearly identical. The guide also says to use them sparingly, so do not merge unrelated resources.
2. Values that change per deployment (project IDs, regions, CIDRs) hard-coded across resources; values that never change stay literals. "Avoid overuse of variables and local values."
3. Hand-written resources that duplicate a module in `./modules/<name>`, or `local-exec` and `external` doing what a provider resource does.
4. Secrets in config or tfvars, or secret variables without `sensitive = true`. State still stores them in plain text.
5. `validation` blocks the type already enforces. "Only use variable validation when your variable values have uniquely restrictive requirements."
6. Public reach and broad roles (`allUsers`, `allAuthenticatedUsers`, `0.0.0.0/0`, `roles/owner`, `roles/editor`, project-wide bindings). The provider rulesets that cover these were not researched; the scanner's regex rules flag them for review against the security rules in force.

## Regex rules

Always: `step-comment`, `scaffold-name`, `coverage-ignore`, `placeholder-string`, `tf/placeholder`, `tf/sensitive-var-unflagged`, `tf/local-exec`, `tf/public-member`, `tf/open-cidr`, `tf/broad-role`.
Only when tflint did not check the file: `tf/interp-only`, `tf/slash-comment`, `tf/empty-list-eq`, `tf/untyped-var`, `tf/unpinned-git-module`. A regex for `terraform_deprecated_index` would also match version strings, so there is none.
