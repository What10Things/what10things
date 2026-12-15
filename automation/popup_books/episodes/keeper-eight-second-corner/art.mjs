// Cover worker loads this file independently of the film renderer.
export function illustrate(api) {
  const {P,L,pp,ellipse}=api;
  const mark=[P(pp(-104,-75,104,-75,104,75,-104,75),'#244f43'),
    L(pp(-89,56,-89,-49,89,-49,89,56),5,'#ffefc8'),
    P(ellipse(-15,0,29,29),'#fff4d9'),P(pp(-29,-7,-14,-15,0,-6,-6,10,-22,11),'#273242'),
    L(pp(51,44,51,-28),3,'#f5dab4'),P(pp(51,-29,82,-22,51,-9),'#f1a142')];
  api.obj(0,0,7,-1,.86,mark); return mark;
}
export function camera(){return {zoom:1.1,x:0,y:-18};}
