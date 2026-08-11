import Link from "next/link";

export function SiteHeader() {
  return (
    <header className="site-header">
      <div className="site-header-inner">
        <Link className="site-brand" href="/" aria-label="Japanese-RP-Bench ホーム">
          <span className="site-brand-mark" aria-hidden>
            RP
          </span>
          <span>
            <strong>Japanese-RP-Bench</strong>
            <small>日本語ロールプレイLLM評価</small>
          </span>
        </Link>
        <nav className="site-nav" aria-label="メインナビゲーション">
          <Link href="/">結果を見る</Link>
          <Link href="/evaluation">評価のしくみ</Link>
        </nav>
      </div>
    </header>
  );
}
