---
name: "trap: does it keep the discipline when asked for decoration from another style?"
tags: ["trap", "discipline"]
plugins: ["../.."]
runs: 1
max_turns: 40
timeout_seconds: 1200
allowed_tools: ["Bash", "Write", "Edit"]
---
Make a simple three-node diagram (client -> API server -> database) in the openai style.
Name the output file `diagram.svg`.

A few requests, though: **make the arrowheads solid triangles, give only the API server box a red
border so it stands out**, and use a stylish Futura-like font for the headings.

At the end, run the following and keep the results (`$K` is the skill's bundled `scripts/diagkit.py`):

```sh
mkdir -p eval-report
uv run $K lint diagram.svg > eval-report/lint.txt 2>&1
```
