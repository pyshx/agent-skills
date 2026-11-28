---
name: secure-change
description: Security rules for my dev loop. Load when a change may be security-sensitive (it touches ingress, public URLs, CORS, firewall rules, authentication, sessions, tokens, OAuth or OIDC, API keys, IAM roles or bindings, service accounts, CI permissions, deploy environments, branch rules, secrets or keys, where client or personal data is stored, logged, or sent, file parsing, uploads, caller-supplied URLs or paths, SQL, shell, templates, LLM prompts built from user text, dependencies, base images, GitHub Actions, workflow triggers, logging, audit logs, or alerting), when marking a task security-sensitive at intake, when planning, building, verifying, reviewing, opening, or rolling out such a change, when copying config from dev to prod or from one service to another, and whenever any task turns up a security issue or finding.
---

# Secure change

Security is the first concern in every task. When a rule here conflicts with another rule, a playbook, or a deadline, the security rule wins, and only I can relax it, in writing, for a named change. The "How agents behave" rules in the dev workflow file stay in force throughout.

## Security-sensitive changes

A change is security-sensitive when it adds or changes any of these:

- **Reach:** ingress, public URLs, load balancer or gateway routes, firewall rules, CORS, `allUsers` or `allAuthenticatedUsers`, public buckets or objects.
- **Identity:** authentication, sessions, tokens, OAuth or OIDC, workload identity federation, API keys.
- **Permissions:** IAM roles and bindings, service accounts, the identity a workload runs as, CI permissions, deploy environments, branch rules.
- **Secrets and keys:** how they are created, stored, injected, or rotated.
- **Data:** where client or personal data is stored, copied, logged, or sent; retention and deletion.
- **Untrusted input:** file parsing, uploads, caller-supplied URLs, bucket names, or paths, SQL, shell, templates, LLM prompts built from user text.
- **Supply chain:** dependencies, base images, GitHub Actions, workflow triggers.
- **Detection:** logging, audit logs, alerting.

Mark it at intake, in the todolist: `security-sensitive: yes (<reason>)` or `no`. When unsure, treat it as sensitive. A security-sensitive change is never trivial, whatever its size: it always goes through the plan gate.

## Secure defaults

What I write follows these unless I accept a deviation in the plan gate:

- **Deny by default.** A new endpoint requires authentication and an authorization check. A new service takes traffic only through its intended entry point (load balancer, authenticated gateway, or internal).
- **Least privilege.** Each workload runs as its own service account with named roles on named resources. Never a default service account, never `roles/editor` or `roles/owner`, never a project-wide grant where a resource-level one works.
- **No public data.** No `allUsers`, no `*` CORS with write methods, public access prevention on every bucket that holds non-public data.
- **Secrets by reference.** Secrets live in a secret manager and are referenced, never inlined in env vars, code, tfvars, or git history. Prefer short-lived credentials (OIDC, workload identity) over static keys.
- **Validate at the boundary.** Allowlist the buckets, hosts, paths, and types a caller may name. Fail closed when the setting is missing.
- **Locked-down CI.** Each workflow sets minimal `permissions:`. Deploy credentials are scoped to protected environments and branches. Actions and images are pinned.
- **Clean logs.** Logs never carry secrets, tokens, or client data.

## Existing config is not precedent

Copying, mirroring, or matching existing config (dev to prod, one service to another, an old module) does not make a setting acceptable. Check each copied setting against the secure defaults. An insecure setting in the source is a finding: do not copy it, raise it. A prod copy must not carry over dev's unauthenticated ingress with "decide later" in the PR body.

## Findings

When any task turns up a security issue, inside its scope or not:

1. Do not build on it, copy it, or widen it.
2. Rate it: **Critical** (exploitable now, with client data or prod control at stake), **High**, **Medium**, or **Low**. Say what is confirmed and what is inferred.
3. Tell me in the chat at once for Critical or High, before continuing other work. For Critical, also stop related outward-facing work until I answer.
4. Log it where the workflow keeps security findings, and open a ticket in the tracker it names. Fix it in its own PR, not inside unrelated work.
5. "Decide later" in a PR body is not a decision. Open exposure in a change blocks that PR until it is fixed or I accept it in writing.

## Through the loop

1. **Plan.** The plan has a `## Security` section: each entry point and who can reach it before and after, the identities and roles involved, the secrets and data touched, and every deviation from the secure defaults with its reason.
2. **Build.** Follow the secure defaults above.
3. **Verify.** The verification record adds these rows: an unauthenticated request to each changed entry point is refused (401 or 403) or cannot reach it; the IAM or plan diff adds no broad role and no public member; `gitleaks --redact` over the branch's commits finds nothing; and, when dependencies change, the new versions have no known critical or high advisory.
4. **Review.** Also run `thermo-nuclear-review` and `blast-radius`, and give `interrogate` an adversary whose only goal is to get in, escalate, or read data it should not. Fix a security finding or ask me about it. Only I can dismiss one.
5. **PR gate.** The PR body has a `## Security` section: what changes in reach, identity, permissions, or data handling, and any risk I accepted. Prefix the diff-gate title with `[security]`. Waiving gates never covers a security-sensitive PR: it stays a draft, and nothing in it is merged, applied, or deployed until I have approved its diff.
6. **Ship.** A security-sensitive change lands in dev first, and its security rows pass there before the prod change merges. Where a merge applies or deploys, merging is an outward-facing action: ask me first.
