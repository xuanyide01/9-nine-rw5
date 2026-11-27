const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const ep = JSON.parse(fs.readFileSync(path.join(root, 'episode.json'), 'utf8'));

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
  for (let i = 0; i < 4000; i++) {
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
  throw Error('Traversal loop at ' + s.node + ':' + s.index);
}

test('all graph nodes, chapters, nexts, and choices are valid and non-R18', () => {
  assert.ok(Object.keys(graph.nodes).length > 30);
  assert.equal(graph.chapters.length, ep.chapters.length);
  assert.equal(graph.endings.length, 2);
  for (const [nid, n] of Object.entries(graph.nodes)) {
    assert.ok(n.count >= 0);
    assert.equal(/replay_h|hscene/i.test(String(n.label)), false, 'R18 scene leaked: ' + nid);
    for (const o of [...(n.nexts || []), ...(n.choices || [])]) {
      assert.ok(o.to === '@end' || graph.nodes[o.to], 'Invalid target: ' + o.to);
    }
  }
  for (const ch of graph.chapters) {
    assert.ok(graph.nodes[ch.node], 'Invalid chapter node: ' + ch.node);
  }
});

test('full route traversal hits OP, resolves all choices (including multi-branch puzzles), and reaches both loopVar and True End', () => {
  const visitedStates = new Set();
  const queue = [e.create(graph)];
  let sawOp = false;
  let sawLoopUnlock = false;
  let sawTrueEnd = false;
  let maxChoices = 0;

  while (queue.length && (!sawTrueEnd || !sawOp || !sawLoopUnlock) && visitedStates.size < 4096) {
    const s = queue.shift();
    const res = fastToDecision(s);
    if (res.sawOp) sawOp = true;
    if (s.progress[ep.loopVar] === 1 || s.progress.loop1) sawLoopUnlock = true;
    if (res.p.type === 'end') {
      if (s.progress.true) {
        sawTrueEnd = true;
        assert.equal(s.progress[ep.cfVar], 1);
        if (ep.key !== 'newep') {
          assert.equal(s.progress.titleBg, 2);
        }
      }
      continue;
    }
    const items = res.p.items;
    maxChoices = Math.max(maxChoices, items.length);
    for (let i = 0; i < items.length; i++) {
      const next = copy(s);
      e.choose(graph, next, i);
      const sig = `${next.node}:${next.index}:${JSON.stringify(next.flag)}:${next.progress[ep.loopVar] || 0}`;
      if (!visitedStates.has(sig)) {
        visitedStates.add(sig);
        queue.push(next);
      }
    }
  }

  assert.equal(sawOp, true, 'Must encounter episode OP');
  assert.equal(sawLoopUnlock, true, `Must unlock ${ep.loopVar}`);
  assert.equal(sawTrueEnd, true, `Must reach True End (${ep.cfVar})`);
  assert.ok(maxChoices >= 1);

  if (ep.key === 'ep4' || ep.key === 'newep') {
    assert.equal(e.matches(['all', ['x', '==', 1], ['y', '==', 1]], { flag: { x: 1, y: 1 } }), true);
    assert.equal(e.matches(['all', ['x', '==', 1], ['y', '==', 1]], { flag: { x: 1, y: 0 } }), false);
    assert.equal(e.matches(['any', ['x', '==', 1], ['y', '==', 1]], { flag: { x: 0, y: 1 } }), true);
    assert.equal(e.matches(['any', ['x', '==', 1], ['y', '==', 1]], { flag: { x: 0, y: 0 } }), false);
  }
});

test('safe skipChapter preserves choice flags and stops cleanly at OP', () => {
  const s = e.create(graph);
  let sawOp = false;
  let sawChoices = 0;
  for (let i = 0; i < 1200; i++) {
    const p = e.locate(graph, s);
    if (p.type === 'end') break;
    if (p.type === 'op') {
      sawOp = true;
      e.advance(graph, s);
      continue;
    }
    if (p.type === 'choice') {
      sawChoices++;
      const idx = p.items.findIndex((x) => x.text === '不接受她。');
      e.choose(graph, s, idx >= 0 ? idx : 0);
      continue;
    }
    const before = copy(s.flag);
    e.skipChapter(graph, s);
    for (const [k, v] of Object.entries(before)) {
      if (s.flag[k] === undefined) throw Error(`skipChapter erased flag ${k}`);
    }
  }
  assert.equal(sawOp, true);
  assert.ok(sawChoices >= 1);
  assert.equal(s.progress.true, true);
  assert.equal(s.progress[ep.cfVar], 1);
});

test('checkpoint, restore with migrations, and previous undo choice flags accurately', () => {
  const s = e.create(graph);
  const { p } = fastToDecision(s);
  assert.equal(p.type, 'choice');
  const before = e.checkpoint(s);
  e.choose(graph, s, 0);
  const cp = e.checkpoint(s);
  const restored = e.restore(graph, cp);
  assert.deepEqual(copy(restored.flag), copy(s.flag));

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
  assert.equal(s.progress[ep.cfVar], undefined);
  assert.equal(s.progress.clear_true, undefined);
  assert.equal(s.progress.titleBg, undefined);
});
