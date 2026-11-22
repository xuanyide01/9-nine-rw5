const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');

function make(options = {}) {
  const map = new Map();
  const timers = new Map();
  let serial = 0;
  let time = 0;
  const plays = [];
  let playingSrc = '';
  const waiting = [];
  const box = {
    console: { log() {}, error() {} },
    GRAPH: null,
    storage: {
      get(o) {
        if (options.deferSettings && o.key.endsWith('settings_v1')) {
          waiting.push(o);
          return;
        }
        o.success(map.get(o.key) ?? o.default);
      },
      set(o) {
        map.set(o.key, o.value);
        o.success?.();
      },
    },
    file: {
      readText(o) {
        o.success({ text: fs.readFileSync(path.join(root, 'src', o.uri), 'utf8') });
      },
    },
    prompt: { showToast() {} },
    audio: {
      stop() {
        playingSrc = '';
        this.onstop?.();
      },
      play() {
        playingSrc = this.src;
        plays.push(this.src);
        this.onplay?.();
      },
    },
    setTimeout(f, ms) {
      const id = ++serial;
      timers.set(id, { f, at: time + ms });
      return id;
    },
    clearTimeout(id) {
      timers.delete(id);
    },
    Date: {
      now() {
        return time;
      },
    },
  };

  let code = fs.readFileSync(path.join(root, 'src/common/graph.js'), 'utf8').replace('export const GRAPH = ', 'globalThis.GRAPH = ');
  code += '\n' + fs.readFileSync(path.join(root, 'src/common/engine.js'), 'utf8').replace(/export \{[^}]+\};/, '');
  code += '\n' + fs.readFileSync(path.join(root, 'src/common/chunk-codec.js'), 'utf8').replace(/export /g, '');
  code += '\n' + fs.readFileSync(path.join(root, 'src/common/auto-reader.js'), 'utf8').replace(/export /g, '');
  code += '\n' + fs.readFileSync(path.join(root, 'src/common/title-music.js'), 'utf8').replace(/^import[^\n]+\n/gm, '').replace(/export /g, '');
  code += '\n' + fs.readFileSync(path.join(root, 'src/common/opening.js'), 'utf8').replace(/export /g, '');
  const text = fs
    .readFileSync(path.join(root, 'src/pages/index/index.ux'), 'utf8')
    .match(/<script>([\s\S]*?)<\/script>/)[1]
    .replace(/^import[^\n]+\n/gm, '')
    .replace('export default', 'globalThis.page=');
  vm.runInNewContext(code + '\n' + text, box);
  const p = box.page;
  Object.assign(p, JSON.parse(JSON.stringify(p.private)));
  p.$element = () => ({ scrollTo() {} });
  let exited = 0;
  p.$app = {
    exit() {
      exited++;
    },
  };
  p.onInit();
  return {
    p,
    map,
    timers,
    plays,
    getActiveAudio: () => playingSrc,
    getExited: () => exited,
    replySettings(soundEnabled) {
      const o = waiting.shift();
      o.success(JSON.stringify({ soundEnabled }));
    },
    advance(ms) {
      const end = time + ms;
      let guard = 0;
      for (;;) {
        const list = [...timers.entries()].filter(([, t]) => t.at <= end).sort((a, b) => a[1].at - b[1].at);
        if (!list.length) break;
        const [id, t] = list[0];
        time = t.at;
        timers.delete(id);
        t.f();
        if (++guard > 200000) throw Error('Timer loop');
      }
      time = end;
    },
  };
}

test('9-nine- UI template uses authentic assets, 1/2/3 BG switcher, and contains zero voice or R18 controls', () => {
  const ux = fs.readFileSync(path.join(root, 'src/pages/index/index.ux'), 'utf8');
  const t = ux.split('<script>')[0];
  const css = ux.split('<style>')[1] || '';
  for (const asset of [
    'title-logo.png',
    'btn-new.png',
    'btn-load.png',
    'btn-gallery.png',
    'btn-config.png',
    'btn-end.png',
    'nameplate.png',
    'clickglyph.png',
    'select-normal.png',
  ]) {
    assert.ok(t.includes('/common/ui/' + asset), 'Missing 9-nine- UI asset: ' + asset);
  }
  assert.ok(t.includes('selectTitleBg(0)') && t.includes('selectTitleBg(1)') && t.includes('selectTitleBg(2)'));
  assert.ok(t.includes('unlockedBgCount >= 2'), 'Title BG switcher must stay hidden until unlocked by story');
  const titleMenuBlock = (t.match(/<div class="title-menu">[\s\S]*?<\/div>\s*<\/div>/) || [''])[0];
  assert.equal(titleMenuBlock.includes('openDirectory'), false, 'Title menu must not have a Chapter Directory button');
  assert.equal((titleMenuBlock.match(/class="title-btn-wrap"/g) || []).length, 5, 'Title menu must have exactly 5 original buttons');
  const extraBlock = (t.match(/mode === 'extra'[\s\S]*?<\/div>/) || [''])[0];
  assert.ok(extraBlock.includes('openDirectory'), 'Chapter Directory must be placed inside Gallery (extra)');
  assert.equal(/语音|R18|成人|XRated/i.test(t), false, 'Template must not contain voice or R18 controls');
  assert.equal(ux.includes('menu-bgm.opus'), false, 'Menus must uniformly use Title BGM without menu-bgm.opus');
  assert.match(css, /\.dialogue-panel[\s\S]*?background-color:\s*#08294a;/);
  assert.match(css, /\.speaker-row[\s\S]*?background-color:\s*#0d406f;/);
});

test('Title 3-CG unlocks follow original game rules, persist, and auto-switch on first clear', () => {
  const { p, map } = make();
  assert.equal(p.titleBgIndex, 0);
  assert.equal(p.unlockedBgCount, 1);
  assert.equal(p.bg2Unlocked, false);
  assert.equal(p.bg3Unlocked, false);
  assert.equal(p.titleHeroSrc, '/common/ui/title-bg1.jpg');

  // Locked BGs 2 and 3 cannot be selected before clearing Loop 1 / True End
  p.selectTitleBg(1);
  p.selectTitleBg(2);
  assert.equal(p.titleBgIndex, 0);
  assert.equal(p.titleHeroSrc, '/common/ui/title-bg1.jpg');

  // Clearing Loop 1 unlocks BG 2 (not BG 3) and auto-switches to BG 2
  p.session.progress.loop1 = true;
  p.session.progress.loop_my = 1;
  p.syncProgress();
  assert.equal(p.unlockedBgCount, 2);
  assert.equal(p.bg2Unlocked, true);
  assert.equal(p.bg3Unlocked, false);
  assert.equal(p.titleBgIndex, 1);
  assert.equal(p.titleHeroSrc, '/common/ui/title-bg2.jpg');

  // Cycling in Config only cycles between unlocked BG 1 and BG 2 (never locked BG 3)
  p.openConfig();
  p.cycleTitleBg();
  assert.equal(p.titleBgIndex, 0);
  p.selectTitleBg(2);
  assert.equal(p.titleBgIndex, 0);

  // Clearing True End unlocks BG 3 and auto-switches to BG 3
  p.session.progress.true = true;
  p.session.progress.clear_true = 1;
  p.syncProgress();
  assert.equal(p.unlockedBgCount, 3);
  assert.equal(p.bg3Unlocked, true);
  assert.equal(p.titleBgIndex, 2);
  assert.equal(p.titleHeroSrc, '/common/ui/title-bg3.jpg');

  // All 3 now cycle 2 -> 0 -> 1 -> 2 and persist
  p.cycleTitleBg();
  assert.equal(p.titleBgIndex, 0);
  p.selectTitleBg(2);
  assert.equal(p.titleBgIndex, 2);
  const saved = JSON.parse(map.get('nine_kokoiro_rw5_settings_v1'));
  assert.equal(saved.titleBgIndex, 2);
  p.onDestroy();
});

test('Audio plays only in Title hub & OP, and stays silent in gameplay, reading menu, and in-game save/load', () => {
  const m = make();
  const { p, plays, timers, advance } = m;
  assert.deepEqual(plays, ['/common/title-bgm.opus']);
  // Directly entered from Title: Load Game slots, Config, Extra, Gallery, CG, Directory keep title-bgm
  p.loadGame();
  assert.equal(p.mode, 'slots');
  assert.equal(m.getActiveAudio(), '/common/title-bgm.opus');
  p.closeSlots();
  p.openConfig();
  assert.equal(m.getActiveAudio(), '/common/title-bgm.opus');
  p.toTitle();
  p.openExtra();
  assert.equal(m.getActiveAudio(), '/common/title-bgm.opus');
  p.openDirectory();
  assert.equal(m.getActiveAudio(), '/common/title-bgm.opus');
  p.openExtra();
  assert.equal(plays.length, 1, 'Staying on Title BGM across Title sub-screens must not restart audio');
  // Gallery OP MOVIE plays opening-bgm and recovers to title-bgm
  p.playExtraOpening();
  assert.equal(p.mode, 'op');
  assert.equal(plays.at(-1), '/common/opening-bgm.opus');
  advance(101000);
  assert.equal(p.mode, 'extra');
  assert.equal(p.openingSrc, '');
  advance(500);
  assert.equal(plays.at(-1), '/common/title-bgm.opus');
  // Starting game stops all music, and reading menu + in-game save/load stay silent
  p.toTitle();
  p.startNew();
  assert.equal(p.mode, 'play');
  assert.equal(m.getActiveAudio(), '');
  p.showMenu();
  assert.equal(p.mode, 'menu');
  assert.equal(m.getActiveAudio(), '', 'Reading menu must NOT play music');
  p.saveGame();
  assert.equal(p.mode, 'slots');
  assert.equal(m.getActiveAudio(), '', 'In-game save slots must NOT play music');
  p.selectSlot(0);
  assert.equal(p.mode, 'play');
  assert.equal(m.getActiveAudio(), '');
  // Returning to Title and loading a slot from Title plays in Title Load then stops on entering game
  p.toTitle();
  assert.equal(m.getActiveAudio(), '/common/title-bgm.opus');
  p.loadGame();
  assert.equal(m.getActiveAudio(), '/common/title-bgm.opus');
  p.selectSlot(0);
  assert.equal(p.mode, 'play');
  assert.equal(m.getActiveAudio(), '', 'Loading a slot from Title must stop music upon entering game');
  p.onDestroy();
  assert.equal(timers.size, 0);
});

test('Mute stops playback, unmute resumes unified title-bgm, and deferred startup waits for settings', () => {
  const { p, plays } = make();
  p.openConfig();
  p.toggleSound();
  const count = plays.length;
  p.toTitle();
  p.openDirectory();
  assert.equal(plays.length, count);
  p.openConfig();
  p.toggleSound();
  assert.equal(plays.at(-1), '/common/title-bgm.opus');
  p.onDestroy();

  for (const enabled of [false, true]) {
    const m = make({ deferSettings: true });
    assert.equal(m.plays.length, 0);
    m.p.onShow();
    assert.equal(m.plays.length, 0);
    m.replySettings(enabled);
    assert.equal(m.plays.length, enabled ? 1 : 0);
    m.p.onDestroy();
  }
});

test('30 save slots support save, load exact position, overwrite confirm, and memory cleanup', () => {
  const { p } = make();
  p.startNew();
  p.advance();
  p.advance();
  const wanted = p.session.index;
  p.saveGame();
  p.selectSlot(29);
  assert.equal(p.mode, 'play');
  p.advance();
  p.loadGame();
  assert.equal(p._slotData.length, 30);
  p.selectSlot(29);
  assert.equal(p.session.index, wanted);
  p.saveGame();
  p.selectSlot(29);
  assert.equal(p.mode, 'overwrite');
  p.confirmOverwrite();
  assert.equal(p.storageBusy, false);
  assert.equal(p._slotData.length, 0);
  p.onDestroy();
});

test('Dialogue tap advances while drag does not, previous line works, and font 24/28 typing is stable', () => {
  const { p, advance, timers } = make();
  p.startNew();
  // Finish initial typing
  p.advance();
  const before = p.session.index;
  p.dialogueTouchStart({ touches: [{ clientX: 100, clientY: 400 }] });
  p.dialogueTouchEnd();
  p.dialogueTap();
  assert.equal(p.session.index, before + 1);
  // Dragging should not advance
  p.advance(); // complete typing
  const afterTap = p.session.index;
  p.dialogueTouchStart({ touches: [{ clientX: 100, clientY: 400 }] });
  p.dialogueTouchMove({ touches: [{ clientX: 100, clientY: 320 }] });
  p.dialogueTouchEnd();
  p.dialogueTap();
  assert.equal(p.session.index, afterTap);
  // Previous line
  p.goBack();
  assert.equal(p.session.index, before);
  // Font size 24 <-> 28 toggle and Kinsoku line wrapping (never start a line with closing/pause punctuation)
  p.fullText = '「请大家冷静听从工作人员的诱导！」';
  p.displayText = p.fullText;
  p.fontSize = 24;
  p._layoutText = '';
  p.updateLines();
  assert.equal(p.dialogueLines.length, 2);
  assert.ok(!/^[，。！？、：；」』）】…—～]/.test(p.dialogueLines[1].text), 'Second line must not start with orphan punctuation: ' + p.dialogueLines[1].text);

  p.showMenu();
  p.toggleFont();
  assert.equal(p.fontSize, 28);
  p.resume();
  advance(3000);
  assert.equal(p.displayText, p.fullText);
  assert.equal(p.dialogueLines.map((x) => x.text).join(''), p.fullText.replace(/\n/g, ''));
  p.onDestroy();
  assert.equal(timers.size, 0);
});

test('Chapter directory (17 chapters) and CG gallery (22 groups / 73 variants) navigate and release RAM on toTitle', () => {
  const { p } = make();
  p.openDirectory();
  assert.equal(p.directoryRows.length, 4);
  assert.equal(p.directoryRows[0].title, '第01章');
  p.nextDirectoryPage();
  assert.equal(p.directoryRows[0].title, '第05章');
  p.pickDirectory(0);
  assert.equal(p.mode, 'play');
  assert.equal(p.session.progression, 'chapter');

  p.openExtra();
  p.openGallery();
  assert.equal(p._gallery.length, 22);
  const totalVariants = p._gallery.reduce((s, g) => s + g.variants.length, 0);
  assert.equal(totalVariants, 73);
  p.viewCg(0);
  assert.equal(p.mode, 'cg');
  const v0 = p.cgSrc;
  p.cycleCg();
  assert.notEqual(p.cgSrc, v0);

  // Returning to title frees transient caches to stay strictly under 10 MB RAM
  p.toTitle();
  assert.equal(p._gallery.length, 0);
  assert.equal(p._slotData.length, 0);
  assert.equal(p.frames.length, 0);
  assert.equal(p.portraits.length, 0);
  assert.equal(p.backgroundSrc, '');
  assert.equal(p.openingSrc, '');
  p.onDestroy();
});

test('All story chunks share unchanged art references and keep multi-portraits inside 432px watch bounds', () => {
  const storyRoot = path.join(root, 'src/common/story');
  const codecBox = {};
  vm.runInNewContext(
    fs.readFileSync(path.join(root, 'src/common/chunk-codec.js'), 'utf8').replace(/export /g, '') + ';globalThis.decodeChunk=decodeChunk;',
    codecBox,
  );
  let checkedChunks = 0;
  let sharedArtPairs = 0;
  let multiCount = 0;
  for (const dir of fs.readdirSync(storyRoot)) {
    const dp = path.join(storyRoot, dir);
    if (!fs.statSync(dp).isDirectory()) continue;
    for (const fn of fs.readdirSync(dp)) {
      if (!fn.endsWith('.txt')) continue;
      checkedChunks++;
      const raw = JSON.parse(fs.readFileSync(path.join(dp, fn), 'utf8'));
      const decoded = codecBox.decodeChunk(raw);
      for (let i = 1; i < decoded.length; i++) {
        if (decoded[i] && decoded[i - 1] && decoded[i].art && decoded[i].art === decoded[i - 1].art) {
          sharedArtPairs++;
        }
      }
      for (const fr of raw) {
        if (!fr || !Array.isArray(fr.p) || fr.p.length < 2) continue;
        multiCount++;
        for (const s of fr.p) {
          const w = s[1];
          const left = s[2];
          const center = left + w / 2;
          assert.ok(center >= 55 && center <= 377, `Portrait center out of bounds: center=${center} w=${w} left=${left}`);
        }
      }
    }
  }
  assert.ok(checkedChunks >= 88 && checkedChunks <= 92);
  assert.ok(sharedArtPairs > 1000, 'Expected delta chunks to share art references');
  assert.ok(multiCount > 100, 'Expected multi-portrait frames checked');

  // Regression check: portrait enter, re-entry (stale posName="消" with showmode=3), and clean exit
  const graphTxt = fs.readFileSync(path.join(root, 'src/common/graph.js'), 'utf8');
  const g = JSON.parse(graphTxt.slice('export const GRAPH = '.length).trim().replace(/;$/, ''));
  const readNodeFrames = (nid) => {
    const out = [];
    for (const c of (g.nodes[nid].chunks || [])) {
      out.push(...codecBox.decodeChunk(JSON.parse(fs.readFileSync(path.join(storyRoot, c.file), 'utf8'))));
    }
    return out;
  };
  const n4 = readNodeFrames('n4'); // a01_1_c: Miyako serves water (96-97) then leaves (98)
  assert.equal(n4[96].speaker, '都');
  assert.equal(n4[96].art.sprites.length, 1, 'Miyako must be visible on re-entry at a01_1_c#96');
  assert.equal(n4[97].art.sprites.length, 1, 'Miyako must remain visible at a01_1_c#97');
  assert.equal(n4[98].art.sprites.length, 0, 'Miyako must cleanly exit at a01_1_c#98');

  const n13 = readNodeFrames('n13'); // a02_1_a: Miyako waiting at school gate (23-26)
  assert.equal(n13[23].art.sprites.length, 1, 'Miyako must be visible at a02_1_a#23');
  assert.equal(n13[25].speaker, '都');
  assert.equal(n13[25].art.sprites.length, 1, 'Miyako must be visible while speaking at a02_1_a#25');

  const n29 = readNodeFrames('n29'); // a06: Yoichi talking with stale posName="消"
  assert.equal(n29[233].speaker, '与一');
  assert.ok(n29[233].art.sprites.length >= 1, 'Yoichi must be visible at a06#233');

  for (const n of Object.keys(g.nodes)) {
    for (const fr of readNodeFrames(n)) {
      if (!fr || fr.kind === 'op') continue;
      assert.equal(/[\u3000\u3100-\u312f]/.test(fr.text + fr.speaker), false, `Found space/bopomofo leak in ${n}`);
      assert.equal(/(?:用户|世界的文本|扭曲的文本|香阪|三级年生)/.test(fr.text), false, `Found patch bug in ${n}: ${fr.text}`);
      const sp = (fr.art && fr.art.sprites) || [];
      for (let i = 0; i < sp.length; i++) {
        for (let j = i + 1; j < sp.length; j++) {
          if (sp[i].src === sp[j].src) {
            const ci = sp[i].left + sp[i].width / 2;
            const cj = sp[j].left + sp[j].width / 2;
            assert.ok(Math.abs(ci - cj) >= 24, `Overlapping duplicate character sprite in ${n}: ${sp[i].src}`);
          }
        }
      }
    }
  }
});

test('exitApplication cleans timers and works even if onDestroy is not a method on this', () => {
  const m = make();
  m.p.onDestroy = undefined;
  m.p.exitApplication();
  assert.equal(m.getExited(), 1);
  assert.equal(m.timers.size, 0);
});
