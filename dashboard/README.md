# Japanese-RP-Bench Results Dashboard

Japanese-RP-Bench v2の最新正式結果を、指標別グラフ、モデル詳細、2モデル比較で
確認するローカルWebダッシュボードです。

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

現在の同梱データは、2026-08-07更新のOpenCode Go Challenge反復評価です。
9モデル × 6シナリオ × 10生成の540会話を3 Judgeで評価し、7,290 Judge出力を
欠損0で収録しています。元データと順位ルールは、リポジトリ直下の`README.md`と
`docs/opencode-challenge-repeatability-results-2026-07-28.md`に記録しています。
