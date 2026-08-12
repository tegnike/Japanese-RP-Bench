# Japanese-RP-Bench Results Dashboard

Japanese-RP-Bench v2の最新正式結果を、指標別グラフ、モデル詳細、2モデル比較で
確認するローカルWebダッシュボードです。`/evaluation`では、6シナリオの台本、モデルへの
入力、実際の回答、3 Judgeの判定、スコア集計と再Judgeの流れを視覚的に確認できます。

## 起動

Node.js 22.13以降が必要です。

```bash
npm install
npm run dev
```

表示されるローカルURLをブラウザで開いてください。

## 検証

```bash
npm test
```

現在の同梱データは、2026-08-12更新のChallenge反復評価です。
14モデル × 6シナリオ × 10生成の840会話を3 Judgeで評価し、11,340 Judge出力を
欠損0で収録しています。元データと順位ルールは、リポジトリ直下の`README.md`と
`docs/opencode-kimi-minimax-qwen-plus-repeatability-results-2026-08-12.md`に記録しています。
