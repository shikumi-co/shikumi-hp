"""shikumi-co.jp のページを作るスクリプト（このファイルがサイトの元データ）。

  python3 _src/build.py            … 確認用を _src/preview/ に作る（公開されない）
  PROD=1 python3 _src/build.py     … 本番用をリポジトリ直下に書き出す（push すると公開される）

使い方と文言・デザインのルールは .github/README.md を参照。
"""
import pathlib, shutil, os, re, json
D = pathlib.Path(__file__).parent
PROD = bool(os.environ.get('PROD'))
OUT = D.parent if PROD else D / 'preview'
SITE = 'https://shikumi-co.jp'
PAGES = []
A = OUT / 'assets'
A.mkdir(parents=True, exist_ok=True)
for f in (D / 'assets').iterdir(): shutil.copy(f, A / f.name)

INK, DARK, O = '#111a3a', '#101a44', '#ff4b00'
EM = 'background:linear-gradient(90deg,#ff4b00 0%,#b23a4e 55%,#16226b 100%);-webkit-background-clip:text;background-clip:text;color:transparent'
LOGO = ('<svg width="26" height="26" viewBox="0 0 200 200" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="18" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M 152 28 L 69 28 A 46.5 46.5 0 0 0 69 121 L 115 121"/><path d="M 79 75 L 132 75 A 47 47 0 0 1 132 169 L 49 169"/></g></svg>')

def mark(uid):
    return ('<svg class="mk draw" viewBox="0 0 200 200" aria-hidden="true"><defs>'
            '<linearGradient id="%s1" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff4b00"/><stop offset="1" stop-color="#16226b"/></linearGradient>'
            '<linearGradient id="%s2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#16226b"/><stop offset="1" stop-color="#ff4b00"/></linearGradient></defs>'
            '<g fill="none" stroke-width="30" stroke-linecap="butt" stroke-linejoin="round">'
            '<path pathLength="1" stroke="url(#%s1)" d="M 152 28 L 69 28 A 46.5 46.5 0 0 0 69 121 L 115 121"/>'
            '<path pathLength="1" stroke="url(#%s2)" d="M 79 75 L 132 75 A 47 47 0 0 1 132 169 L 49 169"/></g></svg>') % (uid, uid, uid, uid)

CSS = """
*{box-sizing:border-box}
:root{--ink:INK;--muted:#5d636e;--line:#e2e4e9;--g:#f5f6f8;--o:#ff4b00;--dark:DARK}
html{scroll-behavior:smooth}
body{margin:0;font-family:"Noto Sans JP","Hiragino Kaku Gothic ProN","Hiragino Sans","Yu Gothic",sans-serif;font-size:16px;line-height:1.95;color:var(--ink);background:#fff;letter-spacing:.03em;-webkit-font-smoothing:antialiased;overflow-x:hidden}
a{color:inherit;text-decoration:none}
img{max-width:100%}
p{margin:0}
.w{max-width:1160px;margin:0 auto;padding-inline:clamp(20px,5vw,56px)}
.sec{padding-block:clamp(64px,8vw,120px);position:relative}
.h2{font-size:clamp(1.7rem,4vw,2.9rem);font-weight:900;line-height:1.5;letter-spacing:.04em;margin:0;word-break:keep-all;overflow-wrap:anywhere}
.h2 em,.hero h1 em,.ph h1 em{font-style:normal;EMCSS}
.h3{font-size:clamp(1.25rem,2.6vw,1.75rem);font-weight:900;line-height:1.55;margin:0}
.lead{color:var(--muted);max-width:36em;margin-top:18px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;font:inherit;font-size:.92rem;font-weight:700;letter-spacing:.06em;white-space:nowrap;padding:16px 30px;border-radius:999px;border:1.5px solid transparent;cursor:pointer;transition:filter .2s,transform .2s}
.btn:hover{filter:brightness(.95)}
.btn-fill{background:var(--o);border-color:var(--o);color:#fff}
.btn-line{border-color:var(--ink);color:var(--ink);background:#fff}
.btn-gh{border-color:#fff;color:#fff;background:transparent}
.arrow{display:inline-flex;align-items:center;gap:14px;font-weight:700}
.arrow i{font-style:normal;width:46px;height:46px;border-radius:50%;background:var(--ink);color:#fff;display:grid;place-items:center;transition:transform .3s}
.arrow:hover i{transform:translateX(4px)}
.mk{display:block}
.mk path{stroke-dasharray:1;stroke-dashoffset:0}
.js .mk.draw path{stroke-dashoffset:1}
.js .mk.draw.go path{animation:mkdraw .95s cubic-bezier(.65,0,.2,1) forwards}
.js .mk.draw.go path:nth-of-type(2){animation-delay:.55s}
@keyframes mkdraw{to{stroke-dashoffset:0}}
.js .rv{opacity:0;transform:translateY(34px);transition:opacity .9s cubic-bezier(.2,.7,.2,1),transform .9s cubic-bezier(.2,.7,.2,1);transition-delay:var(--dl,0s)}
.js .rv.on{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){.js .rv{opacity:1;transform:none;transition:none}.js .mk.draw path{stroke-dashoffset:0;animation:none}}

/* header */
.hd{position:fixed;left:0;right:0;top:0;z-index:30;transition:background .35s,box-shadow .35s}
.hd.sc,.hd.open{background:rgba(255,255,255,.95);backdrop-filter:blur(10px);box-shadow:0 1px 0 rgba(17,26,58,.08)}
.hd .w{display:flex;align-items:center;justify-content:space-between;gap:16px;height:76px}
.logo{display:flex;align-items:center;gap:9px;font-weight:900;letter-spacing:.08em;font-size:1rem}
.logo svg{color:var(--o)}
.nav{display:flex;gap:clamp(14px,2.4vw,34px);font-size:.88rem;font-weight:700}
.nav a{padding:6px 2px;border-bottom:2px solid transparent}
.nav a:hover,.nav a[aria-current]{border-color:var(--o)}
.hr{display:flex;align-items:center;gap:10px}
.hr .btn{padding:11px 24px;font-size:.82rem}
.mb{display:none;background:none;border:1.5px solid currentColor;border-radius:999px;padding:9px 16px;font:inherit;font-size:.78rem;font-weight:700;letter-spacing:.08em;color:var(--ink);cursor:pointer}
.mn{display:none;background:#fff;border-top:1px solid var(--line)}
.hd.open .mn{display:block}
.mn a{display:block;padding:14px clamp(20px,5vw,56px);border-bottom:1px solid var(--line);font-weight:700}
@media (max-width:860px){.nav{display:none}.mb{display:inline-block}}

/* hero (top) */
.bgp{position:absolute;inset:0;z-index:0;overflow:hidden}
.bgp img{position:absolute;top:0;left:0;width:100%;height:100%;object-fit:cover;display:block}
.hero{position:relative;padding-block:calc(76px + clamp(64px,9vw,130px)) clamp(120px,15vw,220px)}
.hero .bgp{-webkit-mask-image:linear-gradient(180deg,#000 0%,#000 58%,transparent 100%);mask-image:linear-gradient(180deg,#000 0%,#000 58%,transparent 100%)}
.hero .bgp img{width:120%;max-width:none;left:-4%;object-position:center 50%}
.hero .bgp::after,.ph .bgp::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(255,255,255,.9) 0%,rgba(255,255,255,.8) 45%,rgba(255,255,255,.52) 100%)}
.hero .bgp::after{background:linear-gradient(90deg,rgba(255,255,255,.93) 0%,rgba(255,255,255,.86) 36%,rgba(255,255,255,.3) 62%,rgba(255,255,255,.18) 100%)}
.hero .mk{position:absolute;right:max(3vw,calc((100vw - 1160px)/2 - 10px));top:calc(50% + 10px);transform:translateY(-50%);width:clamp(300px,37vw,520px);height:auto;z-index:1}
.hero .w{position:relative;z-index:2}
.hero .in{max-width:640px}
.hero .sub{font-weight:700;font-size:clamp(.98rem,1.7vw,1.2rem);letter-spacing:.06em;margin-bottom:14px}
.hero h1{font-size:clamp(2.1rem,4.8vw,3.7rem);font-weight:900;line-height:1.32;letter-spacing:.02em;margin:0 0 26px;word-break:keep-all}
.hero p.d{color:var(--ink);font-weight:500;max-width:30em}
.cta{display:flex;flex-wrap:wrap;gap:12px;margin-top:30px}
.pts{display:grid;gap:12px;margin-top:clamp(36px,5vw,56px)}
.pts div{display:flex;flex-wrap:wrap;align-items:baseline;gap:0 16px}
.pts b{display:block;white-space:nowrap;font-size:clamp(1rem,1.5vw,1.14rem);font-weight:900;line-height:1.5}
@media (max-width:560px){.pts b{white-space:normal}}
.pts span{font-size:.82rem;color:#2a3040;font-weight:700}
@media (max-width:1040px){.hero .mk{width:clamp(220px,34vw,340px);opacity:.9}}
@media (max-width:860px){.hero .bgp::after{background:rgba(255,255,255,.84)}.ph .bgp::after{background:rgba(255,255,255,.86)}.hero .mk{width:62vw;right:-14vw;top:34%;opacity:.22}}

/* page head (lower pages) */
.ph{position:relative;padding-block:calc(76px + clamp(56px,8vw,110px)) clamp(90px,12vw,170px)}
.ph .bgp{-webkit-mask-image:linear-gradient(180deg,#000 0%,#000 52%,transparent 100%);mask-image:linear-gradient(180deg,#000 0%,#000 52%,transparent 100%)}
.ph .bgp img{object-position:center 40%}
.ph .w{position:relative;z-index:1}
.crumb{font-size:.8rem;color:var(--muted);margin-bottom:22px}
.crumb a{text-decoration:underline}
.ph h1{font-size:clamp(1.9rem,4.8vw,3.5rem);font-weight:900;line-height:1.4;margin:0 0 18px;letter-spacing:.03em;word-break:keep-all;overflow-wrap:anywhere}
.ph.s{padding-bottom:clamp(60px,8vw,110px)}

/* list with checks */
.g2{display:grid;grid-template-columns:.8fr 1.2fr;gap:clamp(28px,6vw,96px);align-items:start}
@media (max-width:860px){.g2{grid-template-columns:1fr}}
.chk{list-style:none;margin:0;padding:0}
.chk li{padding:20px 0 20px 44px;font-weight:700;font-size:clamp(1rem,1.8vw,1.18rem);position:relative;line-height:1.7}
.chk li + li{border-top:1px solid var(--line)}
.chk li::before{content:"";position:absolute;left:6px;top:1.65em;width:18px;height:10px;border-left:3px solid var(--o);border-bottom:3px solid var(--o);transform:rotate(-45deg)}
.bridge{margin-top:clamp(56px,8vw,110px);text-align:center}
.bridge p{font-size:.95rem;color:var(--muted);font-weight:700}
.bridge strong{display:block;font-size:clamp(1.35rem,3.2vw,2.2rem);font-weight:900;line-height:1.6;margin-top:6px}
.bridge strong em{font-style:normal;color:var(--o)}

/* numbered reasons */
.rs{display:grid;gap:clamp(40px,6vw,80px);margin-top:clamp(40px,6vw,72px)}
.r{display:grid;grid-template-columns:auto 1fr 1fr;gap:clamp(18px,4vw,56px);align-items:center}
@media (max-width:860px){.r{grid-template-columns:1fr}}
.r .no{font-size:clamp(3rem,7vw,5.4rem);font-weight:900;line-height:1;letter-spacing:-.02em;EMCSS}
.r h3{font-size:clamp(1.25rem,2.6vw,1.75rem);font-weight:900;line-height:1.55;margin:0 0 10px}
.r p{color:#3b414b;font-size:.96rem}
.dash{list-style:none;margin:0;padding:0;font-weight:700;font-size:.95rem}
.dash li{padding:11px 0 11px 22px;position:relative}
.dash li::before{content:"";position:absolute;left:0;top:1.4em;width:10px;height:2px;background:var(--o)}
.r figure,.shot{margin:0;border-radius:12px;overflow:hidden;box-shadow:0 24px 60px rgba(17,26,58,.14)}
.r figure img{display:block;width:100%;aspect-ratio:16/10;object-fit:cover;object-position:left top}

/* service rows */
.sv{margin-top:clamp(36px,5vw,64px)}
.sv a{display:grid;grid-template-columns:auto 1.1fr 1.4fr auto;gap:clamp(16px,3vw,44px);align-items:center;padding:clamp(26px,3.6vw,44px) 0}
.sv a + a{border-top:1px solid var(--line)}
.sv a.sub{border-top:0;padding:0 0 clamp(26px,3.6vw,44px);margin-top:calc(clamp(10px,1.4vw,18px)*-1)}
.sv a.sub .n{visibility:hidden}.sv a.sub .n::before{content:"00"}
.sv a.sub h3{font-size:clamp(1rem,1.9vw,1.25rem);padding-left:18px;border-left:1px solid var(--line)}
.sv a.sub h3 small{display:block;font-size:.72rem;color:var(--muted);font-weight:700;letter-spacing:.08em}
.sv a.sub p{font-size:.88rem}
.sv a.sub i{width:40px;height:40px;margin-right:6px}
@media (max-width:860px){.sv a{grid-template-columns:auto 1fr auto}.sv a p{grid-column:1/-1}}
.sv .n{font-weight:900;font-size:.95rem;color:var(--o);letter-spacing:.08em}
.sv h3{font-size:clamp(1.2rem,2.5vw,1.7rem);font-weight:900;margin:0;line-height:1.5}
.sv p{font-size:.94rem;color:#3b414b}
.sv i{font-style:normal;width:52px;height:52px;border-radius:50%;border:1.5px solid var(--ink);display:grid;place-items:center;transition:.3s}
.sv a:hover i{background:var(--ink);color:#fff;transform:translateX(4px)}
.plans{margin-top:clamp(40px,6vw,72px);display:grid;grid-template-columns:1.25fr 1fr 1fr;gap:clamp(18px,3vw,40px)}
@media (max-width:860px){.plans{grid-template-columns:1fr}}
.plans small{color:var(--o);font-weight:700;letter-spacing:.08em}
.plans h4{font-size:1.2rem;font-weight:900;margin:2px 0 8px}
.plans p{font-size:.92rem;color:#3b414b}
.guar{margin-top:26px;font-size:.95rem}
.guar b{color:var(--o);margin-right:10px}
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:clamp(20px,4vw,56px);margin-top:clamp(36px,5vw,64px);counter-reset:s}
@media (max-width:860px){.steps{grid-template-columns:1fr}}
.steps div{counter-increment:s}
.steps div::before{content:"0" counter(s);display:block;font-size:clamp(2.4rem,5vw,3.6rem);font-weight:900;line-height:1;margin-bottom:10px;EMCSS}
.steps h3{font-size:1.4rem;font-weight:900;margin:0 0 6px}
.steps p{color:#3b414b;font-size:.95rem}

/* tools */
.tools{display:grid;grid-template-columns:1fr 1fr;gap:clamp(32px,5vw,64px) clamp(22px,3vw,44px);margin-top:clamp(40px,6vw,72px)}
@media (max-width:860px){.tools{display:flex;gap:14px;overflow-x:auto;scroll-snap-type:x mandatory;-webkit-overflow-scrolling:touch;scrollbar-width:none;margin-inline:calc(clamp(20px,5vw,56px)*-1);padding:0 clamp(20px,5vw,56px) 26px;scroll-padding-inline:clamp(20px,5vw,56px)}.tools::-webkit-scrollbar{display:none}.tools .tool{flex:0 0 80%;scroll-snap-align:start}.tools .tool figure{box-shadow:0 10px 24px rgba(17,26,58,.12);margin-bottom:14px}.js .tools .rv{opacity:1;transform:none}.tools .tool p{font-size:.86rem}}
.tool figure{margin:0 0 18px;border-radius:12px;overflow:hidden;background:#fff;box-shadow:0 24px 60px rgba(17,26,58,.14)}
.tool .bar{height:26px;background:#eceef2;display:flex;align-items:center;gap:6px;padding-left:12px}
.tool .bar i{width:9px;height:9px;border-radius:50%;background:#c9cdd6}
.tool img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;object-position:left top}
.tool h3{font-size:1.25rem;font-weight:900;margin:0 0 4px;letter-spacing:.05em}
.tool p{font-size:.92rem;color:#3b414b;max-width:30em}
.tg{display:grid;grid-template-columns:repeat(3,1fr);gap:clamp(20px,4vw,48px);margin-top:clamp(32px,5vw,56px)}
@media (max-width:860px){.tg{grid-template-columns:1fr}}
.tg h4{font-size:.95rem;margin:0;padding-bottom:10px;border-bottom:2px solid var(--o);letter-spacing:.08em}
.tg ul{list-style:none;margin:0;padding:0;font-size:.9rem;color:#3b414b}
.tg li{padding:9px 0;border-bottom:1px solid var(--line)}

/* cases */
.vx .tool{display:flex;flex-direction:column}
.tool p.voice{max-width:none;color:var(--ink)}
.voice{position:relative;background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px 20px;margin:0 0 26px;font-weight:700;font-size:1rem;line-height:1.7;box-shadow:0 8px 22px rgba(17,26,58,.06)}
.voice small{display:block;font-size:.74rem;color:var(--o);letter-spacing:.08em;margin-bottom:2px}
.voice::after{content:"";position:absolute;left:50%;bottom:-17px;width:2px;height:16px;background:linear-gradient(180deg,#ff4b00,#16226b)}
.vshot{position:relative}
.vshot .pop{position:absolute;display:grid;place-items:center;text-align:center;width:clamp(92px,9.5vw,116px);aspect-ratio:1;border-radius:50%;background:#fff;border:3px solid transparent;background-image:linear-gradient(#fff,#fff),linear-gradient(135deg,#ff4b00,#16226b);background-origin:border-box;background-clip:padding-box,border-box;font-size:clamp(.68rem,.95vw,.78rem);font-weight:900;line-height:1.45;padding:8px;box-shadow:0 10px 24px rgba(17,26,58,.16)}
.vshot .pop.a{right:12px;top:-20px}
.vshot .pop.b{left:12px;bottom:-14px}
.vx .tool figure{margin-bottom:26px}
.vx .tool img{aspect-ratio:1320/600;object-position:left top}
@media (max-width:860px){.tools.vx{padding-top:16px}.vshot .pop{width:88px;font-size:.64rem;padding:6px}.vshot .pop.a{right:8px;top:-14px}.vshot .pop.b{left:8px}.voice{font-size:.92rem}}
.ind{margin-top:clamp(32px,5vw,56px);border-top:2px solid var(--ink,#111a44)}
.ind > div{display:grid;grid-template-columns:.8fr 1.7fr 1fr;gap:clamp(14px,3vw,40px);align-items:center;padding:clamp(18px,2.4vw,26px) 0;border-bottom:1px solid var(--line)}
.ind h3{font-size:1.08rem;font-weight:900;margin:0}
.ind h3 small{display:block;font-size:.78rem;color:var(--muted);font-weight:700}
.ind p{font-size:.92rem;color:#3b414b;margin:0}
.ind .n{font-weight:700;font-size:.88rem;color:#111a44;white-space:nowrap}
.ind .n b{font-size:clamp(1.5rem,2.8vw,2.1rem);font-weight:900;margin:0 4px;EMCSS}
.ind .n small{display:block;font-size:.76rem;color:var(--muted);white-space:normal}
@media (max-width:860px){.ind > div{grid-template-columns:1fr;gap:6px}}
.cc{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:clamp(14px,1.6vw,22px);margin-top:clamp(32px,5vw,56px)}
.cc.w3{grid-template-columns:repeat(3,minmax(0,1fr))}
.cc a{display:flex;flex-direction:column;background:#fff;border:1px solid var(--line);border-radius:16px;padding:clamp(20px,2vw,28px);text-decoration:none;color:var(--ink);box-shadow:0 10px 30px rgba(17,26,58,.06);transition:transform .25s,box-shadow .25s}
.cc a:hover{transform:translateY(-4px);box-shadow:0 18px 44px rgba(17,26,58,.13)}
.cc .who{line-height:1.6;min-height:3.2em}
.cc .who i{margin:4px 0 0;display:table}
.cc h3{font-size:1.02rem;font-weight:900;line-height:1.7;margin:12px 0 18px;flex:1}
.cc .n{font-weight:700;font-size:.82rem;line-height:1.3;margin:0;padding-top:16px;border-top:1px solid var(--line)}
.cc .n b{display:block;white-space:nowrap;font-size:clamp(1.1rem,1.5vw,1.3rem);letter-spacing:0;font-weight:900;letter-spacing:-.01em;margin-top:2px;EMCSS}
.cc .go{display:flex;align-items:center;justify-content:space-between;margin-top:16px;font-size:.8rem;font-weight:700}
.cc .go i{font-style:normal;display:grid;place-items:center;width:34px;height:34px;border-radius:50%;background:var(--ink);color:#fff}
@media (max-width:1040px){.cc,.cc.w3{grid-template-columns:1fr 1fr}}
@media (max-width:860px){.cc,.cc.w3{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;margin-inline:calc(clamp(20px,5vw,56px)*-1);padding:4px clamp(20px,5vw,56px) 26px;scroll-padding-inline:clamp(20px,5vw,56px)}.cc::-webkit-scrollbar{display:none}.cc a{flex:0 0 78%;scroll-snap-align:start}.js .cc .rv{opacity:1;transform:none}}
.sub2{font-size:clamp(1.15rem,2.2vw,1.5rem);font-weight:900;margin:clamp(48px,7vw,88px) 0 0}
.cd{display:grid;grid-template-columns:.9fr 1.1fr;gap:clamp(28px,5vw,72px);align-items:start}
@media (max-width:860px){.cd{grid-template-columns:1fr}}
.cd h2,.ch2{font-size:clamp(1.25rem,2.4vw,1.7rem);font-weight:900;line-height:1.6;margin:0 0 16px}
.cq{font-weight:900;font-size:clamp(1.05rem,2vw,1.3rem);line-height:1.8;margin:0 0 8px}
.fl{width:100%;border-collapse:separate;border-spacing:0 6px;font-size:.9rem;margin-top:10px}
.fl th{white-space:nowrap;font-size:.74rem;color:var(--muted);font-weight:700;text-align:left;padding:0 12px 4px}
.fl td{padding:11px 12px;vertical-align:middle;background:#fff;border:1px solid var(--line);border-right:0}
.fl td:last-child{border-right:1px solid var(--line)}
.fl td.h{white-space:nowrap;text-align:right;font-variant-numeric:tabular-nums;width:4.2em;font-weight:700}
.fl td.ai{background:var(--o);border-color:var(--o);color:#fff;font-weight:900}
.fl td.no{color:#a3a8b3}
.fl caption{caption-side:top;text-align:left;font-weight:900;font-size:1.05rem;padding:0 0 6px}
.fl caption b{color:var(--o);margin-left:10px;white-space:nowrap}
.flw{overflow-x:auto;margin-top:clamp(24px,3vw,40px)}
.flw .fl{min-width:560px}
.fln{font-size:.78rem;color:var(--muted);margin-top:8px}
.cshot{margin:0;border-radius:12px;overflow:hidden;box-shadow:0 24px 60px rgba(17,26,58,.14);max-width:820px}
.cshot img{display:block;width:100%}
.cs{margin-top:clamp(36px,5vw,64px);display:grid;gap:clamp(30px,4vw,52px)}
.c1{display:grid;grid-template-columns:1.25fr auto;gap:clamp(18px,4vw,56px);align-items:end}
@media (max-width:860px){.c1{grid-template-columns:1fr}}
.who{font-size:.84rem;font-weight:700;color:var(--muted)}
.who i{font-style:normal;display:inline-block;background:var(--g);border-radius:4px;padding:1px 9px;margin-left:8px;font-size:.76rem}
.c1 h3,.case h3{font-size:clamp(1.1rem,2.2vw,1.45rem);font-weight:900;line-height:1.65;margin:6px 0 0}
.fig{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap;font-weight:900;line-height:1;margin:0}
.fig s{font-size:clamp(1.5rem,3.2vw,2.3rem);color:#a3a8b3;text-decoration:none}
.fig i{font-style:normal;color:var(--o);font-size:1.3rem}
.fig b{font-size:clamp(2.6rem,6vw,4.4rem);letter-spacing:-.02em;EMCSS}
.fig small{font-size:.9rem;font-weight:700;color:var(--muted)}
.case{display:grid;grid-template-columns:.95fr 1.05fr;gap:clamp(24px,5vw,72px);padding:clamp(32px,5vw,60px) 0;align-items:start}
.case + .case{border-top:1px solid var(--line)}
@media (max-width:860px){.case{grid-template-columns:1fr}}
.case h3{margin:8px 0 18px}
.minus{margin-top:10px;font-weight:900;color:var(--o);font-size:1.05rem}
.case p.tx{color:#3b414b;font-size:.94rem;margin-top:14px}
.tb{width:100%;border-collapse:collapse;font-size:.92rem}
.tb th,.tb td{padding:12px 0;border-bottom:1px solid var(--line);text-align:left;font-weight:400;vertical-align:top}
.tb thead th{font-size:.76rem;color:var(--muted);font-weight:700;border-bottom:1px solid var(--ink)}
.tb .nn{text-align:right;white-space:nowrap;width:6.4em;font-variant-numeric:tabular-nums}
.tb td.af{font-weight:900;color:var(--o)}
.tb tr.sum td{font-weight:900;border-bottom:0;border-top:1px solid var(--ink)}
.tb.kv th{width:8.5em;color:var(--muted);font-weight:700;font-size:.86rem;padding-right:16px}
.tb.kv td ol{margin:0;padding-left:1.3em}
.note{font-size:.78rem;color:#8a8f98;margin-top:12px}

/* message / company */
.mg{display:grid;grid-template-columns:300px 1fr;gap:clamp(28px,6vw,88px);align-items:center}
@media (max-width:800px){.mg{grid-template-columns:1fr}.mg figure{max-width:240px}}
.mg figure{margin:0;border-radius:8px;overflow:hidden;aspect-ratio:4/5}
.mg figure img{width:100%;height:100%;object-fit:cover;display:block}
.mg .h2{font-size:clamp(1.5rem,3.1vw,2.3rem)}
.bio{color:#3b414b;font-size:.95rem;margin:22px 0;max-width:36em}
.nm{font-weight:900;font-size:1.15rem}.rl{font-size:.82rem;color:var(--muted);margin-right:12px}
.co{display:grid;grid-template-columns:.8fr 1.2fr;gap:clamp(24px,6vw,96px)}
@media (max-width:800px){.co{grid-template-columns:1fr}}
.map{border-radius:12px;overflow:hidden;box-shadow:0 24px 60px rgba(17,26,58,.12)}
.map iframe{display:block;width:100%;aspect-ratio:16/10;border:0}
.big{font-size:clamp(1.6rem,4.4vw,3.2rem);font-weight:900;line-height:1.5;letter-spacing:.04em}

/* faq */
.faq{max-width:860px;margin:clamp(32px,5vw,56px) auto 0}
.faq details + details{border-top:1px solid var(--line)}
.faq summary{cursor:pointer;list-style:none;padding:24px 0;font-weight:700;font-size:1.02rem;display:flex;gap:16px;align-items:baseline}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"＋";margin-left:auto;color:var(--o);font-weight:900}
.faq details[open] summary::after{content:"－"}
.faq .ans{padding:0 0 26px;font-size:.95rem;color:#3b414b;max-width:44em}
.faq .ans a{text-decoration:underline}

/* forms */
.fg{display:grid;grid-template-columns:1fr 1.1fr;gap:clamp(28px,5vw,80px);align-items:start}
@media (max-width:860px){.fg{grid-template-columns:1fr}}
.form{display:grid;gap:16px;background:#fff;border-radius:16px;padding:clamp(22px,3.5vw,40px);box-shadow:0 24px 60px rgba(17,26,58,.12)}
.form h3{margin:0 0 4px;font-size:1.2rem;font-weight:900}
.form label{display:grid;gap:6px;font-size:.84rem;font-weight:700}
.form label small{color:var(--o);margin-left:8px;font-size:.74rem}
.form input[type=text],.form input[type=email],.form input[type=tel],.form select,.form textarea{font:inherit;font-size:.95rem;padding:13px 14px;border:1px solid #cfd3da;border-radius:8px;background:#fff;color:var(--ink);width:100%}
.form textarea{min-height:130px;resize:vertical}
.form input:focus,.form select:focus,.form textarea:focus{outline:2px solid var(--o);border-color:transparent}
.form .row2{display:grid;grid-template-columns:1fr 1fr;gap:14px}
@media (max-width:560px){.form .row2{grid-template-columns:1fr}}
.form .cks{display:grid;gap:8px;font-size:.9rem}
.form .cks label{display:flex;gap:10px;align-items:center;font-weight:400}
.form .fine{font-size:.76rem;color:var(--muted)}
.form .ok{display:none;background:#fff1ea;color:#c23a00;padding:12px 14px;border-radius:8px;font-size:.88rem;font-weight:700}
.form[data-sent="1"] .ok{display:block}
.form .ng{display:none;background:#fdecea;color:#b3261e;padding:12px 14px;border-radius:8px;font-size:.88rem;font-weight:700}
.form[data-sent="2"] .ng{display:block}
.docs{display:grid;gap:0}
.doc{padding:22px 0}
.doc + .doc{border-top:1px solid var(--line)}
.doc small{font-weight:700;color:var(--o);letter-spacing:.06em}
.doc.soon small{color:var(--muted)}
.doc h3{font-size:1.1rem;font-weight:900;margin:2px 0 6px}
.doc p{font-size:.9rem;color:#3b414b}
.doc ul{margin:8px 0 0;padding-left:1.2em;font-size:.86rem;color:#3b414b}

/* news（AgentAdのお知らせページ型：中央見出し＋絞り込み＋角丸の帯） */
.ph.c{text-align:center}
.ph.c .crumb{text-align:left}
.ph.c h1{font-size:clamp(2.4rem,6.4vw,4.6rem);margin-bottom:22px}
.ph.c .lead{margin-inline:auto}
.nf{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:clamp(22px,3vw,36px)}
.nf button{font:inherit;font-size:.84rem;font-weight:700;letter-spacing:.06em;padding:8px 20px;border-radius:999px;border:1.5px solid var(--ink);background:#fff;color:var(--ink);cursor:pointer;transition:.2s}
.nf button[aria-pressed="true"]{background:var(--ink);color:#fff}
.news{display:grid;gap:12px;max-width:1000px;margin:0 auto}
.nf{max-width:1000px;margin-inline:auto}
.news a{display:grid;grid-template-columns:150px 1fr auto;gap:clamp(14px,3vw,36px);align-items:center;padding:clamp(22px,3vw,34px) clamp(20px,3vw,36px);background:var(--g);border-radius:16px;transition:background .25s,transform .25s}
.news a:hover{background:#eceef3;transform:translateY(-2px)}
.news a[hidden]{display:none}
@media (max-width:700px){.news a{grid-template-columns:1fr auto}.news .meta{grid-column:1/-1}}
.news .meta{display:grid;gap:8px;justify-items:start}
.news time{font-size:.86rem;font-variant-numeric:tabular-nums;font-weight:700}
.news .cat{font-size:.72rem;font-weight:700;letter-spacing:.04em;padding:2px 12px;border-radius:999px;border:1.5px solid var(--ink);background:#fff}
.news .cat.pr{border-color:var(--o);color:var(--o)}
.news strong{font-weight:700;font-size:1rem;line-height:1.75}
.news i{font-style:normal;width:46px;height:46px;border-radius:50%;background:var(--ink);color:#fff;display:grid;place-items:center;transition:transform .3s}
.news a:hover i{transform:translateX(4px)}
.news .none{padding:32px;text-align:center;color:var(--muted);background:var(--g);border-radius:16px}
.news .none[hidden]{display:none}
.art{max-width:760px;margin:0 auto;font-size:1rem}
.art p + p{margin-top:1.2em}
.art img{display:block;width:100%;height:auto}
.art h2{font-size:clamp(1.15rem,2.2vw,1.5rem);font-weight:900;line-height:1.6;margin:2.6em 0 .8em}
.art h3{font-size:1rem;font-weight:900;margin:1.6em 0 .4em}
.art ul{margin:1em 0 0;padding-left:1.3em}
.art li + li{margin-top:.5em}
.art ul + p{margin-top:1.2em}
.art a{text-decoration:underline;text-underline-offset:3px;overflow-wrap:anywhere}
.art a.arrow{text-decoration:none}

/* training */
.facts{display:flex;flex-wrap:wrap;gap:18px clamp(18px,3vw,44px);margin-top:clamp(28px,4vw,48px)}
.facts div + div{border-left:1px solid var(--line);padding-left:clamp(18px,3vw,44px)}
.facts b{display:block;font-size:clamp(1.2rem,2.2vw,1.6rem);font-weight:900;line-height:1.4}
.facts span{font-size:.8rem;color:var(--muted);font-weight:700}
.f3{display:grid;grid-template-columns:repeat(3,1fr);gap:clamp(22px,4vw,56px);margin-top:clamp(36px,5vw,64px)}
@media (max-width:860px){.f3{grid-template-columns:1fr}}
.f3 h3{font-size:1.15rem;font-weight:900;margin:0 0 8px;line-height:1.6}
.f3 p{font-size:.94rem;color:#3b414b}
.f3 .k{display:block;font-weight:900;color:var(--o);letter-spacing:.08em;margin-bottom:6px}
.price{font-size:clamp(2rem,5vw,3.2rem);font-weight:900;line-height:1.2}
.price small{font-size:.95rem;font-weight:700;margin-left:8px}
.price span{display:block;font-size:.86rem;font-weight:400;color:var(--muted);margin-top:6px}

/* contact band + footer：ここだけ紺、文字は白 */
.ctc{position:relative;color:#fff;padding-block:clamp(140px,18vw,260px) clamp(80px,10vw,140px);margin-top:clamp(20px,4vw,60px);overflow:hidden}
.ctc .bgc{position:absolute;inset:0;background:var(--dark);-webkit-mask-image:linear-gradient(180deg,transparent 0%,#000 34%);mask-image:linear-gradient(180deg,transparent 0%,#000 34%)}
.ctc .bgc img{width:100%;height:100%;object-fit:cover;display:block;opacity:.3}
.ctc .mk{position:absolute;right:max(5vw,calc((100vw - 1160px)/2 + 20px));bottom:clamp(60px,8vw,120px);width:clamp(160px,20vw,280px)}
.ctc .w{position:relative;z-index:1}
.ctc h2{font-size:clamp(1.8rem,4.6vw,3.4rem);font-weight:900;line-height:1.45;margin:0 0 14px;letter-spacing:.04em}
.ctc p{max-width:30em}
@media (max-width:860px){.ctc .mk{opacity:.35}}
.ft{background:var(--dark);color:#fff;padding-block:clamp(40px,6vw,64px) 28px;font-size:.86rem}
.ft .cols{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:28px}
@media (max-width:700px){.ft .cols{grid-template-columns:1fr}}
.ft .logo{margin-bottom:12px}
.ft .logo svg{color:#fff}
.ft h4{font-size:.8rem;letter-spacing:.1em;margin:0 0 10px;font-weight:700}
.ft ul{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.ft a:hover{text-decoration:underline}
.ft .bt{margin-top:34px;padding-top:18px;border-top:1px solid rgba(255,255,255,.22);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;font-size:.78rem}
""".replace('INK', INK).replace('DARK', DARK).replace('EMCSS', EM)

JS = """<script>(function(){
var hd=document.querySelector('.hd'),mb=document.getElementById('mb');
function sc(){hd.classList.toggle('sc',window.scrollY>24)}sc();window.addEventListener('scroll',sc,{passive:true});
if(mb)mb.addEventListener('click',function(){var o=hd.classList.toggle('open');mb.setAttribute('aria-expanded',o?'true':'false')});
[].slice.call(document.querySelectorAll('form.form')).forEach(function(f){if(window.SHIKUMI_FORM)return;f.addEventListener('submit',function(e){e.preventDefault();f.setAttribute('data-sent','1')})});
if(/[?&]static/.test(location.search))return;
document.documentElement.classList.add('js');
var mks=[].slice.call(document.querySelectorAll('.mk.draw'));
var sel='.hero .in > *, .ph .w > *, .sec .h2, .sec .lead, .chk li, .bridge, .r, .sv a, .plans > div, .guar, .steps > div, .tool, .tg > div, .ind > div, .cc a, .cd, .flw, .cshot, .c1, .case, .mg, .co, .faq details, .f3 > div, .fg > *, .news a, .doc, .tb.kv, .ctc .w > *';
var els=[].slice.call(document.querySelectorAll(sel));
els.forEach(function(e){e.classList.add('rv');var sib=[].slice.call(e.parentNode.children).filter(function(x){return x.classList.contains('rv')});e.style.setProperty('--dl',(Math.min(sib.indexOf(e),5)*0.08)+'s')});
if(!('IntersectionObserver' in window)){els.forEach(function(e){e.classList.add('on')});mks.forEach(function(m){m.classList.add('go')});return}
var io=new IntersectionObserver(function(en){en.forEach(function(x){if(x.isIntersecting){x.target.classList.add('on');io.unobserve(x.target)}})},{rootMargin:'0px 0px -8% 0px',threshold:.08});
els.forEach(function(e){io.observe(e)});
var io2=new IntersectionObserver(function(en){en.forEach(function(x){if(x.isIntersecting){setTimeout(function(){x.target.classList.add('go')},250);io2.unobserve(x.target)}})},{threshold:.3});
mks.forEach(function(m){io2.observe(m)});
})();</script>"""

NAV = [('service/index.html', 'サービス', 'service'), ('cases/index.html', '導入事例', 'cases'), ('company/index.html', '会社概要', 'company'), ('news/index.html', 'お知らせ', 'news')]

CSS += """
.lg{padding-block:clamp(36px,5vw,68px)}
.lg h2{font-size:clamp(1.4rem,3vw,2.1rem);font-weight:900;line-height:1.5;letter-spacing:.03em;margin:0 0 18px;word-break:keep-all;overflow-wrap:anywhere}
.lg h3{font-size:1.08rem;font-weight:900;margin:0 0 8px;line-height:1.6}
.lg p{color:#3b414b;font-size:.95rem;margin:0 0 12px;max-width:52em}
.lg p a,.lg td a{text-decoration:underline}
.lg .lead-s{color:var(--muted)}
.lg .three,.lg .grid2,.lg .rel-cards{display:grid;gap:clamp(16px,2.4vw,28px);margin-top:clamp(20px,3vw,32px)}
.lg .three{grid-template-columns:repeat(3,minmax(0,1fr))}
.lg .grid2,.lg .rel-cards{grid-template-columns:repeat(2,minmax(0,1fr))}
.lg .card{display:block;background:#fff;border:1px solid var(--line);border-radius:14px;padding:clamp(20px,2.6vw,30px)}
.lg .card p{font-size:.9rem;margin-bottom:8px}
.lg a.card{transition:transform .2s,box-shadow .2s}
.lg a.card:hover{transform:translateY(-3px);box-shadow:0 18px 40px rgba(17,26,58,.1)}
.lg .more{font-size:.84rem;font-weight:700;color:var(--o)}
.lg .k-label{font-size:.78rem;font-weight:900;color:var(--o);letter-spacing:.08em;margin-bottom:6px}
.lg .s-meta,.lg .hero-meta,.lg .fine,.lg .meta-line{font-size:.8rem;color:#8a8f98}
.lg .s-price{font-size:1.5rem;font-weight:900;line-height:1.4;color:var(--ink);margin-bottom:6px}
.lg .result{font-weight:900;color:var(--o);font-size:1.02rem}
.lg .checks{list-style:none;margin:20px 0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 clamp(20px,4vw,56px);font-weight:700;font-size:.95rem}
.lg .checks li{padding:13px 0 13px 22px;position:relative;border-bottom:1px solid var(--line)}
.lg .checks li::before{content:"";position:absolute;left:0;top:1.55em;width:10px;height:2px;background:var(--o)}
.lg .conclusion,.lg .note,.lg .warn{background:var(--g);border-radius:14px;padding:clamp(20px,2.6vw,30px);margin-top:24px}
.lg .conclusion p,.lg .note p,.lg .warn p{margin:0;max-width:none}
.lg .note{font-size:inherit;color:inherit}
.lg .tbl-wrap{overflow-x:auto;margin:22px 0 12px}
.lg .tbl{width:100%;border-collapse:collapse;font-size:.9rem;min-width:520px}
.lg .tbl th,.lg .tbl td{padding:12px 10px 12px 0;border-bottom:1px solid var(--line);text-align:left;font-weight:400;vertical-align:top;font-variant-numeric:tabular-nums}
.lg .tbl thead th{font-size:.78rem;color:var(--muted);font-weight:700;border-bottom:1px solid var(--ink)}
.lg .t-head{font-size:.8rem;font-weight:700;color:var(--muted)}
.lg .t-grid{display:flex;flex-wrap:wrap;gap:18px clamp(18px,3vw,44px);margin-top:10px}
.lg .t-item + .t-item{border-left:1px solid var(--line);padding-left:clamp(18px,3vw,44px)}
.lg .t-num{font-size:clamp(1.8rem,3.4vw,2.6rem);font-weight:900;line-height:1.2;color:var(--ink);margin:0}
.lg .t-num small{font-size:.9rem;margin-left:4px}
.lg .t-label{font-weight:700;font-size:.88rem;margin:4px 0 0}
.lg .t-src{font-size:.78rem;color:#8a8f98;margin:0}
.lg blockquote{margin:0 0 18px;font-size:clamp(1.15rem,2.4vw,1.6rem);font-weight:900;line-height:1.8}
.lg .f-bio{font-size:.88rem}
.lg .area-list,.lg .pill-row{list-style:none;margin:18px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.lg .area-list li,.lg .pill-row > *{border:1px solid var(--line);border-radius:999px;padding:5px 14px;font-size:.84rem;background:#fff}
.lg .faqs{max-width:860px;margin-top:8px}
.lg .faqs details + details{border-top:1px solid var(--line)}
.lg .faqs summary{cursor:pointer;list-style:none;padding:22px 0;font-weight:700;font-size:1rem;display:flex;gap:16px;align-items:baseline}
.lg .faqs summary::-webkit-details-marker{display:none}
.lg .faqs summary::after{content:"＋";margin-left:auto;color:var(--o);font-weight:900}
.lg .faqs details[open] summary::after{content:"－"}
.lg .faqs details p{padding:0 0 24px}
.lg .flow{display:grid;gap:0;margin-top:20px;counter-reset:f}
.lg .f-step{counter-increment:f;display:grid;grid-template-columns:3.4em 1fr;gap:0 12px;padding:20px 0;border-bottom:1px solid var(--line)}
.lg .f-step::before{content:"0" counter(f);grid-row:span 2;font-size:1.7rem;font-weight:900;line-height:1.2;color:var(--o)}
.lg .f-step p{margin:0}
.lg .cta{display:flex;flex-wrap:wrap;gap:12px;margin:18px 0 12px}
.lg .cta-mid-line{font-size:clamp(1.1rem,2.2vw,1.45rem);font-weight:900;color:var(--ink);line-height:1.7}
.lg.mid{background:var(--g)}
.lg .sim{background:var(--g);border-radius:14px;padding:clamp(20px,3vw,36px);margin-top:20px}
.lg .sim-row{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;margin-bottom:16px;font-size:.92rem;font-weight:700}
.lg .sim input{font:inherit;padding:9px 12px;border:1px solid #c9cdd6;border-radius:8px;width:90px;background:#fff}
.lg .seg{display:inline-flex;border:1px solid #c9cdd6;border-radius:999px;overflow:hidden;background:#fff;margin-right:12px}
.lg .seg button{font:inherit;font-size:.86rem;font-weight:700;padding:8px 16px;border:0;background:transparent;cursor:pointer;color:var(--ink)}
.lg .seg button.on{background:var(--ink);color:#fff}
.lg .sim-out{background:#fff;border-radius:12px;padding:8px 20px;margin-bottom:12px}
.lg .o-row{display:flex;justify-content:space-between;gap:16px;padding:13px 0;border-bottom:1px solid var(--line);font-size:.92rem}
.lg .o-row.total{border-bottom:0;font-weight:900;align-items:baseline}
.lg .o-row.total b{font-size:1.6rem;color:var(--o)}
@media (max-width:760px){.lg .three,.lg .grid2,.lg .rel-cards,.lg .checks{grid-template-columns:1fr}.lg .t-item + .t-item{border-left:0;padding-left:0}.lg .t-grid{display:grid;grid-template-columns:1fr}}
"""

def chrome(U, cur):
    def href(h): return (U + '../site/column/index.html') if h == 'COLUMN' else U + h
    nav = ''.join('<a href="%s"%s>%s</a>' % (href(h), ' aria-current="page"' if k == cur else '', t) for h, t, k in NAV)
    mn = ''.join('<a href="%s">%s</a>' % (href(h), t) for h, t, k in NAV) + '<a href="%scontact/index.html">お問い合わせ</a>' % U
    header = ('<header class="hd"><div class="w"><a class="logo" href="%sindex.html" aria-label="株式会社シクミ ホーム">%s<span>SHIKUMI</span></a>'
              '<nav class="nav" aria-label="メイン">%s</nav><div class="hr"><a class="btn btn-fill" href="%scontact/index.html">お問い合わせ</a>'
              '<button type="button" class="mb" id="mb" aria-expanded="false">MENU</button></div></div><div class="mn">%s</div></header>') % (U, LOGO, nav, U, mn)
    footer = ('<footer class="ft"><div class="w"><div class="cols"><div><a class="logo" href="%sindex.html">%s<span>SHIKUMI</span></a>'
              '<p>株式会社シクミ<br>東京都渋谷区桜丘町18-4 二宮ビル1F<br>info@shikumi-co.jp</p></div>'
              '<div><h4>サービス</h4><ul><li><a href="%sservice/ai/index.html">AI導入支援</a></li><li><a href="%sservice/realestate/index.html">　不動産会社向け</a></li><li><a href="%sservice/training/index.html">AI研修</a></li></ul></div>'
              '<div><h4>会社情報</h4><ul><li><a href="%scompany/index.html">会社概要</a></li><li><a href="%scases/index.html">導入事例</a></li><li><a href="%snews/index.html">お知らせ</a></li><li><a href="%sdownload/index.html">資料ダウンロード</a></li><li><a href="%scontact/index.html">お問い合わせ</a></li></ul></div></div>'
              '<div class="bt"><span>© 2026 SHIKUMI INC.</span><span>面倒だと思ったら、シクミ化。</span></div></div></footer>') % ((U, LOGO) + (U,) * 8)
    return header, footer

def band(U, h2='御社のどこにAIが使えるか、<br>一緒に確かめます。', p='オンラインの無料相談で、業務のどこに効くかを整理してお返しします。相談だけのご利用も歓迎です。'):
    return ('<section class="ctc"><div class="bgc"><img src="%sassets/band.jpg" alt=""></div>%s<div class="w"><h2>%s</h2><p>%s</p>'
            '<div class="cta"><a class="btn btn-fill" href="%scontact/index.html">無料で相談する</a></div></div></section>') % (U, mark('c'), h2, p, U)

def phead(U, crumbs, h1, lead='', extra='', small=False, center=False):
    c = '<a href="%sindex.html">ホーム</a>' % U + ''.join('　›　' + x for x in crumbs)
    return ('<section class="ph%s"><div class="bgp"><img src="%sassets/sub.jpg" alt=""></div><div class="w"><p class="crumb">%s</p><h1>%s</h1>%s%s</div></section>'
            % ((' s' if small else '') + (' c' if center else ''), U, c, h1, ('<p class="lead">%s</p>' % lead) if lead else '', extra))

ORG_LD = '<script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization","name":"株式会社シクミ","alternateName":"shikumi inc.","url":"https://shikumi-co.jp/","logo":"https://shikumi-co.jp/apple-touch-icon.png","email":"info@shikumi-co.jp","description":"AI導入支援（業務フローの改善・御社専用ツールの開発）とAI研修","address":{"@type":"PostalAddress","addressRegion":"東京都","addressLocality":"渋谷区","streetAddress":"桜丘町18-4 二宮ビル1F","addressCountry":"JP"},"founder":{"@type":"Person","name":"石井由哉"},"foundingDate":"2026"}</script>'

# PR TIMES 経由で来た人にだけ「詳細のご案内」の窓を読み込む（本番だけ・全ページ共通）
# 窓を早く出すため <head> の先頭で読み込みを始める（フォントの CSS を待たない）。窓は本文ができてから自分で表示する。
# 窓の本体は _src/assets/widget.js（Apps Script の窓の写し。待ち時間だけ短くしてある）。窓を直すときは Apps Script 側と両方を直す。
# リンクの末尾が utm_source=prtimes のとき、または30日以内に PR TIMES から来たことがある人だけ。ふつうに来た人には何も出さない。
WIDGET_SRC = '/assets/widget.js?v=20261216-2'
WIDGET = ('<script>(function(){try{var s=new URLSearchParams(location.search).get("utm_source"),'
          'a=JSON.parse(localStorage.getItem("shikumi_widget_attr")||"null");'
          'if(s!=="prtimes"&&!(!s&&a&&a.source==="prtimes"&&Date.now()-a.at<2592e6))return}catch(e){return}'
          'var j=document.createElement("script");j.src="%s";j.async=true;document.head.appendChild(j)})()</script>' % WIDGET_SRC)

def page(path, title, desc, cur, body, head='', tail=''):
    depth = path.count('/')
    U = '/' if PROD else '../' * depth
    header, footer = chrome(U, cur)
    url = SITE + '/' + path.replace('index.html', '')
    meta = ''
    if PROD:
        meta = WIDGET + ('<link rel="canonical" href="%s"><meta property="og:title" content="%s"><meta property="og:description" content="%s">'
                '<meta property="og:type" content="website"><meta property="og:url" content="%s"><meta property="og:image" content="%s/apple-touch-icon.png">'
                '<meta property="og:site_name" content="株式会社シクミ"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">'
                '<link rel="icon" type="image/svg+xml" href="/logo.svg"><link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">'
                % (url, title, desc, url, SITE)) + (ORG_LD if path == 'index.html' else '') + head
    js = ('<script>window.SHIKUMI_FORM=1</script>' + JS + '<script src="/assets/form.js?v=20261224"></script>') if PROD else JS
    html = ('<!doctype html>\n<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            '<title>%s</title><meta name="description" content="%s">%s'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700;900&display=swap" rel="stylesheet">'
            '<style>%s</style></head><body>%s<main>%s</main>%s%s%s</body></html>\n') % (title, desc, meta, CSS, header, body.replace('{U}', U).replace('{BAND}', band(U)), footer, js, tail)
    if PROD:
        html = re.sub(r'((?:href|src)="/[^"#]*?)index\.html', r'\1', html)
    out = OUT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding='utf-8')
    PAGES.append(path)
    return out

def redirect(path, to):
    out = OUT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    t = ('/' + to.replace('index.html', '')) if PROD else '../' * path.count('/') + to
    out.write_text('<!doctype html>\n<html lang="ja"><head><meta charset="utf-8"><title>ページが移動しました｜株式会社シクミ</title>'
                   '<meta http-equiv="refresh" content="0; url=%s"><link rel="canonical" href="%s/%s"><meta name="robots" content="noindex">'
                   '</head><body><p>ページが移動しました。<a href="%s">こちら</a>をご覧ください。</p></body></html>\n' % (t, SITE, to.replace('index.html', ''), t), encoding='utf-8')

TOOLS = """<div class="tools">
  <div class="tool"><figure><div class="bar"><i></i><i></i><i></i></div><img src="{U}assets/tool_mail.jpg" alt="楽々メールの画面" loading="lazy"></figure><h3>楽々メール</h3><p>一斉送信でも20MBまで添付。顧客ごとの個別メッセージ、配信履歴、ダッシュボード付き。</p></div>
  <div class="tool"><figure><div class="bar"><i></i><i></i><i></i></div><img src="{U}assets/tool_teian.jpg" alt="楽々提案の画面" loading="lazy"></figure><h3>楽々提案</h3><p>マイソクを入れるだけで、地図・周辺情報・売買事例を集めて投資家向け提案書に。</p></div>
  <div class="tool"><figure><div class="bar"><i></i><i></i><i></i></div><img src="{U}assets/tool_maisoku.jpg" alt="マイソク作成の画面" loading="lazy"></figure><h3>マイソク作成</h3><p>仕入れ資料（PDF・画像）を読み取り、マイソクを作成。自信のない項目は黄色で示し、人が確認。</p></div>
  <div class="tool"><figure><div class="bar"><i></i><i></i><i></i></div><img src="{U}assets/tool_zumen.jpg" alt="図面拾いの画面" loading="lazy"></figure><h3>図面拾い</h3><p>図面PDFから数量と見積Excelを作成。推測した箇所は「要確認リスト」に分けて出す。</p></div>
</div>"""

PLANS = """<div class="plans">
  <div><small>まずはここから</small><h4>トライアル</h4><p>1ヶ月で、簡易ツールを1つ御社仕様で動かし、全員がClaudeを使える状態にします。主な業務の作業時間を測り、次に何をすべきかの診断書もお渡しします。</p></div>
  <div><small>本格導入</small><h4>AI導入プロジェクト</h4><p>業務フロー2つを自動化し、社内で直せる状態で引き渡します。Claudeの設定と研修を含みます。</p></div>
  <div><small>終了後</small><h4>定期ドック</h4><p>最新のAI情報と他社事例を共有し、次に自動化できる業務を一緒に見つけます。</p></div>
</div>
<p class="guar"><b>保証</b>AI導入プロジェクトは月15時間以上の削減をお約束します。届かなければ、最大1ヶ月無償で続けます。</p>"""

SERVICES = """<div class="sv">
  <a href="{U}service/ai/index.html"><span class="n">01</span><h3>AI導入支援</h3><p>現場に入って業務と作業時間を測り、効果の大きいものから自動化します。御社専用のツールを1〜2週間で作り、社内で直せる状態で引き渡します。</p><i>→</i></a>
  <a class="sub" href="{U}service/realestate/index.html"><span class="n"></span><h3><small>業種別</small>不動産会社向け</h3><p>反響対応、物件資料、提案書、ポータル登録など、不動産の業務に合わせた定番ツールと導入事例をまとめています。</p><i>→</i></a>
  <a href="{U}service/training/index.html"><span class="n">02</span><h3>AI研修</h3><p>実際の業務を題材に、受講者が自分の手で仕組みを作る研修です。Claudeのセットアップから始めます。</p><i>→</i></a>
</div>"""

FAQ_COMMON = """<div class="faq">
  <details><summary>AIやITに詳しい人が社内にいなくても、大丈夫ですか</summary><div class="ans">大丈夫です。困りごとを話していただければ、こちらで整理して作るものに変えます。Claudeのセットアップと使い方の研修も含まれます。</div></details>
  <details><summary>少人数の会社でも、頼めますか</summary><div class="ans">はい。従業員5名程度の会社でも導入を進めています。</div></details>
  <details><summary>どれくらいで使えるようになりますか</summary><div class="ans">ツール単体なら1〜2週間が目安です。トライアルは1ヶ月で、業務フロー1つを御社仕様で動かすところまで進めます。</div></details>
  <details><summary>作ったものは、誰のものになりますか</summary><div class="ans">御社名義です。契約を続けなくても、そのままお使いいただけます。</div></details>
  <details><summary>作ったあとに業務が変わったら、どうなりますか</summary><div class="ans">担当者が自分で直せる状態で引き渡します。直し方は一緒に動かしながらお伝えします。</div></details>
  <details><summary>費用はどれくらいかかりますか</summary><div class="ans">対象にする業務の数で変わります。無料相談のあとに、内訳付きのお見積をお出しします。</div></details>
</div>"""

def _vx(tag, voice, img, alt, a, b, h, p):
    return ('<div class="tool"><p class="voice"><small>' + tag + '</small>' + voice + '</p><div class="vshot"><figure><div class="bar"><i></i><i></i><i></i></div>'
            '<img src="{U}assets/' + img + '" alt="' + alt + '" loading="lazy"></figure><span class="pop a">' + a + '</span><span class="pop b">' + b + '</span></div><h3>' + h + '</h3><p>' + p + '</p></div>')
VOICES = '<div class="tools vx">' + ''.join([
    _vx('建設・設備工事', '「図面から数量を拾うだけで、1枚3時間かかる…」', 'ex_zumen2.jpg', '図面読み込みの画面', '数量拾いの<br>9割を自動に', '属人化を<br>防ぐ', '図面の自動読み込みと見積作成', '図面PDFから配管の長さと桝の数を読み取り、見積Excelを作成します。'),
    _vx('製造業・商社', '「FAXの見積依頼を、毎回手で打ち直している…」', 'ex_mitsumori.jpg', '見積の自動作成の画面', 'メールもFAXも<br>読み取る', '迷う品目は<br>人が確認', '見積依頼の読み取りと見積書作成', '商品マスタと取引先ごとの単価で、見積書と返信メールの下書きまで作ります。'),
    _vx('飲食店舗運営会社', '「月末月初は、請求書の入力で残業が増える…」', 'ex_keiri.jpg', '経理の自動化の画面', '仕訳まで<br>自動', 'オリジナルの<br>品目の追加も<br>簡単', '請求書の読み取りと仕訳', '仕入先から届く請求書・領収書を読み取り、仕訳して会計ソフトへ登録します。'),
    _vx('広告代理店', '「毎月のレポートづくりで、提案の時間がない…」', 'ex_report.jpg', '定例レポートの画面', '数値は<br>自動で取得', '定性コメントと<br>改善策も自動', '定例レポートと提案書の自動作成', '広告の数値を集めて、定例レポートと定性コメント、改善策まで自動で作成します。'),
]) + '</div>'

INDUSTRY = """<div class="ind">
  <div><h3>飲食店舗運営会社<small>従業員30名</small></h3><p>本部のバックオフィス：請求書・領収書の仕訳、店舗日報と売上の集計、社内用のシフト管理アプリの開発。Googleビジネスプロフィール・SNSの投稿の自動化</p><p class="n">月の残業<b>約60時間</b>を削減</p></div>
  <div><h3>製造・商社<small>従業員100名</small></h3><p>見積依頼のメール・FAXを読み取り、商品マスタと掛率で見積書を作る</p><p class="n">月<b>約500時間</b>を削減<small>見積の作業時間</small></p></div>
  <div><h3>広告代理店<small>従業員10名</small></h3><p>運用レポートの作成、入稿データの準備、提案資料の下書き、クリエイティブ制作、定点データの分析と数値の取得</p><p class="n">月<b>約350時間</b>を削減</p></div>
  <div><h3>建設・設備工事<small>従業員20名</small></h3><p>図面PDFから配管の数量を読み取り、見積Excelを作る</p><p class="n">図面1枚<b>3時間 → 15分</b><small>見積の数量との一致率 90〜100%</small></p></div>
  <div><h3>不動産仲介<small>従業員30名程度</small></h3><p>登録依頼メールの処理、営業のメール配信、反響への自動返信、ポータルへの物件登録</p><p class="n">月<b>約290時間</b>を削減</p></div>
</div>"""

CASES_SHORT = """<div class="cs">
  <div class="c1"><div><p class="who">不動産仲介・資産運用会社（従業員30名前後）</p><h3>相談は入力作業ひとつ。営業のメール配信まで広げて、月140時間が浮いた。</h3></div><p class="fig"><s>250</s><i>→</i><b>110</b><small>時間／月</small></p></div>
  <div class="c1"><div><p class="who">投資用不動産仲介会社（従業員5名程度）</p><h3>大手システムでは実現しなかった3つを、個社開発で実現する。</h3></div><p class="fig"><s>90</s><i>→</i><b>13</b><small>時間／月</small></p></div>
  <div class="c1"><div><p class="who">投資用不動産販売会社</p><h3>提案書が、1枚3〜4時間から30分〜1時間で作れるようになる。</h3></div><p class="fig"><s>200</s><i>→</i><b>50</b><small>時間／月</small></p></div>
</div>"""

CASES_FULL = """<article class="case"><div>
    <p class="who">不動産仲介・資産運用会社（従業員30名前後）</p>
    <h3>相談はバックオフィスの入力作業ひとつ。営業のメール配信まで広げて、月140時間が浮いた。</h3>
    <p class="fig"><s>250</s><i>→</i><b>110</b><small>時間／月</small></p><p class="minus">−140時間／月</p>
    <p class="tx">最初のご相談は「AIに興味はあるが、実際に何ができるのか分からない」。業務を洗い出すと、相談された登録作業の4倍の時間が、営業5名のメール配信にかかっていました。使っていたメール配信SaaSも解約。細かい作業を、現場の方が自分でAI化し始めています。</p>
  </div><div>
    <table class="tb"><thead><tr><th>業務</th><th class="nn">導入前</th><th class="nn">導入後</th></tr></thead>
      <tr><td>登録依頼メールの処理（事務3名）</td><td class="nn">50h</td><td class="nn af">10h</td></tr>
      <tr><td>営業のメール配信（営業5名）</td><td class="nn">200h</td><td class="nn af">100h</td></tr>
      <tr class="sum"><td>合計</td><td class="nn">250h</td><td class="nn af">110h</td></tr></table>
  </div></article>
<article class="case"><div>
    <p class="who">投資用不動産仲介会社（従業員5名程度）</p>
    <h3>大手システムでは実現しなかった3つを、個社開発で実現する。</h3>
    <p class="fig"><s>90</s><i>→</i><b>13</b><small>時間／月</small></p><p class="minus">−77時間／月</p>
    <p class="tx">人に残るのは「確認」と「配信の操作」だけ。調べる・探す・打ち込む作業はAIに置き換えます。反響には夜間・土日も即時に資料を送付します。</p>
  </div><div>
    <table class="tb"><thead><tr><th>業務</th><th class="nn">導入前</th><th class="nn">導入後</th></tr></thead>
      <tr><td>反響への自動返信</td><td class="nn">30h</td><td class="nn af">1h</td></tr>
      <tr><td>メルマガ配信</td><td class="nn">20h</td><td class="nn af">2h</td></tr>
      <tr><td>物件登録（楽待・健美家・自社HP）</td><td class="nn">40h</td><td class="nn af">10h</td></tr>
      <tr class="sum"><td>合計</td><td class="nn">90h</td><td class="nn af">13h</td></tr></table>
  </div></article>
<article class="case"><div>
    <p class="who">投資用不動産販売会社</p>
    <h3>投資家向けの提案書が、1枚3〜4時間から30分〜1時間で作れるようになる。</h3>
    <p class="fig"><s>200</s><i>→</i><b>50</b><small>時間／月</small></p><p class="minus">−150時間／月</p>
    <p class="tx">調べものと下書きはAIが担い、営業は「選ぶ」「整える」「最終確認」だけになります。同じ時間で出せる提案書は約4倍です。</p>
  </div><div>
    <table class="tb"><thead><tr><th>作業（月約60枚）</th><th class="nn">導入前</th><th class="nn">導入後</th></tr></thead>
      <tr><td>マイソクの読み取り・物件概要の入力</td><td class="nn">30h</td><td class="nn af">5h</td></tr>
      <tr><td>地図と駅からの徒歩分数を調べる</td><td class="nn">25h</td><td class="nn af">0h</td></tr>
      <tr><td>周辺の賃貸・売買の成約事例を集める</td><td class="nn">60h</td><td class="nn af">10h</td></tr>
      <tr><td>家賃相場を調べる</td><td class="nn">25h</td><td class="nn af">0h</td></tr>
      <tr><td>提案書のレイアウト作成</td><td class="nn">45h</td><td class="nn af">20h</td></tr>
      <tr><td>最終確認</td><td class="nn">15h</td><td class="nn af">15h</td></tr>
      <tr class="sum"><td>合計</td><td class="nn">200h</td><td class="nn af">50h</td></tr></table>
  </div></article>"""

CEO = """<div class="mg">
  <figure><picture><source srcset="{U}assets/ceo.webp" type="image/webp"><img src="{U}assets/ceo.jpg" alt="代表取締役 石井 由哉"></picture></figure>
  <div>
    <h2 class="h2">使える仕組みと、使える人を、<br>同時に作る。</h2>
    <p class="bio">大学卒業後、東証上場の株式会社ジーニーに入社し、新規事業部の立ち上げに従事。その後、ベンチャー広告代理店に役員として参画し、新規事業を立ち上げから年商10億円規模まで成長させる。同時に組織へのAI導入を主導し、人件費を約30%削減。自分のチームでAIを使い、仕事のやり方が変わった経験をほかの会社でも生かすため、株式会社シクミを創業。</p>
    <p>代表取締役　石井 由哉</p>
    MORE
  </div>
</div>"""

PROFILE = """<table class="tb kv">
  <tr><th>社名</th><td>株式会社シクミ（SHIKUMI INC.）</td></tr>
  <tr><th>代表者</th><td>代表取締役　石井 由哉</td></tr>
  <tr><th>所在地</th><td>〒150-0031 東京都渋谷区桜丘町18-4 二宮ビル1F</td></tr>
  <tr><th>設立</th><td>2026年7月</td></tr>
  <tr><th>資本金</th><td>500万円</td></tr>
  <tr><th>人数</th><td>5名</td></tr>
  <tr><th>事業内容</th><td><b>業務フローの改善（ワークフロー開発）</b><br>AIツールの選定と導入・御社専用ツールの開発・AI研修</td></tr>
  <tr><th>連絡先</th><td>info@shikumi-co.jp</td></tr>
</table>"""

# ---------------- 導入事例（詳細あり4件＋そのほかの実績）
def _flow(title, tot, rows):
    tr = ''
    for w, b, hm, a, ai in rows:
        tr += ('<tr><td>%s</td><td class="h">%s</td><td%s>%s</td><td class="h">%s</td><td class="%s">%s</td></tr>'
               % (w, b, '' if hm else ' class="no"', hm or '―', a, 'ai' if ai else 'no', ai or '―'))
    return ('<div class="flw"><table class="fl"><caption>%s<b>%s</b></caption><thead><tr><th>作業</th><th style="text-align:right">導入前</th><th>導入後：人がやる</th><th style="text-align:right">導入後</th><th>導入後：AIがやる</th></tr></thead>%s</table></div>' % (title, tot, tr))

CASE_LIST = [
 dict(slug='fudosan-chukai', who='不動産仲介・資産運用会社', size='従業員30名前後', tag='',
      h='相談は入力作業ひとつ。営業のメール配信まで広げて、月140時間が浮いた。', nl='対象業務の作業時間', n='−140時間／月',
      fig=('250', '110', '時間／月', '−140時間／月'),
      table=[('登録依頼メールの処理（事務3名）', '50h', '10h'), ('営業のメール配信（営業5名）', '200h', '100h'), ('合計', '250h', '110h')],
      ask='「AIに興味はあるが、実際に何ができるのか分からない」',
      found=['登録依頼の処理に月50時間（相談された業務）', '営業5名のメール配信に月200時間', 'AIを使える人が社内にいない'],
      steps=[('AIを全員の手元に', 'Claudeの登録とセットアップ。実際の業務を題材に、使い方を軽い研修で覚えてもらう。'),
             ('バックオフィスを自動化', '登録依頼メールが届くと、添付の保存・DB登録・書式変換・社内共有までを自動で行う。'),
             ('営業のメール配信を作り直す', '自社の書式に合わせた一斉送信ツールを開発し、配信SaaSを解約。改修は社内でできる状態で引き渡し。')],
      flows=[('登録依頼メールの処理', '50h → 10h', [('メールを開いて依頼内容を確認', '8h', '依頼内容の確認', '6h', ''), ('添付ファイルをフォルダに保存', '10h', '', '0h', '自動で保存'), ('DBへ転記', '16h', '要確認分だけ', '2h', '自動で転記'), ('自社書式に変換', '12h', '', '0h', '自動で変換'), ('社内に共有', '4h', '最終送信', '2h', '共有文を作成')]),
             ('営業のメール配信', '200h → 100h', [('配信先リストの抽出', '40h', '条件を選ぶ', '10h', '条件で抽出'), ('文面の作成', '50h', '調整', '20h', '下書きを作成'), ('添付の準備（容量分割・リンク化）', '30h', '確認', '5h', '分割・リンク化'), ('送信作業', '50h', '予約送信', '35h', ''), ('返信・開封の確認', '30h', '返信対応', '30h', '')])],
      flow_h='登録依頼の処理は、メールが届いた時点で終わっている。営業は「送る」と「返信」に集中する。',
      extra=['使っていたメール配信SaaSも解約', 'フォルダ整理、メール文の下書き、スプレッドシート連携など、細かい作業を現場の方が自分でAI化し始めた', '営業が提案に使える時間が増え、新規の商談件数が3ヶ月前の1.3倍に'],
      shot=('tool_mail.jpg', '自社の書式に合わせて作った一斉送信ツール（楽々メール）'), note=''),
 dict(slug='fudosan-toushi', who='投資用不動産仲介会社', size='従業員5名程度', tag='',
      h='大手システムでは実現しなかった3つを、個社開発で実現する。', nl='対象業務の作業時間', n='90 → 13時間／月',
      fig=('90', '13', '時間／月', '−77時間／月'),
      table=[('反響への自動返信（営業）', '30h', '1h'), ('メルマガ配信（営業）', '20h', '2h'), ('物件登録（バックオフィス）', '40h', '10h'), ('合計', '90h', '13h')],
      ask='', found=[], steps=[],
      flows=[('反響への自動返信', '30h → 1h', [('反響メールの確認', '6h', '', '0h', '自動で読み取り'), ('物件資料を探して送付', '15h', '', '0h', '即時に送付（夜間・土日も）'), ('顧客情報の入力', '9h', '確認', '1h', '自動で登録')]),
             ('メルマガ配信', '20h → 2h', [('配信グループの振り分け', '8h', '', '0h', '希望条件でタグ付け'), ('重複送信のチェック', '4h', '', '0h', '自動で除外'), ('配信作業', '8h', '配信', '2h', '')]),
             ('物件登録', '40h → 10h', [('楽待への登録', '7h', '確認', '2h', '自動で入力'), ('健美家への登録', '13h', '確認', '3h', '自動で入力'), ('自社HPへの登録', '20h', '確認', '5h', '自動で入力')])],
      flow_h='人に残るのは「確認」と「配信の操作」だけ。調べる・探す・打ち込む作業はAIに置き換える。',
      extra=['反響には夜間・土日も即時に資料を送付', '使っていたメール配信SaaSも解約'],
      shot=None, note=''),
 dict(slug='fudosan-hanbai', who='投資用不動産販売会社', size='', tag='',
      h='投資家向けの提案書が、1枚3〜4時間から30分〜1時間で作れるようになる。', nl='提案書づくりの作業時間', n='200 → 50時間／月',
      fig=('200', '50', '時間／月', '−150時間／月'),
      table=[('投資家向け提案書の作成（営業／月約60枚）', '200h', '50h')],
      ask='', found=[], steps=[],
      flows=[('投資家向け提案書の作成', '200h → 50h', [('マイソクの読み取り・物件概要の入力', '30h', '確認', '5h', '読み取り・入力'), ('地図と駅からの徒歩分数を調べる', '25h', '', '0h', '自動で取得'), ('周辺の賃貸・売買の成約事例を集める', '60h', '取捨選択', '10h', '自動で収集'), ('家賃相場を調べる', '25h', '', '0h', '自動で算出'), ('提案書のレイアウト作成', '45h', '調整', '20h', '自動で作成'), ('最終確認', '15h', '最終確認', '15h', '')])],
      flow_h='調べものと下書きはAIが担い、営業は「選ぶ」「整える」「最終確認」だけになる。',
      extra=['同じ時間で、出せる提案書は約4倍'],
      shot=('tool_teian.jpg', 'マイソクを入れるだけで、地図・周辺情報・売買事例を集めて提案書にするツール（楽々提案）'), note=''),
 dict(slug='kensetsu-zumen', who='建設・設備工事会社', size='従業員20名', tag='',
      h='図面からの数量拾いを、AIで。1件に約1週間かかっていた拾い出しを短くし、属人化を防ぐ。', nl='図面1枚あたり', n='3時間 → 15分',
      fig=('3時間', '15分', '図面1枚あたり', '導入済み。見積の数量との一致率 90〜100%'),
      table=[], ask='', found=[], steps=[], flows=[],
      body=['図面PDFから配管の口径・長さ、桝などの数量を読み取り、確認が必要な箇所をリストにして、見積Excelで出力します。', '汎用のサービスではなく、この会社の見積フォーマットと拾い方のルールに合わせて、オーダーメイドで作りました。導入は完了し、日々の見積づくりで使われています。'],
      html="""<section class="sec"><div class="w"><h2 class="h2" style="font-size:clamp(1.4rem,3vw,2.1rem)">見積づくりの「数量拾い」に、<br>時間と属人化の2つの課題があった。</h2>
<div class="cd" style="margin-top:clamp(28px,4vw,48px)"><div><h2>時間がかかる</h2><ul class="dash"><li>担当者が図面を見て、配管・継手を1本ずつ数えてExcelに転記</li><li>数量拾いに1件あたり約1週間</li><li>月2〜3件の見積で、拾い出しだけに月50〜80時間前後</li></ul></div>
<div><h2>属人的で、ミスが起きる</h2><ul class="dash"><li>配管・継手50〜100種類を、A4で10〜20枚の図面から目で数える</li><li>数え漏れ・転記ミスが起きやすい</li><li>毎回条件が違ってマニュアルにできず、担当者の経験に頼っている</li></ul></div></div></div></section>
<section class="sec"><div class="w"><h2 class="h2" style="font-size:clamp(1.4rem,3vw,2.1rem)">図面PDFを入れて、確認事項に答え、<br>Excelを出す。</h2>
<div class="steps" style="margin-top:28px"><div><h3>図面PDFを入れる</h3><p>CADから出したPDFをドラッグ＆ドロップ。解析は1枚約2分で、画面を閉じても処理は続きます。</p></div><div><h3>確認事項に答える</h3><p>材質や桝の深さなど、AIが迷った所だけを「要確認リスト」で聞きます。図面上の場所も示します。</p></div><div><h3>見積Excelを出す</h3><p>拾った数量が、この会社の見積内訳の書式に入った状態で出力されます。根拠（場所・読み方）も残ります。</p></div></div>
<div class="flw"><table class="fl"><caption>数量拾いの流れ</caption><thead><tr><th>導入前：人がやる</th><th>導入後：人がやる</th><th>導入後：AIがやる</th></tr></thead>
<tr><td>図面を見て、配管・継手を1本ずつ数える</td><td>図面PDFを入れる</td><td class="ai">数量を拾う（4枚で約7分）</td></tr>
<tr><td>数量をExcelに転記する</td><td>要確認リストに答える</td><td class="ai">見積Excelに出力</td></tr>
<tr><td>見直し・修正を繰り返す</td><td>最終チェック</td><td class="ai">拾った線を太さごとに色分けして表示</td></tr></table></div></div></section>
<section class="sec"><div class="w"><div class="cd"><div><h2>導入後の読み取り精度</h2><p>導入は完了し、見積の実務で使われています。担当者の数量との一致率は、この会社の拾い方の決まりを反映した結果、どの種類の図面でも90%以上になりました。</p><p class="fln">仕様書・機器表などの文字は、スキャンした資料も含めて全ページ読み取れました。スキャン図面の配管の長さは、AIが下書きを出し、最後は担当者が確定する形にしています。</p></div>
<div><table class="tb"><thead><tr><th>図面の種類</th><th class="nn">導入前の検証</th><th class="nn">導入後</th></tr></thead>
<tr><td>外構図（屋外排水・給水、桝）</td><td class="nn">88%</td><td class="nn af">95%</td></tr><tr><td>ピット配管図</td><td class="nn">44%</td><td class="nn af">94%</td></tr><tr><td>各階平面図（給水・排水）</td><td class="nn">68%</td><td class="nn af">90%</td></tr><tr><td>空調ダクト平面図</td><td class="nn">95%</td><td class="nn af">95%</td></tr></table></div></div></div></section>""",
      flow_h='', extra_h='導入で変わること', extra=['拾い方のルールが仕組みに蓄積され、担当者以外でも同じ精度で拾える（属人化を防ぐ）', '数え漏れ・転記ミスを、要確認リストとチェック図で確認できる', '休職・退職・繁忙期でも見積が止まらない', '見積の数量の精度が上がり、余分な仕入れを減らして原価を下げる取り組みが社内で始まった'],
      shot=('ex_zumen2.jpg', '要確認の箇所を図面上で示す確認画面'), note=''),
]

def case_cards(U, skip=None, cls='cc'):
    out = ''
    for c in CASE_LIST:
        if c['slug'] == skip: continue
        out += ('<a href="%scases/%s/index.html"><p class="who">%s%s%s</p><h3>%s</h3><p class="n">%s<b>%s</b></p><span class="go">詳しくみる<i>→</i></span></a>'
                % (U, c['slug'], c['who'], ('（%s）' % c['size']) if c['size'] else '', ('<i>%s</i>' % c['tag']) if c['tag'] else '', c['h'], c['nl'], c['n']))
    return '<div class="%s">%s</div>' % (cls, out)

OTHERS = """<div class="ind">
  <div><h3>製造・商社<small>従業員100名</small></h3><p>見積依頼のメール・FAXを読み取り、商品マスタと掛率で見積書を作る</p><p class="n">月<b>約500時間</b>を削減<small>見積の作業時間</small></p></div>
  <div><h3>広告代理店<small>従業員10名</small></h3><p>運用レポートの作成、入稿データの準備、提案資料の下書き、クリエイティブ制作、定点データの分析と数値の取得</p><p class="n">月<b>約350時間</b>を削減<small>1人が受け持てるクライアント数が3〜4社から5〜7社に</small></p></div>
  <div><h3>飲食店舗運営会社<small>従業員30名</small></h3><p>本部のバックオフィス：請求書・領収書の仕訳、店舗日報と売上の集計、社内用のシフト管理アプリの開発。Googleビジネスプロフィール・SNSの投稿の自動化</p><p class="n">月の残業<b>約60時間</b>を削減<small>Googleの口コミが40件増加</small></p></div>
</div>"""

def case_page(c):
    U = '{U}'
    who = c['who'] + (('（%s）' % c['size']) if c['size'] else '')
    b, a, unit, minus = c['fig']
    sec = '<section class="sec" style="padding-top:0"><div class="w"><div class="cd"><div><p class="who">%s</p><p class="fig" style="margin-top:14px"><s>%s</s><i>→</i><b>%s</b><small>%s</small></p><p class="minus">%s</p>%s</div><div>' % (c['nl'], b, a, unit, minus, ('<p class="note">%s</p>' % c['note']) if c['note'] else '')
    if c['table']:
        rows = ''.join('<tr%s><td>%s</td><td class="nn">%s</td><td class="nn af">%s</td></tr>' % (' class="sum"' if t[0] == '合計' else '', t[0], t[1], t[2]) for t in c['table'])
        sec += '<table class="tb"><thead><tr><th>業務</th><th class="nn">導入前</th><th class="nn">導入後</th></tr></thead>%s</table>' % rows
    else:
        sec += '<h2>AIに置き換えた作業</h2>' + ''.join('<p>%s</p>' % x for x in c.get('body', []))
    sec += '</div></div></div></section>'
    if c['ask']:
        sec += ('<section class="sec"><div class="w"><div class="cd"><div><h2>最初のご相談</h2><p class="cq">%s</p></div><div><h2>ヒアリングで分かったこと</h2><ul class="dash">%s</ul></div></div>'
                % (c['ask'], ''.join('<li>%s</li>' % x for x in c['found'])))
        sec += '<h2 class="ch2" style="margin-top:clamp(48px,6vw,80px)">進め方</h2><div class="steps" style="margin-top:20px">%s</div></div></section>' % ''.join('<div><h3>%s</h3><p>%s</p></div>' % x for x in c['steps'])
    sec += c.get('html', '')
    if c['flows']:
        sec += '<section class="sec"><div class="w"><h2 class="h2" style="font-size:clamp(1.4rem,3vw,2.1rem)">%s</h2><p class="fln">朱色のマスがAIの作業、白いマスが人の作業です。</p>%s%s</div></section>' % (
            c['flow_h'], ''.join(_flow(*f) for f in c['flows']), ('<p class="fln">%s</p>' % c['note']) if c['note'] else '')
    sec += '<section class="sec"><div class="w"><div class="cd"><div><h2>%s</h2><ul class="dash">%s</ul></div><div>%s</div></div></div></section>' % (
        c.get('extra_h', '時間のほかに変わったこと'), ''.join('<li>%s</li>' % x for x in c['extra']),
        ('<figure class="cshot"><img src="{U}assets/%s" alt="%s" loading="lazy"></figure><p class="fln">%s</p>' % (c['shot'][0], c['shot'][1], c['shot'][1])) if c['shot'] else '')
    sec += '<section class="sec"><div class="w"><h2 class="h2" style="font-size:clamp(1.4rem,3vw,2.1rem)">ほかの事例</h2>%s<p style="margin-top:clamp(28px,4vw,44px)"><a class="arrow" href="{U}cases/index.html"><i>→</i>導入事例の一覧へ</a></p></div></section>{BAND}' % case_cards('{U}', skip=c['slug'], cls='cc w3')
    tagx = ('<p class="who" style="margin-top:4px">%s%s</p>' % (who, ('<i>%s</i>' % c['tag']) if c['tag'] else ''))
    page('cases/%s/index.html' % c['slug'], '%s｜導入事例｜株式会社シクミ' % who, c['h'], 'cases',
         phead('{U}', ['<a href="{U}cases/index.html">導入事例</a>', who], c['h'], '', tagx, small=True) + sec)

# ---------------- トップ
page('index.html', '株式会社シクミ｜面倒だと思ったら、シクミ化。', '現場に入って業務を一緒に測り、効果の大きいものからAIで仕組みに変える。仕組みづくりと人の育成を同時に行い、AIが定着する組織をつくります。', '', """
<section class="hero"><div class="bgp"><img src="{U}assets/hero.jpg" alt=""></div>""" + mark('h') + """<div class="w"><div class="in">
  <p class="sub">現場の時間を取り戻し、AIを使いこなせる会社へ。</p>
  <h1>面倒だと思ったら、<br><em>シクミ化。</em></h1>
  <p class="d">シクミは、現場に入って業務を一緒に測り、効果の大きいものから、御社の業務に合わせてオーダーメイドで仕組みを変えていく会社です。AIを使える仕組みづくりと人の育成を同時に行い、AIが定着する組織をつくります。</p>
  <div class="cta"><a class="btn btn-fill" href="{U}contact/index.html">無料で相談する</a></div>
</div></div></section>

<section class="sec"><div class="w">
  <div class="g2"><h2 class="h2">こんな状況、<br>ありませんか。</h2>
    <ul class="chk">
      <li>AIを契約したが、文章づくりにしか使えていない</li>
      <li>今のAIで何ができるのか、自社のどこに使えるのかが分からない</li>
      <li>資料づくりや入力、メール配信の作業に、営業と事務の時間が取られている</li>
      <li>システムを入れたが、現場で使われなくなった</li>
      <li>社内にAIやITに詳しい人がいない</li>
    </ul></div>
  <div class="bridge"><p>AIやシステムに詳しくなくても大丈夫です。</p><strong>シクミが御社の<em>「AI推進担当」</em>として、<br>現場に定着するところまでご一緒します。</strong></div>
</div></section>

<section class="sec"><div class="w">
  <h2 class="h2">シクミが<br><em>選ばれる理由</em></h2>
  <div class="rs">
    <div class="r"><span class="no">01</span><div><h3>見えていない課題まで拾う</h3><p>ご相談いただく業務は、たいてい全体の一部です。主な業務の作業時間を一緒に測り、相談の外にある大きな作業まで洗い出します。</p></div><ul class="dash"><li>相談された業務の外まで、作業時間を測る</li><li>効果の大きい順に並べて、着手を決める</li><li>次に何をすべきかを診断書でお渡し</li></ul></div>
    <div class="r"><span class="no">02</span><div><h3>現場目線で、細部まで作り込む</h3><p>現場で使われなくなる理由は、細かい使いにくさです。担当の方が毎日触る前提で作ります。</p><ul class="dash" style="margin-top:12px"><li>PCを閉じても、予約した時刻に送信される</li><li>一斉送信でも20MBまで添付できる</li><li>配信までのクリック数を最小限に抑える</li></ul></div><figure><img src="{U}assets/tool_mail.jpg" alt="ツールの画面" loading="lazy"></figure></div>
    <div class="r"><span class="no">03</span><div><h3>定着するまで、現場に入る</h3><p>全員のPCにClaudeをセットアップし、実際の業務を題材に使い方を覚えていただきます。作ったものは担当者と一緒に動かします。</p></div><ul class="dash"><li>関わった方は全員、AIを使える状態に</li><li>担当者が自分で直せる状態で引き渡し</li><li>作ったものは御社名義。続けなくても使える</li></ul></div>
  </div>
</div></section>

<section class="sec"><div class="w">
  <h2 class="h2">サービス</h2>
  """ + SERVICES + """
</div></section>

<section class="sec"><div class="w">
  <h2 class="h2">御社の「こうしたい」を、<br>オーダーメイドで形にします。</h2>
  <p class="lead">既製のAIサービスでは届かない所も、御社の業務に合わせた専用ツールを1〜2週間で作ります。これまでに形にしたものの例です。</p>
  """ + VOICES + """
  <p style="margin-top:clamp(32px,5vw,56px)"><a class="arrow" href="{U}service/realestate/index.html"><i>→</i>不動産会社向けのツールと業務一覧をみる</a></p>
</div></section>

<section class="sec"><div class="w">
  <h2 class="h2">導入事例</h2>
  <p class="lead">多岐にわたる業種と現場で、作業時間を減らしています。</p>
  """ + case_cards('{U}') + """
  <h3 class="sub2">そのほかにも、こんな実績があります</h3>
  """ + OTHERS.replace('class="ind"', 'class="ind" style="margin-top:18px"') + """
  <p style="margin-top:clamp(32px,5vw,56px)"><a class="arrow" href="{U}cases/index.html"><i>→</i>導入事例の一覧をみる</a></p>
</div></section>

<section class="sec"><div class="w">""" + CEO.replace('MORE', '<p style="margin-top:22px"><a class="arrow" href="{U}company/index.html"><i>→</i>会社概要をみる</a></p>') + """</div></section>

<section class="sec"><div class="w"><h2 class="h2" style="text-align:center">よくあるご質問</h2>""" + FAQ_COMMON + """</div></section>
{BAND}""")

# ---------------- サービス一覧
page('service/index.html', 'サービス｜株式会社シクミ', 'AI導入支援（不動産会社向けを含む）とAI研修。仕組みづくりから、使える人づくりまで。', 'service',
     phead('{U}', ['サービス'], '仕組みづくりから、<br><em>使える人</em>づくりまで。', '現場に入って業務を測り、仕組みに変え、社内で回る状態にする。AI導入支援とAI研修を、同じチームが担当します。') + """
<section class="sec" style="padding-top:0"><div class="w">""" + SERVICES + """</div></section>
<section class="sec"><div class="w"><h2 class="h2">進め方は、3つの段階から選べます。</h2>""" + PLANS + """</div></section>
{BAND}""")

# ---------------- AI導入支援（新規）
page('service/ai/index.html', 'AI導入支援｜株式会社シクミ', '現場に入って業務と作業時間を測り、効果の大きいものから自動化。御社専用のツールを作り、社内で直せる状態で引き渡します。', 'service',
     phead('{U}', ['<a href="{U}service/index.html">サービス</a>', 'AI導入支援'], 'いまの業務フローを、<br><em>AIを活用した形</em>に進化させます。', '全業務を伺ったうえで、誰がどの順で何をするかを整理し、必要なAIツールを選び、足りない所だけを作ります。作業を減らせる所だけでなく、売上を伸ばせる所も一緒に探します。') + """
<section class="sec" style="padding-top:0"><div class="w">
  <div class="g2"><h2 class="h2">こんな状況、<br>ありませんか。</h2>
    <ul class="chk">
      <li>AIを契約したが、文章づくりにしか使えていない</li>
      <li>どの業務から手をつければいいのか分からない</li>
      <li>システムを入れたが、現場で使われなくなった</li>
      <li>作った人が辞めると、誰も直せなくなる</li>
    </ul></div>
</div></section>
<section class="sec"><div class="w">
  <h2 class="h2">話して、確かめて、すぐ使える。</h2>
  <p class="lead">準備していただくのは、いつもの仕事の話だけです。</p>
  <div class="steps">
    <div><h3>話す</h3><p>困りごとをそのまま話してください。業務と作業時間を一緒に整理し、どこから手をつけるかを決めます。</p></div>
    <div><h3>確かめる</h3><p>AIで速く作った画面を、担当者と一緒に触って確かめながら、御社の書式とデータに合わせて直します。</p></div>
    <div><h3>使う</h3><p>業務に合った仕組みを、すぐに使い始められます。作ったものは御社名義。続けなくても、そのまま使えます。</p></div>
  </div>
</div></section>
<section class="sec"><div class="w"><h2 class="h2">進め方は、3つの段階から選べます。</h2>""" + PLANS + """</div></section>
<section class="sec"><div class="w">
  <h2 class="h2">作る「だけ」で、<br>終わらせません。</h2>
  <div class="rs">
    <div class="r"><span class="no">01</span><div><h3>全員が使える状態にする</h3><p>全員のPCにClaudeをセットアップし、実際の業務を題材に使い方を覚えていただきます。</p></div><ul class="dash"><li>セットアップと初期設定</li><li>実務を題材にした使い方研修</li></ul></div>
    <div class="r"><span class="no">02</span><div><h3>社内で直せる形で渡す</h3><p>作ったものは担当者と一緒に動かし、直し方までお伝えします。業務が変わっても、自分たちで対応できます。</p></div><ul class="dash"><li>担当者と一緒に動かす</li><li>直し方の手順を残す</li></ul></div>
  </div>
</div></section>
<section class="sec"><div class="w"><h2 class="h2" style="font-size:clamp(1.4rem,3vw,2.1rem)">業種別のご案内</h2><div class="sv" style="margin-top:20px"><a href="{U}service/realestate/index.html"><span class="n">不動産</span><h3>不動産会社向け</h3><p>反響対応、物件資料、提案書、ポータル登録など、不動産の業務に合わせた定番ツールと導入事例をまとめています。</p><i>→</i></a></div></div></section>
<section class="sec"><div class="w"><h2 class="h2" style="text-align:center">よくあるご質問</h2>""" + FAQ_COMMON + """</div></section>
{BAND}""")

# ---------------- 不動産会社向け（ツール統合）
page('service/realestate/index.html', '不動産会社向け｜AI導入支援｜株式会社シクミ', '反響対応、物件資料、提案書、ポータル登録。不動産会社の営業と事務に毎日発生する作業を、御社の書式とデータに合わせて仕組みに変えます。', 'service',
     phead('{U}', ['<a href="{U}service/index.html">サービス</a>', '<a href="{U}service/ai/index.html">AI導入支援</a>', '不動産会社向け'], '不動産会社の営業の時間を取り戻し、<br><em>AIを使いこなせる</em>会社へ。', '反響対応、物件資料、提案書、ポータル登録。不動産会社の営業と事務に毎日発生する作業を、御社の書式とデータに合わせて仕組みに変えます。') + """
<section class="sec" style="padding-top:0" id="tools"><div class="w">
  <h2 class="h2">こうしたツールを、<br>1〜2週間で作ります。</h2>
  <p class="lead">どれも不動産会社の現場で実際に動いているツールです。</p>
  """ + TOOLS + """
</div></section>
<section class="sec"><div class="w">
  <h2 class="h2">AIに任せられる業務は、<br>まだたくさんあります。</h2>
  <div class="tg">
    <div><h4>仲介・資産運用</h4><ul><li>反響への自動返信・資料送付</li><li>ポータルへの物件一括登録・再掲載</li><li>希望条件に合わせたメルマガ配信</li><li>投資家向け提案書の作成</li><li>追客メールの下書き</li><li>商談の議事録と次の対応の整理</li><li>登録依頼メールの添付保存・DB登録</li><li>重説・契約書の下書きチェック</li></ul></div>
    <div><h4>賃貸管理</h4><ul><li>オーナー報告書の作成</li><li>請求書・領収書の読み取りと仕訳</li><li>更新・解約の案内文の作成</li><li>入居者からの問合せへの一次回答</li><li>修繕依頼の受付と業者への連絡</li><li>滞納者への連絡文の作成</li><li>管理ソフトのデータ集計</li><li>空室募集の物件登録</li></ul></div>
    <div><h4>販売・買取再販</h4><ul><li>仕入れ資料の読み取りと物件情報化</li><li>収支シミュレーションの作成</li><li>マイソク・販売図面の作成</li><li>投資家向け提案資料の作成</li><li>レインズ・ポータルの新着物件チェック</li><li>査定書の下書き</li><li>案件の進み具合の共有</li><li>契約までの必要書類チェック</li></ul></div>
  </div>
</div></section>
<section class="sec" id="cases"><div class="w">
  <h2 class="h2">導入事例</h2>
  <p class="lead">対象業務にかかっていた月の作業時間を、導入前後で比べています。</p>
  <div style="margin-top:clamp(24px,4vw,48px)">""" + CASES_FULL + """</div>
</div></section>
{BAND}""")

# ---------------- AI研修（文言は助成金要件に合わせた現行文のまま）
COURSE = '不動産業界における現場部門の業務DX推進者向けDX研修（Claude活用による業務変革）'
page('service/training/index.html', '法人向けAI研修｜株式会社シクミ', '不動産業向けの職務別AI研修講座。2.5時間×4回・計10時間の通学制研修で、生成AIを毎日の業務で使い続けられる状態にします。受講料300,000円／1名（税別）。', 'service',
     phead('{U}', ['<a href="{U}service/index.html">サービス</a>', '法人向けAI研修'], '法人向け<em>AI研修</em>', '「触ってみた」で止まっている生成AIを、毎日の業務で使い続けられる状態にする実践研修です。職務別に定型のコースを用意し、受講後に「自分の面倒を、自分で仕組みにできる」ことをゴールにしています。',
           '<div class="cta"><a class="btn btn-fill" href="{U}contact/index.html">研修について相談する</a></div><div class="facts"><div><b>計10時間</b><span>2.5時間×全4回</span></div><div><b>通学制（対面）</b><span>講師と同じ場で手を動かす演習形式</span></div><div><b>3名から</b><span>部署単位など複数名も可</span></div></div>') + """
<section class="sec" style="padding-top:0"><div class="w">
  <p class="big" style="max-width:26em;font-size:clamp(1.15rem,2.2vw,1.5rem);font-weight:700;line-height:2">シクミのAI研修は、ツールの使い方を覚える講座ではありません。不動産業の各職務で発生する定型業務（物件書類の整理、工事見積の比較、取引先への返信、報告書の集計など）を題材に、生成AIをどう組み込めば時間が戻ってくるかを、手を動かしながら身につけます。研修が終わったとき、受講者の手元には「動く仕組み」が一つ残ります。</p>
</div></section>
<section class="sec"><div class="w">
  <h2 class="h2">研修の特長</h2>
  <div class="f3">
    <div><span class="k">01</span><h3>職務に直結した題材</h3><p>一般的なプロンプト講座ではなく、不動産業の職務で実際に発生する書類・メール・シートを題材に演習します。学んだことがそのまま翌日の仕事になります。</p></div>
    <div><span class="k">02</span><h3>未経験からでも安心</h3><p>プログラミングの知識は不要。パソコンの基本操作ができれば受講できます。用語の説明と、やってはいけないことの線引きから始めます。</p></div>
    <div><span class="k">03</span><h3>3名から受講可能</h3><p>まず少人数で試してから社内に広げることもできます。部署単位など複数名での受講もご相談ください。</p></div>
  </div>
</div></section>
<section class="sec"><div class="w">
  <div class="g2"><h2 class="h2">こんな<br>お悩みに。</h2>
    <div><ul class="chk">
      <li>AIを契約したが、触ってみただけで業務に活きていない</li>
      <li>社内に教えられる人がいない。何から始めればいいか分からない</li>
      <li>情報漏洩や、もっともらしい誤情報が不安で、現場に広げられない</li>
    </ul><p class="lead">多くは、最初に正しい手順と社内ルールを整えれば解消できます。研修では「安全に・正しく・毎日使える」状態を、受講者が自分の手で作ります。</p></div></div>
</div></section>
<section class="sec"><div class="w">
  <h2 class="h2">選ばれる理由</h2>
  <div class="f3">
    <div><span class="k">01</span><h3>不動産の現場でAIを実装している会社が教える</h3><p>シクミ自身が不動産会社に入り、書類の自動入力や報告書の自動作成といった仕組みを構築・運用しています。実際に機能している使い方だけをお伝えします。</p></div>
    <div><span class="k">02</span><h3>職務に特化した10時間</h3><p>職務別のコースごとに定型のカリキュラムを用意しています。講師の実演と、受講者各自のPCで仕組みを組み立てる演習を交互に行う、手を動かす10時間です。</p></div>
    <div><span class="k">03</span><h3>研修後も質問できる</h3><p>研修終了後も、実務で出てきた疑問にメールやチャットでお答えする期間を設けます。「研修を受けて終わり」にしません。</p></div>
  </div>
</div></section>
<section class="sec"><div class="w">
  <h2 class="h2">受講までの流れ</h2>
  <div class="steps" style="grid-template-columns:repeat(auto-fit,minmax(220px,1fr))">
    <div><h3>無料相談</h3><p>オンライン約30分。目的・対象者・人数を伺い、受講するコースを一緒に決めます。</p></div>
    <div><h3>お申し込み</h3><p>日程を確定し、お申し込み。週1回×4週など、ご都合に合わせて調整します。</p></div>
    <div><h3>研修実施</h3><p>2.5時間×4回。基礎のインプットと、職務の定型業務を題材にした実践演習を行います。</p></div>
    <div><h3>定着フォロー</h3><p>出席・実施記録をお渡しします。研修後も一定期間、実務での疑問にお答えします。</p></div>
  </div>
</div></section>
<section class="sec" id="course"><div class="w">
  <h2 class="h2">研修コース</h2>
  <p class="lead">職務・業務内容に応じてコースを設定しています。各コースは定型のカリキュラムに沿って実施します。</p>
  <div class="f3" style="margin-bottom:clamp(36px,5vw,64px)">
    <div><span class="k">形式</span><p>通学制（対面）。講師の実演と、受講者各自のPCで仕組みを組み立てる演習を交互に行います。録画視聴型（eラーニング）ではありません。</p></div>
    <div><span class="k">時間</span><p>1回2.5時間×全4回、計10時間。週1回×4週を基本に日程を調整します。</p></div>
    <div><span class="k">使用ツール</span><p>Claude（Anthropic社の生成AI）を使用します。受講者各自のPCで実際に操作しながら進めます。</p></div>
  </div>
  <h3 class="h3" style="margin-bottom:18px">""" + COURSE + """</h3>
  <table class="tb kv">
    <tr><th>研修名</th><td>""" + COURSE + """</td></tr>
    <tr><th>時間数</th><td><b>合計10時間</b>（全4回／各2.5時間）</td></tr>
    <tr><th>実施方法</th><td>通学制（対面）</td></tr>
    <tr><th>対象者</th><td>不動産業界における現場部門の業務DX推進者<br>（物件書類の受付・管理、工事見積の比較・査定、契約書類の作成・管理、テナント・取引先対応の業務を担う方）</td></tr>
    <tr><th>対象業務</th><td>物件書類の受付・管理（ファイル命名・フォルダ格納）、工事見積の比較・査定、契約書類の作成・管理、テナント・取引先対応（メール起点の受付・返信）、業務システムへの入力・資料作成</td></tr>
    <tr><th>研修目的</th><td>自部署の定型業務を生成AI（Claude）で仕組み化し、部署全体が同じ手順で使える「型」を自ら設計・運用できる状態をつくる</td></tr>
    <tr><th>カリキュラム</th><td><ol>
      <li>不動産業界における現場部門の業務DX推進者による、部署の生成AI業務環境の整備</li>
      <li>不動産業界における現場部門の業務DX推進者による、情報管理ルール策定と書類整理の仕組み化</li>
      <li>不動産業界における現場部門の業務DX推進者による、メール起点業務の生成AI自動化</li>
      <li>不動産業界における現場部門の業務DX推進者による、業務システム入力・資料作成の自動化と部署展開</li>
    </ol></td></tr>
    <tr><th>標準定員</th><td>3〜10名</td></tr>
  </table>
  <p class="note">※ 他の職務向けコースは順次追加します。受講のご相談・お見積はお問い合わせからご連絡ください。</p>
</div></section>
<section class="sec"><div class="w">
  <div class="g2"><h2 class="h2">料金</h2>
    <div>
      <p class="who">法人向けAI研修（計10時間）</p>
      <p class="price">300,000円<small>／ 1名（税別）</small><span>税込 330,000円</span></p>
      <ul class="dash" style="margin-top:18px;font-weight:400">
        <li>2.5時間×4回の講義・演習（通学制）</li>
        <li>教材・資料、受講環境の構築支援</li>
        <li>出席・実施記録のお渡し、研修期間中のQ&amp;A対応</li>
        <li>※ 生成AI（Claude）の利用料は含みません</li>
      </ul>
      <p class="lead" style="font-size:.9rem"><b>複数名・訪問での実施</b>は、人数と形式に応じて内訳付きのお見積をお出しします。</p>
      <p class="lead" style="font-size:.9rem"><b>人材開発支援助成金</b>の対象となる場合があります。対象可否は労働局の審査によるため、受給をお約束するものではありません。ご希望があれば、無料相談の際に目安をお伝えします。</p>
    </div></div>
</div></section>
<section class="sec"><div class="w"><h2 class="h2" style="text-align:center">よくあるご質問</h2>
  <div class="faq">
    <details><summary>ITが苦手な社員ばかりでも受講できますか？</summary><div class="ans">できます。対象は非エンジニアの方で、パソコンの基本操作ができれば十分です。用語の説明と、安全に使うためのルールから始めます。</div></details>
    <details><summary>何名から申し込めますか？</summary><div class="ans">3名から実施できます。標準定員は3〜10名で、部署単位など複数名での受講もご相談ください。</div></details>
    <details><summary>オンラインでも受講できますか？</summary><div class="ans">現在のコースは通学制（対面）で実施しています。講師とリアルタイムにやり取りする同時双方向型のオンライン開催については、無料相談の際にご相談ください。</div></details>
    <details><summary>期間はどれくらいですか？</summary><div class="ans">1名あたり計10時間（2.5時間×全4回）です。週1回×4週を基本に、ご都合に合わせて日程を調整します。</div></details>
    <details><summary>研修だけの依頼もできますか？</summary><div class="ans">できます。AI導入コンサルティングとセットでなくても、研修のみでお引き受けしています。各コースは定型のカリキュラムに沿って実施します。</div></details>
    <details><summary>研修後に質問はできますか？</summary><div class="ans">できます。研修終了後も一定期間、実務で出てきた疑問にメールやチャットでお答えします。期間や方法はお申し込み時にご案内します。</div></details>
  </div>
</div></section>
""" + '{BAND}')

# ---------------- 会社概要
page('company/index.html', '会社概要｜株式会社シクミ', '株式会社シクミの会社情報、代表紹介、アクセス。東京都渋谷区桜丘町18-4 二宮ビル1F。', 'company',
     phead('{U}', ['会社概要'], '使える仕組みと、<br><em>使える人</em>を、同時に作る。', '仕組みだけ渡しても、使う人がいなければ止まります。人だけ育てても、回す仕組みがなければ続きません。シクミはその両方を、同じチームで作ります。') + """
<section class="sec" style="padding-top:0"><div class="w">""" + CEO.replace('<h2 class="h2">使える仕組みと、使える人を、<br>同時に作る。</h2>', '<h2 class="h2">代表紹介</h2>').replace('MORE', '') + """</div></section>
<section class="sec"><div class="w"><div class="co"><h2 class="h2">会社情報</h2>""" + PROFILE + """</div></div></section>
<section class="sec"><div class="w"><div class="co"><div><h2 class="h2">アクセス</h2><p class="lead">渋谷駅 西口から徒歩約5分。桜丘町の坂を上った先です。訪問の際は事前にご連絡ください。全国の企業にオンラインで対応しています。</p><p style="margin-top:22px"><a class="arrow" href="https://www.google.com/maps/search/?api=1&query=%E6%9D%B1%E4%BA%AC%E9%83%BD%E6%B8%8B%E8%B0%B7%E5%8C%BA%E6%A1%9C%E4%B8%98%E7%94%BA18-4" target="_blank" rel="noopener"><i>→</i>Googleマップで開く</a></p></div>
  <div class="map"><iframe title="株式会社シクミ 所在地" src="https://www.google.com/maps?q=%E6%9D%B1%E4%BA%AC%E9%83%BD%E6%B8%8B%E8%B0%B7%E5%8C%BA%E6%A1%9C%E4%B8%98%E7%94%BA18-4&output=embed&hl=ja&z=17" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div></div></div></section>
{BAND}""")

# ---------------- お問い合わせ
page('contact/index.html', 'お問い合わせ｜株式会社シクミ', '無料相談、AI研修のご相談、ツールや事例についてのお問い合わせはこちらから。1営業日以内に返信します。', 'contact',
     phead('{U}', ['お問い合わせ'], 'まずは、<em>お話</em>を聴かせてください。', '', '', True) + """
<section class="sec" style="padding-top:0"><div class="w"><div class="fg">
  <div>
    <h2 class="h3">無料相談（オンライン）</h2>
    <p class="lead" style="margin-top:10px">業務のどこにAIが効くかを整理してお返しします。相談だけのご利用も歓迎です。</p>
    <ul class="chk" style="margin-top:22px">
      <li>無料相談を受けたい</li>
      <li>AI研修について相談したい</li>
      <li>ツール・事例について聞きたい</li>
    </ul>
    <p class="lead">メールでのご連絡は <a href="mailto:info@shikumi-co.jp" style="text-decoration:underline;color:var(--ink);font-weight:700">info@shikumi-co.jp</a> へ。1営業日以内に返信します。</p>
  </div>
  <form class="form" id="ctForm" data-sent="0"><input type="hidden" name="kind" value="contact">
    <h3>フォームで送る</h3>
    <div class="row2">
      <label><span>会社名<small>必須</small></span><input id="c-company" name="company" type="text" required autocomplete="organization"></label>
      <label><span>お名前<small>必須</small></span><input id="c-name" name="name" type="text" required autocomplete="name"></label>
    </div>
    <div class="row2">
      <label><span>メールアドレス<small>必須</small></span><input id="c-mail" name="email" type="email" required autocomplete="email"></label>
      <label><span>電話番号（任意）</span><input id="c-tel" name="tel" type="tel" autocomplete="tel"></label>
    </div>
    <label><span>ご相談の種類</span><select id="c-type" name="type"><option>無料相談を受けたい</option><option>AI研修について相談したい</option><option>ツール・事例について聞きたい</option><option>その他</option></select></label>
    <label><span>ご相談内容<small>必須</small></span><textarea id="c-body" name="body" required placeholder="例：契約書の入力に毎日2時間かかっています。自動化できるか相談したいです。"></textarea></label>
    <div aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden"><label>空欄のまま<input name="website" tabindex="-1" autocomplete="off"></label></div>
    <button class="btn btn-fill" type="submit">送信する</button>
    <p class="fine">送信いただいた情報はご連絡と提案の準備にのみ使用し、第三者に提供しません。</p>
    <p class="ok" id="ctOk">送信しました。ご入力のメールアドレスに、ご案内をお送りしました。</p>
    <p class="ng">送信できませんでした。お手数ですが info@shikumi-co.jp へ直接ご連絡ください。</p>
  </form>
</div></div></section>""")

# ---------------- 資料ダウンロード
page('download/index.html', '資料ダウンロード｜株式会社シクミ', 'シクミが作った仕組みの詳細資料をメールでお届けします。会社名・お名前・メールアドレスだけで請求できます。', 'download',
     phead('{U}', ['資料ダウンロード'], '<em>資料</em>ダウンロード', 'フォームを送信すると、資料のリンクをメールでお届けします。営業の電話はしません。', '', True) + """
<section class="sec" style="padding-top:0"><div class="w"><div class="fg">
  <div class="docs">
    <div class="doc"><small>提供中</small><h3>メール一斉送信ツール 詳細資料</h3><p>物件資料や販売図面をPDFのまま添付して一斉送信し、宛先ごとに差出人名や本文を切り替える仕組みの説明資料です。</p><ul><li>できること（PDF添付、宛先ごとの差し替え、リストからの送信先選択）</li><li>費用の考え方</li><li>導入までの流れと必要な環境</li></ul></div>
    <div class="doc soon"><small>準備中</small><h3>会社案内・サービス資料</h3><p>シクミのサービスと進め方をまとめた資料です。</p></div>
    <div class="doc soon"><small>準備中</small><h3>AI研修 概要資料</h3><p>2.5時間×4回の研修の進め方をまとめた資料です。</p></div>
  </div>
  <form class="form" id="dlForm" data-sent="0"><input type="hidden" name="kind" value="download">
    <h3>資料を受け取る</h3>
    <label><span>会社名<small>必須</small></span><input id="f-company" name="company" type="text" required autocomplete="organization"></label>
    <label><span>お名前<small>必須</small></span><input id="f-name" name="name" type="text" required autocomplete="name"></label>
    <label><span>メールアドレス<small>必須</small></span><input id="f-mail" name="email" type="email" required autocomplete="email"></label>
    <label><span>業種</span><select id="f-industry" name="industry"><option>不動産（仲介・買取再販）</option><option>不動産（賃貸管理）</option><option>不動産（その他）</option><option>建設・設備</option><option>その他</option></select></label>
    <div class="cks"><span style="font-size:.84rem;font-weight:700">ご希望の資料</span>
      <label><input id="f-d1" type="checkbox" name="doc" value="tool" checked> メール一斉送信ツール 詳細資料</label>
      <label><input id="f-d2" type="checkbox" name="doc" value="all"> 準備中の資料ができたら送ってほしい</label>
    </div>
    <label><span>ひとこと（任意）</span><textarea id="f-note" name="note" placeholder="例：追客メールの自動化に興味があります"></textarea></label>
    <div aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden"><label>空欄のまま<input name="website" tabindex="-1" autocomplete="off"></label></div>
    <button class="btn btn-fill" type="submit">資料リンクをメールで受け取る</button>
    <p class="fine">送信いただいた情報は資料のご案内とご連絡にのみ使用し、第三者に提供しません。</p>
    <p class="ok" id="dlOk">送信しました。担当から資料をメールでお送りします。</p>
    <p class="ng">送信できませんでした。お手数ですが info@shikumi-co.jp へ直接ご連絡ください。</p>
  </form>
</div></div></section>""")

# ---------------- お知らせ
NEWS = [('2026.09.24', '000000057', '【不動産会社の経営者必見】「『あの資料どこ？』を、会社からなくす」公開のお知らせ'),
        ('2026.09.16', '000000055', '【不動産会社の管理部門必見】「紙とPDFを、そのまま仕訳にする」公開のお知らせ'),
        ('2026.09.15', '000000054', '【不動産会社の経営者必見】「提案と見積を、半日から1時間に」公開のお知らせ'),
        ('2026.08.26', '000000034', '夜22時に届いた反響が、翌朝8時半には返信案になっている。不動産会社向け無料レポート『反響対応、24時間以内に返せていますか』を公開'),
        ('2026.08.21', '000000016', '採用の前に、社内から「1人分」を取り出す。不動産業界向け無料レポート『人手不足の不動産会社が、採用の前にやるべき「AIで1人分」の作り方』を公開'),
        ('2026.08.14', '000000010', '「AIを使っている」と「AIが働いている」は違う。不動産業界向け無料レポート『そのAI、チャット画面で終わっていませんか？』を公開')]
# 自社サイト内の記事ページで読むお知らせ。slug, 日付, タイトル, 本文HTML（種類は下の PRESS で決まる）
# ※ 下の年末年始は枠だけの下書き（日付は未確定）。本番に出す前に必ず日付を入れる。
CORP = [('ishin-teikei', '2026.12.18', 'イシン株式会社との業務提携のお知らせ',
         '<p><img src="{U}assets/news_ishin.jpg" alt="SHIKUMI と Ishin のロゴ" width="1084" height="698"></p>'
         '<p>株式会社シクミ（本社：東京都渋谷区、代表取締役：石井 由哉）は、イシン株式会社（本社：東京都港区、代表取締役社長：西中 大史、東証グロース市場、証券コード：143A）と、2026年12月9日付で業務提携契約を締結しました。本提携により、イシンは顧客企業に対し、シクミが提供する生成AIに関する研修、コンサルティング及びシステム開発等のサービスを紹介します。なお、イシンは2026年12月10日に本提携に関するお知らせを公表しています。</p>'
         '<p>イシンは、『ベンチャー通信』をはじめとする自社メディアを通じて、延べ2万社を超える成長企業の経営者とのネットワークを築いてきました。本提携により、不動産業界に特化してAI導入を支援してきたシクミのサービスを、このネットワークに紹介してまいります。</p>'
         '<h2>イシン株式会社における本提携の位置づけ</h2>'
         '<p>イシンは、2026年12月10日公表のお知らせにおいて、本提携を次のように位置づけています。</p>'
         '<ul><li><b>AI領域で進める取り組みの一つ</b>：イシンは「2027年3月期 第2四半期 決算説明資料」（2026年11月13日公表）で、成長戦略の一つに「AI領域への参入」を掲げています。</li>'
         '<li><b>経営者ネットワークの活用</b>：メディアPR事業が持つ成長企業の経営者とのネットワークを活かし、顧客企業のAI活用を支援します。</li>'
         '<li><b>メディアPR事業の方針</b>：メディアPR事業では、既存顧客への新商品のクロスセルと、メディアを起点とした新サービス開発を継続する方針としています。</li></ul>'
         '<p>イシン株式会社のお知らせ（2026年12月10日）：<br><a href="https://contents.xj-storage.jp/xcontents/AS05114/23b40859/5634/4516/a97d/851a3e7d9772/140120261210594578.pdf" target="_blank" rel="noopener" style="word-break:break-all">https://contents.xj-storage.jp/xcontents/AS05114/23b40859/5634/4516/a97d/851a3e7d9772/140120261210594578.pdf</a></p>'
         '<h2>提携の背景</h2>'
         '<p>不動産会社の営業・事務の現場では、物件情報の入力、物件資料・提案書・報告書の作成、反響への返信、ポータルサイトへの物件登録など、日々発生する定型業務が多くあります。こうした業務へのAI活用に対する関心は、業界内で高まっています。シクミは、どの業務をAIに任せるかを決める段階から支援しています。</p>'
         '<h2>シクミのAI導入支援：洗い出す・作る・任せる</h2>'
         '<p>シクミは、不動産業界に特化して、AI導入のコンサルティング、AI研修、業務自動化の仕組みづくりと内製化の支援を行っています。支援は、次の3つの段階で進めます。</p>'
         '<ul><li><b>洗い出す</b>：どの仕事をAIに任せるかを、お客様と一緒に決めます。</li>'
         '<li><b>仕組みを作る</b>：業務フローの整理やシステム開発で、その仕事をAIに任せられるようにします。</li>'
         '<li><b>任せる</b>：伴走支援と研修により、担当者が自ら運用・改善できる状態になるまで支援します。</li></ul>'
         '<h2>会社概要</h2>'
         '<h3>株式会社シクミ</h3>'
         '<ul><li>本社：東京都渋谷区桜丘町 18-4 二宮ビル 1F</li><li>代表者：代表取締役 石井 由哉</li><li>事業内容：不動産業界向けAI導入コンサルティング、AI研修、業務自動化の仕組みづくり・内製化支援</li><li>URL：<a href="https://shikumi-co.jp/">https://shikumi-co.jp/</a></li></ul>'
         '<h3>イシン株式会社</h3>'
         '<ul><li>本社：東京都港区港南1-6-41 芝浦クリスタル品川9F</li><li>代表者：代表取締役社長 西中 大史</li><li>事業内容：HR事業（企業の採用課題解決の支援）、公民共創事業（官公庁と民間企業の共創の支援）、メディアPR事業（成長企業のブランディング、マーケティング及びM&amp;A仲介支援）、グローバルイノベーション事業（イノベーション領域における企業変革支援）</li><li>URL：<a href="https://ishin1853.co.jp/" target="_blank" rel="noopener">https://ishin1853.co.jp/</a></li></ul>'
         '<h2>本件に関するお問い合わせ</h2>'
         '<p>株式会社シクミ　info@shikumi-co.jp</p>'),
        ('nenmatsu-2026', '2026.12.10', '年末年始休業のお知らせ',
         '<p>平素より格別のご高配を賜り、厚く御礼申し上げます。</p><p>誠に勝手ながら、下記の期間を年末年始の休業とさせていただきます。</p>'
         '<table class="tb kv" style="margin:28px 0"><tr><th>休業期間</th><td>2026年12月29日（火）〜 2027年1月4日（月）</td></tr><tr><th>営業開始</th><td>2027年1月5日（火）より通常どおり</td></tr></table>'
         '<p>休業期間中にいただいたお問い合わせには、営業開始日以降に順次ご連絡いたします。ご不便をおかけしますが、何卒よろしくお願い申し上げます。</p>')]
# 種類が「プレスリリース」の記事（slug）。ここに無い記事は「コーポレート」になる。
PRESS = {'ishin-teikei'}
def ncat(sl): return ('pr', 'プレスリリース') if sl in PRESS else ('corp', 'コーポレート')
items = [(d, '<a data-cat="%s" href="{U}news/%s/index.html"><span class="meta"><time>%s</time><span class="cat">%s</span></span><strong>%s</strong><i>→</i></a>' % (ncat(sl)[0], sl, d, ncat(sl)[1], t)) for sl, d, t, b in CORP]
# 12/10：PR TIMES のプレスリリースは一覧に載せない
rows = ''.join(h for d, h in sorted(items, key=lambda x: x[0], reverse=True))
for sl, d, t, b in CORP:
    page('news/%s/index.html' % sl, t + '｜株式会社シクミ', t, 'news',
         phead('{U}', ['<a href="{U}news/index.html">お知らせ</a>', t], t, '', '<p style="margin-top:6px;font-weight:700"><time>%s</time>　<span style="font-size:.78rem;border:1.5px solid var(--ink);border-radius:999px;padding:2px 12px;background:#fff">%s</span></p>' % (d, ncat(sl)[1]), True) + """
<section class="sec" style="padding-top:0"><div class="w"><div class="art">""" + b + """<p style="margin-top:36px;text-align:right">株式会社シクミ</p>
<p style="margin-top:clamp(36px,5vw,64px)"><a class="arrow" href="{U}news/index.html"><i>←</i>お知らせ一覧へ</a></p></div></div></section>""")
page('news/index.html', 'お知らせ｜株式会社シクミ', '株式会社シクミからのお知らせ。', 'news',
     phead('{U}', ['お知らせ'], 'お知らせ', '当社からのお知らせを掲載しています。', '', True, True) + """
<section class="sec" style="padding-top:0"><div class="w">
  <div class="nf" role="group" aria-label="種類で絞り込む"><button type="button" data-f="all" aria-pressed="true">すべて</button><button type="button" data-f="corp" aria-pressed="false">コーポレート</button><button type="button" data-f="pr" aria-pressed="false">プレスリリース</button></div>
  <div class="news">""" + rows + """<p class="none" hidden>現在、この種類のお知らせはありません。</p></div>
</div></section>
<script>(function(){var bs=[].slice.call(document.querySelectorAll('.nf button')),as=[].slice.call(document.querySelectorAll('.news a')),none=document.querySelector('.news .none');
bs.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f'),n=0;bs.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});
as.forEach(function(a){var show=(f==='all'||a.getAttribute('data-cat')===f);a.hidden=!show;if(show){n++;a.classList.add('on')}});none.hidden=n>0;})});})();</script>
{BAND}""")

page('cases/index.html', '導入事例｜株式会社シクミ', '不動産、建設、製造・商社、広告代理店、飲食など、業種ごとの導入事例と削減できた作業時間。', 'cases',
     phead('{U}', ['導入事例'], '導入事例', '多岐にわたる業種と現場で、作業時間を減らしています。', center=True) + """
<section class="sec" style="padding-top:0"><div class="w">""" + case_cards('{U}') + """
  <h2 class="sub2">そのほかにも、こんな実績があります</h2>""" + OTHERS.replace('class="ind"', 'class="ind" style="margin-top:18px"') + """
</div></section>{BAND}""")
for _c in CASE_LIST: case_page(_c)

# ---- /lp/（全業種LP）を同じ見た目で ----
CSS += """
.lpl{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:clamp(20px,3vw,44px);margin-top:clamp(28px,4vw,48px)}
.lpl h3{font-size:1rem;font-weight:900;margin:0 0 6px;padding-bottom:10px;border-bottom:2px solid var(--ink);min-height:2.4em}
.lpl ul{list-style:none;margin:0;padding:0;font-size:.9rem}
.lpl li{padding:9px 0;border-bottom:1px solid var(--line)}
@media (max-width:860px){.lpl{grid-template-columns:repeat(2,minmax(0,1fr))}.lpl h3{min-height:0}}
@media (max-width:520px){.lpl{grid-template-columns:1fr}}
"""
def _ul(items): return '<ul>' + ''.join('<li>%s</li>' % x for x in items.split('／')) + '</ul>'
page('lp/index.html', '業種を問わないAI導入支援｜業務フローをAIで強化｜株式会社シクミ',
     '面倒だと思ったら、シクミ化。株式会社シクミは、業種を問わず、見積・請求・図面・レポートなど毎日の作業をAIの仕組みに置き換え、業務フローをAIで強化します。飲食・製造・商社・広告・建設・不動産で導入実績。', '',
     phead('{U}', ['業種を問わないAI導入支援'], '面倒だと思ったら、<br><em>シクミ化。</em>', '見積書づくり、請求書の仕訳、図面の読み込み、定例レポート。業種を問わず、毎日くり返している作業をAIの仕組みに置き換え、いまの業務フローをAIで強化します。作業時間を減らすだけでなく、空いた時間を売上につなげるところまでご一緒します。',
           extra='<div class="cta" style="margin-top:28px"><a class="btn btn-fill" href="{U}contact/index.html">無料で相談する</a></div>') + """
<section class="sec" style="padding-top:0"><div class="w">
  <div class="g2"><h2 class="h2">こんな「面倒」、<br>ありませんか。</h2>
    <ul class="chk">
      <li>見積書や請求書の転記が毎日ある</li>
      <li>報告書づくりで月末が消える</li>
      <li>AIを入れたのに、一部の人しか使っていない</li>
    </ul></div>
</div></section>
<section class="sec" style="background:var(--g)"><div class="w">
  <h2 class="h2">多岐にわたる業種と現場で、<br>作業時間を減らしています。</h2><p class="lead">導入先の会社で、いま動いている仕組みと、その効果です。</p>
  """ + INDUSTRY.replace('月<b>約290時間</b>を削減', '月<b>140時間</b>を削減') + """
  <p style="margin-top:28px"><a class="btn btn-line" href="{U}cases/index.html">導入事例をくわしく見る</a></p>
</div></section>
<section class="sec"><div class="w">
  <h2 class="h2">御社の「こうしたい」を、<br>オーダーメイドで形にします。</h2>
  """ + VOICES + """
</div></section>
<section class="sec" style="background:var(--g)"><div class="w">
  <h2 class="h2">作業が楽になるだけでなく、<br>売上と利益にもつながっています。</h2>
  <div class="ind">
  <div><h3>飲食店舗運営会社<small>従業員30名</small></h3><p>Googleビジネスプロフィールと SNS の投稿をAIに任せて、発信を継続</p><p class="n">Googleの口コミが<b>40件</b>増加</p></div>
  <div><h3>広告代理店<small>従業員10名</small></h3><p>定例レポートと提案書の作成、入稿データの準備をAIに任せ、空いた時間を新規の提案へ</p><p class="n">受け持てるクライアント数<b>5〜7社</b>に<small>以前は1人あたり3〜4社</small></p></div>
  <div><h3>建設・設備工事<small>従業員20名</small></h3><p>図面からの数量の読み取りと見積作成。見積の数量の精度が上がった</p><p class="n" style="white-space:normal">余分な仕入れを減らし、原価を下げる取り組みが社内で始まった</p></div>
  </div>
</div></section>
<section class="sec"><div class="w">
  <h2 class="h2">こうした業務は、<br>AIで自動化できます。</h2><p class="lead">どれも、導入先の会社ですでに動いている仕組みです。</p>
  <div class="lpl">
  <div><h3>作業を減らす：現場・営業</h3>""" + _ul('図面からの数量の読み取り／受注内容の生産管理への入力／仕入先への見積依頼と回答の整理／見積依頼の読み取りと見積書の作成／納期回答・在庫の問い合わせ対応／作業日報の集計と報告／点検・検査記録のとりまとめ／作業手順書・マニュアルの作成／現場写真の整理と報告書づくり／商談の議事録と次の対応の整理') + """</div>
  <div><h3>作業を減らす：事務・経理</h3>""" + _ul('請求書・領収書の読み取りと仕訳／取引先メールの添付の保存と登録／書類を自社の書式に変換／発注書・注文書の作成／契約書の下書きチェック／月次資料のデータ集計／経費精算のチェック／顧客情報の登録・更新／営業日報からの案件一覧づくり／書類のファイル名・フォルダの整理') + """</div>
  <div><h3>作業を減らす：連絡・人事</h3>""" + _ul('問い合わせへの自動返信と資料送付／提案書・企画書の下書き／追客メールの下書き／顧客の条件に合わせた一斉配信／社内問い合わせへの一次回答／採用応募の整理と連絡文の作成／面接日程の調整連絡／入社手続き書類のチェック／会議の議事録の作成／勤怠データの集計') + """</div>
  <div><h3>売上を伸ばす</h3>""" + _ul('SNS投稿の作成と予約投稿／Googleビジネスプロフィールの投稿／口コミへの返信文の下書き／AI検索に載る対策（AIO・LLMO）／ホームページの更新と原稿づくり／既存顧客の掘り起こし／顧客管理の仕組み（CRM）の構築／既存顧客向けの公式LINEの構築／既存顧客への追加提案の定期送信／失注したお客様への再提案') + """</div>
  </div>
</div></section>
<section class="sec" style="background:var(--g)"><div class="w">
  <h2 class="h2">御社に合うやり方を選び、<br>現場に根づかせます。</h2>
  <div class="steps"><div><h3>話を伺う</h3><p>現場の方に、毎日どんな作業に時間がかかっているかを伺います。他社の事例と照らして、効果の大きい所から考えます。</p></div>
  <div><h3>規模と社風に合うものを選ぶ</h3><p>会社の規模やいまのやり方に合わせて、既存のAIツールを選び、足りない所だけを作ります。無理に新しい仕組みへ乗り換えさせません。</p></div>
  <div><h3>使い続ける習慣になるまで</h3><p>担当者と一緒に動かし、使い方と直し方を覚えてもらいます。社内だけで回る状態にして引き渡します。</p></div></div>
</div></section>
<section class="sec"><div class="w"><h2 class="h2">サービス</h2>""" + SERVICES + """</div></section>{BAND}""")

# ---- 業種別・エリア別・助成金を同じ見た目に載せ替える ----
LG_WORDS = [  # 12/10：訪問回数・駐在型・無料診断は書かない
    (r'<p class="s-meta">現地訪問\d+回×約\d+ヶ月で内製化まで完了</p>', ''),
    (r'（現地訪問\d+回・約\d+ヶ月）', ''), (r'／現地訪問\d+回・約\d+ヶ月）', '）'),
    (r'<p class="s-meta">(?:調査工数30〜90時間・約1〜3ヶ月|準委任・月60時間・3〜6ヶ月)</p>', ''),
    (r'オンライン・約2時間・無料／診断だけのご利用も歓迎／駐在型のため同時にご支援できる社数には限りがあります', 'オンライン・無料／相談だけのご利用も歓迎です'),
    (r'｜駐在型(?:AIコンサル)?の株式会社シクミ', '｜株式会社シクミ'),
    (r'駐在型AIコンサルティングなら株式会社シクミ', 'AIコンサルティングなら株式会社シクミ'),
    (r'——AI人材が現場に駐在し、', '——AI人材が現場に入り、'), (r'AI人材が現場に駐在し', 'AI人材が現場に入り'),
    (r'現地に駐在し、自ら実装', '現場に入り、自ら実装'), (r'頻度の高い駐在にも', '頻度の高い打ち合わせにも'),
    (r'駐在型のAI導入', '現場に入るAI導入'), (r'実地調査・駐在支援', '実地調査・AI化支援'),
    (r'駐在型（現場で実装）', '現場で実装'), (r'（駐在型AIコンサル(?:ティング)?）', ''),
    (r'駐在型AIコンサルが', 'シクミが'), (r'駐在型AIコンサル', 'AIコンサル'), (r'駐在型AI化支援', 'AI化支援'), (r'駐在型', ''),
    (r'<td>オンライン約2時間</td>', '<td>オンライン</td>'), (r'<td>(?:約1〜3ヶ月|月60時間・3〜6ヶ月)</td>', '<td>内容に応じて</td>'),
    (r'無料簡易診断（オンライン・約2時間）', '無料相談（オンライン）'), (r'オンライン・約2時間', 'オンライン'),
    (r'無料簡易診断を申し込む', '無料で相談する'), (r'無料(?:の)?簡易診断', '無料相談'), (r'無料診断', '無料相談'),
    (r'診断だけのご利用も歓迎', '相談だけのご利用も歓迎'),
]

def legacy():
    from bs4 import BeautifulSoup
    src = D / 'legacy_src'
    remap = {'/service/consulting/': '/service/ai/', '/tools/': '/service/realestate/', '/column/': '/'}
    for f in sorted(src.rglob('index.html')):
        rel = str(f.relative_to(src))
        if rel.startswith('service/'):
            continue
        raw = f.read_text(encoding='utf-8')
        for a, b in LG_WORDS:
            raw = re.sub(a, b, raw)
        soup = BeautifulSoup(raw, 'html.parser')
        title = soup.title.get_text()
        desc = soup.find('meta', attrs={'name': 'description'})['content']
        lds = ''.join(str(x) for x in soup.find_all('script', type='application/ld+json')).replace('/service/consulting/', '/service/ai/')
        main = soup.find('main')
        tail = ''.join(str(x) for x in main.find_all_next('script') if not x.get('src') and 'menuBtn' not in x.get_text() and x.get('type') != 'application/ld+json')
        depth = rel.count('/')
        U = '/' if PROD else '../' * depth
        def fix(h):
            h = remap.get(h, h)
            if h.startswith('/') and not PROD:
                h = U + h[1:] + 'index.html'
            return h
        for a in main.find_all('a', href=True):
            if a['href'].startswith('/'):
                a['href'] = fix(a['href'])
        for x in main.select('.eyebrow,.c-label,section.cta-box'):
            x.decompose()
        for x in main.select('.k-label'):
            if not x.get_text().startswith('STEP'):
                x.decompose()
        for x in main.select('.cta-dual'):
            x.replace_with(BeautifulSoup('<div class="cta"><a class="btn btn-fill" href="%s">無料で相談する</a></div>' % fix('/contact/'), 'html.parser'))
        for x in main.select('.three[style]'):
            del x['style']
        for x in main.select('br.sp'):
            x.replace_with(soup.new_tag('wbr'))
        nav = main.find('nav', class_='crumbs')
        crumbs = [('<a href="%s">%s</a>' % (c['href'], c.get_text())) if c.name == 'a' else c.get_text() for c in nav.find_all(['a', 'span'])][1:]
        nav.decompose()
        hero = main.find('div', class_='hero')
        h1 = hero.h1.decode_contents(); hero.h1.decompose()
        lead = hero.find('p', class_='lead'); lead_h = lead.decode_contents(); lead.decompose()
        rest = hero.decode_contents().strip(); hero.decompose()
        body = phead('{U}', crumbs, h1, lead_h, small=True).replace('<h1>', '<h1 style="font-size:clamp(1.6rem,3.6vw,2.6rem)">')
        if rest:
            body += '<section class="lg" style="padding-top:0"><div class="w">%s</div></section>' % rest
        for el in main.find_all(recursive=False):
            if el.name == 'section':
                cls = 'lg mid' if 'cta-mid' in (el.get('class') or []) else 'lg'
                body += '<section class="%s"><div class="w">%s</div></section>' % (cls, el.decode_contents())
            else:
                body += '<section class="lg"><div class="w">%s</div></section>' % str(el)
        page(rel, title, desc, 'service', body + '{BAND}', head=lds, tail=tail)
legacy()
redirect('service/consulting/index.html', 'service/ai/index.html')
redirect('tools/index.html', 'service/realestate/index.html')
redirect('column/index.html', 'index.html')

if PROD:
    import datetime
    today = datetime.date.today().isoformat()
    urls = sorted(set('/' + p.replace('index.html', '') for p in PAGES), key=lambda u: (u.count('/'), u))
    (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + ''.join('  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n' % (SITE, u, today) for u in urls) + '</urlset>\n', encoding='utf-8')

print('built %d pages -> %s' % (len(PAGES), OUT))
