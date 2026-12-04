/** Print end-card or description credits from the final cut's ordered bank IDs. */
import {parseArgs} from 'node:util';
import {creditsForAssets} from './bank.mjs';

const usage = 'Usage: node credits.mjs [--end | --json] ASSET_ID [ASSET_ID ...]';
try {
  const {values, positionals} = parseArgs({
    allowPositionals: true,
    options: {end: {type: 'boolean'}, json: {type: 'boolean'}, help: {type: 'boolean', short: 'h'}},
  });
  if (values.help) {
    console.log(usage);
  } else {
    if (!positionals.length || (values.end && values.json)) throw new Error(usage);
    const groups = creditsForAssets(positionals);
    if (values.json) console.log(JSON.stringify(groups, null, 2));
    else for (const row of groups) {
      const fields = values.end ? [row.credit] : [row.credit, row.sourceUrl, row.licenseUrl];
      console.log(fields.filter(Boolean).join(' · '));
    }
  }
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
