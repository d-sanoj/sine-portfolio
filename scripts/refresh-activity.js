// Reads the GitHub days for the home page again and saves them in data/source/activity.json.
//
//   npm run refresh:activity
//
// It fails when GitHub cannot be read, so a token that has expired is noticed. The saved days are kept.
import { refreshActivity } from './lib/activity.js';

const FROM = { api: "GitHub's API", page: 'the public calendar on GitHub' };
const { source, failed } = await refreshActivity();
if (failed) {
  console.error('Could not read ' + FROM[source] + ' (' + failed + '), so the saved days are kept.' + (source === 'api' ? ' Is CONTRIBUTIONS_TOKEN still valid?' : ''));
  process.exit(1);
}
console.log('Saved the GitHub days from ' + FROM[source] + '.');
