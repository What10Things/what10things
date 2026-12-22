// Original portrait cover. A gold flight and the boundary between one and two.
export function illustrate({P,pp,ellipse}){
 return [P(ellipse(-9,16,79,78),'#213e47'),P(ellipse(-9,16,68,67),'#f6e8c1'),
 P(pp(-7,16,-21,-49,0,-50),'#232c31'),P(pp(-7,16,0,-50,22,-44),'#f9e8bc'),
 P(pp(-7,16,22,-44,39,-33),'#293a40'),
 P(pp(-21,-50,0,-51,-1,-41,-19,-40),'#bf3926'),
 P(pp(0,-51,23,-45,18,-35,-1,-41),'#158268'),
 P(pp(23,-45,39,-34,31,-26,18,-35),'#c54b38'),
 P(pp(8,-44,9,-8,20,-14),'#9aabb2'),
 P(pp(9,-8,21,-14,46,34,31,41),'#f5ad2a'),
 P(pp(34,39,41,33,55,58,49,63),'#77878b'),
 P(pp(47,56,49,27,74,45,76,77,45,86,25,58),'#ffbc3b'),
 P(pp(46,53,54,56,76,77),'#dc7023')]}
export function camera(){return {zoom:1.22,x:0,y:0}}
