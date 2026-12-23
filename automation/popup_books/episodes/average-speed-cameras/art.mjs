export function illustrate({P,pp,ellipse}){
 const h='#16313b',m='#efa834'
 const box=(x,y,w,b,c)=>P(pp(x,y,x+w,y,x+w,y+b,x,y+b),c)
 return [box(-78,-63,10,126,h),box(-78,-62,126,10,h),box(6,-76,60,47,m),P(ellipse(35,-53,17,17),h),P(ellipse(35,-53,8,8),'#b8e8dc'),P(pp(-47,19,-34,-15,22,-15,41,19),'#0c9089'),P(pp(-38,17,-27,-6,16,-6,28,17),h),box(-47,50,19,25,h),box(22,50,19,25,h),box(-57,16,108,43,'#18b6a9'),box(-49,27,20,13,'#e5533c'),box(24,27,20,13,'#e5533c'),box(-21,31,36,14,m)]
}
export function camera(){return {zoom:1.05,x:0,y:0}}
