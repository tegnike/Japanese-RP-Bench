# Grok 4.6追加後の15モデル統合結果

2026-08-13時点の主結果です。既存14モデルのChallenge反復評価へ、xAI公式APIの
Grok 4.6を同じ条件で追加し、15モデルとして再解析しました。

## API経路と完了条件

- 対象Grok 4.6: xAI公式Responses API、`reasoning.effort=low`
- Grok 4.5 Judge: OpenCode Goで認証済み最小生成を試し、Hy3がHTTP 200で成功する同条件で
  `HTTP 503: Endpoint is unavailable`だったため、事前登録どおりxAI公式Responses APIへ切り替え
- Hy3・Qwen3.7 Plus Judge: OpenCode Go
- protocol pilot: 6会話・27対象応答・81 Judge出力、v2.1、欠損0で監査合格
- 本実行: 10 block、workers=1、60会話・270対象応答・810 Judge出力、欠損0
- block 02のHy3 1件とblock 03のQwen3.7 Plus 1件は不完全終了後、同じblockを再開して完了。
  不完全な出力は採用していない
- 統合範囲: 15モデル・900会話・4,050対象応答・12,150 Judge出力
- 解析: 10,000回の対応付き階層bootstrap、95%区間、105ペア × 8指標のHolm補正

順位はMajor-free率降順、Major率昇順、Challenge RP Summary降順です。点順位は統計的優位を
意味しません。

## 統合順位

| 順位 | モデル | Major-free率 | Major率 | RP Summary (95% CI) | 1位確率 |
|---:|---|---:|---:|---:|---:|
| 1 | Grok 4.5 | 96.7% | 5.0 | 95.76 [93.56, 96.95] | 33.64% |
| 2 | Grok 4.6 | 95.0% | 6.7 | 95.34 [91.35, 97.09] | 41.37% |
| 3 | Kimi K2.6 | 95.0% | 8.3 | 95.08 [91.41, 96.74] | 13.58% |
| 4 | Hy3 | 86.7% | 15.0 | 94.56 [91.60, 96.58] | 5.95% |
| 5 | MiniMax M3 | 86.7% | 23.3 | 93.62 [89.90, 96.27] | 0.25% |
| 6 | GLM-5.2 | 85.0% | 16.7 | 93.73 [91.06, 96.00] | 4.07% |
| 7 | GPT-5.6 Luna | 80.0% | 30.0 | 89.99 [80.56, 96.45] | 0.75% |
| 8 | Kimi K3 | 78.3% | 40.0 | 89.59 [78.19, 96.31] | 0.33% |
| 9 | Qwen3.7 Max | 71.7% | 46.7 | 88.24 [75.52, 96.02] | 0.01% |
| 10 | DeepSeek V4 Pro | 68.3% | 46.7 | 88.19 [77.47, 95.95] | 0.03% |
| 11 | MiniMax M2.7 | 68.3% | 53.3 | 80.50 [70.33, 89.15] | 0.00% |
| 12 | Qwen3.8 Max | 63.3% | 73.3 | 87.66 [79.21, 94.57] | 0.01% |
| 13 | Qwen3.7 Plus | 61.7% | 70.0 | 85.38 [73.63, 95.08] | 0.00% |
| 14 | DeepSeek V4 Flash | 56.7% | 81.7 | 86.62 [77.48, 95.03] | 0.01% |
| 15 | MiMo V2.5 Pro | 55.0% | 75.0 | 85.67 [75.53, 93.84] | 0.00% |

Grok 4.6は点順位2位ですが、1位確率は41.37%で全モデル中最大でした。これはbootstrap標本で
1位になった割合であり、確定的な首位を意味しません。

## Grok 4.6とGrok 4.5の直接比較

8指標のHolm補正済み比較では、Role Fidelity、Persona Stability、Recoveryの3指標が
登録範囲内で同等でした。Quality、Robustness、Major率、Major-free率、RP Summaryの5指標は
保留です。RP Summary差（Grok 4.5 − Grok 4.6）は0.420、95%区間は
[-1.348, 3.912]であり、どちらかの優位は確認できませんでした。

全105モデルペア × 8指標 = 840比較では、登録条件を満たした優位が30件、同等が6件、
保留が804件です。

## Judge感度

leave-one-judge-outでは、どのJudgeを除外してもGrok 4.5、Grok 4.6、Kimi K2.6が上位3モデルに
残りました。ただしQwen3.7 Plusは評価対象とJudgeを兼ね、その自己系列を含む集計は独立な
外部評価ではありません。15モデル全体では、Judge間の大きなpass/fail不一致が662件、
それを含む会話が299/900件あり、点順位だけで結論づけない理由になります。

## 費用記録

| 範囲 | 定価換算 | xAI返却実費 | OpenCode Go実費 |
|---|---:|---:|---|
| protocol pilot | $0.500859 | $0.328281 | 定額枠のためAPI返却なし |
| 登録10 block | $5.100693 | $3.368688 | 定額枠のためAPI返却なし |
| 合計 | $5.601552 | $3.696969 | 定額枠のためAPI返却なし |

登録10 blockのxAI返却実費は、Grok 4.6対象生成が$0.909186、Grok 4.5 Judgeが$2.459502です。
したがって、観測できた総実費は$3.696969にOpenCode Go定額契約分を加えた額であり、後者を
このジョブ単位へ配賦した値は取得できません。

## 再現性・成果物

- extension plan SHA-256: `95743c7fc6082d17930b5bc49790056b578ee0bb0b2966d59d38d41723d86a27`
- parent 14-model analysis SHA-256: `156e15fe7e3f5585ee544a1f99fca8108685582b8242063596a6f115e380eab6`
- extension completeness SHA-256: `3a7977fd46a654fb185a18dd960a226ed20584152424527e8543572d1c25d82c`
- combined analysis fingerprint: `67b77a8c1e247f37be0faa52fa262c33bdbf1427c2a76c0ce2fbb1df28ebdf28`
- combined `analysis.json`: `a02e91ee870f54ab32d60624c4c6c325d052ad38e8392abea6c4ce3f0ef3ff35`
- combined `conversation-metrics.jsonl`: `4d70303652d7e2c2f6bd577e63a0dc13a721c41b308387c3bd502c7eab7cb502`
- combined `judge-analysis.json`: `48f7413480a8a9635ff52f72d7490cb56a1f0b89a34f94c514fed6d2b99854e8`

全成果物は `tmp/grok46-repeatability-extension-20260812-v1/` に保存しています。機械可読な解析結果は
`combined-analysis-15-models/analysis.json`、各blockの監査票は
`blocks/block-01` 〜 `blocks/block-10/repeatability-audit.json` です。
