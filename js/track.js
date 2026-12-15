// ============================================================
// お問い合わせの入口の計測（Google アナリティクスに記録する）
//   どのページの、どのボタンから問い合わせにつながったかを数えるための仕組み。
//   記録するもの（個人の情報は送らない。押された場所とページだけ）:
//     tel_click          … 電話番号のボタン・リンクが押された
//     line_click         … LINE のボタン・リンクが押された
//     contact_form_click … お問い合わせの入力画面へのボタン・リンクが押された
//     generate_lead      … お問い合わせの入力画面から送信が終わった（送信後のページを開いた）
//   それぞれに link_place（ヘッダー・フッター・画面下の固定ボタン・本文）を付ける。
//   ページは Google アナリティクスが自動で記録する（「ページの場所」で分かる）。
// ============================================================
(function () {
  function send(name, params) {
    if (typeof window.gtag !== 'function') return;
    window.gtag('event', name, params || {});
  }

  function placeOf(el) {
    if (el.closest('header')) return 'ヘッダー';
    if (el.closest('footer')) return 'フッター';
    for (var node = el; node && node !== document.body; node = node.parentElement) {
      if (window.getComputedStyle(node).position === 'fixed') return '画面下の固定ボタン';
    }
    return '本文';
  }

  function kindOf(href) {
    if (/^tel:/i.test(href)) return 'tel_click';
    if (/^https:\/\/(page\.line\.me|lin\.ee|line\.me)\//i.test(href)) return 'line_click';
    if (/(^|\/)contact\.html(\?|#|$)/i.test(href)) return 'contact_form_click';
    return null;
  }

  document.addEventListener('click', function (event) {
    var link = event.target.closest && event.target.closest('a[href]');
    if (!link) return;
    var kind = kindOf(link.getAttribute('href') || '');
    if (!kind) return;
    // お問い合わせのページの中で、同じページの入力欄へ移るだけのリンクは数えない
    if (kind === 'contact_form_click' && /(^|\/)contact\.html$/i.test(location.pathname) && /#/.test(link.getAttribute('href'))) return;
    send(kind, { link_place: placeOf(link) });
  }, true);

  // 送信後のページ（thanks.html）を開いた＝入力画面からの問い合わせが届いた
  if (/(^|\/)thanks\.html$/i.test(location.pathname)) {
    send('generate_lead', { method: 'お問い合わせの入力画面' });
  }
})();
