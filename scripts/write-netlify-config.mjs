import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';

const apiBase = (
  process.env.API_BASE ||
  process.env.RENDER_API_BASE ||
  'https://your-render-service.onrender.com'
).replace(/\/+$/, '');

const outFile = resolve('frontend/js/env-config.js');
mkdirSync(dirname(outFile), { recursive: true });
writeFileSync(
  outFile,
  `window.__AGROAI_CONFIG__ = ${JSON.stringify({ API_BASE: apiBase }, null, 2)};\n`,
  'utf8',
);

console.log(`Wrote ${outFile} with API_BASE=${apiBase}`);
