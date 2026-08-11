/* eslint-disable @next/next/no-html-link-for-pages -- vinext currently hydrates next/link with a duplicate React runtime. */

export function SiteHeader() {
  return (
    <header className="site-header">
      <div className="site-header-inner">
        <a className="site-brand" href="/" aria-label="Japanese-RP-Bench ホーム">
          <span className="site-brand-mark" aria-hidden>
            RP
          </span>
          <span>
            <strong>Japanese-RP-Bench</strong>
            <small>日本語ロールプレイLLM評価</small>
          </span>
        </a>
        <nav className="site-nav" aria-label="メインナビゲーション">
          <a href="/">結果を見る</a>
          <a href="/evaluation">評価のしくみ</a>
        </nav>
      </div>
    </header>
  );
}
