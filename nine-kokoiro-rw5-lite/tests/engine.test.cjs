const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');

function runtime() {
  let code = fs.readFileSync(path.join(root, 'src/common/engine.js'), 'utf8').replace(/export \{[^}]+\};/, '');
  code += ';globalThis.api={create,checkpoint,restore,locate,advance,choose,skipChapter,previous,flags,matches}';
  const box = {};
  vm.runInNewContext(code, box);
  return box.api;
}

const e = runtime();
const graph = JSON.parse(fs.readFileSync(path.join(root, 'converted/graph.json'), 'utf8'));
for (const n of Object.values(graph.nodes)) {
  n.chunks = n.count ? [{ file: 'stub', count: n.count }] : [];
}

function copy(x) {
  return JSON.parse(JSON.stringify(x));
}

function fastToDecision(s) {
  let sawOp = false;
  for (let i = 0; i < 2000; i++) {
    const p = e.locate(graph, s);
    if (p.type === 'choice' || p.type === 'end') return { p, sawOp };
    if (p.type === 'op') {
      sawOp = true;
      e.advance(graph, s);
      continue;
    }
    const n = graph.nodes[s.node];
    const nextOp = (n.ops || []).find((x) => x > s.index);
    s.index = nextOp !== undefined ? nextOp : n.count;
  }
  throw Error('Traversal loop');
}

test('all 74 graph nodes, 17 chapters, nexts, and choices are valid and non-R18', () => {
  assert.equal(Object.keys(graph.nodes).length, 74);
  assert.equal(graph.chapters.length, 17);
  assert.equal(graph.endings.length, 2);
  for (const [nid, n] of Object.entries(graph.nodes)) {
    assert.ok(n.count >= 0);
    assert.ok(!String(n.label).endsWith('_1_b') || !['a13.txt', 'a14.txt', 'a17.txt'].includes(n.script), 'R18 scene leaked: ' + nid);
    for (const o of [...(n.nexts || []), ...(n.choices || [])]) {
      assert.ok(o.to === '@end' || graph.nodes[o.to], 'Invalid target: ' + o.to);
    }
  }
  for (const ch of graph.chapters) {
    assert.ok(graph.nodes[ch.node], 'Invalid chapter node: ' + ch.node);
  }
});

test('Loop 1 (loop_my=0) hits OP, forces single loop-end choice, and unlocks loop_my=1 & titleBg=1', () => {
  const s = e.create(graph);
  const { p, sawOp } = fastToDecision(s);
  assert.equal(sawOp, true, 'Loop 1 must encounter OP in a04');
  assert.equal(p.type, 'choice');
  assert.equal(p.items.length, 1);
  assert.equal(p.items[0].text, '从头来过。');
  e.choose(graph, s, 0);
  const endRes = fastToDecision(s);
  assert.equal(endRes.p.type, 'end');
  assert.equal(s.progress.loop1, true);
  assert.equal(s.progress.loop_my, 1);
  assert.equal(s.progress.titleBg, 1);
});

test('Loop 2 (loop_my=1) unlocks all 4 choices and reaches both True End and Bad Loop End', () => {
  const pending = [e.create(graph, { loop1: true, loop_my: 1 })];
  const endings = new Set();
  let truePaths = 0;
  let badPaths = 0;
  let maxChoicesOnPath = 0;
  while (pending.length) {
    const item = pending.pop();
    const s = item.state || item;
    const depth = item.depth || 0;
    const { p } = fastToDecision(s);
    if (p.type === 'end') {
      maxChoicesOnPath = Math.max(maxChoicesOnPath, depth);
      if (s.progress.true) {
        endings.add('true');
        truePaths++;
      } else {
        endings.add('loop1');
        badPaths++;
      }
      continue;
    }
    for (let i = 0; i < p.items.length; i++) {
      const next = copy(s);
      e.choose(graph, next, i);
      pending.push({ state: next, depth: depth + 1 });
    }
  }
  assert.deepEqual([...endings].sort(), ['loop1', 'true']);
  assert.equal(truePaths, 1, 'Exactly one all-Miyako path reaches True End');
  assert.equal(badPaths, 15, 'Remaining 15 choice combinations reach Loop 1 Bad End');
  assert.ok(maxChoicesOnPath >= 4);
});

test('safe skipChapter preserves choice flags, applies node effects, and stops cleanly at OP', () => {
  const s = e.create(graph, { loop1: true, loop_my: 1 });
  const trueChoices = [0, 0, 1, 0];
  let sawOp = false;
  let sawChoices = 0;
  for (let i = 0; i < 300; i++) {
    const p = e.locate(graph, s);
    if (p.type === 'end') break;
    if (p.type === 'op') {
      sawOp = true;
      e.advance(graph, s);
      continue;
    }
    if (p.type === 'choice') {
      const pick = trueChoices[sawChoices] ?? 0;
      sawChoices++;
      e.choose(graph, s, pick);
      continue;
    }
    const before = copy(s.flag);
    e.skipChapter(graph, s);
    for (const [k, v] of Object.entries(before)) {
      assert.equal(s.flag[k], v, `skipChapter must preserve existing flag ${k}`);
    }
  }
  assert.equal(sawOp, true);
  assert.equal(sawChoices, 4);
  assert.equal(s.flag.likable_my, 4);
  assert.equal(s.progress.true, true);
});

test('checkpoint, restore with migrations, and previous undo choice flags accurately', () => {
  const s = e.create(graph, { loop1: true, loop_my: 1 });
  const { p } = fastToDecision(s);
  assert.equal(p.type, 'choice');
  const before = e.checkpoint(s);
  e.choose(graph, s, 0);
  assert.equal(s.flag.likable_my, 1);
  const cp = e.checkpoint(s);
  const restored = e.restore(graph, cp);
  assert.deepEqual(copy(restored.flag), copy(s.flag));

  // Verify migration mapping works when an old node ID is remapped
  const migGraph = Object.assign({}, graph, { migrations: { legacy_n0: graph.start } });
  const migrated = e.restore(migGraph, Object.assign({}, before, { node: 'legacy_n0', index: 0 }));
  assert.equal(migrated.node, graph.start);

  e.previous(graph, s);
  assert.deepEqual(copy(s.flag), copy(before.flag));
  assert.equal(e.locate(graph, s).type, 'choice');
});

test('chapter preview mode never pollutes persistent progress', () => {
  const s = e.create(graph);
  s.progression = 'chapter';
  const lastNode = Object.entries(graph.nodes).find(([, n]) => (n.complete || []).includes('true'))[0];
  s.node = lastNode;
  s.index = graph.nodes[lastNode].count;
  e.locate(graph, s);
  assert.equal(s.progress.true, undefined);
  assert.equal(s.progress.clear_true, undefined);
  assert.equal(s.progress.titleBg, undefined);
});
