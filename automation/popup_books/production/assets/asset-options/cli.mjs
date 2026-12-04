#!/usr/bin/env node
import {readFile} from 'node:fs/promises';
import {parseArgs} from 'node:util';

const usage = `Usage:
  node cli.mjs request EPISODE BRIEF.json [--reject REASON] [--designs DESIGNS.json] [--retry REVISION]
  node cli.mjs choose EPISODE ID CANDIDATE --revision REVISION --reason REASON
  node cli.mjs show EPISODE ID

EPISODE is a local episode directory. Paths are relative to the working directory.
Successful commands print one JSON object to stdout. Errors go to stderr.`;

const commands = {
  request: {count: 2, flags: ['reject', 'designs', 'retry']},
  choose: {count: 3, flags: ['revision', 'reason'], required: ['revision', 'reason']},
  show: {count: 2, flags: []},
};

class UsageError extends Error {}

function parseCommand(argv) {
  const [command, ...args] = argv;
  if (!Object.hasOwn(commands, command)) throw new UsageError('Expected request, choose or show');
  const {count, flags, required = []} = commands[command];
  const options = Object.fromEntries(flags.map(flag => [flag, {type: 'string'}]));
  let parsed;
  try {
    parsed = parseArgs({args, options, allowPositionals: true, tokens: true});
  } catch (error) {
    throw new UsageError(error.message);
  }
  const {values, positionals, tokens} = parsed;
  if (positionals.length !== count || positionals.some(value => !value.trim())) {
    throw new UsageError(`${command} expects ${count} positional arguments`);
  }
  const seen = new Set();
  for (const token of tokens.filter(token => token.kind === 'option')) {
    if (seen.has(token.name)) throw new UsageError(`Duplicate --${token.name}`);
    seen.add(token.name);
  }
  for (const name of [...required, ...Object.keys(values)]) {
    if (!values[name]?.trim()) throw new UsageError(`Provide a value for --${name}`);
  }
  return {command, positionals, values};
}

async function readBrief(file) {
  const contents = await readFile(file, 'utf8');
  try {
    return JSON.parse(contents);
  } catch (error) {
    throw new Error(`Invalid JSON in ${file}: ${error.message}`);
  }
}

async function main(argv) {
  if (argv.length === 1 && ['--help', '-h'].includes(argv[0])) {
    process.stdout.write(usage + '\n');
    return;
  }
  const {command, positionals, values} = parseCommand(argv);
  const [episodeDir, idOrBrief, candidateId] = positionals;
  const brief = command === 'request' ? await readBrief(idOrBrief) : undefined;
  const store = await import('./store.mjs');
  let result;
  if (command === 'request') {
    result = await store.requestAssetOptions(episodeDir, brief, {
      rejectReason: values.reject, designsPath: values.designs, retryToken: values.retry,
    });
  } else if (command === 'choose') {
    result = await store.chooseAssetOption(episodeDir, idOrBrief, {
      candidateId, reason: values.reason, revision: values.revision,
    });
  } else {
    result = await store.getAssetRequest(episodeDir, idOrBrief);
  }
  process.stdout.write(JSON.stringify(result) + '\n');
}

main(process.argv.slice(2)).catch(error => {
  const detail = {error: error.message};
  if (error instanceof UsageError) detail.usage = usage;
  process.stderr.write(JSON.stringify(detail) + '\n');
  process.exitCode = error instanceof UsageError ? 2 : 1;
});
