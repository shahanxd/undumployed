// URL (hash) routing state, saved items, theme.

const SAVED_KEY = 'undumployed:saved';
const THEME_KEY = 'undumployed:theme';

// Every view has a real address (/browse?cat=tech, /o/cern-summer-student), so it can be found, linked and shared.
export function parseUrl(url = location.pathname + location.search) {
  let h = url.replace(/^#?\/?/, '');
  const qi = h.indexOf('?');
  const rawQuery = qi >= 0 ? h.slice(qi + 1) : '';
  if (qi >= 0) h = h.slice(0, qi);
  const parts = h.split('/').filter(Boolean);
  const route = parts[0] || 'home';
  const id = parts.length > 1 ? decodeURIComponent(parts.slice(1).join('/')) : '';
  return { route, id, params: new URLSearchParams(rawQuery), rawQuery };
}

export function urlFor(route, params, id) {
  const q = params ? (params instanceof URLSearchParams ? params.toString() : new URLSearchParams(params).toString()) : '';
  const base = route === 'home' ? '/' : `/${route}${id ? '/' + encodeURIComponent(id) : ''}`;
  return q ? `${base}?${q}` : base;
}

const here = () => location.pathname + location.search;
export function go(url) {
  if (here() === url) return;
  history.pushState(null, '', url);
  window.dispatchEvent(new Event('routechange'));
}
export function replaceUrl(url) {
  if (here() === url) return;
  history.replaceState(history.state, '', url);
  window.dispatchEvent(new Event('routechange'));
}

// ------------------------------------------------------------------ saved
// There are no accounts. Saved items live in this browser's localStorage, so they survive reloads
// and restarts. If storage is blocked (some private windows), we keep them in memory for the visit
// and say so on the Saved page.
export const storageOk = (() => {
  try { localStorage.setItem('undumployed:probe', '1'); localStorage.removeItem('undumployed:probe'); return true; } catch { return false; }
})();
let memory = [];
const listeners = new Set();
export function onSavedChange(fn) { listeners.add(fn); return () => listeners.delete(fn); }
function emit() { const ids = getSaved(); for (const fn of listeners) fn(ids); }

export function getSaved() {
  if (!storageOk) return [...memory];
  try {
    const v = JSON.parse(localStorage.getItem(SAVED_KEY) || '[]');
    return Array.isArray(v) ? v.filter((x) => typeof x === 'string') : [];
  } catch { return []; }
}
function setSaved(ids) {
  const clean = [...new Set(ids)];
  if (!storageOk) { memory = clean; return; }
  try { localStorage.setItem(SAVED_KEY, JSON.stringify(clean)); } catch { memory = clean; }
}
export function isSaved(id) { return getSaved().includes(id); }
export function toggleSaved(id) {
  const s = getSaved();
  const i = s.indexOf(id);
  if (i >= 0) s.splice(i, 1); else s.push(id);
  setSaved(s);
  emit();
  return i < 0;
}
/** Add several at once (used when opening a shared list). Returns how many were new. */
export function addSaved(ids) {
  const s = getSaved();
  const fresh = ids.filter((id) => !s.includes(id));
  if (fresh.length) { setSaved([...s, ...fresh]); emit(); }
  return fresh.length;
}
export function clearSaved() { setSaved([]); emit(); }

// Saving in one tab shows up in the others.
window.addEventListener('storage', (e) => { if (e.key === SAVED_KEY || e.key === DONE_KEY) emit(); });

// ------------------------------------------------------------------ you, and what you've finished
// Both stay in this browser. There's no account, and nothing here is ever sent anywhere.
const ME_KEY = 'undumployed:me';
const DONE_KEY = 'undumployed:done';
const held = {}; // when storage is blocked, the visit still works
function read(key, fallback) {
  if (!storageOk) return held[key] ?? fallback;
  try { return JSON.parse(localStorage.getItem(key)) ?? fallback; } catch { return fallback; }
}
function write(key, value) {
  held[key] = value;
  if (!storageOk) return;
  try { if (value === null) localStorage.removeItem(key); else localStorage.setItem(key, JSON.stringify(value)); } catch { /* kept for this visit */ }
}
/** { stage: 'ug', field: 'cs' } or null. field is '' when anything goes. */
export function getMe() { const m = read(ME_KEY, null); return m && typeof m.stage === 'string' ? { stage: m.stage, field: m.field || '' } : null; }
export function setMe(me) { write(ME_KEY, me); window.dispatchEvent(new Event('mechange')); }

/** Finished steps, as "entry-address|step". */
export function getDone() { const d = read(DONE_KEY, []); return new Set(Array.isArray(d) ? d : []); }
export function setDone(keys, on) {
  const d = getDone();
  for (const k of keys) { if (on) d.add(k); else d.delete(k); }
  write(DONE_KEY, [...d]);
  emit();
}

// A link that carries everything to another device. It sits after the #, which browsers never send to the server.
export function packLink() {
  const json = JSON.stringify({ s: getSaved(), m: getMe(), d: [...getDone()] });
  const b64 = btoa(String.fromCharCode(...new TextEncoder().encode(json))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  return `${location.origin}/saved#take=${b64}`;
}
export function unpack(hash) {
  const m = /^#take=([\w-]+)$/.exec(hash || '');
  if (!m) return null;
  try {
    const bytes = Uint8Array.from(atob(m[1].replace(/-/g, '+').replace(/_/g, '/')), (c) => c.charCodeAt(0));
    const v = JSON.parse(new TextDecoder().decode(bytes));
    const strings = (a) => (Array.isArray(a) ? a.filter((x) => typeof x === 'string') : []);
    return { saved: strings(v.s), me: v.m && typeof v.m.stage === 'string' ? v.m : null, done: strings(v.d) };
  } catch { return null; }
}

// ------------------------------------------------------------------ theme
export function getTheme() { return document.documentElement.getAttribute('data-theme') || 'golden'; }
export function setTheme(t) {
  document.documentElement.setAttribute('data-theme', t);
  try { localStorage.setItem(THEME_KEY, t); } catch { /* the choice just won't be remembered */ }
}
export function toggleTheme() { const t = getTheme() === 'storm' ? 'golden' : 'storm'; setTheme(t); return t; }
export const reducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
