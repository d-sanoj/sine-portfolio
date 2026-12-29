// The GitHub section of the home page: a circle for each day of the last 12 months.
// The days are read from GitHub ahead of time, so a visitor's browser never asks GitHub for anything.

export const GITHUB_USER = 'd-sanoj';
const TIMEOUT = 10000; // milliseconds GitHub gets to answer
const DAY = 24 * 60 * 60 * 1000;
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
  if (!res.ok) throw new Error('status ' + res.status);
  return res;
}

export const fromApi = async (token) => readApi(await (await get('https://api.github.com/graphql', {
  method: 'POST',
  headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json', 'User-Agent': 'sine-portfolio' },
  body: JSON.stringify({ query: QUERY, variables: { login: GITHUB_USER } }),
})).json());

export const fromPage = async () => readPage(await (await get('https://github.com/users/' + GITHUB_USER + '/contributions', {
  headers: { 'User-Agent': 'sine-portfolio' },
})).text());
