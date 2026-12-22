// Keep the right-hand platform controls and the bottom caption/description area clear.
const left = 29, right = 402, centre = (left + right) / 2, font = 'bold 23px sans-serif';

export function prepareCaptions(g, cues) {
  g.save();
  g.font = font;
  const captions = [];
  for (const [start, duration, who, text] of cues) {
    const words = text.replace(/\bFollow What Ten Things for more things you've always wondered about\./g, "Follow What10Things for more things you've always wondered about.").trim().split(/\s+/);
    // Balance each two-line page and prefer complete clauses over isolated tails.
    const n = words.length, max = right-left-22;
    const fit = Array.from({length:n},()=>[]);
    for(let i=0;i<n;i++){
      for(let j=i+1;j<=n;j++){
        const line=words.slice(i,j).join(' '), w=g.measureText(line).width;
        if(w>max)break;
        fit[i].push({line,w,j});
      }
      if(!fit[i].length)throw new Error("Caption word exceeds safe width: "+words[i]);
    }
    const best=Array(n+1);best[n]={cost:0};
    for(let i=n-1;i>=0;i--){
      for(const first of fit[i])for(const second of [null,...(fit[first.j]||[])]){
        const j=second?.j??first.j;
        const ragged=second?Math.abs(first.w-second.w)/max:0.3;
        const boundary=/[.!?;:]$/.test(words[j-1])?0:/,$/.test(words[j-1])?3:9;
        const split=j<n&&/^(do|does|did|not|the|to|or|and|a|of|is|are|may|were|can|be|your|you|personal|what|been|why|nectar|double|there['’]s|zero|on|no|never|isn['’]t|can['’]t|don['’]t)$/i.test(words[j-1]);
        const shortTail=j===n&&i>0&&words.slice(i,j).join(' ').length<16;
        const numberBreak=j<n&&/^(hundred|thousand)$/i.test(words[j-1])&&/^and$/i.test(words[j]);
        const negationBreak=j<n&&/\bno way( to)?$/i.test(words.slice(i,j).join(' '));
        const cost=(negationBreak?100:0)+(shortTail||numberBreak?40:0)+best[j].cost+10+boundary*1.8+ragged*6+(split?60:0)+(j-i<3?60:0);
        if(!best[i]||cost<best[i].cost)best[i]={cost,j,page:second?[first.line,second.line]:[first.line]};
      }
    }
    const weight = words.join(' ').length + 1;
    let consumed = 0;
    for (let i=0;i<n;i=best[i].j) {
      const page=best[i].page;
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
