// The GitHub section of the home page: a circle for each day of the last 12 months, the months above them, and the total.
//
// The days live in data/source/activity.json, and the page is built from that file alone: neither a build nor a visitor's
// browser asks GitHub for anything. Once a day .github/workflows/refresh-activity.yml runs scripts/refresh-activity.js, which
// reads them again, from one of two places:
//   api    GitHub's API, when there is a token in CONTRIBUTIONS_TOKEN
//   page   the calendar on the public profile, which needs no token
// With a token the calendar is never used instead, because it can leave out private work and the total would jump. When GitHub
// cannot be read the saved days stay as they are. The token is only ever sent to api.github.com. It is never written to a file
// or to the log, and neither is the text of an error, which could hold it.
import fs from 'node:fs';
import path from 'node:path';
import { PATHS } from './paths.js';

export const GITHUB_USER = 'd-sanoj';
const TIMEOUT = 10000; // milliseconds GitHub gets to answer
const ATTEMPTS = 3; // GitHub is asked this often before the refresh gives up
const PAUSE = 20000; // milliseconds between two attempts
const DAY = 24 * 60 * 60 * 1000;
const FILE = path.join(PATHS.source, 'activity.json');
const QUERY = 'query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }';

// { 'YYYY-MM-DD': count } -> { start, counts }: one count a day with none missing, from the first Sunday on
export function toDays(byDate) {
  const all = Object.keys(byDate).sort();
  const dates = all.slice(all.findIndex((date) => new Date(date).getUTCDay() === 0));
  const first = Date.parse(dates[0]);
  if (dates.length < 300) throw new Error('only ' + dates.length + ' days');
  const counts = dates.map((date, i) => {
    const n = byDate[date];
    if (Date.parse(date) !== first + i * DAY) throw new Error('a day is missing before ' + date);
    if (!Number.isInteger(n) || n < 0) throw new Error('no count for ' + date);
    return n;
  });
  return { start: dates[0], counts };
}

// GitHub's API answer -> { date: count }
export function readApi(answer) {
  const weeks = answer?.data?.user?.contributionsCollection?.contributionCalendar?.weeks;
  if (!Array.isArray(weeks)) throw new Error('the answer holds no calendar');
  return Object.fromEntries(weeks.flatMap((w) => w.contributionDays).map((d) => [d.date, d.contributionCount]));
}

// The public calendar -> { date: count }. Each day is a table cell with a date and an id; its count is only in the tooltip for that id.
export function readPage(html) {
  const attr = (tag, name) => (new RegExp('\\s' + name + '="([^"]*)"').exec(tag) || [])[1];
  const counts = {};
  for (const [, tag, text] of html.matchAll(/<tool-tip\b([^>]*)>([^<]*)/g)) {
    const m = /^\s*(No|[\d,]+) contributions?\b/.exec(text);
    if (m) counts[attr(tag, 'for')] = m[1] === 'No' ? 0 : +m[1].replace(/,/g, '');
  }
  const byDate = {};
  for (const [, tag] of html.matchAll(/<td\b([^>]*)>/g)) {
    const date = attr(tag, 'data-date');
    if (date) byDate[date] = counts[attr(tag, 'id')];
  }
  return byDate;
}

async function get(url, options) {
  const res = await fetch(url, { ...options, signal: AbortSignal.timeout(TIMEOUT) });
  if (!res.ok) throw Object.assign(new Error('status ' + res.status), { status: res.status });
  return res;
}

const fromApi = async (token) => readApi(await (await get('https://api.github.com/graphql', {
  method: 'POST',
  headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json', 'User-Agent': 'sine-portfolio' },
  body: JSON.stringify({ query: QUERY, variables: { login: GITHUB_USER } }),
})).json());

const fromPage = async () => readPage(await (await get('https://github.com/users/' + GITHUB_USER + '/contributions', {
  headers: { 'User-Agent': 'sine-portfolio' },
})).text());

// The saved days: { start, counts }.
export function readActivity() {
  return JSON.parse(fs.readFileSync(FILE, 'utf8'));
}

// Reads the days from GitHub and saves them. Returns where they came from and whether any day changed, or
// { failed } with the saved days left as they were.
export async function refreshActivity({ token = (process.env.CONTRIBUTIONS_TOKEN || '').trim(), pause = PAUSE } = {}) {
  const source = token ? 'api' : 'page';
  for (let attempt = 1; ; attempt++) {
    let days;
    try {
      days = toDays(await (token ? fromApi(token) : fromPage()));
    } catch (e) {
      if (attempt < ATTEMPTS) { await new Promise((done) => setTimeout(done, pause)); continue; }
      return { source, failed: e.status ? 'status ' + e.status : 'no usable answer' };
    }
    const saved = readActivity();
    if (saved.start === days.start && saved.counts.join() === days.counts.join()) return { source, changed: false };
    fs.writeFileSync(FILE, JSON.stringify({ format: 'sine-activity', source, updated: new Date().toISOString().slice(0, 10), ...days }) + '\n');
    return { source, changed: true };
  }
}

const LEVELS = [1, 3, 7, 16]; // a day with at least this many contributions gets the next colour (.d1 to .d4 in apps/plain/index.html)
const HALF = 27; // weeks in the first half; on a phone the second half sits below it, so the whole year fits
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const DAYS_RE = /<!-- github:days -->[\s\S]*?<!-- \/github:days -->/;

// Fills the GitHub section in the plain page: two halves of weeks (a column for each week, Sunday at the top), then the total.
export function applyActivity(html, { start, counts }) {
  if (!DAYS_RE.test(html)) throw new Error('apps/plain/index.html is missing the <!-- github:days --> markers');
  const weeks = Math.ceil(counts.length / 7);
  const months = []; // { name, week }: each month's name goes above the first week that starts in it
  counts.forEach((n, i) => {
    const date = new Date(Date.parse(start) + i * DAY);
    const week = Math.ceil(i / 7);
    if (date.getUTCDate() === 1 && week < weeks - 1) months.push({ name: MONTHS[date.getUTCMonth()], week });
  });
  const half = (from, to) => {
    const names = months.filter((m) => m.week >= from && m.week < to)
      .map((m) => '<span style="left: ' + +(((m.week - from) * 100) / (to - from)).toFixed(3) + '%">' + m.name + '</span>').join('');
    const days = counts.slice(from * 7, to * 7).map((n) => '<i class="d' + LEVELS.filter((least) => n >= least).length + '"></i>').join('');
    return '        <div class="half" style="--weeks: ' + (to - from) + '"><div class="months">' + names + '</div><div class="weeks" data-sine-dots>' + days + '</div></div>\n';
  };
  const total = counts.reduce((a, n) => a + n, 0).toLocaleString('en-US');
  return html.replace(DAYS_RE, '<!-- github:days -->\n'
    + '      <div class="days" data-sine="skip" aria-hidden="true">\n' + half(0, HALF) + half(HALF, weeks) + '      </div>\n'
    + '      <p class="total">' + total + ' contributions in the last year</p>\n'
    + '      <!-- /github:days -->');
}
