const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const ep = JSON.parse(fs.readFileSync(path.join(root, 'episode.json'), 'utf8'));
const tl = JSON.parse(fs.readFileSync(path.join(root, 'converted/opening/timeline.json'), 'utf8'));
const galleryJson = JSON.parse(fs.readFileSync(path.join(root, 'converted/gallery.json'), 'utf8'));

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

test('Title hub shows 7-CG unlock progression matching original default.tjs', () => {
  const { p, map } = make();
  assert.equal(p.mode, 'title');
  assert.equal(p.titleBgIndex, 0);
  assert.equal(p.unlockedBgCount, 1);
  assert.equal(p.bg2Unlocked, false);
  assert.equal(p.bg3Unlocked, false);
  assert.equal(p.titleHeroSrc, '/common/ui/title-bg1.jpg');

  p.selectTitleBg(1);
  p.selectTitleBg(2);
  assert.equal(p.titleBgIndex, 0);
  p.openConfig();
  assert.equal(p.titleBgLabel.includes('水面教室') && p.titleBgLabel.includes('1/7'), true);
  p.cycleTitleBg();
  assert.equal(p.titleBgIndex, 0);

  p.toTitle();
  p.session.progress.true = true;
  p.session.progress[ep.cfVar] = 1;
  p.session.progress.clear_true = 1;
  p.syncProgress();
  assert.equal(p.unlockedBgCount, 2);
  assert.equal(p.bg2Unlocked, true);
  assert.equal(p.bg3Unlocked, false);
  assert.equal(p.titleBgIndex, 1);
  assert.equal(p.titleHeroSrc, '/common/ui/title-bg2.jpg');

  p.selectTitleBg(2);
  assert.equal(p.titleBgIndex, 1);
  p.openConfig();
  assert.equal(p.titleBgLabel.includes('樱舞') && p.titleBgLabel.includes('2/7'), true);
  p.cycleTitleBg();
  assert.equal(p.titleBgIndex, 0);

  p.session.progress.omk = true;
  p.session.progress.cf_omk = 1;
  p.session.progress.clear_omk = 1;
  p.syncProgress();
  assert.equal(p.unlockedBgCount, 7);
  assert.equal(p.bg3Unlocked, true);
  assert.equal(p.titleBgIndex, 2);
  assert.equal(p.titleHeroSrc, '/common/ui/title-bg3.jpg');

  p.selectTitleBg(6);
  assert.equal(p.titleBgIndex, 6);
  assert.equal(p.titleHeroSrc, '/common/ui/title-bg7.jpg');
  p.cycleTitleBg();
  assert.equal(p.titleBgIndex, 0);
  const saved = JSON.parse(map.get(ep.prefix + 'settings_v1'));
  assert.equal(saved.titleBgIndex, 0);
  p.onDestroy();
});

test('Audio plays only in Title hub & OP, and stays silent in gameplay, reading menu, and in-game save/load', () => {
  const m = make();
  const { p, plays, timers, advance } = m;
  assert.deepEqual(plays, ['/common/title-bgm.opus']);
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

  p.playExtraOpening();
  assert.equal(p.mode, 'op');
  assert.equal(plays.at(-1), '/common/opening-bgm.opus');
  advance((tl.durationMs || 100000) + 1500);
  assert.equal(p.mode, 'extra');
  assert.equal(p.openingSrc, '');
  advance(500);
  assert.equal(plays.at(-1), '/common/title-bgm.opus');

  p.toTitle();
  p.startNew();
  assert.equal(p.mode, 'play');
  assert.equal(m.getActiveAudio(), '');
  p.showMenu();
  assert.equal(p.mode, 'menu');
  assert.equal(m.getActiveAudio(), '');
  p.saveGame();
  assert.equal(p.mode, 'slots');
  assert.equal(m.getActiveAudio(), '');
  p.selectSlot(0);
  assert.equal(p.mode, 'play');
  assert.equal(m.getActiveAudio(), '');

  p.toTitle();
  assert.equal(m.getActiveAudio(), '/common/title-bgm.opus');
  p.loadGame();
  assert.equal(m.getActiveAudio(), '/common/title-bgm.opus');
  p.selectSlot(0);
  assert.equal(p.mode, 'play');
  assert.equal(m.getActiveAudio(), '');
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
  assert.notEqual(p.session.index, wanted);
  p.toTitle();
  p.loadGame();
  p.selectSlot(29);
  assert.equal(p.session.index, wanted);
  p.saveGame();
  p.selectSlot(29);
  assert.equal(p.mode, 'overwrite');
  p.cancelOverwrite();
  assert.equal(p.mode, 'slots');
  p.selectSlot(29);
  assert.equal(p.mode, 'overwrite');
  p.confirmOverwrite();
  assert.equal(p.storageBusy, false);
  assert.equal(p._slotData.length, 0);
  p.onDestroy();
});

test('Kinsoku wrapping avoids orphan leading punctuation and trailing opening quotes', () => {
  const { p } = make();
  p.startNew();
  p.fullText = '一二三四五六七八九十十一十二十三，十四十五';
  p.displayText = p.fullText;
  p._layoutText = '';
  p.updateLines();
  const lines1 = p.dialogueLines.map((r) => r.text);
  assert.ok(lines1.length >= 2);
  for (const ln of lines1.slice(1)) {
    assert.equal(/^[，。、！？：；」』”）》】]/.test(ln), false, `Orphan leading punct in line: ${ln}`);
  }
  p.fullText = '一二三四五六七八九十十一十二十三「对话开始」';
  p.displayText = p.fullText;
  p._layoutText = '';
  p.updateLines();
  const lines2 = p.dialogueLines.map((r) => r.text);
  for (let i = 0; i < lines2.length - 1; i++) {
    assert.equal(/[「『“（《【]$/.test(lines2[i]), false, `Trailing open quote in line: ${lines2[i]}`);
  }
  p.onDestroy();
});

test('Gallery contains episode CGs, Chapters, and OP MOVIE, and returns to Title cleanly freeing memory', () => {
  const { p } = make();
  p.openExtra();
  assert.equal(p.mode, 'extra');
  assert.equal(p.galleryBtnLabel, 'CG 鉴赏 (' + galleryJson.length + ' 组)');
  assert.equal(p.directoryBtnLabel, '章节目录 (' + ep.chapters.length + ' 章)');
  p.openDirectory();
  assert.equal(p.mode, 'directory');
  assert.equal(p.directoryRows.length, Math.min(4, ep.chapters.length));
  assert.ok(p.directoryPageLabel.startsWith(ep.chapters.length + ' 章'));
  p.openExtra();
  assert.equal(p.mode, 'extra');
  p.openGallery();
  assert.equal(p.mode, 'gallery');
  assert.equal(p._gallery.length, galleryJson.length);
  const expectedVariants = galleryJson.reduce((s, g) => s + g.variants.length, 0);
  const totalVariants = p._gallery.reduce((s, g) => s + g.variants.length, 0);
  assert.equal(totalVariants, expectedVariants);
  p.viewCg(0);
  assert.equal(p.mode, 'cg');
  const v0 = p.cgSrc;
  p.cycleCg();
  if (p._gallery[0].variants.length > 1) {
    assert.notEqual(p.cgSrc, v0);
  }

  p.toTitle();
  assert.equal(p._gallery.length, 0);
  assert.equal(p._slotData.length, 0);
  assert.equal(p.frames.length, 0);
  assert.equal(p.portraits.length, 0);
  assert.equal(p.backgroundSrc, '');
  assert.equal(p.openingSrc, '');
  p.onDestroy();
});

test('All story chunks share unchanged art references, keep multi-portraits valid, and contain zero patch leaks', () => {
  const storyRoot = path.join(root, 'src/common/story');
  const codecBox = {};
  vm.runInNewContext(
    fs.readFileSync(path.join(root, 'src/common/chunk-codec.js'), 'utf8').replace(/export /g, '') + ';globalThis.decodeChunk=decodeChunk;',
    codecBox,
  );
  let checkedChunks = 0;
  let sharedArtPairs = 0;
  let multiCount = 0;
  let portraitTransitions = 0;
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
        if (decoded[i] && decoded[i - 1] && decoded[i].art && decoded[i - 1].art && decoded[i].art.sprites.length !== decoded[i - 1].art.sprites.length) {
          portraitTransitions++;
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
  assert.ok(checkedChunks >= 50);
  assert.ok(sharedArtPairs > 1000, 'Expected delta chunks to share art references');
  assert.ok(multiCount > 50, 'Expected multi-portrait frames checked');
  assert.ok(portraitTransitions > 50, 'Expected portrait enter/exit transitions');

  const graphTxt = fs.readFileSync(path.join(root, 'src/common/graph.js'), 'utf8');
  const g = JSON.parse(graphTxt.slice('export const GRAPH = '.length).trim().replace(/;$/, ''));
  const readNodeFrames = (nid) => {
    const out = [];
    for (const c of (g.nodes[nid].chunks || [])) {
      out.push(...codecBox.decodeChunk(JSON.parse(fs.readFileSync(path.join(storyRoot, c.file), 'utf8'))));
    }
    return out;
  };
  for (const n of Object.keys(g.nodes)) {
    for (const fr of readNodeFrames(n)) {
      if (!fr || fr.kind === 'op') continue;
      assert.equal(/[\u3000\u3100-\u312f]/.test(fr.text + fr.speaker), false, `Found space/bopomofo leak in ${n}`);
      assert.equal(/\$f\.|\$sf\.|\[[^\]]+\]/.test(fr.text + fr.speaker), false, `Found variable/tag leak in ${n}: ${fr.text}`);
      assert.equal(/(?:用户|世界的文本|扭曲的文本|香阪|三级年生|CN河本)/.test(fr.text + fr.speaker), false, `Found patch bug in ${n}: ${fr.text}`);
      const sp = (fr.art && fr.art.sprites) || [];
      for (let i = 0; i < sp.length; i++) {
        for (let j = i + 1; j < sp.length; j++) {
          const bi = sp[i].src.replace(/_\d+\.png$/, '');
          const bj = sp[j].src.replace(/_\d+\.png$/, '');
          if (bi === bj) {
            const ci = sp[i].left + sp[i].width / 2;
            const cj = sp[j].left + sp[j].width / 2;
            assert.ok(Math.abs(ci - cj) >= 24, `Overlapping duplicate sprite in ${n}: ${sp[i].src}`);
          }
        }
      }
      if (ep.key === 'ep2' && fr.text && fr.text.includes('知道是知道……但是。')) {
        assert.equal(sp.length, 1, 'Ep2 b18_2a must not overlay cutin Sora on top of main Sora');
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
