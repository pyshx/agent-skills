# arch-diagram / diagkit

[English](./README.md) | **日本語**

美しいアーキテクチャ図の生成器（YAML DSL → SVG）と、それを包むスキル。

**思想: AIには視覚規律を破る自由を与えない。** 配置（グリッド・ポート面・入れ子）は宣言させ、
自動化は3つだけ——直交ルーティング / 白縁ケーシング / フォント実測によるボックスサイズ。
線幅1種・色は系統トークン内・直交のみ・角丸一定・段差ジョグなし——は設定ではなく構造で強制される。

## クイックスタート

```sh
K=scripts/diagkit.py
uv run $K gen  examples/gpt-live.yaml            # 生成（依存はuvが自動解決）
uv run $K png  examples/gpt-live.svg             # headless ChromeでPNG（目視QA）
uv run $K lint examples/gpt-live.svg             # 視覚規律の自己点検
uv run $K gen  examples/ts-vpn.yaml --style openai   # レイアウト×スタイルの組み替え
```

## 系統（スタイル）

| 系統 | 文法 | 参照元 |
|---|---|---|
| `openai` | ヘアライン黒・等幅大文字・開いたV字・アクセント面1色 | OpenAIブログ図 |
| `slide` | 淡塗り2系統（青=外部/橙=自社）・ベタ三角・Arial | Cloudflareブログ図 |
| `tailscale` | 暖色地・グレーピル（枠なし）・黒ヒーロー・青角丸配線・等幅緑メタ | Tailscaleドキュメント図 |

レイアウトとスタイルは直交。`--style` で同じ spec を別系統に描き分けられる。

## 構成

- `SKILL.md` — スキル本体（ワークフロー・DSLリファレンス）
- `scripts/diagkit.py` — 生成器（PEP 723・単一ファイル。cache/ にフォント・アイコンをオンデマンド取得）
- `examples/` — ゴールデンテスト3枚（参照図の再現。**新しい図はここからコピーして始める**）
- `evals/` — 有用性チェック（claude plugin eval 公式フォーマット＋つなぎランナー run.py）

## 設計の背景

視覚規律とレイアウトアルゴリズムの分析（Cloudflare/OpenAI/Tailscale図の逆算）に基づく。
グラフレイアウト（dagre/ELK）ではなくグリッド宣言＋直交ルーティングを選んだ理由、
ケーシング（白縁）が自動化に向く理由などは分析文書とSKILL.mdを参照。
