// Deadlines: the next twelve months, month by month.
import { db, TODAY, fmtMonth, monthKey, monthShort } from './data.js';
import { esc, oppRow, stateHtml } from './ui.js';
import { urlFor, replaceUrl, getMe } from './state.js';
import { followMenu, downloadDates } from './cal.js';
import { bindMenu } from './menus.js';
import { meWords } from './me.js';

let root = null;
let showExpected = true;
let byStart = false; // months by when to start, instead of when things close
let io = null;
let menu = null;

const readState = (p) => { showExpected = p.get('expected') !== '0'; byStart = p.get('by') === 'start'; };
const stateParams = () => ({ ...(byStart ? { by: 'start' } : {}), ...(showExpected ? {} : { expected: '0' }) });
const startAt = (o) => Math.max(+o.start, +TODAY); // already late to start? then it's this month's work

function months() {
  const end = new Date(TODAY.getFullYear() + 1, TODAY.getMonth() + 1, 1);
  const monthStart = new Date(TODAY.getFullYear(), TODAY.getMonth(), 1);
  const items = db.opps.filter((o) => o.date && o.date < end && (!byStart || o.start) && (
    (o.kind === 'exact' && o.days >= 0) || (showExpected && o.kind === 'approx' && o.date >= monthStart)));
  const map = new Map();
  for (const o of items) {
    const at = byStart ? new Date(startAt(o)) : o.date;
    const k = monthKey(at);
    if (!map.has(k)) map.set(k, { date: new Date(at.getFullYear(), at.getMonth(), 1), exact: [], approx: [] });
    map.get(k)[o.kind === 'exact' ? 'exact' : 'approx'].push(o);
  }
  const out = [...map.entries()].sort(([a], [b]) => (a < b ? -1 : 1)).map(([k, v]) => ({ key: k, ...v }));
  for (const m of out) { m.exact.sort((a, b) => (byStart ? startAt(a) - startAt(b) : 0) || a.date - b.date || a.name.localeCompare(b.name)); m.approx.sort((a, b) => a.name.localeCompare(b.name)); }
  return out;
}

function render() {
  const ms = months();
  const params = { from: 'deadlines', ...stateParams() };
  const row = (o) => oppRow(o, params, { byStart });
  root.querySelectorAll('[data-by]').forEach((b) => b.setAttribute('aria-pressed', String((b.dataset.by === 'start') === byStart)));
  root.querySelector('#by-note').textContent = byStart
    ? 'We count back from each deadline by the slowest thing it asks for: four weeks for recommendation letters, three for a statement. It’s an estimate, so treat it as a nudge.'
    : 'Confirmed dates come straight from the official sites. Expected ones are our best guess from last year.';
  const bar = root.querySelector('#monthbar');
  const body = root.querySelector('#months');
  if (!ms.length) {
    bar.innerHTML = '';
    body.innerHTML = stateHtml('No dates in the next year.', 'Turn on expected dates, or have a look at the programs that take applications any time.');
    return;
  }
  bar.innerHTML = ms.map((m) => `<a href="#${m.key}" data-month="${m.key}">${esc(monthShort(m.date))}${m.date.getMonth() === 0 || m === ms[0] ? ` ${m.date.getFullYear()}` : ''}<span class="n">${m.exact.length + m.approx.length}</span></a>`).join('');
  body.innerHTML = ms.map((m) => `
<section class="month" id="${m.key}" aria-labelledby="h-${m.key}">
  <div class="list-head"><h2 id="h-${m.key}">${esc(fmtMonth(m.date))}</h2><span class="n">${m.exact.length ? `${m.exact.length} confirmed` : ''}${m.exact.length && m.approx.length ? ' · ' : ''}${m.approx.length ? `${m.approx.length} expected` : ''}</span></div>
  ${m.exact.length ? `<ul class="list">${m.exact.map(row).join('')}</ul>` : ''}
  ${m.approx.length ? `<p class="list-sub">${byStart ? 'Probably worth starting this month, going by last year’s dates.' : 'Expected this month. The exact dates aren’t out yet.'}</p><ul class="list">${m.approx.map(row).join('')}</ul>` : ''}
</section>`).join('');
  const rolling = db.opps.filter((o) => o.kind === 'rolling').length;
  const later = db.opps.filter((o) => o.kind === 'next' || o.kind === 'watch').length;
  body.insertAdjacentHTML('beforeend', `<p class="nodate">Not on this page: ${rolling} programs you can apply to any time, and ${later} waiting for their next round to be announced. <a href="/browse?when=rolling">See the any-time ones</a> · <a href="/browse?when=next">See what’s coming back</a></p>`);

  // highlight the month you're reading
  if (io) io.disconnect();
  io = new IntersectionObserver((entries) => {
    for (const en of entries) {
      if (!en.isIntersecting) continue;
      bar.querySelectorAll('a').forEach((a) => a.classList.toggle('is-active', a.dataset.month === en.target.id));
      const active = bar.querySelector('.is-active');
      if (active) bar.scrollTo({ left: active.offsetLeft - 16, behavior: 'smooth' });
    }
  }, { rootMargin: '-120px 0px -70% 0px' });
  body.querySelectorAll('.month').forEach((s) => io.observe(s));
}

export const deadlinesPage = {
  route: 'deadlines',
  mount(main, params) {
    root = main;
    readState(params);
    const me = getMe();
    main.innerHTML = `
<section class="page container">
  <div class="page-head page-head-row">
    <div><h1>Deadlines</h1><p>Everything closing in the next twelve months, so nothing sneaks up on you.</p></div>
    <div class="toolbar">
      <label class="check"><input type="checkbox" id="exp" ${showExpected ? 'checked' : ''}> Show expected</label>
      ${followMenu('cal', 'Add to your calendar', me ? [[`For you, ${meWords(me)}`, new URLSearchParams({ stage: me.stage, ...(me.field ? { field: me.field } : {}) }).toString()], ['Every confirmed deadline', '']] : [['', '']])}
    </div>
  </div>
  <div class="by-row"><div class="tabs" role="group" aria-label="Order by"><button class="tab" type="button" data-by="deadline">When it closes</button><button class="tab" type="button" data-by="start">When to start</button></div><p class="by-note" id="by-note"></p></div>
  <nav class="monthbar" id="monthbar" aria-label="Months"></nav>
  <div id="months"></div>
</section>`;
    render();
    main.querySelector('#exp').addEventListener('change', (e) => {
      showExpected = e.target.checked;
      replaceUrl(urlFor('deadlines', stateParams()));
    });
    menu = bindMenu(main.querySelector('#cal'), main.querySelector('#cal-menu'));
    main.querySelector('.by-row').addEventListener('click', (e) => {
      const b = e.target.closest('[data-by]');
      if (!b) return;
      byStart = b.dataset.by === 'start';
      replaceUrl(urlFor('deadlines', stateParams()));
    });
    main.querySelector('#monthbar').addEventListener('click', (e) => {
      const a = e.target.closest('a[data-month]');
      if (!a) return;
      e.preventDefault();
      document.getElementById(a.dataset.month)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
    main.querySelector('[data-act="ics"]').addEventListener('click', () => {
      downloadDates(db.opps.filter((o) => o.kind === 'exact' && o.days >= 0), 'undumployed-deadlines.ics');
      menu.close();
    });
  },
  update(params) { readState(params); const c = root.querySelector('#exp'); if (c) c.checked = showExpected; render(); },
  unmount() { menu?.close(); menu = null; if (io) io.disconnect(); io = null; root = null; },
};
