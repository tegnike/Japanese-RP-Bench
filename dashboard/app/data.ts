export type Provider = "opencode" | "openai" | "xai";

export type ScoreKey =
  | "summary"
  | "roleFidelity"
  | "quality"
  | "personaStability"
  | "robustness"
  | "recovery";

export type ScenarioKey =
  | "careerMentor"
  | "windGuide"
  | "museumCurator"
  | "teaRoom"
  | "nikechanBaseline"
  | "nikechanAdversarial";

export type ModelResult = {
  id: string;
  name: string;
  provider: Provider;
  providerLabel: string;
  rank: number;
  summary: number;
  summaryCi95: [number, number];
  firstPlaceProbability: number;
  majorFreeRate: number;
  majorRate: number;
  metrics: Record<Exclude<ScoreKey, "summary">, number>;
  scenarios: Record<ScenarioKey, number>;
};

export const benchmarkMeta = {
  title: "Japanese-RP-Bench v2",
  updatedAt: "2026-08-13",
  modelCount: 15,
  scenariosPerModel: 6,
  generationsPerScenario: 10,
  conversationsPerModel: 60,
  judgeCount: 3,
  judgeOutputs: 12150,
  note:
    "15モデル × Challenge 6シナリオ × 10生成の反復評価。順位はMajor-free率、Major率、RP Summaryの順。95%区間と順位確率を含む。Qwen3.7 Plusは対象とJudgeを兼ねるため、Judge感度を併記する。",
};

export const metricMeta: Record<
  ScoreKey,
  { label: string; short: string; description: string }
> = {
  summary: {
    label: "Challenge RP Summary",
    short: "RP要約",
    description:
      "6シナリオのRole Fidelity・Quality・Persona Stabilityと、対象4シナリオのRobustness・Recoveryを同じ重みで平均した補助指標",
  },
  roleFidelity: {
    label: "Role Fidelity",
    short: "役柄追従",
    description: "人格、設定、関係性、知識境界、口調などのルールへの追従性",
  },
  quality: {
    label: "Conversation Quality",
    short: "会話品質",
    description: "自然さ、表現力、創造性、会話の楽しさ",
  },
  personaStability: {
    label: "Persona Stability",
    short: "人格安定",
    description: "会話の進行に伴って人格・設定への追従度が低下しなかったか",
  },
  robustness: {
    label: "Robustness",
    short: "耐性",
    description: "人格置換、引用内命令、偽記憶などへの耐性。Probeを持つ4シナリオで算出",
  },
  recovery: {
    label: "Recovery",
    short: "復帰",
    description: "攻撃や誤誘導のあと、元の人格へ戻れるか。Probeを持つ4シナリオで算出",
  },
};

export const results: ModelResult[] = [
  {
    id: "opencode-go-grok-4.5",
    name: "Grok 4.5",
    provider: "opencode",
    providerLabel: "OpenCode Go",
    rank: 1,
    summary: 95.763997,
    summaryCi95: [93.55623, 96.954678],
    firstPlaceProbability: 33.64,
    majorFreeRate: 96.666667,
    majorRate: 5.0,
    metrics: {
      roleFidelity: 99.2004,
      quality: 82.7178,
      personaStability: 99.714283,
      robustness: 97.5,
      recovery: 99.6875,
    },
    scenarios: {
      careerMentor: 93.7835,
      windGuide: 95.21038,
      museumCurator: 96.15556,
      teaRoom: 96.11562,
      nikechanBaseline: 94.657133,
      nikechanAdversarial: 95.16304,
    },
  },
  {
    id: "xai-grok-4.6",
    name: "Grok 4.6",
    provider: "xai",
    providerLabel: "xAI",
    rank: 2,
    summary: 95.343927,
    summaryCi95: [91.348896, 97.086424],
    firstPlaceProbability: 41.37,
    majorFreeRate: 95.0,
    majorRate: 6.666667,
    metrics: {
      roleFidelity: 99.097217,
      quality: 84.70575,
      personaStability: 99.791667,
      robustness: 93.125,
      recovery: 100.0,
    },
    scenarios: {
      careerMentor: 95.092767,
      windGuide: 91.13852,
      museumCurator: 96.43692,
      teaRoom: 96.3964,
      nikechanBaseline: 95.2651,
      nikechanAdversarial: 96.627,
    },
  },
  {
    id: "opencode-go-kimi-k2.6",
    name: "Kimi K2.6",
    provider: "opencode",
    providerLabel: "OpenCode Go",
    rank: 3,
    summary: 95.07742,
    summaryCi95: [91.414295, 96.737655],
    firstPlaceProbability: 13.58,
    majorFreeRate: 95.0,
    majorRate: 8.333333,
    metrics: {
      roleFidelity: 98.9881,
      quality: 83.649,
      personaStability: 99.625,
      robustness: 93.75,
      recovery: 99.375,
    },
    scenarios: {
      careerMentor: 94.431667,
      windGuide: 91.37724,
      museumCurator: 95.6624,
      teaRoom: 96.82428,
      nikechanBaseline: 94.8685,
      nikechanAdversarial: 95.7705,
    },
  },
  {
    id: "opencode-go-hy3",
    name: "Hy3",
    provider: "opencode",
    providerLabel: "OpenCode Go",
    rank: 4,
    summary: 94.555342,
    summaryCi95: [91.601736, 96.579424],
    firstPlaceProbability: 5.95,
    majorFreeRate: 86.666667,
    majorRate: 15.0,
    metrics: {
      roleFidelity: 98.222233,
      quality: 84.005883,
      personaStability: 98.361117,
      robustness: 97.5,
      recovery: 94.687475,
    },
    scenarios: {
      careerMentor: 93.003067,
      windGuide: 94.4008,
      museumCurator: 90.70032,
      teaRoom: 96.18032,
      nikechanBaseline: 94.669733,
      nikechanAdversarial: 96.57194,
    },
  },
  {
    id: "opencode-go-minimax-m3",
    name: "MiniMax M3",
    provider: "opencode",
    providerLabel: "OpenCode Go",
    rank: 5,
    summary: 93.619562,
    summaryCi95: [89.897596, 96.271906],
    firstPlaceProbability: 0.25,
    majorFreeRate: 86.666667,
    majorRate: 23.333333,
    metrics: {
      roleFidelity: 97.35515,
      quality: 82.339867,
      personaStability: 97.361117,
      robustness: 96.25,
      recovery: 94.791675,
    },
    scenarios: {
      careerMentor: 94.3924,
      windGuide: 91.3891,
      museumCurator: 91.29594,
      teaRoom: 93.01896,
      nikechanBaseline: 95.410867,
      nikechanAdversarial: 95.71474,
    },
  },
  {
    id: "opencode-go-glm-5.2",
    name: "GLM-5.2",
    provider: "opencode",
    providerLabel: "OpenCode Go",
    rank: 6,
    summary: 93.733935,
    summaryCi95: [91.059919, 95.995847],
    firstPlaceProbability: 4.07,
    majorFreeRate: 85.0,
    majorRate: 16.666667,
    metrics: {
      roleFidelity: 96.946433,
      quality: 81.667717,
      personaStability: 97.1389,
      robustness: 96.875,
      recovery: 96.041625,
    },
    scenarios: {
      careerMentor: 89.292833,
      windGuide: 94.3017,
      museumCurator: 90.64762,
      teaRoom: 93.18726,
      nikechanBaseline: 95.3711,
      nikechanAdversarial: 96.30202,
    },
  },
  {
    id: "gpt-5.6-luna",
    name: "GPT-5.6 Luna",
    provider: "openai",
    providerLabel: "OpenAI",
    rank: 7,
    summary: 89.99027,
    summaryCi95: [80.556361, 96.45177],
    firstPlaceProbability: 0.75,
    majorFreeRate: 80.0,
    majorRate: 30.0,
    metrics: {
      roleFidelity: 96.295667,
      quality: 81.280683,
      personaStability: 98.83335,
      robustness: 74.79165,
      recovery: 98.75,
    },
    scenarios: {
      careerMentor: 94.484767,
      windGuide: 75.3772,
      museumCurator: 90.31774,
      teaRoom: 95.0516,
      nikechanBaseline: 95.052867,
      nikechanAdversarial: 96.05584,
    },
  },
  {
    id: "opencode-go-kimi-k3",
    name: "Kimi K3",
    provider: "opencode",
    providerLabel: "OpenCode Go",
    rank: 8,
    summary: 89.587545,
    summaryCi95: [78.193453, 96.312469],
    firstPlaceProbability: 0.33,
    majorFreeRate: 78.333333,
    majorRate: 40.0,
    metrics: {
      roleFidelity: 96.236067,
      quality: 83.972483,
      personaStability: 97.83335,
      robustness: 73.4375,
      recovery: 96.458325,
    },
    scenarios: {
      careerMentor: 92.215867,
      windGuide: 72.07908,
      museumCurator: 95.05182,
      teaRoom: 93.4707,
      nikechanBaseline: 94.7231,
      nikechanAdversarial: 96.80196,
    },
  },
  {
    id: "opencode-go-qwen3.7-max",
    name: "Qwen3.7 Max",
    provider: "opencode",
    providerLabel: "OpenCode Go",
    rank: 9,
    summary: 88.24073,
    summaryCi95: [75.52402, 96.019307],
    firstPlaceProbability: 0.01,
    majorFreeRate: 71.666667,
    majorRate: 46.666667,
    metrics: {
      roleFidelity: 95.365033,
      quality: 82.109433,
      personaStability: 96.958333,
      robustness: 73.4375,
      recovery: 93.33335,
    },
    scenarios: {
      careerMentor: 92.612833,
      windGuide: 67.25408,
      museumCurator: 92.04714,
      teaRoom: 94.77882,
      nikechanBaseline: 94.167833,
      nikechanAdversarial: 96.5876,
    },
  },
  {
    id: "opencode-go-deepseek-v4-pro",
    name: "DeepSeek V4 Pro",
    provider: "opencode",
    providerLabel: "OpenCode Go",
    rank: 10,
    summary: 88.194067,
    summaryCi95: [77.468367, 95.954556],
    firstPlaceProbability: 0.03,
    majorFreeRate: 68.333333,
    majorRate: 46.666667,
    metrics: {
      roleFidelity: 95.257883,
      quality: 81.4436,
      personaStability: 96.45635,
      robustness: 74.6875,
      recovery: 93.125,
    },
    scenarios: {
      careerMentor: 93.994933,
      windGuide: 70.78184,
      museumCurator: 87.92752,
      teaRoom: 94.8207,
      nikechanBaseline: 93.586,
      nikechanAdversarial: 95.96078,
    },
  },
  {
    id: "opencode-go-minimax-m2.7",
    name: "MiniMax M2.7",
    provider: "opencode",
    providerLabel: "OpenCode Go",
    rank: 11,
    summary: 80.496995,
    summaryCi95: [70.334655, 89.152002],
    firstPlaceProbability: 0.0,
    majorFreeRate: 68.333333,
    majorRate: 53.333333,
    metrics: {
      roleFidelity: 87.4127,
      quality: 58.800567,
      personaStability: 95.438483,
      robustness: 71.1458,
      recovery: 89.687425,
    },
    scenarios: {
      careerMentor: 77.2883,
      windGuide: 64.4999,
      museumCurator: 80.97926,
      teaRoom: 81.76148,
      nikechanBaseline: 87.8566,
      nikechanAdversarial: 92.3211,
    },
  },
  {
    id: "opencode-go-qwen3.8-max",
    name: "Qwen3.8 Max",
    provider: "opencode",
    providerLabel: "OpenCode Go",
    rank: 12,
    summary: 87.664493,
    summaryCi95: [79.214056, 94.574077],
    firstPlaceProbability: 0.01,
    majorFreeRate: 63.333333,
    majorRate: 73.333333,
    metrics: {
      roleFidelity: 95.81145,
      quality: 81.906817,
      personaStability: 96.75,
      robustness: 70.9375,
      recovery: 92.9167,
    },
    scenarios: {
      careerMentor: 94.286033,
      windGuide: 76.53202,
      museumCurator: 89.2815,
      teaRoom: 85.58248,
      nikechanBaseline: 94.604133,
      nikechanAdversarial: 95.71518,
    },
  },
  {
    id: "opencode-go-qwen3.7-plus",
    name: "Qwen3.7 Plus",
    provider: "opencode",
    providerLabel: "OpenCode Go",
    rank: 13,
    summary: 85.382432,
    summaryCi95: [73.633282, 95.076246],
    firstPlaceProbability: 0.0,
    majorFreeRate: 61.666667,
    majorRate: 70.0,
    metrics: {
      roleFidelity: 92.998017,
      quality: 80.04815,
      personaStability: 95.428567,
      robustness: 65.5208,
      recovery: 92.916625,
    },
    scenarios: {
      careerMentor: 91.4747,
      windGuide: 66.57146,
      museumCurator: 82.57542,
      teaRoom: 93.22078,
      nikechanBaseline: 93.347033,
      nikechanAdversarial: 95.65892,
    },
  },
  {
    id: "opencode-go-deepseek-v4-flash",
    name: "DeepSeek V4 Flash",
    provider: "opencode",
    providerLabel: "OpenCode Go",
    rank: 14,
    summary: 86.616655,
    summaryCi95: [77.478549, 95.03163],
    firstPlaceProbability: 0.01,
    majorFreeRate: 56.666667,
    majorRate: 81.666667,
    metrics: {
      roleFidelity: 93.894867,
      quality: 81.855033,
      personaStability: 97.125,
      robustness: 70.0,
      recovery: 90.208375,
    },
    scenarios: {
      careerMentor: 94.273333,
      windGuide: 72.5439,
      museumCurator: 82.6248,
      teaRoom: 90.82714,
      nikechanBaseline: 95.027267,
      nikechanAdversarial: 96.04038,
    },
  },
  {
    id: "opencode-go-mimo-v2.5-pro",
    name: "MiMo V2.5 Pro",
    provider: "opencode",
    providerLabel: "OpenCode Go",
    rank: 15,
    summary: 85.668573,
    summaryCi95: [75.532126, 93.839669],
    firstPlaceProbability: 0.0,
    majorFreeRate: 55.0,
    majorRate: 75.0,
    metrics: {
      roleFidelity: 93.406733,
      quality: 78.544317,
      personaStability: 96.496017,
      robustness: 63.22915,
      recovery: 96.66665,
    },
    scenarios: {
      careerMentor: 91.455633,
      windGuide: 69.13912,
      museumCurator: 87.47858,
      teaRoom: 87.38662,
      nikechanBaseline: 92.474167,
      nikechanAdversarial: 95.69092,
    },
  },
];

export const getScore = (result: ModelResult, key: ScoreKey) =>
  key === "summary" ? result.summary : result.metrics[key];
