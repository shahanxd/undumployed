// Saved: what you've kept, and what to do about it. No accounts, so it lives in this browser, and a link carries it anywhere else.
import { db, fmtDay, monthShort } from './data.js';
import { esc, icon, oppRow, stateHtml, toast, copyText } from './ui.js';
import { getSaved, addSaved, clearSaved, onSavedChange, storageOk, urlFor, replaceUrl, getDone, setDone, getMe, setMe, packLink, unpack, reducedMotion } from './state.js';
import { followMenu, downloadDates } from './cal.js';
import { bindMenu } from './menus.js';
import { sortItems, DEFAULT } from './filters.js';
import { stepsFor, sentKey } from './plan.js';

const FIRST = 6; // steps shown before "Show more"
let unsub = null;
let shared = null; // ids from a shared link, when you open one
let menus = [];
let allSteps = false;

const byDeadline = (ids) => sortItems([...new Set(ids.map((id) => db.byId.get(id)).filter(Boolean))], { ...DEFAULT, closed: true });
const linkFor = (items) => `${location.origin}${urlFor('saved', { ids: items.map((o) => o.anchor).join(',') })}`;

function sharedHtml() {
  const items = byDeadline(shared);
  const mine = new Set(byDeadline(getSaved()));
  const fresh = items.filter((o) => !mine.has(o)).length;
  return `
<section class="page container">
  <div class="page-head"><h1>A shared list</h1>
    <p>Someone sent you ${items.length === 1 ? 'one program' : `${items.length} programs`}. Have a look, and keep whichever you like.</p></div>
  <div class="saved-tools">
    ${fresh ? `<button class="btn btn-primary btn-s" type="button" data-act="keep">${icon('i-mark-on')} Save ${fresh === items.length ? 'all of them' : `the ${fresh} you don’t have`}</button>` : '<p class="muted-note">You already have all of these saved.</p>'}
    <a class="btn btn-s btn-quiet" href="/saved">Go to your own list</a>
  </div>
  ${items.length ? `<ul class="list">${items.map((o) => oppRow(o, { from: 'saved', ids: shared.join(',') })).join('')}</ul>` : stateHtml('This link is empty.', 'The programs in it may have been removed after a check.')}
</section>`;
}

// ------------------------------------------------------------------ what to do next
function stepHtml(s) {
  const when = s.send ? (s.days === 0 ? 'Today' : fmtDay(s.by)) : s.days <= 0 ? 'Now' : s.rough ? `~${monthShort(s.by)}` : fmtDay(s.by);
  const sub = s.send ? 'closes' : s.days <= 0 ? '' : 'start by';
  const links = s.items.map((o) => `<a href="${esc(urlFor('o', { from: 'saved' }, o.anchor))}">${esc(o.name)}</a>`);
  const shown = links.length > 3 ? `${links.slice(0, 3).join(', ')} and ${links.length - 3} more` : links.join(', ');
  const usual = !s.send && s.items.every((o) => o.needsUsual);
  const first = s.items[0];
  const meta = s.send
    ? (first.applyUrl ? `<a href="${esc(first.applyUrl)}" target="_blank" rel="noopener">Open the official page</a>` : `<a href="${esc(urlFor('o', { from: 'saved' }, first.anchor))}">See the details</a>`)
    : `${usual ? 'Usually asked for by' : 'For'} ${shown}`;
  return `<li class="step${s.days <= 0 && !s.send ? ' is-now' : ''}">
  <button class="step-tick" type="button" data-tick="${esc(s.keys.join(','))}" aria-label="Mark done: ${esc(s.title)}"></button>
  <div class="step-body"><p class="step-title">${esc(s.title)}</p><p class="step-meta">${meta}</p></div>
  <div class="step-when"><span class="when-main">${esc(when)}</span>${sub ? `<span class="when-sub">${sub}</span>` : ''}</div>
</li>`;
}

function planHtml(items, done) {
  const steps = stepsFor(items, done);
  if (!steps.length) return '';
  const show = allSteps ? steps : steps.slice(0, FIRST);
  const once = steps.some((s) => s.items.length > 1);
  return `<section class="plan" aria-labelledby="plan-h">
  <div class="list-head"><h2 id="plan-h">What to do next</h2></div>
  <p class="list-sub">Worked out from what each program asks for.${once ? ' Anything they share, you do once.' : ''} The start dates are our estimate.</p>
  <ul class="steps">${show.map(stepHtml).join('')}</ul>
  ${steps.length > FIRST ? `<p class="nodate"><button class="link-btn" type="button" data-act="steps">${allSteps ? 'Show less' : `Show ${steps.length - FIRST} more`}</button></p>` : ''}
</section>`;
}

function mineHtml() {
  const ids = getSaved();
  const all = byDeadline(ids);
  const done = getDone();
  const sent = all.filter((o) => done.has(sentKey(o)));
  const items = all.filter((o) => !sent.includes(o));
  const missing = new Set(ids.filter((id) => !db.byId.has(id))).size;
  const exact = items.filter((o) => o.kind === 'exact');
  const note = storageOk
    ? 'Everything here stays in this browser. There’s no account, and clearing your browsing data wipes it.'
    : 'Your browser isn’t letting this site store anything right now (a private window, maybe), so this disappears when you close the tab.';
  return `
<section class="page container">
  <div class="page-head"><h1>Saved</h1><p>${note}</p></div>
  ${all.length ? `<div class="saved-tools">
    ${exact.length ? followMenu('s-cal', 'Put these in your calendar', [['', new URLSearchParams({ ids: exact.map((o) => o.anchor).join(',') }).toString()]], 'It covers what’s saved today, so add it again after saving more.') : ''}
    <button class="btn btn-s" type="button" data-act="link">${icon('i-link')} Share the list</button>
    <button class="btn btn-s" type="button" data-act="move">Move to another device</button>
    <button class="btn btn-s btn-quiet" type="button" data-act="clear">Clear all</button>
  </div>
  ${planHtml(items, done)}
  ${items.length ? `<div class="list-head"><h2>Your list</h2><span class="n">${items.length}</span></div><ul class="list">${items.map((o) => oppRow(o, { from: 'saved' })).join('')}</ul>` : ''}
  ${sent.length ? `<div class="list-head"><h2>Sent</h2><span class="n">${sent.length}</span></div><ul class="list">${sent.map((o) => oppRow(o, { from: 'saved' })).join('')}</ul><p class="nodate"><button class="link-btn" type="button" data-act="unsend">Move the last one back</button></p>` : ''}`
    : stateHtml('Nothing saved yet.', 'Save a few things you might apply to, and this page works out what to do first.', '<a class="btn" href="/browse">Browse opportunities</a>')}
  ${missing > 0 ? `<p class="nodate">${missing === 1 ? 'One saved program is' : `${missing} saved programs are`} no longer in the list. Usually that means it ended or changed name after a check.</p>` : ''}
</section>`;
}

/** A "move to another device" link: take everything in, then tidy the address. */
function takeIn() {
  const pack = unpack(location.hash);
  if (!pack) return;
  history.replaceState(history.state, '', '/saved');
  const n = addSaved(pack.saved.filter((id) => db.byId.has(id)));
  if (pack.done.length) setDone(pack.done, true);
  if (pack.me && !getMe()) setMe(pack.me);
  toast(n ? `Brought over ${n} saved ${n === 1 ? 'program' : 'programs'}.` : 'You already have all of this here.');
}

export const savedPage = {
  route: 'saved',
  mount(main, params) {
    const read = (p) => { const raw = p.get('ids'); shared = raw ? raw.split(',').filter(Boolean) : null; };
    read(params);
    takeIn();
    const render = () => {
      menus.forEach((m) => m.close());
      main.innerHTML = shared ? sharedHtml() : mineHtml();
      const cal = main.querySelector('#s-cal');
      menus = cal ? [bindMenu(cal, main.querySelector('#s-cal-menu'))] : [];
    };
    render();
    this._render = render;
    this._read = read;
    unsub = onSavedChange(render);

    main.addEventListener('click', async (e) => {
      const tick = e.target.closest('[data-tick]');
      if (tick) {
        const keys = tick.dataset.tick.split(',');
        tick.closest('.step').classList.add('is-done');
        setTimeout(() => setDone(keys, true), reducedMotion() ? 0 : 380);
        toast(keys[0].endsWith('|sent') ? 'Sent. That was the hard part.' : 'Done.', { action: ['Undo', () => setDone(keys, false)] });
        return;
      }
      const act = e.target.closest('[data-act]')?.dataset.act;
      if (!act) return;
      const items = byDeadline(getSaved());
      if (act === 'keep') {
        const have = new Set(items);
        const n = addSaved(byDeadline(shared).filter((o) => !have.has(o)).map((o) => o.id));
        toast(n === 1 ? 'Saved one program to your list.' : `Saved ${n} programs to your list.`);
        replaceUrl('/saved');
      } else if (act === 'link' || act === 'move') {
        const url = act === 'link' ? linkFor(items) : packLink();
        // phones have a share sheet; everywhere else, the clipboard
        if (navigator.share && window.matchMedia('(pointer: coarse)').matches) {
          try { await navigator.share({ url, title: act === 'link' ? 'My undumployed list' : 'My undumployed list, for my other device' }); } catch { /* closed the sheet */ }
          return;
        }
        try {
          await copyText(url);
          toast(act === 'link' ? 'Link copied. Anyone who opens it sees these programs.' : 'Link copied. Open it on your other device to pick up where you left off.');
        } catch { toast('Couldn’t copy that. Try again?'); }
      } else if (act === 'ics') {
        downloadDates(items.filter((o) => o.kind === 'exact' && !getDone().has(sentKey(o))), 'undumployed-saved.ics', 'My undumployed deadlines');
      } else if (act === 'steps') {
        allSteps = !allSteps; render();
      } else if (act === 'unsend') {
        const last = [...getDone()].filter((k) => k.endsWith('|sent')).pop();
        if (last) setDone([last], false);
      } else if (act === 'clear') {
        if (window.confirm(`Remove all ${items.length} saved ${items.length === 1 ? 'program' : 'programs'}? This can’t be undone.`)) clearSaved();
      }
    });
  },
  update(params) { this._read?.(params); this._render?.(); },
  unmount() { if (unsub) unsub(); unsub = null; shared = null; allSteps = false; menus.forEach((m) => m.close()); menus = []; },
};
