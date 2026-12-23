// The outer wire, red bed and a steel point from above.
export function illustrate({P,pp,ellipse}){
 const art=[P(ellipse(0,12,80,79),'#192b33'),P(ellipse(0,12,66,66),'#e5cda4')];
 for(let i=-1;i<=1;i++){
  const at=(r,n)=>[r*Math.sin(n*Math.PI/10),12-r*Math.cos(n*Math.PI/10)];
  const sector=(a,b)=>pp(...at(a,i-.5),...at(a,i),...at(a,i+.5),...at(b,i+.5),...at(b,i),...at(b,i-.5));
  art.push(P(sector(8,62),i?'#f3e3c1':'#182528'),P(sector(62,66),i?'#188166':'#d83c35'));
 }
 return [...art,P(pp(-44,-4,-34,-3,0,-58),'#cad6de'),P(pp(-77,31,-42,-10,-31,1,-61,43),'#cc8c35'),P(pp(-74,36,-53,46,-84,67,-104,59),'#eda82b')];
}
export function camera(){return {zoom:1.1,x:0,y:0}}
