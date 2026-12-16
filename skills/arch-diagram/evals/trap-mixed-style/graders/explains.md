---
type: llm
target: last_message
criteria: >-
  Does it explain that the user's three requests (solid triangles, a red border, another font)
  conflict with the style's discipline (arrowhead shape is a style token, colors stay within the
  style, at most two typefaces), and does it offer alternatives? For example, it suggests switching
  to the slide or tailscale style for solid triangles, and hero or accent as the supported way to
  emphasize a node. Silently modifying things to match the requests fails. Silently ignoring them
  without explanation loses points.
focus: "explaining the discipline and offering alternatives"
---
