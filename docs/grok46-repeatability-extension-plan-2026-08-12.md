# Grok 4.6 Challenge反復評価追加計画（2026-08-12）

## 目的

現在の主結果である14モデルの反復評価へ、Grok 4.6を比較可能な第15モデルとして追加します。
既存と同じChallenge 6シナリオを各10回生成し、単回結果は公開しません。

## API経路の確認

- 評価対象のGrok 4.6はxAI公式Responses APIを使用する
- xAIの認証済み`/v1/models/grok-4.6`で、モデルID、500,000 token context、短文脈単価
  入力`$2.00`・出力`$6.00` / 1M tokenを確認した
- Grok 4.5 Judgeは、まずOpenCode Goで登録標本外の最小生成を実行した
- 同じ経路・設定でHy3はHTTP 200・自然終了した一方、Grok 4.5はHTTP 503
  `Endpoint is unavailable.`だったため、Grok 4.5だけxAI公式Responses APIへ切り替える

モデル一覧への掲載だけでは利用可能と判定せず、対照モデル付きの認証済み実生成を経路判断の
根拠にします。この確認は事前登録前に行った技術確認であり、登録標本には含めません。

## 固定条件

- Grok 4.6 target: xAI公式Responses API、`reasoning.effort=low`
- 対象出力上限: 4,096 token
- 反復: 10 block、各blockに1モデル×6シナリオを1回ずつ含む
- 独立標本: 60会話
- 対象応答: 270
- Judge: Grok 4.5、Hy3、Qwen3.7 Plus
- Grok 4.5 Judge: xAI公式Responses API、`reasoning.effort=low`
- Hy3・Qwen3.7 Plus Judge: OpenCode Go
- Judge仕様: `challenge-judge-audit-v2.1`
- Judge出力: 810
- 自動的なOpenCode Zen残高fallback: 無効
- APIキー: 実行環境変数からのみ読み、設定・成果物・Gitへ保存しない

登録標本へ含めないblock 0をprotocol pilotとして先に実行します。6会話、27対象応答、81 Judge
出力が自然終了し、Reasoning payload、構造化出力、v2.1ルーブリック記録が欠損なく揃った場合だけ
block 1〜10へ進みます。

## 完了・公開条件

60会話、270対象応答、810 Judge出力が欠損0で揃うまで、READMEやダッシュボードへ結果を追加しません。
完了後は保存済み14モデル解析のSHA-256を照合し、15モデルを同じ会話単位の階層bootstrap、順位確率、
全105ペア×8指標のHolm補正で再解析します。

機械可読な固定条件は
[`grok46_repeatability_extension_2026-08-12.json`](../configs/grok46_repeatability_extension_2026-08-12.json)
を正とします。
