// Bounded 9-nine- reader state machine (XRated=false): persistent progression, branch conditions, stable node IDs.
const PERSISTENT_KEYS = {
  loop1: true,
  clear_true: true,
  titleBg: true,
  loop_my: true,
  loop_sr: true,
  cf_sr: true,
  loop_hk: true,
  cf_hk: true,
  loop_na: true,
  cf_na: true,
  after_any: true,
  clear: true,
  cf_omk: true,
  clear_omk: true,
  omk: true,
  E08_count: true,
};

function copyState(s) {
  const out = {
    format: s.format,
    node: s.node,
    index: s.index,
    flag: Object.assign({}, s.flag),
    progress: Object.assign({}, s.progress),
  };
  if (s.progression !== undefined) out.progression = s.progression;
  if (s.preview !== undefined) out.preview = s.preview;
  return out;
}

function create(graph, progress) {
  return {
    format: 1,
    node: graph.start,
    index: 0,
    flag: {},
    progress: Object.assign({}, progress || {}),
    history: [],
  };
}

function checkpoint(state) {
  return copyState(state);
}

function restore(graph, saved) {
  if (!saved || saved.format !== 1 || !saved.flag || typeof saved.flag !== 'object') {
    throw Error('存档数据不匹配');
  }
  let node = saved.node;
  if (!graph.nodes[node] && graph.migrations && graph.migrations[node]) {
    node = graph.migrations[node];
  }
  if (!graph.nodes[node] || !Number.isInteger(saved.index) || saved.index < 0 || saved.index > graph.nodes[node].count) {
    throw Error('存档数据不匹配');
  }
  const out = copyState(saved);
  out.node = node;
  out.history = [];
  return out;
}

function remember(state) {
  state.history.push(checkpoint(state));
  if (state.history.length > 24) state.history.shift();
}

function applyEffects(state, effects) {
  if (!effects || !effects.length) return;
  for (let i = 0; i < effects.length; i++) {
    const ef = effects[i];
    if (!Array.isArray(ef) || ef.length < 3) continue;
    const key = ef[0];
    const op = ef[1];
    const val = ef[2];
    if (PERSISTENT_KEYS[key]) {
      if (state.progression === 'chapter') continue;
      if (op === '=') state.progress[key] = val;
      else if (op === '+') state.progress[key] = (state.progress[key] || 0) + val;
    } else {
      if (op === '=') state.flag[key] = val;
      else if (op === '+') state.flag[key] = (state.flag[key] || 0) + val;
    }
  }
}

function flags(state) {
  const out = Object.assign({}, state.flag);
  out.loop1 = state.progress && state.progress.loop1 ? 1 : 0;
  return out;
}

function matches(when, state) {
  if (!when) return true;
  if (when[0] === 'all') {
    for (let i = 1; i < when.length; i++) {
      if (!matches(when[i], state)) return false;
    }
    return true;
  }
  if (when[0] === 'any') {
    for (let i = 1; i < when.length; i++) {
      if (matches(when[i], state)) return true;
    }
    return false;
  }
  const f = flags(state);
  const key = when[0];
  const op = when[1];
  const target = when[2];
  const cur = Number(f[key] || 0);
  if (op === '==') return cur === target;
  if (op === '!=') return cur !== target;
  if (op === '<') return cur < target;
  if (op === '<=') return cur <= target;
  if (op === '>') return cur > target;
  if (op === '>=') return cur >= target;
  throw Error('未知分支条件: ' + op);
}

function visibleChoices(items, state) {
  const filtered = [];
  for (let i = 0; i < items.length; i++) {
    if (matches(items[i].when, state)) filtered.push(items[i]);
  }
  return filtered.length ? filtered : items;
}

function locate(graph, state) {
  for (let steps = 0; steps < 500; steps++) {
    if (state.node === '@end') return { type: 'end' };
    const n = graph.nodes[state.node];
    if (!n) throw Error('剧情连接缺失: ' + state.node);
    if (state.index < n.count) {
      if (n.ops && n.ops.indexOf(state.index) >= 0) return { type: 'op' };
      let offset = state.index;
      const chunks = n.chunks || [];
      for (let i = 0; i < chunks.length; i++) {
        const c = chunks[i];
        if (offset < c.count) {
          return { type: 'text', file: c.file, index: offset, title: n.title, chapter: n.chapter };
        }
        offset -= c.count;
      }
      throw Error('剧情块下标错误');
    }
    if (n.effects && n.effects.length) {
      applyEffects(state, n.effects);
    }
    if (state.progression !== 'chapter' && n.complete && n.complete.length) {
      for (let i = 0; i < n.complete.length; i++) {
        const endId = n.complete[i];
        state.progress[endId] = true;
        if (endId === 'loop1') state.progress.loop1 = true;
        if (endId === 'true') {
          state.progress.clear_true = 1;
          state.progress.clear = 1;
        }
        if (endId === 'omk') {
          state.progress.omk = true;
          state.progress.cf_omk = 1;
          state.progress.clear_omk = 1;
        }
      }
    }
    if (n.choices && n.choices.length) return { type: 'choice', items: visibleChoices(n.choices, state) };
    const next = (n.nexts || []).find((x) => matches(x.when, state));
    if (!next) throw Error('剧情意外中断: ' + state.node);
    state.node = next.to;
    state.index = 0;
  }
  throw Error('剧情连接超出范围');
}

function advance(graph, state) {
  const p = locate(graph, state);
  if (p.type !== 'text' && p.type !== 'op') return p;
  remember(state);
  state.index++;
  return locate(graph, state);
}

function choose(graph, state, index) {
  const p = locate(graph, state);
  if (p.type !== 'choice') throw Error('当前位置没有选项');
  const o = p.items[index];
  if (!o) throw Error('选项不存在');
  remember(state);
  applyEffects(state, o.effects);
  state.node = o.to;
  state.index = 0;
  return locate(graph, state);
}

function skipChapter(graph, state) {
  const initial = locate(graph, state);
  if (initial.type !== 'text') return initial;
  remember(state);
  for (let steps = 0; steps < 500; steps++) {
    const n = graph.nodes[state.node];
    const stop = (n.ops || []).find((x) => x > state.index);
    state.index = stop === undefined ? n.count : stop;
    const p = locate(graph, state);
    if (p.type !== 'text' || p.chapter !== initial.chapter) return p;
  }
  throw Error('章节跳转超出范围');
}

function previous(graph, state) {
  if (!state.history.length) return locate(graph, state);
  const h = state.history;
  const s = h.pop();
  Object.assign(state, s, { history: h });
  return locate(graph, state);
}

export { create, checkpoint, restore, locate, advance, choose, skipChapter, previous, flags, matches };
