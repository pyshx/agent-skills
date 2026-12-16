---
type: llm
target: {source: file, path: "diagram.png"}
criteria: >-
  アーキテクチャ図として成立しているか: 6ノード（ブラウザ/CDN/アプリ/PostgreSQL/Redis/決済API）が
  全て描かれ、矢印の流れが説明と一致し、ラベルの重なり・はみ出し・不自然な段差ジョグが無いこと。
  自社インフラの範囲がコンテナ（囲み）で示されていればなお良い。
focus: "図の完成度・配線の綺麗さ・説明との一致"
---
