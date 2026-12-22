// Shortlists: a handful of good ones for one kind of person, as cards you swipe and can send to a friend.
// The picks live in guides/shortlists.json; dates and money come from the list itself, so they never go stale.
import { db, loadLists } from './data.js';
import { esc, icon, oppRow, whenFor, moneyShort, placeFor, stateHtml, toast, copyText } from './ui.js';
import { urlFor, getSaved, addSaved } from './state.js';
import { sortItems, DEFAULT } from './filters.js';

const LABS = { slug: 'labs-in-india', name: 'Labs you can write to', sub: 'Labs in India whose own site says how they take interns.', mood: 'night' };

/** The entries in a list, soonest deadline first, with anything closed at the end. */
function picksOf(list) {
  const notes = new Map(list.picks);
  const items = list.picks.map(([a]) => db.byId.get(a)).filter(Boolean);
  return sortItems([...new Set(items)], { ...DEFAULT, closed: true }).map((o) => ({ o, note: notes.get(o.anchor) || '' }));
}
const whenText = (o) => { const w = whenFor(o); return o.kind === 'rolling' ? 'Apply any time' : o.kind === 'next' || o.kind === 'watch' ? 'Back next cycle' : `${w.main}${w.sub ? ` · ${w.sub}` : ''}`; };
const metaText = (o) => [placeFor(o), moneyShort(o)].filter(Boolean).join(' · ');

// ------------------------------------------------------------------ covers (home, guides, /lists)
function coverHtml(l, n, i) {
  return `<li><a class="card cover" data-mood="${esc(l.mood)}" style="--pan:${(i * 37) % 100}%" href="/list/${esc(l.slug)}">
  <span class="card-n">${n}</span><span class="card-body"><span class="card-name">${esc(l.name)}</span><span class="card-note">${esc(l.sub)}</span></span></a></li>`;
}
export function coversHtml({ lists, labs }) {
  return [...lists.map((l, i) => coverHtml(l, `${l.picks.length} programs`, i)), coverHtml(LABS, `${labs.length} labs`, lists.length)].join('');
}

export const listsPage = {
  route: 'lists',
  async mount(main) {
    main.innerHTML = `<section class="page container"><div class="page-head"><h1>Shortlists</h1><p>A few good ones for where you are, instead of five hundred. Swipe through, save what you like, send it to whoever needs it.</p></div><ul class="covers is-grid" id="covers"></ul></section>`;
    const box = main.querySelector('#covers');
    try { box.innerHTML = coversHtml(await loadLists()); } catch { box.outerHTML = stateHtml('The shortlists didn’t load.', 'It’s probably the connection. A reload should do it.'); }
  },
  update() {},
};

// ------------------------------------------------------------------ one list
function cardHtml({ o, note }, i, n, list) {
  const on = getSaved().includes(o.id);
  return `<li class="card${o.kind === 'closed' ? ' is-closed' : ''}" data-mood="${esc(list.mood)}" style="--pan:${n > 1 ? Math.round((i / (n - 1)) * 100) : 50}%">
  <span class="card-n">${i + 1} of ${n}</span>
  <button class="save card-save" type="button" data-save="${esc(o.id)}" data-name="${esc(o.name)}" aria-pressed="${on}" aria-label="${on ? 'Remove from saved' : 'Save'}: ${esc(o.name)}">${icon(on ? 'i-mark-on' : 'i-mark')}</button>
  <div class="card-body">
    <a class="card-name" href="${esc(urlFor('o', { from: 'list', list: list.slug }, o.anchor))}">${esc(o.name)}</a>
    <p class="card-note">${esc(note)}</p>
    <p class="card-facts"><strong>${esc(whenText(o))}</strong><span>${esc(metaText(o))}</span></p>
  </div></li>`;
}

function labsHtml(labs) {
  const areas = [...new Set(labs.map((l) => l.area))];
  return `<section class="page container">
  <a class="back-link" href="/lists">${icon('i-arrow')} All shortlists</a>
  <div class="page-head"><h1>Labs in India you can write to</h1><p>${labs.length} labs whose own site says how they take interns. Most never post a deadline: read a paper or two, send a short email, and wait. Many are unpaid, so ask about money before you book a train.</p></div>
  <div class="saved-tools"><a class="btn btn-s btn-primary" href="/guide/how-to-cold-email">How to write that email</a><button class="btn btn-s" type="button" data-act="send">${icon('i-link')} Send to a friend</button></div>
  ${areas.map((a) => `<div class="list-head"><h2>${esc(a)}</h2></div><ul class="labs">${labs.filter((l) => l.area === a).map((l) => `<li><p class="lab-name"><a href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.name)} ${icon('i-out')}</a></p><p class="lab-meta">${esc(l.where)} · ${esc(l.works)}</p><p class="lab-how">${esc(l.how)}</p></li>`).join('')}</ul>`).join('')}
  <p class="nodate">Read on each lab’s own page in December 2026. Know one that belongs here? <a href="/guide/contributing">Add it</a>.</p>
</section>`;
}

async function send(title) {
  const url = location.origin + location.pathname;
  if (navigator.share && window.matchMedia('(pointer: coarse)').matches) {
    try { await navigator.share({ title, url }); } catch { /* closed the sheet */ }
    return;
  }
  try { await copyText(url); toast('Link copied.'); } catch { toast('Couldn’t copy that. The link is in the address bar.'); }
}

let teardown = [];
export const listPage = {
  route: 'list',
  async mount(main, params, slug) {
    let data;
    try { data = await loadLists(); } catch {
      main.innerHTML = `<section class="page container">${stateHtml('This list didn’t load.', 'It’s probably the connection. A reload should do it.')}</section>`;
      return;
    }
    if (!document.body.contains(main)) return;
    if (slug === LABS.slug) {
      main.innerHTML = labsHtml(data.labs);
      document.title = 'Research internships at labs in India: who to write to · undumployed';
      main.querySelector('[data-act="send"]').addEventListener('click', () => send('Labs in India you can write to'));
      return;
    }
    const list = data.lists.find((l) => l.slug === slug);
    if (!list) {
      main.innerHTML = `<section class="page container">${stateHtml('That shortlist isn’t here.', 'It may have been renamed.', '<a class="btn" href="/lists">See all shortlists</a>')}</section>`;
      return;
    }
    document.title = `${list.title} · undumployed`;
    const picks = picksOf(list);
    const n = picks.length;
    main.innerHTML = `<section class="page container">
  <a class="back-link" href="/lists">${icon('i-arrow')} All shortlists</a>
  <div class="page-head"><h1>${esc(list.name)}</h1><p>${esc(list.sub)}</p></div>
  <div class="deck-wrap">
    <ol class="deck" id="deck" tabindex="0" aria-label="${esc(list.name)}, ${n} cards">${picks.map((p, i) => cardHtml(p, i, n, list)).join('')}</ol>
    <button class="deck-go is-prev" type="button" data-go="-1" aria-label="Previous card">${icon('i-arrow')}</button>
    <button class="deck-go is-next" type="button" data-go="1" aria-label="Next card">${icon('i-arrow')}</button>
  </div>
  <div class="deck-bar" aria-hidden="true">${picks.map(() => '<i></i>').join('')}</div>
  <div class="saved-tools deck-tools">
    <button class="btn btn-s btn-primary" type="button" data-act="all">${icon('i-mark')} Save all ${n}</button>
    <button class="btn btn-s" type="button" data-act="send">${icon('i-link')} Send to a friend</button>
    <button class="btn btn-s" type="button" data-act="pics">${icon('i-download')} Get as pictures</button>
  </div>
  <div class="list-head"><h2>The same ones, by deadline</h2></div>
  <ul class="list">${picks.map(({ o }) => oppRow(o, { from: 'list', list: slug })).join('')}</ul>
</section>`;

    const deck = main.querySelector('#deck');
    const cards = [...deck.children];
    const ticks = [...main.querySelectorAll('.deck-bar i')];
    const [prev, next] = main.querySelectorAll('[data-go]');
    const step = () => (cards[1] ? cards[1].offsetLeft - cards[0].offsetLeft : deck.clientWidth);
    const mark = () => {
      const first = Math.round(deck.scrollLeft / step());
      const last = deck.scrollLeft + deck.clientWidth >= deck.scrollWidth - 4;
      const seen = last ? n : first + 1;
      ticks.forEach((t, i) => t.classList.toggle('is-on', i < seen));
      prev.disabled = deck.scrollLeft < 4;
      next.disabled = last;
    };
    mark();
    deck.addEventListener('scroll', mark, { passive: true });
    window.addEventListener('resize', mark);
    teardown.push(() => window.removeEventListener('resize', mark));
    const by = (d) => deck.scrollBy({ left: d * step(), behavior: 'smooth' });
    deck.addEventListener('keydown', (e) => {
      if (e.target !== deck || (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft')) return;
      e.preventDefault(); by(e.key === 'ArrowRight' ? 1 : -1);
    });

    main.addEventListener('click', async (e) => {
      const go = e.target.closest('[data-go]');
      if (go) { by(Number(go.dataset.go)); return; }
      const btn = e.target.closest('[data-act]');
      if (!btn) return;
      if (btn.dataset.act === 'send') send(list.title);
      else if (btn.dataset.act === 'all') {
        const added = addSaved(picks.filter(({ o }) => o.kind !== 'closed').map(({ o }) => o.id));
        toast(added ? `Saved ${added}. Your Saved page now has a plan for them.` : 'You already have all of these.');
      } else if (btn.dataset.act === 'pics') {
        btn.disabled = true;
        try { await getPictures(list, picks); } catch { toast('Couldn’t make the pictures here. A screenshot works too.'); }
        btn.disabled = false;
      }
    });
  },
  update() {},
  unmount() { teardown.forEach((fn) => fn()); teardown = []; },
};

// ------------------------------------------------------------------ the same cards as pictures, for WhatsApp and Instagram
const W = 1080, H = 1350, PAD = 84;

function wrap(ctx, text, width) {
  const lines = [];
  let line = '';
  for (const word of text.split(/\s+/)) {
    const t = line ? `${line} ${word}` : word;
    if (line && ctx.measureText(t).width > width) { lines.push(line); line = word; } else line = t;
  }
  if (line) lines.push(line);
  return lines;
}

function drawCard(img, pan, { top, name, note, strong, small }) {
  const c = Object.assign(document.createElement('canvas'), { width: W, height: H });
  const ctx = c.getContext('2d');
  const sw = img.naturalHeight * (W / H);
  ctx.drawImage(img, (img.naturalWidth - sw) * pan, 0, sw, img.naturalHeight, 0, 0, W, H);
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, 'rgba(12,14,22,.42)'); g.addColorStop(0.28, 'rgba(12,14,22,.12)'); g.addColorStop(0.62, 'rgba(12,14,22,.72)'); g.addColorStop(1, 'rgba(12,14,22,.92)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  const serif = '"Newsreader", Georgia, serif', sans = '"Schibsted Grotesk", system-ui, sans-serif';
  ctx.fillStyle = 'rgba(255,255,255,.86)'; ctx.font = `600 34px ${sans}`; ctx.fillText(top, PAD, PAD + 34);
  ctx.textAlign = 'right'; ctx.fillText('undumployed', W - PAD, PAD + 34); ctx.textAlign = 'left';
  // laid out from the bottom up, so long names push upwards
  let y = H - PAD;
  ctx.font = `400 34px ${sans}`; ctx.fillStyle = 'rgba(255,255,255,.8)'; ctx.fillText(small, PAD, y);
  if (strong) { y -= 54; ctx.font = `600 42px ${sans}`; ctx.fillStyle = '#ffd694'; ctx.fillText(strong, PAD, y); }
  y -= 92;
  ctx.font = `400 42px ${sans}`; ctx.fillStyle = 'rgba(255,255,255,.94)';
  for (const l of wrap(ctx, note, W - PAD * 2).reverse()) { ctx.fillText(l, PAD, y); y -= 58; }
  y -= 22;
  ctx.font = `500 88px ${serif}`; ctx.fillStyle = '#fff';
  for (const l of wrap(ctx, name, W - PAD * 2).reverse()) { ctx.fillText(l, PAD, y); y -= 92; }
  return new Promise((ok, no) => c.toBlob((b) => (b ? ok(b) : no(new Error('no picture'))), 'image/jpeg', 0.9));
}

async function getPictures(list, picks) {
  const img = new Image();
  img.src = `/assets/scene/${list.mood}.webp`;
  await Promise.all([img.decode(), ...['500 88px Newsreader', '400 42px "Schibsted Grotesk"', '600 42px "Schibsted Grotesk"'].map((f) => document.fonts.load(f))]);
  const open = picks.filter(({ o }) => o.kind !== 'closed');
  const cards = [{ top: `${open.length} worth a look`, name: list.name, note: list.sub, strong: '', small: `undumployed.vercel.app/list/${list.slug}` },
    ...open.map(({ o, note }, i) => ({ top: `${i + 1} of ${open.length}`, name: o.name, note, strong: whenText(o), small: metaText(o) }))];
  const files = [];
  for (const [i, card] of cards.entries()) {
    files.push(new File([await drawCard(img, cards.length > 1 ? i / (cards.length - 1) : 0.5, card)], `${list.slug}-${i + 1}.jpg`, { type: 'image/jpeg' }));
  }
  if (window.matchMedia('(pointer: coarse)').matches && navigator.canShare?.({ files })) {
    try { await navigator.share({ files }); return; } catch (err) { if (err.name === 'AbortError') return; /* otherwise download them */ }
  }
  for (const f of files) {
    const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(f), download: f.name });
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    await new Promise((r) => { setTimeout(r, 160); });
  }
  toast(`${files.length} pictures downloaded, ready to post.`);
}
