// A calendar anyone can subscribe to, so new deadlines and changed dates show up by themselves.
//   /api/calendar                      every confirmed deadline
//   /api/calendar?stage=ug&field=cs    what fits an undergrad in software
//   /api/calendar?ids=a,b,c            chosen entries (their short addresses)
// Nothing is stored and there's no account: the address itself says what to include.
const opps = require('../site/data/opportunities.json');
const { needs: NEEDS } = require('../site/data/meta.json');

const SITE = 'https://undumployed.vercel.app';
const DAY = 864e5;
const iso = (d) => d.toISOString().slice(0, 10);
const ymd = (d) => iso(d).replace(/-/g, '');
const escapeText = (s) => String(s || '').replace(/\\/g, '\\\\').replace(/;/g, '\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n');

/** RFC 5545: lines of at most 75 bytes, continued with a leading space. */
function fold(line) {
  const out = [];
  let cur = '', bytes = 0;
  for (const ch of line) {
    const n = Buffer.byteLength(ch);
    if (bytes + n > (out.length ? 74 : 75)) { out.push(cur); cur = ''; bytes = 0; }
    cur += ch; bytes += n;
  }
  out.push(cur);
  return out.join('\r\n ');
}

function pick(query) {
  const list = (v) => String(v || '').split(',').map((x) => x.trim()).filter(Boolean).slice(0, 300);
  const ids = list(query.ids), stage = list(query.stage), field = list(query.field);
  return opps.filter((o) => !o.isNote && o.deadlineKind === 'exact' && o.deadlineDate
    && (!ids.length || ids.includes(o.anchor))
    && (!stage.length || stage.some((s) => o.stage.includes(s)))
    && (!field.length || o.field.includes('any') || field.some((f) => o.field.includes(f))));
}

function calendar(query, now = new Date()) {
  const items = pick(query);
  const stamp = `${ymd(now)}T000000Z`;
  const name = query.ids ? 'My undumployed list' : 'undumployed deadlines';
  const lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//undumployed//deadlines//EN', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
    `X-WR-CALNAME:${name}`, 'REFRESH-INTERVAL;VALUE=DURATION:PT12H', 'X-PUBLISHED-TTL:PT12H'];
  const add = (uid, date, title, desc, url, alarms) => {
    lines.push('BEGIN:VEVENT', `UID:${uid}@undumployed`, `DTSTAMP:${stamp}`, `DTSTART;VALUE=DATE:${ymd(date)}`,
      `DTEND;VALUE=DATE:${ymd(new Date(+date + DAY))}`, `SUMMARY:${escapeText(title)}`, `DESCRIPTION:${escapeText(desc)}`, `URL:${url}`, 'TRANSP:TRANSPARENT');
    for (const [trigger, text] of alarms) lines.push('BEGIN:VALARM', `TRIGGER:${trigger}`, 'ACTION:DISPLAY', `DESCRIPTION:${escapeText(text)}`, 'END:VALARM');
    lines.push('END:VEVENT');
  };
  for (const o of items) {
    const due = new Date(`${o.deadlineDate}T00:00:00Z`);
    const url = `${SITE}/o/${encodeURIComponent(o.anchor)}`;
    const wants = o.needs.map((n) => NEEDS[n].label).join(', ');
    add(o.anchor, due, `Deadline: ${o.name}`, [`Deadline: ${o.deadline}`, o.applyUrl && `Apply: ${o.applyUrl}`, url, 'Confirm on the official page before you rely on it.'].filter(Boolean).join('\n'), url,
      [['-P7D', `${o.name} closes in a week`], ['-P1D', `${o.name} closes tomorrow`]]);
    // start dates would double a long calendar, so they come only with a list someone chose
    if (query.ids) add(`${o.anchor}-start`, new Date(+due - Math.max(...o.needs.map((n) => NEEDS[n].days)) * DAY), `Start on: ${o.name}`, `Our estimate, so there's time for ${wants}.\n${url}`, url, []);
  }
  lines.push('END:VCALENDAR');
  return `${lines.map(fold).join('\r\n')}\r\n`;
}

module.exports = (req, res) => {
  const query = Object.fromEntries(new URL(req.url, SITE).searchParams);
  res.setHeader('Content-Type', 'text/calendar; charset=utf-8');
  res.setHeader('Cache-Control', 'public, max-age=0, s-maxage=3600');
  res.end(calendar(query));
};
module.exports.calendar = calendar;

// `node api/calendar.js "stage=ug"` prints the calendar; scripts/serve.py uses this locally
if (require.main === module) process.stdout.write(calendar(Object.fromEntries(new URLSearchParams(process.argv[2] || ''))));
