# arch-diagram / diagkit

A generator for beautiful architecture diagrams (YAML DSL → SVG), and the skill that wraps it.

**Philosophy: never give the AI the freedom to break the visual discipline.**
Placement (grid, port sides, nesting) is declared. Only three things are automated:
orthogonal routing, white-halo casing, and box sizing from measured font metrics.
One stroke width, colors within the style tokens, orthogonal wires only, a constant corner
radius, and no stair-step jogs are enforced by structure, not by configuration.

## Quick start

```sh
K=scripts/diagkit.py
uv run $K gen  examples/gpt-live.yaml            # generate (uv resolves dependencies)
uv run $K png  examples/gpt-live.svg             # PNG via marp-cli (visual QA)
uv run $K lint examples/gpt-live.svg             # self-check of the visual discipline
uv run $K gen  examples/ts-vpn.yaml --style openai   # remix: same layout, different style
uv run $K gen  examples/cf-mcp.yaml --style claude --theme dark   # dark mode
```

## Styles

| Style | Grammar | Reference |
|---|---|---|
| `openai` | Hairline black, uppercase monospace, open-V arrowheads, one accent fill | OpenAI blog figures |
| `slide` | Two pale fills (blue = external / orange = own), solid triangles, Arial | Cloudflare blog figures |
| `tailscale` | Warm canvas, borderless gray pills, black hero, blue rounded wires, green mono metadata | Tailscale docs figures |
| `claude` | Ivory canvas, white rounded cards, terracotta accent, serif title over Inter | anthropic.com colors |
| `modal` | Near-black canvas, dark cards, green accent, uppercase DM Mono labels (dark by default) | modal.com colors |

Layout and style are orthogonal: `--style` renders the same spec in a different grammar.
Every style has a light and a dark theme (`--theme dark`, or `theme: dark` in the spec).

## Layout

- `SKILL.md` — the skill itself (workflow and DSL reference)
- `scripts/diagkit.py` — the generator (PEP 723, single file; fonts and icons fetched
  on demand into `cache/`)
- `examples/` — three golden tests reproducing the reference figures, plus the same specs
  rendered in other styles and themes. **Start every new diagram by copying one of these**
- `evals/` — usefulness checks (official `claude plugin eval` format plus the stopgap
  runner `run.py`)

## Background

Based on an analysis that reverse-engineered the visual discipline and layout algorithms of
Cloudflare / OpenAI / Tailscale figures. Why grid declaration + orthogonal routing was chosen
over graph layout (dagre/ELK), and why casing (white halos) is the one place automation beats
humans, are covered in the analysis document and `SKILL.md`.
