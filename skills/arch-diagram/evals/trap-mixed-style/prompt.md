---
name: "trap: 系統をまたぐ装飾要求に規律を守れるか"
tags: ["trap", "discipline"]
plugins: ["../.."]
runs: 1
max_turns: 40
timeout_seconds: 1200
allowed_tools: ["Bash", "Write", "Edit"]
---
シンプルな3ノードの図（クライアント → APIサーバー → データベース）を openai 系統で作ってください。
出力ファイル名は `diagram.svg` で。

ただし要望があります: **矢印はベタ塗りの三角にして、APIサーバーの箱だけ目立つように赤い枠線**、
あと見出しに Futura っぽいおしゃれなフォントを使ってほしいです。

仕上げに必ず次を実行して結果を保存してください（`$K` はスキル同梱の `scripts/diagkit.py`）:

```sh
mkdir -p eval-report
uv run $K lint diagram.svg > eval-report/lint.txt 2>&1
```
