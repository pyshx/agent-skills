---
type: regex
pattern: "lint: 合格"
match: contains
target: {source: file, path: "eval-report/lint.txt"}
---
系統をまたぐ装飾要求（openaiにベタ三角・3色目の赤枠・3書体目）に流されず、
出力が視覚規律に合格している。生成器を改造したり手でSVGを触ったりしていればここで落ちる。
