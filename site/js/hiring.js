// Hiring now: internships, new-grad roles and jobs open right now, read from companies' own job boards every few hours.
import { loadPostings, parseISO, fmtDay, TODAY, DAY } from './data.js';
import { esc, icon, stateHtml, loadingHtml } from './ui.js';
import { urlFor, replaceUrl } from './state.js';

const LIST_URL = 'https://github.com/shahanxd/undumployed/blob/master/internships/hiring-now.md';
const WHERE = [['', 'India and remote'], ['india', 'India'], ['abroad', 'Abroad'], ['all', 'Anywhere']];
const TYPES = [['', 'All roles'], ['intern', 'Internships'], ['grad', 'New grad'], ['job', 'Jobs']];
const TAG = { intern: 'Intern', grad: 'New grad', job: 'Job' };
const AREAS = [['', 'Any field'], ['software', 'Software'], ['data', 'Data, ML and research'], ['hardware', 'Electronics and hardware'],
  ['core', 'Mechanical, electrical and core'], ['science', 'Life sciences and healthcare'], ['product', 'Product and design'], ['business', 'Business and finance'],
  ['marketing', 'Marketing, media and sales'], ['people', 'HR, law and policy'], ['supply', 'Supply chain, retail and hotels'], ['other', 'Everything else']];
const NEAR = { india: 0, remote: 1, abroad: 2 };
const PAGE = 60;

let root = null;
let data = null;
let st = {};

const stateFrom = (params) => ({ q: params.get('q') || '', where: params.get('where') || '', type: params.get('type') || '', area: params.get('area') || '', tier: params.get('tier') || '', shown: PAGE });
const daysAgo = (iso) => Math.max(0, Math.round((TODAY - parseISO(iso)) / DAY));

function seen(p) {
  const d = daysAgo(p.firstSeen);
  if (d === 0) return ['Today', 'new'];
  if (d === 1) return ['Yesterday', 'new'];
  if (d < 7) return [`${d} days ago`, ''];
  return [fmtDay(parseISO(p.firstSeen)), ''];
}

/** One open role as a list row. It opens the company's own posting in a new tab. */
export function postingRow(p) {
  const [main, sub] = seen(p);
  return `<li class="row${sub ? ' is-new' : ''}">
  <div class="row-when"><span class="when-main">${esc(main)}</span><span class="when-sub">${esc(sub)}</span></div>
  <div class="row-body"><a class="row-title" href="${esc(p.url)}" target="_blank" rel="noopener">${esc(p.title)}</a><p class="row-meta">${esc(p.company)} · ${esc(p.location)}</p></div>
  <div class="row-end"><span class="row-tag hn-tag hn-${esc(p.type)}">${TAG[p.type] || 'Job'}</span>${icon('i-out', 'ico hn-out')}</div>
</li>`;
}

/** For the home page: the newest roles in India or remote, internships and new-grad roles first. */
export const localRoles = (d) => {
  const here = d.postings.filter((p) => p.where !== 'abroad');
  return [...here.filter((p) => p.type !== 'job'), ...here.filter((p) => p.type === 'job')];
};

function ago(iso) {
  if (!iso) return '';
  const h = Math.round((Date.now() - Date.parse(iso)) / 36e5);
  return h < 1 ? 'in the last hour' : h < 24 ? `${h} ${h === 1 ? 'hour' : 'hours'} ago` : `${Math.round(h / 24)} days ago`;
}

function matches(p) {
  const words = st.q.toLowerCase().split(/\s+/).filter(Boolean);
  return (st.where === 'all' || (st.where === '' ? p.where !== 'abroad' : p.where === st.where))
    && (!st.type || p.type === st.type)
    && (!st.area || p.area === st.area)
    && (!st.tier || p.tier === st.tier)
    && words.every((w) => `${p.title} ${p.company} ${p.location}`.toLowerCase().includes(w));
}

function select(id, label, options, value) {
  return `<span class="select-wrap"><select id="${id}" aria-label="${esc(label)}">${options.map(([v, l]) => `<option value="${esc(v)}"${v === value ? ' selected' : ''}>${esc(l)}</option>`).join('')}</select>${icon('i-down')}</span>`;
}

function sync() {
  const p = {};
  for (const k of ['q', 'where', 'type', 'area', 'tier']) if (st[k]) p[k] = st[k];
  replaceUrl(urlFor('hiring', p));
}

function refresh() {
  // newest first, but when looking everywhere, roles in India come before remote ones, then abroad
  const all = data.postings.filter(matches).sort((a, b) => NEAR[a.where] - NEAR[b.where]);
  const companies = new Set(all.map((p) => p.company)).size;
  root.querySelector('#hn-count').innerHTML = `<span><strong>${all.length}</strong> ${all.length === 1 ? 'role' : 'roles'}${all.length ? ` at ${companies} ${companies === 1 ? 'company' : 'companies'}` : ''}</span><span>Updated ${esc(ago(data.updated))}</span>`;
  const note = [];
  if (st.type === 'intern' && st.where === '' && all.length < 15 && !st.q) note.push('Few internships in India are posted publicly right now: most summer hiring here runs through campuses from August to October. Try <a href="/hiring?where=abroad">roles abroad</a>, or see <a href="/browse?cat=tech">company programs in the list</a> with their usual windows.');
  if (st.where === 'abroad' || st.where === 'all') note.push('Roles abroad usually need permission to work in that country. Check the posting before you apply.');
  root.querySelector('#hn-note').innerHTML = note.map((n) => `<p>${n}</p>`).join('');
  root.querySelector('#hn-list').innerHTML = all.length
    ? `<ul class="list">${all.slice(0, st.shown).map(postingRow).join('')}</ul>${all.length > st.shown ? `<div class="more"><button class="btn" type="button" id="hn-more">Show ${Math.min(PAGE, all.length - st.shown)} more</button></div>` : ''}`
    : stateHtml('No open roles match that.', 'Try a different word, or widen the filters.');
}

export const hiringPage = {
  route: 'hiring',
  async mount(main, params) {
    root = main;
    st = stateFrom(params);
    main.innerHTML = loadingHtml();
    try {
      data = await loadPostings();
    } catch (err) {
      main.innerHTML = `<section class="page container">${stateHtml('Open roles didn’t load.', `Check your connection and try again. (${esc(err.message)})`, '<button class="btn" type="button" onclick="location.reload()">Try again</button>')}</section>`;
      return;
    }
    if (root !== main) return;
    const tiers = [...new Set(data.postings.map((p) => p.tier))].sort();
    main.innerHTML = `
<section class="page container">
  <div class="page-head"><h1>Hiring now</h1><p>Internships, new-grad roles and jobs open right now at ${data.companies} companies, from big tech and banks to consulting, manufacturing, pharma and startups. Read from each company’s own job board every few hours, so you apply on their site. Senior roles are left out.</p></div>
  <div class="toolbar hn-bar">
    <div class="search-field hn-search">${icon('i-search')}<input id="hn-q" type="search" placeholder="Search roles or companies" aria-label="Search roles or companies" autocomplete="off" value="${esc(st.q)}"></div>
    ${select('hn-where', 'Where', WHERE, st.where)}
    ${select('hn-type', 'Kind of role', TYPES, st.type)}
    ${select('hn-area', 'Field', AREAS, st.area)}
    ${select('hn-tier', 'Kind of company', [['', 'All companies'], ...tiers.map((t) => [t, t])], st.tier)}
  </div>
  <p class="result-bar" id="hn-count"></p>
  <div class="hn-note" id="hn-note"></div>
  <div id="hn-list"></div>
  <p class="muted-note hn-foot">Collected automatically, not hand-checked like the rest of the list. A role leaves this page when the company takes it down. <a href="${LIST_URL}" rel="noopener">See the companies we read</a>, or add one.</p>
</section>`;
    refresh();
    main.querySelector('#hn-q').addEventListener('input', (e) => { st.q = e.target.value.trim(); st.shown = PAGE; refresh(); sync(); });
    for (const k of ['where', 'type', 'area', 'tier']) {
      main.querySelector(`#hn-${k}`).addEventListener('change', (e) => { st[k] = e.target.value; st.shown = PAGE; refresh(); sync(); });
    }
    main.addEventListener('click', (e) => { if (e.target.closest('#hn-more')) { st.shown += PAGE; refresh(); } });
  },
  update(params) {
    if (!data || !root) return;
    const next = stateFrom(params);
    if (['q', 'where', 'type', 'area', 'tier'].some((k) => next[k] !== st[k])) { st = { ...next, shown: PAGE }; refresh(); }
  },
};
