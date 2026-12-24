/* シクミHP フォーム送信（お問い合わせ／資料DL）
   「詳細のご案内」の窓と同じ Apps Script に送る。Apps Script がシートに記録し、社内に通知し、自動返信を送る。
   受け取れたと返ってきたときだけ「送信しました」を出す。送れなかったときは info@ への連絡をお願いする文を出す。 */
(function () {
  var FORM_ENDPOINT = 'https://script.google.com/a/shikumi-co.jp/macros/s/AKfycbz-ViCfP2HzEC_N_fgqP3K2O2iyx47-BD6POtYbLniw46Ovmf4qgUdCAY-j240BZHAl/exec';
  // PR TIMES などから来た人は、窓と同じく「どこから来たか」を30日覚えている
  function attr() {
    try {
      var a = JSON.parse(localStorage.getItem('shikumi_widget_attr') || 'null');
      if (a && Date.now() - a.at < 2592e6) return a;
    } catch (e) { /* 読めなければ「なし」 */ }
    return {};
  }
  document.querySelectorAll('form.form').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var btn = f.querySelector('button[type="submit"]');
      if (btn && btn.disabled) return;
      var data = {}, a = attr();
      new FormData(f).forEach(function (v, k) { if (k !== 'doc') data[k] = String(v); });
      // 希望資料は、チェックした項目の名前で送る
      data.doc = [].map.call(f.querySelectorAll('input[name="doc"]:checked'), function (c) { return c.parentNode.textContent.trim(); }).join('、');
      data.page = location.href.slice(0, 300);
      data.referrer = (document.referrer || '').slice(0, 300);
      data.source = a.source || '';
      data.campaign = a.campaign || '';
      if (btn) btn.disabled = true;
      f.setAttribute('data-sent', '0');
      fetch(FORM_ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(data) })
        .then(function (r) { return r.json(); })
        .then(function (j) { f.setAttribute('data-sent', j && j.ok ? '1' : '2'); })
        .catch(function () { f.setAttribute('data-sent', '2'); })
        .then(function () { if (btn) btn.disabled = f.getAttribute('data-sent') === '1'; });
    });
  });
})();
