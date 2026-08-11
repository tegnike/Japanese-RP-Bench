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
    title: "評価のしくみ — Japanese-RP-Bench",
    description:
      "6つのシナリオ、モデルへの入力、3つのLLM Judge、スコア集計まで、Japanese-RP-Benchの評価過程を実例で解説します。",
    openGraph: {
      title: "Japanese-RP-Bench — 評価のしくみ",
      description:
        "ロール定義から会話生成、3 Judgeの判定、反復集計までを視覚的にたどれます。",
      images: [{ url: imageUrl, width: 1734, height: 907 }],
      type: "website",
    },
    twitter: {
      card: "summary_large_image",
      title: "Japanese-RP-Bench — 評価のしくみ",
      description: "モデルに何を答えさせ、Judgeが何を見ているのかを実例で解説。",
      images: [imageUrl],
    },
  };
}

export default function EvaluationPage() {
  return <EvaluationGuide />;
}
