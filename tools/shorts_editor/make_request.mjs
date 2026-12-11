#!/usr/bin/env node
// 에피소드(episode.json) → Codex용 그림 요청서(그림요청.json)
// 사용법: node tools/shorts_editor/make_request.mjs shorts/EP001_제목
import fs from 'node:fs';
import path from 'node:path';
const dir = path.resolve(process.argv[2] || '');
const epPath = path.join(dir, 'episode.json');
if (!fs.existsSync(epPath)) { console.error('사용법: node tools/shorts_editor/make_request.mjs <episode.json이 있는 폴더>'); process.exit(1); }
const P = JSON.parse(fs.readFileSync(epPath, 'utf8'));
const KIND = { hook: '훅', number: '숫자', bars: '막대', compare: '비교', text: '문장', outro: '마무리' };
const style = P.style || '';
const req = {
  kind: 'shorts-image-request', version: 1, title: P.title || '', size: '1080x1920', aspect: '9:16', style,
  rules: ['이미지 안에 글자·숫자·로고·실제 상호를 넣지 않는다 (글자는 편집기가 위에 얹음)', '세로 1080x1920 PNG',
    '위 260px·아래 420px에는 중요한 피사체를 두지 않는다', '실존 인물 얼굴을 그리지 않는다','전체적으로 어둡고 차분한 톤 (흰 글자가 위에 얹힘), 밝은 흰 배경 피하기'],
  cuts: P.cuts.map((c, i) => ({
    file: 'cut' + String(i + 1).padStart(2, '0') + '.png', cut: i + 1, screen: KIND[c.kind] || c.kind, scene: c.img || '',
    on_screen_text: [c.head, c.big].filter(Boolean).join(' / ').replace(/==/g, ''), narration: c.nar,
    prompt: c.img ? `${c.img}. 스타일: ${style}. 글자·숫자·로고 없음.` : '',
  })),
};
fs.writeFileSync(path.join(dir, '그림요청.json'), JSON.stringify(req, null, 2) + '\n');
const miss = req.cuts.filter(c => !c.scene).map(c => c.cut);
console.log(`✔ ${path.join(dir, '그림요청.json')} (${req.cuts.length}컷${miss.length ? ', 그림 설명 빈 컷: ' + miss.join(',') : ''})`);
