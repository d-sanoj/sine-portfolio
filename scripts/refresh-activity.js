// Reads the GitHub days for the home page again and saves them in data/source/activity.json.
//
//   npm run refresh:activity
import { refreshActivity } from './lib/activity.js';

const FROM = { api: "GitHub's API", page: 'the public calendar on GitHub' };
const { source } = await refreshActivity();
console.log('Saved the GitHub days from ' + FROM[source] + '.');
