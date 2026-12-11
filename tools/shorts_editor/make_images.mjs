#!/usr/bin/env node
// 그림요청.json → OpenAI 이미지 API → <에피소드>/images/cutNN.png
// 사용법: node tools/shorts_editor/make_images.mjs shorts/EP001_제목 [--only 1,3] [--force]
//   OPENAI_API_KEY 환경변수가 필요합니다 (Claude 클라우드 작업 공간에서는 자동으로 붙음 → 아무 값이나 넣으면 됨)
//   모델·품질 바꾸기: IMAGE_MODEL=gpt-image-2  IMAGE_QUALITY=medium (low|medium|high)
import fs from 'node:fs';
import path from 'node:path';
const args = process.argv.slice(2);
const dir = path.resolve(args.find(a => !a.startsWith('--')) || '');
const reqPath = path.join(dir, '그림요청.json');
if (!fs.existsSync(reqPath)) { console.error('사용법: node tools/shorts_editor/make_images.mjs <그림요청.json이 있는 폴더>'); process.exit(1); }
const oi = args.indexOf('--only');
const only = oi >= 0 ? new Set(args[oi + 1].split(',').map(Number)) : null;
const force = args.includes('--force');
const MODEL = process.env.IMAGE_MODEL || 'gpt-image-2';
const QUALITY = process.env.IMAGE_QUALITY || 'medium';
const KEY = process.env.OPENAI_API_KEY || 'proxy-injected';
const req = JSON.parse(fs.readFileSync(reqPath, 'utf8'));
const out = path.join(dir, 'images');
fs.mkdirSync(out, { recursive: true });
const rules = (req.rules || []).join(' ');
let made = 0, skipped = [];
for (const c of req.cuts) {
  if (only && !only.has(c.cut)) continue;
  const file = path.join(out, c.file);
  if (!c.prompt) { skipped.push(`${c.cut}(설명 없음)`); continue; }
  if (fs.existsSync(file) && !force) { skipped.push(`${c.cut}(이미 있음)`); continue; }
  const prompt = `${c.prompt}\n규칙: ${rules}`;
  process.stdout.write(`컷 ${c.cut} 그리는 중… `);
  const t0 = Date.now();
  const r = await fetch('https://api.openai.com/v1/images/generations', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${KEY}` },
    body: JSON.stringify({ model: MODEL, prompt, size: '1024x1536', quality: QUALITY, n: 1 }),
  });
  const j = await r.json();
  if (!r.ok || !j.data?.[0]) { console.log(`실패 (${r.status}): ${j.error?.message || JSON.stringify(j).slice(0, 200)}`); continue; }
  const d = j.data[0];
  const buf = d.b64_json ? Buffer.from(d.b64_json, 'base64') : Buffer.from(await (await fetch(d.url)).arrayBuffer());
  fs.writeFileSync(file, buf);
  made++;
  console.log(`✔ ${c.file} (${Math.round(buf.length / 1024)}KB, ${((Date.now() - t0) / 1000).toFixed(0)}초)`);
}
console.log(`\n완료: ${made}장 생성 → ${out}${skipped.length ? `\n건너뜀: ${skipped.join(', ')}` : ''}`);
