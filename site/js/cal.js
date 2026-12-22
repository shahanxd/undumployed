// Getting dates into a calendar without an account: Google's own "add" links, and a feed calendars can follow.
import { esc, icon, plain, toast } from './ui.js';
import { icsForDeadlines, download } from './ics.js';

const LIVE = 'https://undumployed.vercel.app';
const pad = (n) => String(n).padStart(2, '0');
const ymd = (d) => `${d.getFullYear()}${pad(d.getMonth() + 1)}${pad(d.getDate())}`;

/** Opens Google Calendar with this one deadline filled in. */
export function googleEvent(o) {
  const end = new Date(o.date.getFullYear(), o.date.getMonth(), o.date.getDate() + 1);
  const details = [o.deadline && `Deadline: ${plain(o.deadline)}`, o.applyUrl, `${LIVE}/o/${o.anchor}`].filter(Boolean).join('\n');
  return `https://calendar.google.com/calendar/render?${new URLSearchParams({ action: 'TEMPLATE', text: `Deadline: ${o.name}`, dates: `${ymd(o.date)}/${ymd(end)}`, details })}`;
}

const feed = (query) => `${LIVE.replace('https:', 'webcal:')}/api/calendar${query ? `?${query}` : ''}`;
const item = (href, label) => `<a class="opt" href="${esc(href)}"${href.startsWith('webcal:') ? '' : ' target="_blank" rel="noopener"'}><span>${label}</span></a>`;
const follow = (query) => item(`https://calendar.google.com/calendar/r?cid=${encodeURIComponent(feed(query))}`, 'Google Calendar') + item(feed(query), 'Apple Calendar or Outlook');

/** A button and its menu. groups: [[heading, feed query]]. Bind it with bindMenu(#id, #id-menu). */
export function followMenu(id, label, groups, extra = '') {
  return `<button class="btn btn-s" type="button" id="${id}">${icon('i-cal')} ${esc(label)}</button>
<div class="menu cal-menu" id="${id}-menu" role="group" aria-label="${esc(label)}">
  ${groups.map(([head, query]) => `${head ? `<p class="menu-head">${esc(head)}</p>` : ''}${follow(query)}`).join('')}
  <p class="menu-note">No sign-in here. Your calendar follows our list, so a date we change should change there too, usually within a day. Google only lets you add it from a computer, and then it’s on your phone as well.${extra ? ` ${esc(extra)}` : ''}</p>
  <button class="opt" type="button" data-act="ics"><span>Just download the dates</span></button>
</div>`;
}

export function downloadDates(items, filename, name) {
  download(filename, icsForDeadlines(items, name));
  toast(items.length === 1 ? 'Calendar file downloaded, with reminders a week and a day before.' : `${items.length} deadlines downloaded as a calendar file.`);
}
