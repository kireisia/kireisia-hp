// ============================================================
// 相談文の下書き（法人の提携相談・マンションの一斉受付のページで使う）
//   ・「相談したいこと」を選ぶと、下書きの2行目（用件）だけを差し替える。
//     ほかの行に書き込んだ内容は、そのまま残す。
//   ・下書きはこのページの中だけで使う。URL・アクセス解析・外部には送らない。
//   ・「コピー」はお問い合わせの完了ではない（計測もしない）。
//     コピーした文章を、お問い合わせの入力画面かLINEに貼り付けて送ってもらう。
// ============================================================
(function () {
  var box = document.querySelector('[data-consult]');
  if (!box) return;
  var topic = box.querySelector('[data-consult-topic]');
  var draft = box.querySelector('[data-consult-draft]');
  var copy = box.querySelector('[data-consult-copy]');
  var status = box.querySelector('[data-consult-status]');
  if (!topic || !draft || !copy || !status) return;

  var options = Array.prototype.map.call(topic.options, function (o) { return o.text; });

  // 今の下書きに入っている用件（選択肢の文＋「。」）を探す
  function currentTopic() {
    for (var i = 0; i < options.length; i++) {
      if (draft.value.indexOf(options[i] + '。') !== -1) return options[i];
    }
    return null;
  }

  function setStatus(text) { status.textContent = text; }

  topic.addEventListener('change', function () {
    var next = topic.value + '。';
    var prev = currentTopic();
    if (prev) {
      draft.value = draft.value.replace(prev + '。', next);
    } else {
      // 用件の行が消されていた時は、1行目（見出し）の次に入れる
      var lines = draft.value.split('\n');
      if (lines.length && /^【.*】$/.test(lines[0])) {
        lines.splice(1, 0, next);
        draft.value = lines.join('\n');
      } else {
        draft.value = next + '\n' + draft.value;
      }
    }
    setStatus('');
  });

  draft.addEventListener('input', function () { setStatus(''); });

  // 戻る操作でページに戻った時、選択肢を下書きの用件に合わせる
  window.addEventListener('pageshow', function () {
    var prev = currentTopic();
    if (prev && topic.value !== prev) topic.value = prev;
  });

  function fallbackCopy() {
    draft.focus();
    draft.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
    setStatus(ok
      ? 'コピーしました。お問い合わせの入力画面かLINEに貼り付けて、送信してください。'
      : '文章を選んだ状態にしました。長押し（パソコンは右クリック）で「コピー」を選んでください。');
  }

  copy.addEventListener('click', function () {
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(draft.value).then(function () {
        setStatus('コピーしました。お問い合わせの入力画面かLINEに貼り付けて、送信してください。');
      }, fallbackCopy);
    } else {
      fallbackCopy();
    }
  });
})();
