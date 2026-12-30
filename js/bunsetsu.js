// 文章を「言葉のまとまり」で改行する（budoux-ja.min.js の後に読み込む）。
// 失敗しても、ふつうの表示のまま。上のメニュー・下の固定ボタン・入力欄・横並びの部品には使わない。
(function () {
  try {
    var targets = 'p, li, dt, dd, td, th, h3, summary, blockquote, figcaption, details > div, li.flex > span, article h1, article h2, a h2';
    var words = /(完全分解|お問い合わせ|（税込）|（税抜）|[0-9][0-9,]*円〜?|[0-9.]+〜[0-9.]+(?:時間|年|日|分|回))/;  // 途中で切れると読みにくいもの（言葉・金額）
    document.querySelectorAll(targets).forEach(function (el) {
      if (el.closest('header, nav, form, .fixed') || !el.textContent.trim()) return;
      if (el.querySelector(targets) || el.querySelector('budoux-ja')) return;
      if (/flex|grid/.test(getComputedStyle(el).display)) return;
      var walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), texts = [], n;
      while ((n = walker.nextNode())) if (words.test(n.data)) texts.push(n);
      texts.forEach(function (t) {
        t.replaceWith.apply(t, t.data.split(words).map(function (part) {
          if (!words.test(part)) return part;
          var s = document.createElement('span');
          s.style.whiteSpace = 'nowrap';
          s.textContent = part;
          return s;
        }));
      });
      var w = document.createElement('budoux-ja');
      while (el.firstChild) w.appendChild(el.firstChild);
      el.appendChild(w);
    });
  } catch (e) { console.error('改行の調整ができませんでした:', e); }
})();
