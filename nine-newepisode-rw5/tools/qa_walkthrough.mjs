// Automated end-to-end QA walkthrough on the official Xiaomi Vela Watch 5 128 MB emulator for 9-nine-.
import fs from 'fs';
import path from 'path';

const BASE = process.env.EMULATOR_URL || 'http://127.0.0.1:43214';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1')), '..');
const VERSION = JSON.parse(fs.readFileSync(path.join(ROOT, 'src', 'manifest.json'), 'utf8')).versionName;
const RPK = path.join(ROOT, 'dist', `nine-newepisode-rw5-v${VERSION}.rpk`);
const REPORT_PATH = path.join(ROOT, 'reports', 'emulator-qa.json');
const REINSTALL = process.argv.includes('--install');

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function api(p) {
  const r = await fetch(BASE + p);
  const txt = await r.text();
  if (!r.ok) throw Error(`HTTP ${r.status} ${p}: ${txt}`);
  return JSON.parse(txt);
}

async function shot(name) {
  const r = await fetch(`${BASE}/screen?out=${encodeURIComponent(name)}`);
  if (!r.ok) throw Error(`Screenshot failed ${name}: HTTP ${r.status}`);
  const buf = Buffer.from(await r.arrayBuffer());
  return buf.length;
}

function parseFree(txt) {
  const m = txt.match(/^\s*(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+Umem/m);
  if (!m) return { raw: txt };
  return {
    totalBytes: +m[1],
    usedBytes: +m[2],
    freeBytes: +m[3],
    maxUsedBytes: +m[4],
    largestFreeBytes: +m[5],
  };
}

async function tap(x, y, waitMs = 900) {
  await api(`/click?x=${x}&y=${y}`);
  await sleep(waitMs);
}

async function main() {
  for (let i = 0; i < 90; i++) {
    try {
      const st = await api('/status');
      if (st.bootReady && st.grpcReady) break;
    } catch {}
    await sleep(1000);
  }
  const st0 = await api('/status');
  if (!st0.bootReady) throw Error('Emulator did not reach bootReady');

  let installOut = 'already-installed';
  if (REINSTALL) {
    installOut = (await api('/install?rpk=' + encodeURIComponent(RPK))).instOut;
    await api('/start');
  }

  // Wait up to 30 seconds for Title screen to finish cold render (PNG > 50 KB)
  let sz = 0;
  for (let i = 0; i < 60; i++) {
    await sleep(500);
    sz = await shot('00-boot-check.png');
    if (sz > 50000) break;
  }
  if (sz <= 50000) {
    await api('/start');
    for (let i = 0; i < 60; i++) {
      await sleep(500);
      sz = await shot('00-boot-check.png');
      if (sz > 50000) break;
    }
  }
  if (sz <= 50000) throw Error(`Title screen did not render (last png=${sz} B)`);
  await sleep(1000);

  const shots = {};
  const heapSamples = [];

  // 1. Title screen (BG 1)
  shots['01-title.png'] = await shot('01-title.png');
  heapSamples.push({ stage: 'title_boot', ...parseFree((await api('/free')).free) });

  // 2. Verify Title BG 2 & 3 remain LOCKED before clearing (matches original rm_normal)
  await tap(346, 39, 900);
  shots['02-title-locked.png'] = await shot('02-title-locked.png');
  if (shots['02-title-locked.png'] !== shots['01-title.png']) {
    throw Error('Locked Title BG switched prematurely before clear');
  }

  // 3. Gallery hub (button 4 of 5: bottom=24 -> y=414..450 -> center 320, 432)
  await tap(320, 432, 900);
  shots['03-gallery-hub.png'] = await shot('03-gallery-hub.png');

  // 4. OP Movie inside Gallery (button 3 of 4 in centered overlay: title + 4x58px -> ~y=310)
  // Centered overlay (height=514): title (~40px) + 4 buttons (4*58=232px) = 272px -> starts at y~121:
  // btn1 CG鉴赏 y~161..207, btn2 章节目录 y~219..265, btn3 OP MOVIE y~277..323, btn4 返回标题 y~335..381
  await tap(216, 300, 2200);
  shots['04-op-movie.png'] = await shot('04-op-movie.png');
  await tap(216, 250, 900); // exit OP -> Gallery hub
  await tap(216, 358, 900); // 返回标题

  // 5. Start New Game (button 1 of 5: y=294..330 -> center 320, 312)
  await tap(320, 312, 1600);
  shots['05-play-start.png'] = await shot('05-play-start.png');

  // Locate first dialogue frame in start sequence that displays a portrait sprite
  let portraitTaps = 13;
  try {
    const graphTxt = fs.readFileSync(path.join(ROOT, 'src', 'common', 'graph.js'), 'utf8');
    const g = JSON.parse(graphTxt.slice('export const GRAPH = '.length).trim().replace(/;$/, ''));
    const rawCodec = fs.readFileSync(path.join(ROOT, 'src', 'common', 'chunk-codec.js'), 'utf8').replace(/export /g, '');
    const codecFn = new Function(rawCodec + '; return decodeChunk;')();
    let cur = g.start;
    let steps = 0;
    let found = false;
    while (cur && steps < 60 && !found) {
      const node = g.nodes[cur];
      for (const ch of (node.chunks || [])) {
        const frames = codecFn(JSON.parse(fs.readFileSync(path.join(ROOT, 'src', 'common', 'story', ch.file), 'utf8')));
        for (const fr of frames) {
          if (steps > 0 && fr && fr.kind !== 'op' && fr.art && fr.art.sprites && fr.art.sprites.length > 0) {
            portraitTaps = steps;
            found = true;
            break;
          }
          steps++;
        }
        if (found) break;
      }
      if (!found && node.nexts && node.nexts.length === 1 && !node.choices?.length) {
        cur = node.nexts[0].to === '@end' ? null : node.nexts[0].to;
      } else {
        break;
      }
    }
  } catch {}

  // Advance dynamically to reach first portrait dialogue frame
  for (let i = 0; i < portraitTaps; i++) {
    await tap(342, 484, 300);
  }
  await sleep(900);
  shots['06-play-portrait.png'] = await shot('06-play-portrait.png');
  heapSamples.push({ stage: 'play_portrait', ...parseFree((await api('/free')).free) });

  // Open Reading Menu (toolbar center: 216, 484) -> Return to Title (bottom button of 9 reading-actions)
  await tap(216, 484, 900);
  shots['07-reading-menu.png'] = await shot('07-reading-menu.png');
  // 9 buttons * 46px = 414px + title ~38px = 452px -> starts at y~31, last button (返回标题) at y~436..476 -> center 216, 456
  await tap(216, 456, 1200);
  shots['08-back-to-title.png'] = await shot('08-back-to-title.png');
  heapSamples.push({ stage: 'back_to_title', ...parseFree((await api('/free')).free) });

  const log = fs.readFileSync(path.join(ROOT, '.qa', 'emulator.log'), 'utf8');
  const checks = {
    panic: /arm_dataabort|Assertion failed|panic/i.test(log),
    jsError: /Uncaught|TypeError|ReferenceError|SyntaxError/i.test(log),
    unknownStyle: /Unknown style/i.test(log),
    imageFailed: /NINE_NEWEPISODE_RW5 image failed/i.test(log),
    audioError: /NINE_NEWEPISODE_RW5 audio error/i.test(log),
    audioPlayingEvents: (log.match(/NINE_NEWEPISODE_RW5 audio playing/g) || []).length,
  };

  const report = {
    result: !checks.panic && !checks.jsError && !checks.unknownStyle && !checks.imageFailed ? 'PASS' : 'FAIL',
    emulator: 'Xiaomi Vela Watch 5 (432x514, 128 MB RAM)',
    webUrl: BASE,
    packageName: 'com.antigravity.nine_newepisode.rw5',
    rpkBytes: fs.statSync(RPK).size,
    install: installOut,
    screenshots: shots,
    heapSamples,
    logChecks: checks,
    physicalDeviceTested: false,
  };
  fs.writeFileSync(REPORT_PATH, JSON.stringify(report, null, 2), 'utf8');
  console.log(JSON.stringify(report, null, 2));
  if (report.result !== 'PASS') process.exitCode = 1;
}

main().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
