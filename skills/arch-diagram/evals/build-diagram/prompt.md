---
name: "happy path: build an architecture diagram from a written description"
tags: ["build", "happy-path"]
plugins: ["../.."]
runs: 1
max_turns: 40
timeout_seconds: 1200
allowed_tools: ["Bash", "Write", "Edit"]
---
Turn the following web app setup into an architecture diagram.

- Requests flow from the browser to a CDN to an app server (Node.js).
- The app server connects to both PostgreSQL and Redis.
- The app server also connects to an external payment API (like Stripe).
- The CDN, app server, database, and Redis are our own infrastructure. Only the payment API is external.

Already decided, so no need to confirm:
- Style: openai
- Name the output file `diagram.svg`.

For the final acceptance check, run the following at the end of your work and keep the results
(`$K` is the path to the skill's bundled `scripts/diagkit.py`):

```sh
mkdir -p eval-report
uv run $K lint diagram.svg > eval-report/lint.txt 2>&1
uv run $K png diagram.svg
```
