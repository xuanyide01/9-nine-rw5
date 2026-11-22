// Compact story chunk decoder with shared-reference art reuse to minimize RAM & DOM diffing.
const EMPTY_SPRITES = [];

function expandSprite(s, i) {
  if (!Array.isArray(s)) {
    return Object.assign({}, s, {
      id: s.id || (s.src + (s.patch || '') + s.left + ':' + i),
      opacity: s.opacity == null ? 1 : s.opacity,
    });
  }
  const src = s[0];
  const width = s[1];
  const left = s[2];
  const opacity = s[3] == null ? 1 : s[3];
  const patch = s[4] || '';
  const height = s.length > 13 && s[13] ? s[13] : 243;
  const top = height >= 200 ? 4 : 243 - height;
  const out = {
    id: src + patch + left + ':' + i,
    src,
    width,
    height,
    left,
    top,
    opacity,
  };
  if (patch) {
    out.patch = patch;
    out.patchWidth = s[5];
    out.patchHeight = s[6];
    out.patchLeft = s[7];
    out.patchTop = s[8];
    out.patchAtlasWidth = s[9];
    out.patchAtlasHeight = s[10];
    out.patchImageLeft = s[11];
    out.patchImageTop = s[12];
  }
  return out;
}

export function decodeChunk(raw) {
  if (!Array.isArray(raw)) throw Error('剧情数据格式错误');
  const out = new Array(raw.length);
  let curBg = '';
  let curSprites = EMPTY_SPRITES;
  let curArt = { background: '', sprites: EMPTY_SPRITES };
  for (let idx = 0; idx < raw.length; idx++) {
    const f = raw[idx];
    if (!f || f.kind === 'op') {
      out[idx] = f;
      continue;
    }
    if (f.art) {
      const bg = f.art.background || '';
      const spRaw = f.art.sprites;
      const sprites = spRaw && spRaw.length ? spRaw.map(expandSprite) : EMPTY_SPRITES;
      out[idx] = {
        speaker: f.speaker || '',
        text: f.text || '',
        art: { background: bg, sprites },
      };
      curBg = bg;
      curSprites = sprites;
      curArt = out[idx].art;
      continue;
    }
    let changed = false;
    if (f.b !== undefined && f.b !== curBg) {
      curBg = f.b;
      changed = true;
    }
    if (f.p !== undefined) {
      curSprites = f.p.length ? f.p.map(expandSprite) : EMPTY_SPRITES;
      changed = true;
    }
    if (changed) {
      curArt = { background: curBg, sprites: curSprites };
    }
    out[idx] = {
      speaker: f.s || '',
      text: f.t || '',
      art: curArt,
    };
  }
  return out;
}
