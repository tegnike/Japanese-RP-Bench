import type { Metadata } from "next";
import { headers } from "next/headers";
import { EvaluationGuide } from "./evaluation-guide";

export async function generateMetadata(): Promise<Metadata> {
  const requestHeaders = await headers();
  const host =
    requestHeaders.get("x-forwarded-host") ??
    requestHeaders.get("host") ??
    "japanese-rp-bench.tegnike.chatgpt.site";
  const protocol =
    requestHeaders.get("x-forwarded-proto") ??
    (host.startsWith("localhost") ? "http" : "https");
  const imageUrl = `${protocol}://${host}/og.png`;

  return {
    title: "評価方法 — Japanese-RP-Bench",
    description:
      "6つのシナリオ、モデルへの入力、3つのLLM Judge、スコア集計まで、Japanese-RP-Benchの評価過程を実例で解説します。",
    openGraph: {
      title: "Japanese-RP-Bench — 評価方法",
      description:
        "ロール定義、会話生成、3 Judgeの判定、反復集計から構成される評価方法を説明します。",
      images: [{ url: imageUrl, width: 1734, height: 907 }],
      type: "website",
    },
    twitter: {
      card: "summary_large_image",
      title: "Japanese-RP-Bench — 評価方法",
      description: "モデル入力、LLM Judgeの判定、スコア集計方法を実例とともに説明します。",
      images: [imageUrl],
    },
  };
}

export default function EvaluationPage() {
  return <EvaluationGuide />;
}
