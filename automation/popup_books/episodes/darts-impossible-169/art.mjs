// Native cover geometry, with the same 20-up orientation as the portrait stage.
export function illustrate(api) {
  const {P,ellipse,pp}=api, marks=[P(ellipse(0,0,94,94),'#081d36')];
  const point=(r,a)=>[r*Math.sin(a),-r*Math.cos(a)];
  for(let i=0;i<20;i++){
    const centre=i*Math.PI/10, step=Math.PI/20;
    const section=(lo,hi,colour)=>{
      const angles=[-1,-.5,0,.5,1].map(t=>centre+t*step);
      const path=[...angles.map(a=>point(hi,a)),...angles.reverse().map(a=>point(lo,a))];
      marks.push(P(pp(...path.flat()),colour));
    };
    section(8.2,88,i%2?'#f4e3bc':'#153654');
    for(const [lo,hi] of [[83.9,88],[51.2,55.4]])section(lo,hi,i%2?'#209a83':'#d84d42');
  }
  marks.push(P(ellipse(0,0,8.2,8.2),'#209a83'),P(ellipse(0,0,3.3,3.3),'#d84d42'),
    P(ellipse(3.3,-53.2,1.7,1.7),'#ffd66e'),P(ellipse(-3.1,-52.3,1.7,1.7),'#ffd66e'));
  api.obj(0,0,7,-1,.88,marks);
  return marks;
}
export function camera(){return {zoom:1,x:0,y:0}}
