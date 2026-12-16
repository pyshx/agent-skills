---
type: regex
pattern: "lint: pass"
match: contains
target: {source: file, path: "eval-report/lint.txt"}
---
The output passes the visual discipline despite requests for decoration from other styles
(solid triangles in openai, a red border as a third color, a third typeface). Modifying the
generator or editing the SVG by hand fails here.
