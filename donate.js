// =====================================================================
// ☕ Donate pop-up for the Midnight Satellite pages (welcome, About us, Play…).
// Any link or button with data-donate opens it. Single → Stripe (secure page, card / Apple Pay / Google Pay),
// Monthly → Ko-fi. A grown-up check comes before leaving the site, as in the app.
// =====================================================================
(() => {
const FR = (document.documentElement.lang || '').startsWith('fr');
const T = (en, fr) => FR ? fr : en;
// One Stripe link per amount once they exist; until then every single gift uses the "choose your amount" link.
const STRIPE_ANY = 'https://buy.stripe.com/28EbJ05cvaRj0LR6MXfEk03';
const STRIPE_FIXED = { /* 2: 'https://buy.stripe.com/…', 5: '…', 10: '…' */ };
const KOFI = 'https://ko-fi.com/midnightsatellite';
const AMOUNTS = [2, 5, 10];
const css = `
#dnWrap{position:fixed;inset:0;z-index:1000;display:none;align-items:center;justify-content:center;padding:18px;background:rgba(3,5,18,.72);backdrop-filter:blur(6px)}
#dnWrap.on{display:flex;animation:dnFade .25s ease}
@keyframes dnFade{from{opacity:0}to{opacity:1}}
#dnBox{position:relative;width:min(440px,100%);max-height:calc(100vh - 36px);overflow:auto;background:#0d1330;color:#eef1ff;border:1px solid rgba(255,214,107,.35);border-radius:26px;padding:26px 24px 22px;box-shadow:0 30px 80px rgba(0,0,0,.6);font:16px/1.45 'IBM Plex Sans',system-ui,sans-serif;animation:dnUp .35s cubic-bezier(.2,1.4,.4,1)}
@keyframes dnUp{from{transform:translateY(30px) scale(.94)}to{transform:none}}
#dnBox h2{font:700 26px/1.15 'Space Grotesk',sans-serif;margin:0 0 4px;text-align:center}
#dnBox .sub{color:#a9b1d6;text-align:center;margin:0 0 18px;font-size:15px}
#dnX{position:absolute;right:14px;top:12px;width:38px;height:38px;border-radius:50%;border:0;background:rgba(255,255,255,.08);color:#fff;font-size:20px;cursor:pointer}
.dnSeg{display:grid;grid-template-columns:1fr 1fr;border:1px solid rgba(255,255,255,.18);border-radius:14px;overflow:hidden;margin-bottom:12px}
.dnSeg button,.dnAmt button{font:700 18px 'Space Grotesk',sans-serif;padding:14px 8px;border:0;background:transparent;color:#eef1ff;cursor:pointer}
.dnSeg button.on,.dnAmt button.on{background:#ffd66b;color:#1a1300}
.dnAmt{display:grid;grid-template-columns:repeat(3,1fr);border:1px solid rgba(255,255,255,.18);border-radius:14px;overflow:hidden;margin-bottom:10px}
.dnAmt button+button{border-left:1px solid rgba(255,255,255,.18)}
.dnWhat{text-align:center;color:#cfd6f5;font-size:15px;min-height:44px;margin:4px 0 12px}
.dnOther{display:flex;align-items:center;border:1px solid rgba(255,255,255,.18);border-radius:14px;overflow:hidden;margin-bottom:16px}
.dnOther span{padding:0 14px;font:700 20px 'Space Grotesk',sans-serif;color:#a9b1d6;border-right:1px solid rgba(255,255,255,.18);align-self:stretch;display:flex;align-items:center}
.dnOther input{flex:1;min-width:0;background:transparent;border:0;color:#fff;font:600 18px 'IBM Plex Sans',sans-serif;padding:14px}
.dnOther input:focus{outline:none}
#dnGo{width:100%;padding:16px;border:0;border-radius:16px;background:linear-gradient(90deg,#ffb84d,#ffd66b);color:#1a1300;font:700 21px 'Space Grotesk',sans-serif;cursor:pointer;box-shadow:0 10px 30px rgba(255,190,80,.25)}
#dnGo:hover{filter:brightness(1.06)}
.dnPay{display:flex;justify-content:center;flex-wrap:wrap;gap:6px 14px;margin-top:14px;color:#a9b1d6;font-size:13.5px}
.dnPay b{color:#eef1ff;font-weight:600}
.dnNote{color:#8f9ac8;font-size:12.5px;text-align:center;margin-top:10px}
.dnCheck{display:none;text-align:center}
.dnCheck.on{display:block}
.dnCheck p{margin:4px 0 12px;color:#cfd6f5}
.dnCheck .q{font:700 30px 'Space Grotesk',sans-serif;margin:6px 0 12px}
.dnCheck input{width:120px;text-align:center;font:700 24px 'Space Grotesk',sans-serif;padding:10px;border-radius:12px;border:1px solid rgba(255,214,107,.6);background:#070b1f;color:#fff}
.dnCheck .err{color:#ff8a7a;min-height:20px;font-size:14px;margin-top:6px}
.dnSat{display:block;margin:0 auto 8px;width:86px;animation:dnBob 3s ease-in-out infinite}
@keyframes dnBob{50%{transform:translateY(-6px) rotate(6deg)}}
@media (prefers-reduced-motion:reduce){#dnBox,.dnSat,#dnWrap.on{animation:none}}`;
const st = document.createElement('style'); st.textContent = css; document.head.append(st);
const sat = `<svg class="dnSat" viewBox="0 0 140 90" aria-hidden="true"><rect x="4" y="30" width="38" height="26" rx="3" fill="#3a5bd9" stroke="#9cc0ff" stroke-width="3"/><path d="M17 30v26M30 30v26M4 43h38" stroke="#9cc0ff" stroke-width="2"/><rect x="98" y="30" width="38" height="26" rx="3" fill="#3a5bd9" stroke="#9cc0ff" stroke-width="3"/><path d="M111 30v26M124 30v26M98 43h38" stroke="#9cc0ff" stroke-width="2"/><rect x="42" y="40" width="10" height="6" fill="#cfd6ef"/><rect x="88" y="40" width="10" height="6" fill="#cfd6ef"/><rect x="50" y="22" width="40" height="44" rx="12" fill="#ffd66b" stroke="#fff3c4" stroke-width="2"/><circle cx="62" cy="40" r="4.5" fill="#1a1530"/><circle cx="78" cy="40" r="4.5" fill="#1a1530"/><path d="M62 51q8 7 16 0" stroke="#1a1530" stroke-width="3.5" fill="none" stroke-linecap="round"/><path d="M70 22V8" stroke="#cfd6ef" stroke-width="3" stroke-linecap="round"/><circle cx="70" cy="7" r="5.5" fill="#ff6b6b"/></svg>`;
const WHAT = { 2: T('A big thank-you ☕', 'Un grand merci ☕'),
  5: T('Helps make new lessons and games', 'Aide à créer de nouvelles leçons et de nouveaux jeux'),
  10: T('Helps make new space videos', 'Aide à créer de nouvelles vidéos sur l’espace') };
const wrap = document.createElement('div'); wrap.id = 'dnWrap'; wrap.setAttribute('role', 'dialog'); wrap.setAttribute('aria-modal', 'true'); wrap.setAttribute('aria-labelledby', 'dnT');
wrap.innerHTML = `<div id="dnBox"><button id="dnX" type="button" aria-label="${T('Close', 'Fermer')}">✕</button>
 <div class="dnMain">${sat}<h2 id="dnT">${T('Support Midnight Satellite', 'Soutenir Midnight Satellite')}</h2>
 <p class="sub">${T('Everything stays free, with no ads. Your gift keeps it that way.', 'Tout reste gratuit, sans pub. Ton don permet que ça continue.')}</p>
 <div class="dnSeg"><button type="button" class="on" data-m="once">${T('Single', 'Une fois')}</button><button type="button" data-m="month">${T('Monthly', 'Chaque mois')}</button></div>
 <div class="dnAmt">${AMOUNTS.map(a => `<button type="button" data-a="${a}"${a === 5 ? ' class="on"' : ''}>£${a}</button>`).join('')}</div>
 <p class="dnWhat" id="dnWhat"></p>
 <label class="dnOther"><span>£</span><input id="dnIn" type="number" inputmode="decimal" min="1" step="1" placeholder="${T('Or enter other amount', 'Ou un autre montant')}"></label>
 <button id="dnGo" type="button">❤ ${T('Donate now', 'Faire un don')}</button>
 <div class="dnPay"><b>Apple Pay</b><b>Google Pay</b><b>Visa</b><b>Mastercard</b><b>Amex</b></div>
 <p class="dnNote" id="dnNote"></p></div>
 <div class="dnCheck"><h2>${T('Grown-ups only', 'Réservé aux adultes')}</h2><p>${T('Please ask a grown-up to answer:', 'Demande à un adulte de répondre :')}</p><div class="q" id="dnQ"></div>
 <input id="dnA" type="number" inputmode="numeric" aria-label="${T('Answer', 'Réponse')}"><div class="err" id="dnE"></div>
 <button id="dnOk" type="button" style="margin-top:8px;width:100%;padding:14px;border:0;border-radius:14px;background:#ffd66b;color:#1a1300;font:700 19px 'Space Grotesk',sans-serif;cursor:pointer">${T('Continue to the secure page', 'Continuer vers la page sécurisée')}</button></div></div>`;
document.body.append(wrap);
const $ = id => document.getElementById(id);
let mode = 'once', amt = 5, ans = 0, lastFocus = null;
function refresh() {
  const other = +$('dnIn').value;
  const a = other >= 1 ? other : amt;
  wrap.querySelectorAll('.dnAmt button').forEach(b => b.classList.toggle('on', !(other >= 1) && +b.dataset.a === amt));
  $('dnWhat').textContent = WHAT[a] || T('Thank you, every pound helps!', 'Merci, chaque euro compte !');
  $('dnGo').textContent = '❤ ' + (mode === 'month' ? T(`Give £${a} a month`, `Donner ${a} £ par mois`) : T(`Donate £${a}`, `Donner ${a} £`));
  $('dnNote').textContent = mode === 'month' ? T('Monthly gifts go through Ko-fi. Choose "Make this monthly" and cancel anytime.', 'Les dons mensuels passent par Ko-fi. Choisis « Make this monthly », résiliable à tout moment.')
    : (STRIPE_FIXED[a] ? T('Secure payment by Stripe.', 'Paiement sécurisé par Stripe.') : T(`Secure payment by Stripe: you'll confirm £${a} on the next page.`, `Paiement sécurisé par Stripe : tu confirmeras ${a} £ sur la page suivante.`));
}
function open(e) { e && e.preventDefault(); lastFocus = document.activeElement; wrap.querySelector('.dnMain').style.display = ''; wrap.querySelector('.dnCheck').classList.remove('on');
  wrap.classList.add('on'); refresh(); setTimeout(() => $('dnGo').focus(), 50); try { window.goatcounter?.count?.({ path: 'ev-donate-open', event: true }); } catch (x) { } }
function close() { wrap.classList.remove('on'); lastFocus?.focus?.(); }
wrap.addEventListener('click', e => { if (e.target === wrap) close(); });
$('dnX').onclick = close; addEventListener('keydown', e => { if (e.key === 'Escape' && wrap.classList.contains('on')) close(); });
wrap.querySelectorAll('.dnSeg button').forEach(b => b.onclick = () => { mode = b.dataset.m; wrap.querySelectorAll('.dnSeg button').forEach(c => c.classList.toggle('on', c === b)); refresh(); });
wrap.querySelectorAll('.dnAmt button').forEach(b => b.onclick = () => { amt = +b.dataset.a; $('dnIn').value = ''; refresh(); });
$('dnIn').oninput = refresh;
$('dnGo').onclick = () => { const x = 3 + Math.floor(Math.random() * 7), y = 6 + Math.floor(Math.random() * 7); ans = x * y;
  $('dnQ').textContent = `${x} × ${y} = ?`; $('dnA').value = ''; $('dnE').textContent = '';
  wrap.querySelector('.dnMain').style.display = 'none'; wrap.querySelector('.dnCheck').classList.add('on'); setTimeout(() => $('dnA').focus(), 50); };
const go = () => { if (+$('dnA').value !== ans) { $('dnE').textContent = T('Not quite, try again.', 'Pas tout à fait, réessaie.'); return; }
  const other = +$('dnIn').value, a = other >= 1 ? other : amt;
  const url = mode === 'month' ? KOFI : (STRIPE_FIXED[a] || STRIPE_ANY) + (FR ? '?locale=fr' : '');
  try { window.goatcounter?.count?.({ path: `ev-donate-${mode}-${a}`, event: true }); } catch (x) { }
  const w = window.open(url, '_blank', 'noopener'); if (!w) location.href = url; close(); };
$('dnOk').onclick = go; $('dnA').addEventListener('keydown', e => { if (e.key === 'Enter') go(); });
document.addEventListener('click', e => { const t = e.target.closest('[data-donate]'); if (t) open(e); });
window.MSDonate = { open };
})();
