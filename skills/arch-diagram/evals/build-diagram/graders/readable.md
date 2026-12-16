---
type: llm
target: {source: file, path: "diagram.png"}
criteria: >-
  Does it work as an architecture diagram? All six nodes (browser, CDN, app, PostgreSQL, Redis,
  payment API) are drawn, the arrows follow the description, and there are no overlapping or
  overflowing labels and no awkward stair-step jogs. Better still if a container shows the extent
  of our own infrastructure.
focus: "diagram completeness, clean wiring, match with the description"
---
