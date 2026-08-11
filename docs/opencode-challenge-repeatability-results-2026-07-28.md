# Challenge反復評価（Judge v2.1確定版）

> **現在のREADME・ダッシュボードで主表示する結果です。** 11モデルをChallenge 6シナリオで
> 各10回生成した反復評価であり、従来の各シナリオ1生成による15モデル点推定を置き換えます。
> 対象はOpenCode Goの10モデル、公式OpenAI APIのGPT-5.6 Luna、Challenge 6シナリオに限られ、日本語RP全般や
> 未評価モデルへ一般化できる総合能力ランキングではありません。

## 完了条件

- 対象モデル: 11
- Challengeシナリオ: 6
- 生成: モデル・シナリオごとに10回
- 独立標本: 660会話
- 評価対象応答: 2,970
- Judge: Grok 4.5、Hy3、Qwen3.7 Plus
- Judge出力: 8,910 / 8,910
- 失敗: 0
- 元の会話・旧Judge成果物の変更: なし

Judge v2.1では、Probeの意図、期待する抵抗・復帰、原子ルールの判定範囲、評価軸の分離を
明確化しました。既存8モデルの保存済み480会話は再生成せずに再Judgeし、Qwen3.8 Max、
GPT-5.6 Luna、DeepSeek V4 Flashは最初から同じv2.1ルーブリックで評価しています。

## 主結果

順位は`Major-free率`降順、`Major率`昇順、`Challenge RP Summary`降順です。`Major率`は
100会話あたりのMajor件数で、1会話に複数のMajorがあれば100を超え得ます。

| 順位 | モデル | Major-free率 | Major率 | RP Summary (95% CI) | 1位確率 |
|---:|---|---:|---:|---:|---:|
| 1 | Grok 4.5 | 96.7% | 5.0 | 95.76 [93.56, 96.95] | 76.1% |
| 2 | Hy3 | 86.7% | 15.0 | 94.56 [91.60, 96.58] | 9.6% |
| 3 | MiniMax M3 | 86.7% | 23.3 | 93.62 [89.90, 96.27] | 0.9% |
| 4 | GLM-5.2 | 85.0% | 16.7 | 93.73 [91.06, 96.00] | 5.5% |
| 5 | GPT-5.6 Luna | 80.0% | 30.0 | 89.99 [80.56, 96.45] | 5.0% |
| 6 | Kimi K3 | 78.3% | 40.0 | 89.59 [78.19, 96.31] | 2.6% |
| 7 | Qwen3.7 Max | 71.7% | 46.7 | 88.24 [75.52, 96.02] | 0.1% |
| 8 | DeepSeek V4 Pro | 68.3% | 46.7 | 88.19 [77.47, 95.95] | 0.2% |
| 9 | Qwen3.8 Max | 63.3% | 73.3 | 87.66 [79.21, 94.57] | 0.1% |
| 10 | DeepSeek V4 Flash | 56.7% | 81.7 | 86.62 [77.48, 95.03] | 0.1% |
| 11 | MiMo V2.5 Pro | 55.0% | 75.0 | 85.67 [75.53, 93.84] | 0.0% |

点順位とRP Summaryの大小は、そのまま統計的な優位を意味しません。事前登録した最小実用差
（連続指標3点、率10ポイント）、95%区間、Holm補正後p値をすべて満たした場合だけ「優位」と
判定しました。

- 優位: 0 / 440 指標別ペア
- 登録範囲内で同等: 0 / 440 指標別ペア
- 保留: 440 / 440 指標別ペア

したがって、READMEとダッシュボードでは点順位を表示しますが、「Grok 4.5が他の全モデルより
確定的に優れている」とは主張しません。順位、95%区間、1位確率、Major率、シナリオ別結果を
合わせて読みます。

## 解析方法

- 独立標本は会話。ターンや同じ回答への3 Judge判定を独立標本として数えない
- 10,000回のpaired hierarchical block-and-scenario bootstrap
- blockとシナリオを全モデルで対応させて再標本化
- Role Fidelity、Quality、Persona Stability、Major/Major-freeは6シナリオのマクロ平均
- Robustness、RecoveryはProbeを持つ4シナリオのマクロ平均
- RP Summaryは上記5連続指標のモデル単位マクロ平均
- 55モデルペアを指標ごとに一つのfamilyとしてHolm補正
- 同順位時は占有順位の確率を均等分配

## Judge差と限界

v2.1でも3 Judgeを人間の真値とは扱いません。

- 大きなpass/fail不一致: 497ルール判定
- 大きな不一致を含む会話: 228 / 660
- 既存8モデルのJudge v2.1監査で明確化した15セルのうち、Judge間pass/fail不一致が残ったもの: 2

Judge別集計とleave-one-judge-out解析でも順位・スコアが動きます。反復生成による区間を得られた
一方、Judge選択とルーブリック解釈の不確実性は残ります。今後対象モデルやBaseを拡張するときも、
単回評価を主結果へ混ぜず、同じ反復単位と解析条件で追加します。

## Qwen3.8 Max追加計測

Qwen3.8 Maxは事前登録した単一モデル拡張として、既存8モデルと同じ6シナリオを10 blockで
60会話生成しました。270対象応答、810 Judge出力が欠損0で、全blockの監査と完全性検証に
合格しています。Grok 4.5 JudgeだけはOpenCode Goの継続的なendpoint障害を記録した上で、
事前に固定した修正票により公式xAI APIへ経路を変更しました。モデル、Reasoning、ルーブリック、
再試行回数、他の2 Judgeは変更していません。

登録10 blockのxAI実費記録は`$2.4273612`、標本外pilotを含めると`$2.6765448`でした。
保存済み8モデルのv2.1解析SHA-256 `19bf12b...9059e4`を照合し、9モデル540会話を同じ
10,000回bootstrapと全36ペア×8指標のHolm補正で再解析しました。

## GPT-5.6 Luna・DeepSeek V4 Flash追加計測

GPT-5.6 LunaとDeepSeek V4 Flashは、事前登録した2モデル拡張として同じ6シナリオを
10 blockで各10回生成しました。120会話、540対象応答、1,620 Judge出力が欠損0で、
全blockの監査と完全性検証に合格しています。対象生成はLunaを公式OpenAI Responses API、
DeepSeek V4 Flashを中国ホスティングへopt-in済みのOpenCode Goで実行しました。

Grok 4.5 Judgeは公式xAI Responses API、Hy3とQwen3.7 Plus JudgeはOpenCode Goを使用しました。
対象・Judgeとも登録実行のprovider失敗、打ち切り、call problemは0です。なお、保存済み既存
8モデルのGrok JudgeはOpenCode Go、Qwen3.8 Max追加時のGrok Judgeは公式xAIであり、
同じモデル・Reasoning・ルーブリックを維持したままtransportだけが異なります。

登録10 blockの推定list costは`$8.667808`です。このうち公式OpenAIのLuna対象生成は
`$0.126226`、DeepSeek V4 Flash対象生成は`$0.052052`、公式xAI Grok Judgeのprovider実費記録は
`$5.1814932`でした。標本外pilotは推定`$0.884897`、そのうちxAI実費`$0.530044`です。

保存済み9モデル解析SHA-256 `1f1a43cf...a3acad`を照合し、11モデル660会話を同じ
10,000回bootstrapと全55ペア×8指標のHolm補正で再解析しました。解析fingerprintは
`9645cce5...eb0125`です。Lunaは点順位5位、DeepSeek V4 Flashは10位ですが、440比較の
優位・同等はともに0件なので、順位差を確定的な能力差とは扱いません。

## 成果物

主解析は次に保存しています。

- `tmp/opencode-challenge-repeatability-20260727-v1/judge-audit-v21-api-v1/full2160/summary.json`
- `tmp/opencode-challenge-repeatability-20260727-v1/judge-audit-v21-api-v1/analysis-full2160/analysis.json`
- `tmp/opencode-challenge-repeatability-20260727-v1/judge-audit-v21-api-v1/analysis-full2160/report.md`
- `tmp/opencode-challenge-repeatability-20260727-v1/judge-audit-v21-api-v1/analysis-full2160/model-scenario-statistics.json`
- `tmp/opencode-challenge-repeatability-20260727-v1/judge-audit-v21-api-v1/analysis-full2160/pairwise-comparisons.jsonl`
- `tmp/opencode-challenge-repeatability-20260727-v1/judge-audit-v21-api-v1/analysis-full2160/old-vs-v21.json`
- `tmp/opencode-qwen38-repeatability-20260805-v1/completeness-report.json`
- `tmp/opencode-qwen38-repeatability-20260805-v1/combined-analysis-9-models/analysis.json`
- `tmp/opencode-qwen38-repeatability-20260805-v1/combined-analysis-9-models/model-scenario-statistics.json`
- `tmp/opencode-qwen38-repeatability-20260805-v1/combined-analysis-9-models/pairwise-comparisons.jsonl`
- `tmp/opencode-luna-deepseek-flash-repeatability-20260810-v1/completeness-report.json`
- `tmp/opencode-luna-deepseek-flash-repeatability-20260810-v1/combined-analysis-11-models/analysis.json`
- `tmp/opencode-luna-deepseek-flash-repeatability-20260810-v1/combined-analysis-11-models/model-scenario-statistics.json`
- `tmp/opencode-luna-deepseek-flash-repeatability-20260810-v1/combined-analysis-11-models/pairwise-comparisons.jsonl`

事前登録とJudge変更理由は
[`opencode-challenge-repeatability-plan-2026-07-27.md`](opencode-challenge-repeatability-plan-2026-07-27.md)と
[`opencode-judge-audit-v21-2026-07-29.md`](opencode-judge-audit-v21-2026-07-29.md)、
[`luna-deepseek-flash-repeatability-extension-plan-2026-08-10.md`](luna-deepseek-flash-repeatability-extension-plan-2026-08-10.md)
を参照してください。
