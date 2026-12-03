#!/usr/bin/env node
// After a Codex compaction, restore the procedure selected by an opted-in
// Monet coordinator. Invalid or missing input fails open and emits nothing.

'use strict';

const fs = require('fs');
const path = require('path');

const MAX_STDIN_BYTES = 1024 * 1024;
const MAX_CONFIG_BYTES = 64 * 1024;
const MAX_PROCEDURE_LENGTH = 4096;

function readConfig(projectDir) {
  const configPath = path.join(projectDir, '.codex', 'handoff-relay.json');
  const stat = fs.statSync(configPath);
  if (!stat.isFile() || stat.size > MAX_CONFIG_BYTES) return null;
  const config = JSON.parse(fs.readFileSync(configPath, 'utf8'));
  if (!config || typeof config !== 'object' || Array.isArray(config)) return null;
  const procedure = config.procedure;
  if (typeof procedure !== 'string' || !procedure || procedure.length > MAX_PROCEDURE_LENGTH ||
      /[\0\r\n]/.test(procedure)) return null;

  const root = fs.realpathSync(projectDir);
  const target = fs.realpathSync(path.resolve(root, procedure));
  if (target !== root && !target.startsWith(root + path.sep)) return null;
  if (!fs.statSync(target).isFile()) return null;
  return target;
}

let input = '';
let bytes = 0;
let rejected = false;
const timer = setTimeout(() => process.exit(0), 10000);

process.stdin.setEncoding('utf8');
process.stdin.on('data', chunk => {
  bytes += Buffer.byteLength(chunk, 'utf8');
  if (bytes > MAX_STDIN_BYTES) {
    rejected = true;
    input = '';
    return;
  }
  if (!rejected) input += chunk;
});

process.stdin.on('end', () => {
  clearTimeout(timer);
  try {
    if (rejected) return;
    const data = JSON.parse(input);
    if (data.hook_event_name !== 'SessionStart' || data.source !== 'compact') return;
    if (typeof data.cwd !== 'string' || !path.isAbsolute(data.cwd)) return;
    const procedure = readConfig(data.cwd);
    if (!procedure) return;

    const additionalContext =
      `MONET RELAY: context was compacted during an opted-in Monet run. ` +
      `Before starting new work, read ${procedure}, recover the run state from its source-of-truth files, ` +
      `checkpoint the current atomic step if needed, and continue the procedure. Do not rely on the compacted transcript.`;
    process.stdout.write(JSON.stringify({
      hookSpecificOutput: {
        hookEventName: 'SessionStart',
        additionalContext
      }
    }));
  } catch (error) {
    // Fail open so a broken opt-in file never blocks a Codex session.
  }
});
