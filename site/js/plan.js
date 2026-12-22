// What to do, and when: whether an entry fits you, and the steps behind everything you've saved. No DOM.
import { STAGES, FIELDS } from './filters.js';
import { db, TODAY, DAY } from './data.js';

const GATE_WORDS = {
  nomination: 'your college has to nominate you',
  'faculty-first': 'you need a professor’s yes first',
  'campus-only': 'it runs through your college’s placement cell',
  'invite-only': 'it’s by invitation',
  'work-experience': 'it asks for work experience',
  'age-limit': 'there’s an age limit',
  'women-only': 'it’s for women',
  noc: 'your college has to sign a no-objection letter',
  team: 'you enter as a team',
};
const STAGE_IN_WORDS = { hs: 'school students', ug: 'undergrads', pg: 'master’s students', phd: 'PhD students', grad: 'graduates' };
const join = (a) => (a.length < 2 ? a.join('') : `${a.slice(0, -1).join(', ')} and ${a[a.length - 1]}`);

/** Does this entry fit `me`? Says why not, and what's still worth checking. */
export function fitOf(o, me) {
  const no = [];
  if (!o.stage.includes(me.stage)) no.push(`it’s for ${join(STAGES.filter(([s]) => o.stage.includes(s)).map(([s]) => STAGE_IN_WORDS[s]))}`);
  if (me.field && !o.field.includes('any') && !o.field.includes(me.field)) {
    const f = FIELDS.filter(([v]) => o.field.includes(v)).map(([, l]) => l.toLowerCase().replace('ai ', 'AI '));
    no.push(`it’s aimed at ${f.length > 3 ? `${f.slice(0, 3).join(', ')} and a few others` : join(f)}`);
  }
  const check = o.gates.map((g) => GATE_WORDS[g]).filter(Boolean);
  if (o.citizenship === 'indian-only') check.push('it’s for Indian citizens');
  return { fits: !no.length, no: join(no), check: join(check) };
}

/** Open entries that fit and that you still have time for: your own field before the open-to-anyone ones, soonest start first. */
export function forYou(me, n = 6) {
  const today = +TODAY;
  const startAt = (o) => Math.max(+o.start, today);
  const yours = (o) => (me.field && o.field.includes(me.field) ? 0 : 1);
  return db.opps
    .filter((o) => o.kind === 'exact' && o.days >= 3 && !o.tight && fitOf(o, me).fits && !o.gates.includes('invite-only'))
    .sort((a, b) => yours(a) - yours(b) || startAt(a) - startAt(b) || a.date - b.date)
    .slice(0, n);
}

// Work you do once and use everywhere, so it's one step however many programs want it.
const SHARED = new Set(['letters', 'documents', 'cv', 'language', 'exam', 'portfolio']);
const keyOf = (o, need) => `${o.anchor}|${need}`;
export const sentKey = (o) => keyOf(o, 'sent');

/** The steps behind a set of saved entries, soonest first. Each has keys to tick, a date and the entries it's for. */
export function stepsFor(items, done) {
  const open = items.filter((o) => o.start && o.days >= 0 && !done.has(sentKey(o)));
  const steps = new Map();
  for (const o of open) {
    let left = 0;
    for (const need of o.needs) {
      if (need === 'form') continue;
      const key = keyOf(o, need);
      if (done.has(key)) continue;
      left += 1;
      const id = SHARED.has(need) ? need : key;
      const by = new Date(o.date.getFullYear(), o.date.getMonth(), o.date.getDate() - db.meta.needs[need].days);
      const s = steps.get(id) || { id, title: db.meta.needs[need].step, by, keys: [], items: [], rough: o.kind !== 'exact' };
      if (by < s.by) { s.by = by; s.rough = o.kind !== 'exact'; }
      s.keys.push(key); s.items.push(o);
      steps.set(id, s);
    }
    // sending it shows up once it's close, or once everything before it is done
    if (o.kind === 'exact' && (!left || o.days <= 21)) steps.set(sentKey(o), { id: sentKey(o), title: `Send ${o.name}`, by: o.date, keys: [sentKey(o)], items: [o], send: true });
  }
  return [...steps.values()].map((s) => ({ ...s, days: Math.round((s.by - TODAY) / DAY) })).sort((a, b) => a.by - b.by || a.title.localeCompare(b.title));
}
