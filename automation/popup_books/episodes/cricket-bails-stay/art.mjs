export function illustrate({P,pp,ellipse}){
const m=[],A=(s,c)=>m.push(P(s,c)),R=(x1,y1,x2,y2)=>pp(x1,y1,x2,y1,x2,y2,x1,y2);
A(ellipse(-48,66,30,6),'#d8d0bb');A(ellipse(38,64,34,5),'#cfc6ad');
for(const x of [-66,-48,-30]){A(R(x-8,-64,x+8,64),'#5c4a2d');A(ellipse(x,-64,8,3.5),'#5c4a2d');A(R(x-6,-62,x+6,62),'#d9c79f');A(R(x+1,-62,x+6,62),'#b8a47c');A(R(x-5,-62,x-2,62),'#efe2c2');A(ellipse(x,-62,6,2.6),'#efe2c2')}
const bail=(x1,x2,f,l)=>{A(R(x1,-73,x2,-62),l);A(ellipse(x1,-67.5,3.2,5.5),l);A(ellipse(x2,-67.5,3.2,5.5),l);A(R(x1,-71.5,x2,-63.5),f);A(ellipse(x1,-67.5,1.8,4),f);A(ellipse(x2,-67.5,1.8,4),f)};
bail(-66,-47,'#efe6cf','#6b5a3a');bail(-49,-30,'#e0961c','#7a4505');
A(ellipse(38,30,33.5,33.5),'#7a1216');A(ellipse(38,30,31.5,31.5),'#c0272d');A(ellipse(29,19,9,12),'#d94a4f');
const X=k=>38+12*Math.sin(k*.5),Y=k=>30+k*4.6;
for(let k=-6;k<6;k++)A(pp(X(k)-2.5,Y(k),X(k)+2.5,Y(k),X(k+1)+2.5,Y(k+1),X(k+1)-2.5,Y(k+1)),'#8f1a20');
for(let k=-6;k<=6;k++)A(R(X(k)-6,Y(k)-.8,X(k)+6,Y(k)+.8),'#f2e8d0');
return m}
