# GPT-5.6 Luna・DeepSeek V4 Flash Challenge反復評価追加計画（2026-08-10）

## 目的

現在の主結果である9モデルの反復評価へ、GPT-5.6 LunaとDeepSeek V4 Flashを比較可能な
第10・第11モデルとして追加します。単回評価は公開せず、既存と同じChallenge 6シナリオを
各10回生成します。

## 固定条件

- GPT-5.6 Luna: OpenAI公式Responses API、`reasoning.effort=none`
- DeepSeek V4 Flash: OpenCode Go OpenAI互換API、`reasoning_effort=low`
- 対象出力上限: 4,096 token
- 反復: 10 block、各blockに2モデル×6シナリオを1回ずつ含む
- 独立標本: 120会話
- 対象応答: 540
- Judge: Grok 4.5、Hy3、Qwen3.7 Plus
- Grok 4.5 Judge: xAI公式Responses API、`reasoning.effort=low`
- Judge仕様: `challenge-judge-audit-v2.1`
- Judge出力: 1,620
- 自動的なOpenCode Zen残高fallback: 無効
- APIキー: 実行環境変数からのみ読み、設定・成果物・Gitへ保存しない

GPT-5.6 Lunaの価格は実行計画を固定した2026-08-10時点のOpenAI公式モデルページに基づき、
入力`$0.20`、出力`$1.20` / 1M tokenとします。過去の単回評価設定と成果物は変更しません。

実行前に、登録標本へ含めない完全なblock 0をpilotとして実行します。対象本文、自然終了、
Reasoning payload、3 Judgeの構造化出力、v2.1ルーブリック記録がすべて揃った場合だけ
block 1〜10へ進みます。

## 完了・公開条件

120会話、540対象応答、1,620 Judge出力が欠損0で揃うまで、READMEやダッシュボードへ
追加しません。完了後は保存済み9モデル解析のSHA-256を照合し、11モデルを同じ会話単位の
階層bootstrap、順位確率、全55ペア×8指標のHolm補正で再解析します。

機械可読な固定条件は
[`opencode_luna_deepseek_flash_repeatability_extension_2026-08-10.json`](../configs/opencode_luna_deepseek_flash_repeatability_extension_2026-08-10.json)
を正とします。
