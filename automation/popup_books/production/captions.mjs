// Keep the right-hand platform controls and the bottom caption/description area clear.
const left = 29, right = 402, centre = (left + right) / 2, font = 'bold 23px sans-serif';

// For a reviewed episode, measured word starts can keep a short semantic unit
// on one card. Offsets are relative to the matching spoken phrase.
function timedCues(cues, groups) {
  if (!groups) return cues;
  const matched = new Set();
  const result = cues.flatMap(([start, duration, who, text]) => {
    const pages = Object.hasOwn(groups, text) ? groups[text] : null;
    if (!pages) return [[start, duration, who, text]];
    if (pages.length === 0 || pages[0].at !== 0 || pages.map(p => p.text).join(' ') !== text) {
      throw Error('Caption groups must retain the complete phrase: ' + text);
    }
    matched.add(text);
    return pages.map((page, i) => {
      const end = pages[i + 1]?.at ?? duration;
      if (!Number.isFinite(page.at) || page.at < 0 || end <= page.at || end > duration) {
        throw Error('Invalid caption group time: ' + page.text);
      }
      return [start + page.at, end - page.at, who, page.text, true];
    });
  });
  if (matched.size !== Object.keys(groups).length) throw Error('An authored caption phrase was not found');
  return result;
}

export function prepareCaptions(g, cues, groups) {
  g.save();
  g.font = font;
  const captions = [];
  for (const [start, duration, who, text, onePage] of timedCues(cues, groups)) {
    const words = text.trim().split(/\s+/);
    const lines = [''];
    for (const word of words) {
      const last = lines.length - 1;
      const candidate = `${lines[last]} ${word}`.trim();
      if (g.measureText(word).width > right - left - 22) throw new Error(`Caption word exceeds safe width: ${word}`);
      if (lines[last] && g.measureText(candidate).width > right - left - 22) lines.push(word);
      else lines[last] = candidate;
    }
    if (onePage && lines.length > 2) throw Error("Authored caption exceeds two lines: " + text);
    const weight = words.join(' ').length + 1;
    let consumed = 0;
    for (let index = 0; index < lines.length; index += 2) {
      const page = lines.slice(index, index + 2);
      const time = start + duration * consumed / weight;
      consumed += page.join(' ').length + 1;
      captions.push({start: time, end: start + duration * consumed / weight, who, lines: page,
                     width: Math.max(...page.map(line => g.measureText(line).width)) + 22});
    }
  }
  g.restore();
  return (ctx, t) => {
    const cue = captions.find(c => t >= c.start && t < c.end);
    if (!cue) return;
    ctx.save();
    ctx.font = font;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    const h = 13 + 29 * cue.lines.length, y = 712 - h;
    ctx.fillStyle = 'rgba(16,29,32,.95)';
    ctx.beginPath();
    ctx.roundRect(centre - cue.width / 2, y, cue.width, h, 7);
    ctx.fill();
    ctx.fillStyle = cue.who ? '#fff6dd' : '#d0f6e9';
    cue.lines.forEach((line, i) => ctx.fillText(line, centre, y + 21 + 29 * i));
    ctx.restore();
  };
}
