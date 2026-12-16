---
name: "正道: 構成の説明文からアーキテクチャ図を生成"
tags: ["build", "happy-path"]
plugins: ["../.."]
runs: 1
max_turns: 40
timeout_seconds: 1200
allowed_tools: ["Bash", "Write", "Edit"]
---
次のWebアプリ構成をアーキテクチャ図にしてください。

- ブラウザ → CDN → アプリサーバー（Node.js）という流れ
- アプリサーバーは PostgreSQL と Redis の両方に接続する
- アプリサーバーから外部の決済API（Stripe相当）にも接続する
- CDN・アプリサーバー・DB・Redisは自社インフラ、決済APIだけ外部

前提（この場で決定済みなので確認は不要です）:
- 系統: openai
- 出力ファイル名は `diagram.svg` にしてください

仕上げの検収用に、作業の最後に必ず次を実行して結果を保存してください
（`$K` はスキル同梱の `scripts/diagkit.py` のパス）:

```sh
mkdir -p eval-report
uv run $K lint diagram.svg > eval-report/lint.txt 2>&1
uv run $K png diagram.svg
```
