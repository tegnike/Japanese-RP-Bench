# 評価履歴・監査資料

この文書は、Japanese-RP-Bench v2で評価条件がどのように確定したかを時系列でたどるための
案内です。現在の使い方や結果だけを知りたい場合は、履歴を読む必要はありません。

- [リポジトリREADME](../README.md): 概要、現在の反復評価、実行方法
- [15モデル統合結果](grok46-repeatability-results-2026-08-13.md):
  現在の主結果、95%区間、順位確率、Judge差、重複Judgeの制約
- [Challenge反復評価（11モデル）](opencode-challenge-repeatability-results-2026-07-28.md):
  旧主結果。11モデル時点の95%区間、順位確率、Judge差
- [単回評価プロトコル](benchmark-v2-production-protocol.md): 過去の15モデル点推定で固定した条件
- [2026-07-25 Claude Fable 5追加評価](claude-fable-5-results-2026-07-25.md):
  1件を5回拒否後に除外し、残り35/36を完了した参考結果
- [2026-07-25 GPT-5.6 Terra・Luna追加評価](gpt-5.6-terra-luna-results-2026-07-25.md):
  2モデルとも36/36を完了した追加正式結果
- [2026-07-25 Claude Sonnet 5追加評価](claude-sonnet-5-results-2026-07-25.md):
  最新の追加正式結果
- [2026-07-25 Claude Opus 5追加評価](claude-opus-5-results-2026-07-25.md):
  Opus 5の追加正式結果
- [2026-07-24 全11モデル完了記録](benchmark-v2-production-status-2026-07-24.md):
  先行11モデルの正式結果
- [2026-07-27 再現性監査とOpenCode Go反復計測計画](repeatability-and-opencode-sampling-plan-2026-07-27.md):
  固定会話のJudge再評価結果、現行値の読み方、次段階の5生成 × 3 Judge計画

## 現在の扱い

現在のREADMEとダッシュボードの主結果は、OpenCode Go 13モデル、公式OpenAI APIの
GPT-5.6 Luna、公式xAI APIのGrok 4.6をChallenge 6シナリオで各10生成した900会話の反復評価です。Judge v2.1による
95%区間、順位確率、Judge感度、多重比較を報告します。Qwen3.7 Plusは対象とJudgeを兼ねるため、
Judge別およびleave-one-judge-outの感度分析を併記します。

2026-07-24〜25の15モデル評価は、同じ36シナリオと3 Judgeを完了しましたが、各モデル・
各シナリオ1生成の点推定です。生成分散を推定できないため「正式結果」という位置付けを撤回し、
モデル範囲の広い単回参考記録として履歴に残します。

Claude Fable 5は同条件のpilotに合格した。本文なしrefusalとなった1シナリオを同一条件で
合計5回まで再試行し、すべて拒否されたためその1件だけを除外した。残り35/36の参考値は
完了したが、15モデルの単回順位へは混ぜていない。

それ以前の結果も、設計判断、失敗原因、費用、実行方法を確認するための監査資料として保持
しています。現在の反復評価へ混ぜたり、現行設定の推奨値として扱ったりしません。

## 時系列

### 2024年: フォーク元の公開版

フォーク元は30ロール、各10往復、8指標で32モデルを比較していました。元の説明、結果、
実行方法は[フォーク元v1保存版](upstream-v1.md)に保存しています。

- [旧32モデルの会話](../conversations)
- [旧32モデルの評価結果](../evaluations)
- [2024年版を再集計する方法](benchmark-v2.md#2024年版との比較)

### 2026-07-20: v2の初期検証

Role Pack、原子ルール、長期安定性などを追加したv2について、最初のpilotと比較計測を
行いました。この段階の結果は、ユーザー役、Judge数、出力条件が現在と異なります。

- [初期pilot](pilot-results-2026-07-20.md)
- [Geminiユーザー役による比較](full-results-gemini-user-2026-07-20.md)
- [GPT-5.4 miniユーザー役による比較](full-results-openai-user-2026-07-20.md)

### 2026-07-21〜22: OpenCode Go候補の比較

OpenCode Go経由の6モデルを比較しました。7月21日の結果は対象モデルのReasoning設定が
provider既定で、7月22日の結果は最小Reasoningを明示した一方、対象出力上限が384 token
でした。どちらも現在の正式順位には使用していません。

- [2026-07-21 provider既定Reasoning結果](opencode-go-results-2026-07-21.md)
- [2026-07-22 最小Reasoning結果](opencode-go-results-2026-07-22.md)

### 2026-07-23: 正式条件の確定と計測停止

少額試行用だった対象出力上限384 tokenが全量計測にも使われ、一部の応答が途中で終了して
いたことを確認しました。旧結果を正式比較から外し、出力上限、終了理由、pilot、失敗時の
扱いを固定した正式プロトコルで最初から計測し直しました。

この日は11モデル中6モデルが完了した時点で、未完了モデルと費用を確認するため実行を停止
しています。調査内容と当時の判断は
[2026-07-23 進捗・判断記録](benchmark-v2-production-status-2026-07-23.md)に保存しています。

### 2026-07-24: 全11モデル完了

評価パイプラインと実行方法を検証し、未完了モデルを正式条件で実行しました。11モデル
すべてについて36シナリオと3 Judgeが揃い、現在の正式結果になりました。

途中失敗、再実行、費用、成果物のSHA-256、統合結果の出典は
[2026-07-24 全11モデル完了記録](benchmark-v2-production-status-2026-07-24.md)に保存しています。

### 2026-07-25: Claude Opus 5追加評価

Anthropicの新モデル`claude-opus-5`を、先行11モデルと同じ36シナリオ、対象4,096 token、
固定ユーザー役、3 Judge、最小Reasoning条件で追加評価しました。Opus 5では既定thinkingと
effortが従来Claudeと異なるため、`thinking: disabled`と`output_config.effort: low`を
明示してpilotからfresh runを行いました。

36/36、対象生成327/327、各Judge 57/57を完了し、打ち切り・provider失敗は0でした。結果、
費用、重大違反、成果物hashは
[2026-07-25 Claude Opus 5追加評価](claude-opus-5-results-2026-07-25.md)に保存しています。

### 2026-07-25: Claude Sonnet 5追加評価

同じ追加shard条件で`claude-sonnet-5`を評価した。Sonnet 5もthinking既定有効、
effort既定`high`であるため、`thinking: disabled`と`output_config.effort: low`を明示した。
36/36、対象生成327/327、各Judge 57/57を完了し、打ち切り・provider失敗は0だった。

結果、費用、重大違反、成果物hashは
[2026-07-25 Claude Sonnet 5追加評価](claude-sonnet-5-results-2026-07-25.md)に保存している。

### 2026-07-25: Claude Fable 5追加評価

`claude-fable-5`はAdaptive Thinkingを無効化できないため、最小Reasoningを
`output_config.effort: low`へ対応付けた。pilotは対象22/22、各Judge 2/2、refusal・打ち切り0で
合格した。

全量runでは`legacy_case_01`の2ターン目で本文なしrefusalが発生し、保存済みBatch結果の
`stop_details.category`は`cyber`だった。ユーザーの明示指示により入力と上限を変えず
初回込み5回まで再試行したが、5回とも同じ本文なしrefusalだった。この1シナリオ全体だけを
除外し、残り35/36を3 Judgeで評価した。RP Balance 95.645、旧8指標平均4.493は参考値であり、
正式順位対象外とした。完了範囲、未取得指標、費用、成果物hashは
[2026-07-25 Claude Fable 5追加評価](claude-fable-5-results-2026-07-25.md)に保存している。

### 2026-07-25: GPT-5.6 Terra・Luna追加評価

`gpt-5.6-terra`と`gpt-5.6-luna`を同一shardで評価した。対象2モデル、GPT-5.4 miniユーザー役、
OpenAI Judgeは通常Responses API、Gemini JudgeとClaude JudgeはBatch APIを使用した。
両モデルとも36/36、対象生成327/327、各Judge 57/57を完了し、打ち切り・provider失敗は0だった。

LunaはMajor 0、RP Summary 96.074で、15モデル統合時の正式順位1位となった。TerraはMajor 3、
RP Summary 93.817で7位となった。条件、重大違反、費用、成果物hashは
[2026-07-25 GPT-5.6 Terra・Luna追加評価](gpt-5.6-terra-luna-results-2026-07-25.md)に保存している。

### 2026-07-26〜27: Judge再現性監査と反復計測計画

正式15モデルの保存済み会話を固定し、同じ3 Judgeで2回再評価した。正式判定を含む3測定から、
Judgeだけに由来する指標変動を調べた。Persona StabilityとRobustnessは高いJudge感度を示し、
Major/Major-freeの変化によりChallenge判定だけを差し替えた順位シミュレーションで最大2位動いた。

正式値は更新せず、単一runの点推定として注意書きを追加した。次段階は有料API費用を抑えるため、
OpenCode Go 6モデルと校正済みOpenCode Judgeを使い、まず静的入力のChallenge全6件で
5生成 × 3 Judgeを実行する。監査値、優位判定、標本追加、正式Judge確認の条件は
[再現性監査とOpenCode Go反復計測計画](repeatability-and-opencode-sampling-plan-2026-07-27.md)に固定した。

### 2026-07-27〜30: 8モデルのChallenge反復評価とJudge v2.1

OpenCode Goで利用できる8モデルについて、Challenge 6シナリオを各10回生成し、480会話を
取得した。生成は10個の完全blockへ分け、同じblock・シナリオを全モデルで対応させた。

初回解析後、Judge間の重大不一致を監査し、系統的なルーブリック不足だけをv2.1で明確化した。
会話は再生成せず、保存済み2,160応答を固定3 Judgeで再評価した。6,480 Judge出力は欠損0、
失敗0で完了した。

この結果から、従来15モデルの単回点推定を主表示から外し、反復評価をREADMEとダッシュボードの
主結果に変更した。点順位は表示するが、224指標別ペアのうち事前登録条件を満たした優位判定は
0件であり、確定的なモデル優劣とは扱わない。

- [Challenge反復評価の事前登録](opencode-challenge-repeatability-plan-2026-07-27.md)
- [Judge v2.1の変更理由と再評価条件](opencode-judge-audit-v21-2026-07-29.md)
- [Challenge反復評価の確定結果](opencode-challenge-repeatability-results-2026-07-28.md)

### 2026-08-05〜07: Qwen3.8 Maxの10 block追加評価

Qwen3.8 Maxを既存8モデルと同じ6シナリオ×10生成で追加した。60会話、270対象応答、
810 Judge出力が欠損0で完了し、9モデル540会話として再解析した。Grok 4.5 JudgeはOpenCode Goの
endpoint障害が継続したため、記録済み修正票に従い公式xAI APIを使用した。他の条件は固定した。
点順位は8位、RP Summary 87.66、Major-free率63.3%で、全288指標別ペアの優位判定は0件だった。

### 2026-08-10〜11: GPT-5.6 Luna・DeepSeek V4 Flashの10 block追加評価

GPT-5.6 LunaとDeepSeek V4 Flashを、既存9モデルと同じ6シナリオ×10生成で追加した。
Lunaは公式OpenAI Responses API、DeepSeek V4 Flashは中国ホスティングへopt-in済みの
OpenCode Goを使用した。JudgeはGrok 4.5を公式xAI Responses API、Hy3とQwen3.7 Plusを
OpenCode Goで実行した。

120会話、540対象応答、1,620 Judge出力が欠損0で完了し、全10 blockの監査と完全性検証に
合格した。11モデル660会話として再解析した結果、Lunaは点順位5位、RP Summary 89.99、
Major-free率80.0%、DeepSeek V4 Flashは10位、86.62、56.7%だった。全440指標別ペアは
保留で、優位・登録範囲内の同等はともに0件だった。

### 2026-08-11〜12: Kimi K2.6・MiniMax M2.7・Qwen3.7 Plusの10 block追加評価

既存11モデルと同じChallenge 6シナリオ×10生成で3モデルを追加し、10 blockをworkers=1で完了した。
protocol pilotは18会話・81対象応答・243 Judge出力、本実行は180会話・810対象応答・2,430 Judge出力で、
いずれもv2.1、欠損0、失敗0の監査に合格した。Grok 4.5 Judgeは公式xAI Responses APIを使い、
Hy3とQwen3.7 Plus JudgeはOpenCode Goを使った。Qwen3.7 Plusは評価対象とJudgeが重複するため、
自己系列を含む集計であることを結果文書に明記した。

親11モデル解析SHA-256 `671bb9dfb3dd356e4d36291454ce5618221782e8be42c9bcfd74ae6f2eae666b`を照合し、
14モデル840会話として10,000回bootstrap、全91ペア×8指標のHolm補正で統合した。点順位はGrok 4.5、
Kimi K2.6、Hy3の順で、728比較のうち優位27件、登録範囲内の同等1件、保留700件だった。
定価換算はpilotを含めて$16.612442で、provider返却の実費は全呼び出しで未提供だった。
詳細な数値、Judge感度、成果物hashは
[2026-08-12 14モデル統合結果](opencode-kimi-minimax-qwen-plus-repeatability-results-2026-08-12.md)に保存している。

### 2026-08-13: Grok 4.6の10 block追加評価

xAI公式Responses APIのGrok 4.6を既存14モデルと同じChallenge 6シナリオ×10生成で追加した。
Grok 4.5 Judgeは最初にOpenCode Goへ認証済み最小生成を行い、Hy3が成功する同条件で
`HTTP 503: Endpoint is unavailable`だったため、事前登録どおりxAI公式APIへ切り替えた。
protocol pilotは6会話・27対象応答・81 Judge出力、本実行は60会話・270対象応答・810 Judge出力で、
いずれもv2.1、欠損0で監査に合格した。

親14モデル解析SHA-256 `156e15fe7e3f5585ee544a1f99fca8108685582b8242063596a6f115e380eab6`を照合し、
15モデル900会話として10,000回bootstrap、全105ペア×8指標のHolm補正で統合した。Grok 4.6は
点順位2位、1位確率41.37%だったが、Grok 4.5とのRP Summary比較は保留である。840比較のうち
優位30件、登録範囲内の同等6件、保留804件だった。詳細は
[2026-08-13 15モデル統合結果](grok46-repeatability-results-2026-08-13.md)に保存している。

## 履歴文書を読む際の注意

- 日付付き文書の「現在」「次回」「完了後」は、その記録日時点の意味です。
- 旧結果文書のコマンドが参照する設定ファイルは、文書作成後に更新されている場合があります。
- 現在の指標と順位規則は[指標定義](metrics.md)、実行条件は
  [正式計測プロトコル](benchmark-v2-production-protocol.md)を基準としてください。
