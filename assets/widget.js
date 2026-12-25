/* PR TIMES 経由の「詳細のご案内」の窓。Apps Script の窓（exec?f=widget）の写しを、早く出すためにこのサイトから配る。
 * Apps Script 側と違うのは、開くまでの待ち時間（autoOpenDelayMs）を 1200 → 300 にしたところだけ。
 * 窓の文言や質問を直したときは、Apps Script 側とこのファイルの両方を直す。
 * もう1つの違い：役職は任意（「飛ばす」）。受け取り側は役職が空だと受け付けないので、飛ばした人は「（未記入）」で送る。
 * 窓の動き（開いた・何問目まで答えた・閉じた・送った）は、ページに Google アナリティクス（gtag）があればそこへ送る。無ければ何もしない。 */
(function () {
  'use strict';
  if (window.__shikumiWidget) return;
  window.__shikumiWidget = true;

  var CFG = {"endpoint":"https://script.google.com/a/shikumi-co.jp/macros/s/AKfycbz-ViCfP2HzEC_N_fgqP3K2O2iyx47-BD6POtYbLniw46Ovmf4qgUdCAY-j240BZHAl/exec","autoOpenSource":"prtimes","autoOpenDelayMs":300,"showButtonForAll":true,"buttonLabel":"詳細はこちら","title":"シクミ 詳細のご案内","privacyUrl":"https://shikumi-co.jp/","accent":"#FF4D04","navy":"#111A3A"};
  var KEY = 'shikumi_widget_';
  var QS = [
    { k: 'company', q: 'まず、ご会社名を教えてください。', label: 'ご会社名', ph: '例）株式会社〇〇', type: 'text', ac: 'organization' },
    { k: 'name', q: 'ありがとうございます。お名前を教えてください。', label: 'お名前', ph: '例）山田 太郎', type: 'text', ac: 'name' },
    { k: 'title', q: '役職を教えてください。なければ「飛ばす」を押してください。', label: '役職（任意）', ph: '例）営業部長', type: 'text', ac: 'organization-title', opt: true },
    { k: 'phone', q: '日中つながりやすいお電話番号は？', label: 'お電話番号', ph: '例）03-1234-5678', type: 'tel', ac: 'tel' },
    { k: 'email', q: '最後に、詳細をお送りするメールアドレスを教えてください。', label: 'メールアドレス', ph: '例）yamada@example.co.jp', type: 'email', ac: 'email' }
  ];

  function store(kind) {
    try { return kind === 'local' ? window.localStorage : window.sessionStorage; } catch (e) { return null; }
  }
  function get(kind, k) { var s = store(kind); try { return s ? s.getItem(KEY + k) : null; } catch (e) { return null; } }
  function set(kind, k, v) { var s = store(kind); try { if (s) s.setItem(KEY + k, v); } catch (e) { /* 保存できなくても動かす */ } }

  // どこから来たか：リンクの末尾（utm_source / utm_campaign）を読み、30日覚えておく
  var params = new URLSearchParams(window.location.search);
  var landedSource = params.get('utm_source') || '';
  var landedCampaign = params.get('utm_campaign') || '';
  if (window.SHIKUMI_TEST_ATTR) {
    landedSource = window.SHIKUMI_TEST_ATTR.source || '';
    landedCampaign = window.SHIKUMI_TEST_ATTR.campaign || '';
  }
  if (landedSource) {
    set('local', 'attr', JSON.stringify({ source: landedSource.slice(0, 40), campaign: landedCampaign.slice(0, 60), at: Date.now() }));
  }
  var attr = { source: '', campaign: '' };
  try {
    var saved = JSON.parse(get('local', 'attr') || 'null');
    if (saved && Date.now() - saved.at < 30 * 24 * 3600 * 1000) attr = saved;
  } catch (e) { /* 読めなければ「なし」 */ }

  var special = !!CFG.autoOpenSource && attr.source === CFG.autoOpenSource;
  var autoOpen = !!landedSource && landedSource === CFG.autoOpenSource && get('session', 'closed') !== '1';
  if (!special && !CFG.showButtonForAll) return;

  var SKIP = '（未記入）';
  function track(name, p) { try { if (typeof window.gtag === 'function') window.gtag('event', name, p || {}); } catch (e) { /* 数えられなくても動かす */ } }

  var st = { open: false, anim: false, answers: [], draft: '', err: '', sending: false, done: get('session', 'done') === '1' };
  if (st.done) st.answers = QS.map(function () { return ''; });

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; });
  }

  var ORG = CFG.accent || '#FF4D04', NAVY = CFG.navy || '#111A3A';
  var css = '' +
    ':host{all:initial}' +
    '*{box-sizing:border-box;font-family:"Noto Sans JP","Hiragino Sans","Hiragino Kaku Gothic ProN",Meiryo,system-ui,sans-serif}' +
    '.panel{position:fixed;z-index:2147483000;display:flex;flex-direction:column;background:#F4F4F1;color:#1A1A1A;overflow:hidden;box-shadow:0 -8px 32px rgba(0,0,0,.22);right:24px;bottom:24px;width:370px;height:min(560px,calc(100vh - 48px));border-radius:16px}' +
    '@media (max-width:600px){.panel{left:0;right:0;bottom:0;width:auto;height:min(520px,78vh);border-radius:18px 18px 0 0}}' +
    '.anim{animation:up .4s ease-out}@keyframes up{from{transform:translateY(40px);opacity:0}to{transform:none;opacity:1}}' +
    '@media (prefers-reduced-motion:reduce){.anim{animation:none}}' +
    '.ph{display:flex;align-items:center;gap:10px;padding:12px 8px 12px 14px;background:#fff;border-bottom:1px solid #E4E4E0}' +
    '.av{width:40px;height:40px;border-radius:50%;background:' + ORG + ';color:#fff;display:flex;align-items:center;justify-content:center;flex:none}' +
    '.t{flex:1;min-width:0}.t b{display:block;font-size:14px;line-height:1.4}.t span{font-size:12px;color:#5C5C58}' +
    '.prog{font-size:12px;font-weight:700;color:' + NAVY + '}' +
    '.x{width:44px;height:44px;border:0;background:none;color:#5C5C58;display:flex;align-items:center;justify-content:center;cursor:pointer;border-radius:8px}' +
    '.log{flex:1;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:10px}' +
    '.b{max-width:85%;padding:10px 12px;font-size:13px;line-height:1.7;overflow-wrap:anywhere}' +
    '.op{align-self:flex-start;background:#fff;border-radius:4px 12px 12px 12px}' +
    '.me{align-self:flex-end;background:' + NAVY + ';color:#fff;border-radius:12px 4px 12px 12px}' +
    '.done{padding:14px;border-radius:12px;background:#fff;border:1px solid #FFD2BF;display:flex;flex-direction:column;gap:8px}' +
    '.done b{font-size:15px;color:' + NAVY + '}.done p{margin:0;font-size:13px;line-height:1.7;color:#3D3D3A}' +
    '.sec{min-height:44px;border:1px solid ' + NAVY + ';border-radius:10px;background:#fff;color:' + NAVY + ';font-size:14px;font-weight:700;cursor:pointer}' +
    'form{margin:0;padding:10px 12px 12px;background:#fff;border-top:1px solid #E4E4E0;display:flex;flex-direction:column;gap:6px}' +
    'label{font-size:12px;color:#5C5C58}' +
    '.row{display:flex;gap:8px}' +
    'input{flex:1;min-width:0;min-height:44px;padding:0 12px;border:1px solid #C9C9C3;border-radius:10px;font-size:16px;color:#1A1A1A;background:#fff}' +
    '.send{width:48px;min-height:44px;border:0;border-radius:10px;background:' + NAVY + ';color:#fff;display:flex;align-items:center;justify-content:center;cursor:pointer}' +
    '.send[disabled]{opacity:.6;cursor:wait}' +
    '.err{font-size:12px;color:#B42318}' +
    '.pp{font-size:11px;line-height:1.6;color:#5C5C58}.pp a{color:' + NAVY + '}' +
    '.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}' +
    '.fab{position:fixed;z-index:2147483000;right:16px;bottom:16px;min-height:52px;padding:0 20px;border:0;border-radius:26px;background:' + ORG + ';color:#fff;font-size:18px;font-weight:700;display:flex;align-items:center;gap:8px;box-shadow:0 6px 20px rgba(0,0,0,.25);cursor:pointer}' +
    'button:focus-visible,input:focus-visible,a:focus-visible{outline:3px solid ' + ORG + ';outline-offset:2px}';

  var ICON = {
    person: '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/></svg>',
    x: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    arrow: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    chat: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M4 5h16v11H9l-5 4z"/></svg>'
  };

  var host, root;

  function render() {
    var step = st.answers.length, done = st.done || step >= QS.length, cur = QS[Math.min(step, QS.length - 1)];
    var html = '<style>' + css + '</style>';
    if (st.open) {
      var log = '<div class="b op">' + (special ? 'PR TIMES のリリースをご覧いただき、ありがとうございます。' : 'ご覧いただき、ありがとうございます。') + 'ご会社名などを入れていただくと、支援の詳細をすぐにメールでお送りします。</div>';
      if (!st.done) {
        st.answers.forEach(function (a, i) { log += '<div class="b op">' + QS[i].q + '</div><div class="b me">' + (a === SKIP ? '（飛ばしました）' : esc(a)) + '</div>'; });
      }
      if (!done) {
        log += '<div class="b op">' + cur.q + '</div>';
      } else {
        log += '<div class="done" role="status"><b>詳細をメールでお送りしました</b><p>ご入力のメールアドレスに、詳細をお送りしました。届かないときは、迷惑メールのフォルダもご確認ください。</p><button type="button" class="sec" data-act="close">閉じて、HP を見る</button></div>';
      }
      var form = done ? '' :
        '<form novalidate>' +
        '<label for="ans">' + cur.label + '</label>' +
        '<div class="row"><input id="ans" name="' + cur.k + '" type="' + cur.type + '" placeholder="' + cur.ph + '" autocomplete="' + cur.ac + '" value="' + esc(st.draft) + '"' + (st.sending ? ' disabled' : '') + '>' +
        '<button type="submit" class="send" aria-label="送る"' + (st.sending ? ' disabled' : '') + '>' + ICON.arrow + '</button></div>' +
        (cur.opt ? '<button type="button" class="sec" data-act="skip"' + (st.sending ? ' disabled' : '') + '>飛ばす</button>' : '') +
        '<div class="hp" aria-hidden="true"><label>空欄のまま<input id="website" tabindex="-1" autocomplete="off"></label></div>' +
        (st.err ? '<div class="err" role="alert">' + esc(st.err) + '</div>' : '') +
        (step === 0 ? '<div class="pp">ご入力の内容は、ご案内とご連絡にのみ使います。<a href="' + esc(CFG.privacyUrl) + '" target="_blank" rel="noopener">プライバシーポリシー</a></div>' : '') +
        '</form>';
      html += '<div class="panel' + (st.anim ? ' anim' : '') + '" role="dialog" aria-modal="false" aria-label="' + esc(CFG.title) + '">' +
        '<div class="ph"><div class="av">' + ICON.person + '</div><div class="t"><b>' + esc(CFG.title) + '</b><span>' + (special ? 'PR TIMES をご覧の方へ' : 'お気軽にどうぞ') + '</span></div>' +
        '<div class="prog">' + (done ? '完了' : (step + 1) + ' / ' + QS.length) + '</div>' +
        '<button type="button" class="x" data-act="close" aria-label="閉じる">' + ICON.x + '</button></div>' +
        '<div class="log" id="log">' + log + '</div>' + form + '</div>';
    } else {
      html += '<button type="button" class="fab" data-act="open">' + ICON.chat + esc(CFG.buttonLabel) + '</button>';
    }
    st.anim = false;
    root.innerHTML = html;
    var lg = root.getElementById('log');
    if (lg) lg.scrollTop = lg.scrollHeight;
  }

  function focusInput() { var i = root.getElementById('ans'); if (i) i.focus(); }

  function submitAll() {
    st.sending = true; st.err = ''; render();
    var data = { website: (root.getElementById('website') || {}).value || '', source: attr.source || '', campaign: attr.campaign || '', page: window.location.href.slice(0, 300), referrer: (document.referrer || '').slice(0, 300) };
    QS.forEach(function (q, i) { data[q.k] = st.answers[i]; });
    fetch(CFG.endpoint, { method: 'POST', mode: 'no-cors', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(data) })
      .then(function () {
        st.sending = false; st.done = true; set('session', 'done', '1'); track('widget_submit', { campaign: attr.campaign || '' }); render();
      })
      .catch(function () {
        st.answers.pop();
        st.draft = data.email; st.sending = false;
        st.err = '送れませんでした。通信を確かめて、もう一度送ってください。';
        render(); focusInput();
      });
  }

  function mount() {
    host = document.createElement('div');
    host.id = 'shikumi-widget';
    document.body.appendChild(host);
    root = host.attachShadow({ mode: 'open' });

    function answer(v) {
      var i = st.answers.length;
      st.answers.push(v); st.draft = ''; st.err = '';
      track('widget_answer', { step: i + 1, field: QS[i].k, skipped: v === SKIP });
      if (st.answers.length >= QS.length) { submitAll(); return; }
      render(); focusInput();
    }
    function close() {
      track('widget_close', { step: st.done ? 'done' : st.answers.length + 1 });
      st.open = false; set('session', 'closed', '1'); render();
    }

    root.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('[data-act]');
      if (!a) return;
      var act = a.getAttribute('data-act');
      if (act === 'open') { st.open = true; st.anim = true; track('widget_open', { how: 'button' }); render(); focusInput(); }
      else if (act === 'skip') { if (!st.sending) answer(SKIP); }
      else { close(); var f = root.querySelector('.fab'); if (f) f.focus(); }
    });
    root.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && st.open) close();
    });
    root.addEventListener('input', function (e) { if (e.target.id === 'ans') st.draft = e.target.value; });
    root.addEventListener('submit', function (e) {
      e.preventDefault();
      if (st.sending) return;
      var cur = QS[st.answers.length], v = st.draft.trim();
      if (!v && cur.opt) { answer(SKIP); return; }
      if (!v) { st.err = cur.label + 'を入れてください。'; render(); focusInput(); return; }
      if (cur.type === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) { st.err = 'メールアドレスの形を確かめてください。'; render(); focusInput(); return; }
      if (cur.type === 'tel' && !/^[0-9０-９+\-－()（）\s]{8,}$/.test(v)) { st.err = 'お電話番号の形を確かめてください。'; render(); focusInput(); return; }
      answer(v.slice(0, 120));
    });

    render();
    if (autoOpen && !st.done) {
      setTimeout(function () { if (!st.open) { st.open = true; st.anim = true; track('widget_open', { how: 'auto' }); render(); } }, CFG.autoOpenDelayMs || 1200);
    }
  }

  if (document.body) mount();
  else document.addEventListener('DOMContentLoaded', mount);
})();
