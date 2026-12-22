// One sentence that says who you are. It's remembered in this browser and used to match you to the list.
import { esc, icon } from './ui.js';
import { getMe, setMe } from './state.js';

export const STAGE_WORDS = [['hs', 'in school'], ['ug', 'an undergrad'], ['pg', 'doing a master’s'], ['phd', 'doing a PhD'], ['grad', 'out of college']];
export const FIELD_WORDS = [
  ['', 'anything'], ['cs', 'software'], ['ai', 'AI and data'], ['ee', 'electronics'], ['mech', 'mechanical and aero'],
  ['civil', 'civil and architecture'], ['physics', 'physics'], ['math', 'maths'], ['chem', 'chemistry'], ['bio', 'biology'],
  ['med', 'medicine and health'], ['design', 'design'], ['business', 'business and finance'], ['econ', 'economics'],
  ['policy', 'policy and social science'], ['law', 'law'], ['humanities', 'the humanities'], ['media', 'media and film'], ['edu', 'teaching'],
];
const word = (words, v) => (words.find(([k]) => k === v) || words[0])[1];
/** "an undergrad and into software" */
export const meWords = (me) => `${word(STAGE_WORDS, me.stage)}${me.field ? ` and into ${word(FIELD_WORDS, me.field)}` : ''}`;

const picker = (name, label, words, value) => `<span class="fit-pick"><select name="${name}" aria-label="${label}">${words.map(([v, l]) => `<option value="${v}"${v === value ? ' selected' : ''}>${esc(l)}</option>`).join('')}</select>${icon('i-down')}</span>`;
export function sentenceHtml(tail = '') {
  const me = getMe() || { stage: 'ug', field: '' };
  return `<p class="fit-line">I’m ${picker('stage', 'Where you are', STAGE_WORDS, me.stage)} and I’m into ${picker('field', 'What you’re into', FIELD_WORDS, me.field)}.${tail}</p>`;
}
export const readSentence = (el) => ({ stage: el.querySelector('[name="stage"]').value, field: el.querySelector('[name="field"]').value });

/** Selects that are only as wide as the chosen option (native in newer browsers, measured elsewhere). */
function autosize(select) {
  if (window.CSS && CSS.supports('field-sizing', 'content')) return null;
  const fit = () => {
    const cs = getComputedStyle(select);
    const probe = document.createElement('span');
    probe.style.cssText = `position:absolute;visibility:hidden;white-space:pre;font:${cs.font};letter-spacing:${cs.letterSpacing}`;
    probe.textContent = select.options[select.selectedIndex]?.text || '';
    document.body.appendChild(probe);
    const w = probe.getBoundingClientRect().width;
    probe.remove();
    if (w) select.style.width = `calc(${Math.ceil(w)}px + 1.15em)`;
  };
  fit();
  select.addEventListener('change', fit);
  return fit;
}

/** Remember every change and report it. Returns a function that undoes the listeners. */
export function wireSentence(el, onChange) {
  const selects = [...el.querySelectorAll('.fit-pick select')];
  const fits = selects.map(autosize).filter(Boolean);
  const change = () => { const before = getMe(); setMe(readSentence(el)); onChange?.(getMe(), before); };
  selects.forEach((s) => s.addEventListener('change', change));
  const refit = () => fits.forEach((fn) => fn());
  if (fits.length) {
    window.addEventListener('resize', refit);
    document.fonts?.ready.then(refit);
  }
  return () => window.removeEventListener('resize', refit);
}
