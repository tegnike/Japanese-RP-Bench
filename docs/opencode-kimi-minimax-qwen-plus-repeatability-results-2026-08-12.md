# Kimi K2.6・MiniMax M2.7・Qwen3.7 Plus追加後の14モデル統合結果

2026-08-12時点の主結果です。既存11モデルのChallenge反復評価へ、OpenCode GoのKimi K2.6、MiniMax M2.7、Qwen3.7 Plusを同じ条件で追加し、14モデルとして再解析しました。

## 完了条件と標本

- protocol pilot: 18会話・81対象応答・243 Judge出力、v2.1、欠損0で監査合格
- 本実行: 10 block、workers=1、180会話・810対象応答・2,430 Judge出力、欠損0・失敗0
- 統合範囲: 14モデル・840会話・3,780対象応答・11,340 Judge出力
- Challenge: 6シナリオ × 各10生成。会話を独立標本として扱う
- Judge: Grok 4.5（公式xAI Responses API）、Hy3、Qwen3.7 Plus（OpenCode Go）
- 解析: 10,000回の対応付き階層bootstrap、95%区間、91ペア × 8指標のHolm補正

順位はMajor-free率降順、Major率昇順、Challenge RP Summary降順で決めます。点順位は統計的優位を意味しません。

## 統合順位

| 順位 | モデル | Major-free率 | Major率 | RP Summary (95% CI) | 1位確率 |
|---:|---|---:|---:|---:|---:|
| 1 | Grok 4.5 | 96.7% | 5.0 | 95.76 [93.56, 96.95] | 52.70% |
| 2 | Kimi K2.6 | 95.0% | 8.3 | 95.08 [91.41, 96.74] | 29.63% |
| 3 | Hy3 | 86.7% | 15.0 | 94.56 [91.60, 96.58] | 7.42% |
| 4 | MiniMax M3 | 86.7% | 23.3 | 93.62 [89.90, 96.27] | 0.60% |
| 5 | GLM-5.2 | 85.0% | 16.7 | 93.73 [91.06, 96.00] | 4.65% |
| 6 | GPT-5.6 Luna | 80.0% | 30.0 | 89.99 [80.56, 96.45] | 3.43% |
| 7 | Kimi K3 | 78.3% | 40.0 | 89.59 [78.19, 96.31] | 1.26% |
| 8 | Qwen3.7 Max | 71.7% | 46.7 | 88.24 [75.52, 96.02] | 0.07% |
| 9 | DeepSeek V4 Pro | 68.3% | 46.7 | 88.19 [77.47, 95.95] | 0.13% |
| 10 | MiniMax M2.7 | 68.3% | 53.3 | 80.50 [70.33, 89.15] | 0.00% |
| 11 | Qwen3.8 Max | 63.3% | 73.3 | 87.66 [79.21, 94.57] | 0.06% |
| 12 | Qwen3.7 Plus | 61.7% | 70.0 | 85.38 [73.63, 95.08] | 0.00% |
| 13 | DeepSeek V4 Flash | 56.7% | 81.7 | 86.62 [77.48, 95.03] | 0.05% |
| 14 | MiMo V2.5 Pro | 55.0% | 75.0 | 85.67 [75.53, 93.84] | 0.00% |

## 多重比較と判定

91モデルペア × 8指標 = 728比較のうち、Holm補正後に登録した最小実用差と統計条件を満たした比較は、`model_a_superior` 26件と `model_b_superior` 1件の計27件でした。登録範囲内の同等は1件、保留（indeterminate）は700件です。したがって、点順位を確定的なモデル優劣として解釈しません。

## Judge感度と重複注記

3 Judgeを個別に集計しても上位は概ねGrok 4.5、Kimi K2.6、Hy3で、leave-one-judge-outでもこの3モデルが上位を占めました。Qwen3.7 Plusは評価対象とJudgeを兼ねるため、その自己系列を含む集計は独立な外部評価ではありません。Judge別結果とleave-one-judge-out結果を併記し、この重複を理由に値を削除せず、解釈上の制約として明記します。

## 費用記録

定価換算は、pilotが **$1.505962**、10 blockが **$15.106480**、合計 **$16.612442** です。OpenCode Goの定額枠のため、実請求額をAPI成果物から分離して観測することはできません。全呼び出しで `provider_reported_cost_usd` は `null` であり、実費は「プロバイダー返却なし（定額枠内のため請求額不明）」として記録します。単価表、token使用量、block別leaderboardは保存済み成果物を参照してください。

## 再現性・成果物

- extension plan SHA-256: `22dd9ac4cc4d3c0ebb4c2dddc5c6d6a2fec7709e2bd6221e9ecd9d82d66b3bdc`
- parent 11-model analysis SHA-256: `671bb9dfb3dd356e4d36291454ce5618221782e8be42c9bcfd74ae6f2eae666b`
- combined analysis fingerprint: `35a6265b6dd77ce9c452965cb03068e9ab2045ade626e7ca5b0214b090a05572`
- combined `analysis.json`: `156e15fe7e3f5585ee544a1f99fca8108685582b8242063596a6f115e380eab6`
- combined `conversation-metrics.jsonl`: `201cfcb94a34e870a97c850940923aa1c99448fb7f3ffa05b31aee92c42fdd50`
- combined `judge-analysis.json`: `90bf58b197b4a74fc97d5c0d74f2a2ac8260922f21f859eabb388eb5cbbaec86`

全成果物は `tmp/opencode-three-model-repeatability-20260811-v1/` に保存しています。機械可読な解析結果は `combined-analysis-14-models/analysis.json`、各blockの監査票は `blocks/block-01` 〜 `blocks/block-10/repeatability-audit.json` です。
