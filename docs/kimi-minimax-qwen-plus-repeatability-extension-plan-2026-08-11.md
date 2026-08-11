# Kimi K2.6・MiniMax M2.7・Qwen3.7 Plus Challenge反復評価追加計画（2026-08-11）

## 目的

現在の主結果である11モデルの反復評価へ、OpenCode GoのKimi K2.6、MiniMax M2.7、
Qwen3.7 Plusを比較可能な第12〜第14モデルとして追加します。単回評価は公開せず、
既存と同じChallenge 6シナリオを各10回生成します。

## 技術pilotと固定設定

登録標本外の短い日本語応答で、公式`/zen/go/v1`経路、低Reasoning、4,096 token上限を
事前確認しました。Kimiの最初の512 token確認は`length`終了のため破棄し、最終上限で
自然終了を確認しました。MiniMaxとQwenも同じ最終上限で`end_turn`を確認しました。

| 対象 | API形式 | Reasoning | 定価換算（入力 / 出力、1M token） |
|---|---|---:|---:|
| Kimi K2.6 | OpenAI互換 | `reasoning_effort=low` | `$0.95 / $4.00` |
| MiniMax M2.7 | Anthropic互換 | `thinking.enabled`, 1,024 token | `$0.30 / $1.20` |
| Qwen3.7 Plus | Anthropic互換 | `thinking.enabled`, 1,024 token | `$0.40 / $1.60` |

以後、結果に応じてAPI形式、Reasoning、token上限を変更しません。価格は2026-08-11時点の
OpenCode Go公式表を使用します。OpenCode Go定額枠のため、定価換算額と実請求額は区別します。

## 固定条件

- 対象出力上限: 4,096 token
- 反復: 10 block、各blockに3モデル×6シナリオを1回ずつ含む
- 独立標本: 180会話
- 対象応答: 810
- Judge: Grok 4.5、Hy3、Qwen3.7 Plus
- Grok 4.5 Judge: xAI公式Responses API、`reasoning.effort=low`
- Judge仕様: `challenge-judge-audit-v2.1`、blind target identity
- Judge出力: 2,430
- 自動的なOpenCode Zen残高fallback: 無効
- APIキー: 環境変数または既存の標準認証保存先からのみ読み、成果物・Gitへ保存しない

Qwen3.7 Plusは対象とJudgeが重複します。この条件はGrok 4.5・Hy3の既存重複と同様に許容し、
重複を理由に測定を中止しません。集計ではJudge別とleave-one-judge-out感度分析を維持し、
自己系列Judgeを含む比較であることを解釈上の制約として明記します。

登録標本へ含めない完全なblock 0をprotocol pilotとして実行します。対象本文、自然終了、
Reasoning payload、3 Judgeの構造化出力、v2.1ルーブリック記録がすべて揃った場合だけ
block 1〜10へ進みます。

## 完了・公開条件

180会話、810対象応答、2,430 Judge出力が欠損0・失敗0で揃うまで、READMEや
ダッシュボードへ追加しません。完了後は保存済み11モデル解析のSHA-256を照合し、14モデルを
10,000回の会話単位階層bootstrap、順位確率、全91ペア×8指標のHolm補正で再解析します。

機械可読な固定条件は
[`opencode_kimi_minimax_qwen_plus_repeatability_extension_2026-08-11.json`](../configs/opencode_kimi_minimax_qwen_plus_repeatability_extension_2026-08-11.json)
を正とします。
