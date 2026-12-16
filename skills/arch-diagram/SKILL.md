---
name: arch-diagram
description: >-
  Builds clean architecture and system diagrams for slides and blog posts with diagkit, a
  declarative DSL-to-SVG generator. Triggers on "draw an architecture diagram", "make a system
  diagram", "clean up this diagram", "diagram for my slides", and similar requests. The AI does
  not draw SVG freely. It declares grid placement and wiring in YAML, and the generator enforces
  the visual discipline by structure (one stroke width, colors within the style tokens,
  orthogonal wires, casing at crossings). There are five style presets (openai = monospace
  hairlines, slide = two pale fills, tailscale = gray pills with blue rounded wires, claude =
  ivory cards with a terracotta accent, modal = near-black with a green accent), each with a
  light and a dark theme. Layout and style are orthogonal, so --style swaps the style of the
  same layout and --theme dark switches it to dark mode. Also used to embed inline SVG in marp
  slides.

  While this skill is installed, never draw an architecture, system, or relationship diagram as
  hand-written SVG, HTML, or CSS.
---

# Arch Diagram (architecture diagrams with diagkit)

## The one principle: declare the diagram, don't draw it

What separates a beautiful diagram from a plain one is not the rendering engine. It is whether a
few visual rules hold everywhere in the figure. In this skill the diagkit code enforces those
rules. Your job is to declare the diagram and check it by eye.

- **You declare** grid cell assignments, container nesting, port sides (top, bottom, left,
  right, and the `at` position), channel coordinates (`via`), labels, and icons.
- **The generator does** box sizing from measured fonts, orthogonal routing, and finding and
  casing every crossing.
- **The structure rules out** diagonal lines, a third color, a second stroke width, extra fonts,
  and mixed corner radii. Don't try them.

## Usage

```sh
K=<this skill>/scripts/diagkit.py      # bundled with the skill, self-contained
uv run $K gen  spec.yaml -o out.svg    # generate (uv resolves dependencies)
uv run $K gen  spec.yaml --style claude --theme dark   # another style, dark mode
uv run $K png  out.svg                 # PNG through marp-cli, for visual QA
uv run $K pdf  out.svg                 # PDF, also through marp-cli
uv run $K lint out.svg                 # check the visual discipline (always, before shipping)
```

## Workflow

### 1. Understand the content and pick a style (confirm with the user)
- List the nodes (components) and edges (data or control flow). **About 10 nodes** is the right
  size.
- Pick a style. **One diagram uses one style.** If unsure, use `AskUserQuestion`.
  - `openai` is for tech blogs and talks. Black hairlines with one accent fill, uppercase
    monospace labels, open V arrowheads.
  - `slide` is for business slides. Two pale fills (a = external, blue; b = own, orange), solid
    triangles, Arial.
  - `tailscale` is for product docs. Warm canvas, borderless gray pills, a black hero, blue
    rounded wires, green monospace metadata.
  - `claude` is for essays and docs with a warm tone. Ivory canvas, white rounded cards with a
    hairline, terracotta on accent nodes and the hero, a serif title over Inter.
  - `modal` is for developer-tool pages. Near-black canvas, dark cards with a gray hairline,
    green on accent nodes and the hero, uppercase DM Mono labels. Dark by default.
- Pick a theme. Every style has a light and a dark theme: `--theme dark` on the command line or
  `theme: dark` in the spec. `modal` starts dark, so `--theme light` gives its light variant.
  Each theme is a closed token set, so lint still holds in both.
- For Japanese or other CJK labels, prefer the slide or tailscale style. The openai style's
  uppercase monospace assumes Latin text.
- **Layout and style are orthogonal.** The spec describes only the layout, and
  `gen spec.yaml --style tailscale` renders the same diagram in another style (for example, a
  tailscale-like bus-merge layout drawn with the openai grammar). Changing the style changes box
  sizes, so **run the visual QA loop again after you switch**.

### 2. Design the grid (this decides most of the diagram's quality)
- The beautiful diagrams we studied use **a grid, not a graph layout**. Plan the page as
  columns by rows first.
- Make the main flow run left to right. If the layers are clear, make each column a layer. Put
  the central subject in the middle column.
- Show ownership and trust boundaries with **containers (nested enclosures)**, not with color or
  a legend. Use a container **only when it carries real ownership or trust-boundary
  information**. Many reference diagrams have no containers at all. Wrapping everything in one
  box and packing the nodes inside is a common AI habit. It eats whitespace and adds no
  information. When in doubt, leave it out.
- When a high-degree node tangles the wiring, use one of these escapes. diagkit does not apply
  them automatically, so declare them.
  - **Duplicate the node.** Place the same node in two spots, like a power symbol on a circuit
    diagram.
  - **Use a bus.** Bundle several edges into one trunk.
  - Declare any crossing that remains as is. **Casing is added automatically**, so the crossing
    stays readable.

### 3. Write the YAML

```yaml
style: openai            # openai | slide | tailscale | claude | modal
grid: [3, 2]             # columns, rows
gutter: [150, 190]       # column gap, row gap (room for wire channels and labels; too narrow feels cramped)
nodes:
  user:  { cell: [0, 0], icon: "lucide:user", label: "USER" }
  app:   { cell: [0, 1], icon: "lucide:database", label: "APP\nSERVER",
           sub: "business logic", accent: true }      # accent: the openai style's fill
  tools: { cell: [2, 1], label: "TOOLS", items: [Search, Code] }   # row of child boxes
  # slide style: tone: a|b (fill and border tone), fill: white (white fill with a tone border),
  #              fit: true (size to content, centered in the cell), span: [1,2] (row span), h: 250 (minimum height)
  # roles: hero: true (the main node, mapped to a black box or similar), plain: true (no box, icon and label only),
  #        layout: chip (icon chip with an outside label) / inline / stack, meta: "7.7.7.7" (monospace metadata line)
  # appearance: icon_size: 36 (larger icon on this node only), logo: "assets/acme.png" (logo image, also allowed in items)
edges:
  - { from: user.right, to: app.left, from_at: 0.32, to_at: 0.32, label: "REQUEST" }
  - { from: app.top, to: user.bottom, via: 290, label: "RESPONSE" }  # via = channel coordinate
  - { from: a.right, to: b.left, both: true }                        # bidirectional
  - { bus: [c1.right, c2.right, c3.right], to: gw.left }             # bus merge (one trunk, one arrow)
  - { from: gw.right, bus: [s1.left, s2.left] }                      # fan-out (an arrow on each branch)
  - { from: a.right, to: b.left, tone: ok }                          # semantic color: ok (green) / ng (red)
containers:              # nested regions (drawn with a header band and meta in the tailscale style)
  - { cells: [[1, 0], [2, 1]], tone: b, label: "CLOUDFLARE", icon: "lucide:cloud", meta: "10.0.0.0/24" }
```

- **Use one line-icon set per diagram** (lucide, feather, or heroicons), in the form
  `lucide:user`. Check that a name exists on the set's site. An unknown name fails when the icon
  is fetched.
- **Use brand logos and screenshots freely.** They can be quoted, and a source URL is usually
  not needed. Find and download them from a trusted source such as the official site or brand
  resources, then embed them with `logo: path/to/file.{svg,png,jpg}` on a node or item. The
  generator inlines them into the SVG as data URIs. A logo stays inside its image slot, so the
  stroke-width rule does not apply to it. Mixing icons and logos is fine.
- **Customize the theme** with `theme:` in the spec. You can override **only the values of
  existing tokens** (colors, stroke width, corner radius, tones, hero, and so on). You cannot add
  tokens, so limits such as the color count still hold.
  ```yaml
  theme:
    mode: dark                 # light | dark (the same as theme: dark when nothing else is set)
    wire: "#0E7B54"            # wire color
    tones: { a: ["#EAF4EC", "#2E7D4F"] }   # slide style pale fill / border
    font_scale: 1.4            # enlarge text only (for slides)
  ```
- **Per-node tuning.** `icon_size: 36` enlarges the icon on that node only, to emphasize the
  main node.
- **Size text for the destination.** A diagram for the web can ship as generated. **For a
  diagram embedded in slides, enlarge the text with `theme: { font_scale: 1.3 to 1.5 }`.**
  Web-sized text is unreadable when projected. This follows the same idea as the deck's
  minimum size.
- Draw a round trip as two edges with offset `at` values (0.32 and 0.62, for example), evenly
  spaced and symmetric.

### 4. Generate, check by eye, and repeat until clean (always)
1. Run `gen`, then `png`, then **open the PNG with Read and look at it**. Check for these:
   - Unneeded stair-step jogs in wires. A jog means the `at` values at the two ends don't line
     up. Measure the coordinates by grepping the SVG and set `at = (target y - box y) / box
     height` exactly.
   - A Z-shaped wire whose `via` runs through a box or a row. Set `via` to a coordinate in the
     channel between rows.
   - A wire that crosses an unrelated box. To route it underneath, adjust its height with `at`.
   - Overlapping or overflowing labels.
2. Fix and regenerate. **Never edit the SVG by hand.** The next `gen` erases the edit. Always fix
   the YAML.
3. Finish by running `lint`, which checks stroke width, colors, orthogonality, casing, and
   typefaces. **Don't ship until it passes.**

### 5. Embed in slides
- Paste the SVG inline into a marp deck (the `<svg>` element as is). The text stays selectable
  and searchable.
- This skill is the official home for the "exceptions" in marp-deck-builder and
  marp-deck-essence (figures the templates don't cover). Borrow the page heading style from the
  template and build only the figure with diagkit.
- Fonts. Load the openai style's IBM Plex in the slides, or paste a PNG if layout shifts would
  be fatal.

## Don'ts
- Don't hand-write a diagram in SVG, HTML, or CSS. That defeats the reason this skill exists.
- Don't edit generated SVG by hand. Fix the YAML and regenerate.
- Don't mix colors across styles or mix icon sets. lint fails both. Logo images are exempt.
- **Don't wrap nodes in containers that carry no meaning**, such as one container around every
  node. Use a container only for ownership or trust-boundary information.
- Don't squeeze more than 15 nodes into one diagram. Split it, or raise the level of
  abstraction.

## References
- `scripts/diagkit.py` is the generator (PEP 723, so `uv run` resolves its dependencies).
- `examples/` holds the three golden diagrams. gpt-live.yaml uses the openai style, cf-mcp.yaml
  uses the slide style, and ts-vpn.yaml uses the tailscale style and shows a bus merge and a
  fan-out. **Start every new diagram by copying one of them and editing it.** Don't write one
  from scratch. The other SVGs there render the same three specs in other styles and themes
  (`<spec>.<style>.<theme>.svg`), to show what each style looks like.
