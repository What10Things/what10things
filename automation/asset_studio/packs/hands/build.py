"""Original paper-cut editorial illustrations of hands interacting with physical objects."""
from html import escape
from math import cos, sin, pi

INK = '#243d3d'
TEAL = '#28565a'
MINT = '#85a79a'
CREAM = '#f6e9cc'
OCHRE = '#d6a457'
CORAL = '#cf7056'
STEEL = '#718e8b'
SKIN = 'url(#skin)'
LIGHT = '#efbf96'
MID = '#c88265'
JOINT = '#9b6856'
SHADOW = '#a66852'
EDGE = '#513d35'


def path(d, fill='none', stroke=INK, w=2.5, extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def rect(x, y, width, height, fill, stroke=INK, w=2.5, r=0):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'


def circle(x, y, radius, fill, stroke=INK, w=2.4):
    return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'


def ellipse(x, y, rx, ry, fill, stroke=INK, w=2.4):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'


def line(d, colour=INK, w=2.5):
    return path(d, 'none', colour, w)


def group(content, x=0, y=0, scale=1, rotate=0, flip=False):
    return f'<g transform="translate({x:g} {y:g}) rotate({rotate:g}) scale({-scale if flip else scale:g} {scale:g})">{content}</g>'


def paper(d, fill, stroke=INK, w=2.3):
    return path(d, fill, stroke, w) + path(d, 'url(#fibre)', 'none', 0)


def palm(d):
    return paper(d, SKIN, EDGE, 2.8)


def nail(d):
    return path(d, '#edc4aa', '#ab7866', 1.5)


def print_dots(x, y, n, step, radius=1.3):
    return ''.join(circle(x+i*step, y, radius, INK, 'none', 0) for i in range(n))


def txt(x, y, text, size=14, fill=INK, anchor='start'):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-family="DejaVu Sans,sans-serif" font-weight="bold" font-size="{size}" text-anchor="{anchor}">{escape(text)}</text>'


def cuff(d, seam, accent=TEAL):
    return paper(d, accent) + line(seam, '#b0c1a6', 2)


# The finger joints and tips are individual contours; overlaps establish which hand surface is nearest.
# All local contact points are at the origin. The arm runs towards positive X.
def index_hand():
    outline = ('M 324 38 L 261 38 C 249 37 237 22 222 12 C 208 3 195 -3 174 -10 '
               'C 149 -19 123 -28 101 -28 C 85 -28 76 -22 58 -20 L 17 -15 '
               'C 3 -14 -5 -8 -4 0 C -3 9 7 14 23 13 L 80 10 Q 99 11 111 15 '
               'C 107 20 101 27 105 36 Q 107 45 119 47 Q 116 60 129 67 '
               'Q 131 80 146 82 Q 155 94 174 92 L 200 88 Q 224 91 243 101 '
               'L 309 134 Z')
    return (palm(outline) + path('M 112 14 Q 138 20 158 31 L 186 48 C 173 50 164 46 153 42 Q 127 35 113 34 Z', '#d49672', 'none', 0)
            + line('M 121 46 Q 130 47 146 52 L 162 56 M 131 66 Q 145 61 163 65 M 147 82 Q 158 74 177 76', JOINT, 2)
            + line('M 71 -13 Q 75 -5 72 1 M 77 -14 Q 80 -8 78 -4 M 148 -12 Q 153 -5 152 1 M 215 55 Q 223 63 235 65', JOINT, 1.7)
            + nail('M 2 -5 Q 6 -10 20 -11 L 29 -11 Q 32 -8 29 -2 Q 19 1 7 1 Q 2 1 2 -5 Z')
            + cuff('M 256 29 L 329 42 L 324 143 L 235 110 Z','M 252 100 L 269 40 M 258 107 L 275 40'))


def pinch_back():
    outline = ('M 310 56 L 251 50 C 225 47 204 20 183 0 C 166 -20 154 -38 135 -48 '
               'C 112 -60 77 -72 58 -62 C 46 -55 33 -44 29 -37 L 3 -21 '
               'Q -9 -15 -8 -7 Q -8 4 5 6 Q 16 9 30 1 L 58 -14 Q 73 -24 83 -28 '
               'Q 105 -17 120 -2 L 97 21 C 83 26 78 38 85 49 Q 89 57 101 58 '
               'Q 100 73 115 78 Q 122 92 138 92 Q 150 106 173 105 Q 194 100 210 100 '
               'Q 238 108 265 124 L 300 142 Z')
    return (palm(outline) + path('M 83 -28 Q 109 -17 128 4 L 147 24 L 136 33 L 112 7 Z', '#d4906c','none',0)
            + line('M 30 -38 Q 40 -36 43 -30 M 50 -48 Q 57 -42 58 -37 M 91 -53 Q 99 -52 103 -48', JOINT,1.5)
            + line('M 99 57 Q 114 52 128 48 M 113 77 Q 126 69 140 66 M 140 92 Q 153 81 168 79',JOINT,2)
            + cuff('M 249 39 L 330 57 L 313 152 L 228 114 Z','M 244 107 L 261 53 M 250 112 L 267 56'))


def pinch_front():
    return (palm('M 166 61 C 154 45 131 33 110 31 Q 90 29 76 29 L 39 20 Q 26 13 14 6 C 4 0 -5 2 -8 10 C -13 23 1 34 14 41 L 60 68 C 74 78 88 83 111 86 Q 132 86 149 93')
            + nail('M -4 11 Q 0 7 6 10 L 20 19 Q 22 23 17 27 Q 11 29 4 23 Q -5 18 -4 11 Z')
            + line('M 55 47 Q 59 41 66 39 M 61 51 Q 63 47 68 45', JOINT,1.7))


def pinch(x, y, obj, sc=1, angle=0, flip=False):
    return group(pinch_back(),x,y,sc,angle,flip)+obj+group(pinch_front(),x,y,sc,angle,flip)


def grip_back():
    return (palm('M 242 106 L 158 62 C 136 36 133 16 118 -9 Q 110 -24 96 -35 '
                 'Q 73 -53 51 -57 L 13 -64 Q -3 -67 -13 -57 Q -20 -51 -20 -40 '
                 'Q -28 -34 -27 -20 L -23 24 Q -18 55 7 78 Q 32 102 63 112 '
                 'Q 98 121 123 146 L 176 192 Z')
            + line('M 67 -41 Q 91 -33 101 -19 M 93 88 Q 102 92 111 102',JOINT,2)
            + cuff('M 153 52 L 248 102 L 182 204 L 116 147 Z','M 130 146 L 165 69 M 136 149 L 171 73'))


def grip_front():
    s=''
    for i,(x,y,length) in enumerate([(-23,-49,57),(-27,-22,57),(-24,5,52),(-16,31,42)]):
        s+=group(palm(f'M {length} 8 C {length-3} -4 24 -10 7 -7 C -8 -6 -11 2 -7 12 Q -5 19 5 21 L {length-10} 27 Q {length+3} 26 {length} 8 Z')
                 +nail('M -4 2 Q 1 -3 12 -2 Q 17 0 17 6 Q 14 11 4 12 Q -4 12 -4 2 Z')
                 +line(f'M {length-13} 4 Q {length-17} 12 {length-14} 18',JOINT,1.5),x,y,1,-5+i)
    # The thumb opposes the four curled fingers and crosses the near edge of the grip.
    s+=palm('M 94 37 C 91 23 82 11 72 1 L 51 -19 Q 43 -29 33 -35 '
            'Q 25 -39 19 -34 Q 14 -29 17 -21 Q 18 -15 25 -9 L 46 15 Q 50 28 61 41')
    s+=nail('M 19 -29 Q 23 -33 28 -30 L 38 -22 Q 40 -18 36 -14 Q 32 -10 28 -14 L 19 -22 Q 17 -25 19 -29 Z')
    return s+line('M 53 8 Q 58 5 62 6 M 63 53 Q 75 48 87 54',JOINT,1.6)


def grip(x,y,object_layer,sc=1,angle=0):
    return group(grip_back(),x,y,sc,angle)+object_layer+group(grip_front(),x,y,sc,angle)


def open_hand():
    return (palm('M -120 70 L -61 45 Q -45 35 -19 31 Q 1 29 22 18 '
                 'L 60 -5 Q 71 -11 80 -9 Q 91 -4 83 7 L 67 25 '
                 'L 128 3 Q 142 -2 148 5 Q 150 9 148 14 L 159 10 Q 173 7 177 15 '
                 'Q 180 24 165 31 L 160 34 Q 169 33 175 40 Q 179 46 171 52 '
                 'L 134 72 Q 141 71 146 76 Q 153 83 143 89 L 91 119 '
                 'Q 61 135 27 137 Q 3 137 -19 145 L -67 175 Z')
            + line('M 66 26 Q 40 45 32 67 M 148 14 L 104 36 M 160 34 L 114 56 '
                   'M 134 72 L 105 84 M 27 84 Q 69 76 84 63 M -5 111 Q 13 116 32 109', JOINT,2)
            + cuff('M -130 71 L -65 36 L -31 149 L -80 183 Z','M -72 51 L -46 143'))


def writing_hand(x,y,sc=1,angle=0):
    # Pencil tip (0,0), ferrule points up and right. The nib remains visible beneath the index and thumb.
    under=(palm('M 299 -22 L 225 -45 Q 203 -60 177 -80 L 134 -115 '
                'Q 119 -124 104 -119 L 72 -107 Q 61 -102 56 -90 L 34 -56 '
                'Q 30 -45 41 -39 Q 51 -33 62 -44 L 84 -70 L 106 -76 '
                'Q 94 -62 93 -43 Q 95 -25 109 -18 Q 111 0 129 4 Q 137 17 156 16 '
                'Q 173 15 192 23 L 260 56 Z')
           +line('M 103 -113 Q 111 -104 113 -96 M 130 -101 Q 140 -96 145 -87 M 113 -18 Q 125 -25 139 -24 M 133 5 Q 141 -3 152 -3',JOINT,1.7))
    pen=(paper('M 0 0 L 4 -23 L 119 -196 L 132 -188 L 16 -13 Z',OCHRE)
         +path('M 1 -1 L 4 -22 L 17 -14 Z','#eac79b',INK,1.4)+path('M 0 0 L 2 -8 L 6 -5 Z',INK,'none',0)
         +line('M 17 -18 L 126 -185','#f4d995',2)+path('M 116 -190 L 124 -202 L 138 -193 L 130 -182 Z',STEEL,INK,1.4)
         +path('M 123 -201 L 128 -208 Q 130 -212 135 -208 L 141 -204 Q 146 -201 141 -195 L 138 -191 Z',CORAL,INK,1.6))
    near=(palm('M 164 -48 C 149 -64 125 -72 104 -73 Q 84 -73 69 -77 L 54 -82 '
               'Q 40 -90 33 -82 Q 23 -71 36 -61 L 65 -38 Q 84 -22 111 -22 Q 129 -23 148 -13')
          +nail('M 33 -78 Q 36 -84 42 -81 L 55 -73 Q 57 -66 50 -64 Q 42 -65 35 -70 Q 31 -74 33 -78 Z')
          +line('M 77 -55 Q 81 -62 86 -63 M 82 -50 Q 86 -56 90 -56',JOINT,1.5)
          +cuff('M 220 -56 L 312 -23 L 269 68 L 186 25 Z','M 203 23 L 232 -42'))
    return group(under+pen+near,x,y,sc,angle)


def phone(x, y, w, h, mode='home'):
    s=rect(0,0,w,h,'#38545a',INK,3.5,19)+rect(5,3,w-10,h-8,'#172f34','#7a9692',1.4,15)
    s+=rect(12,18,w-24,h-39,'#dfd9b6',INK,1.5,9)+rect(w*.36,7,w*.26,3,'#91a49a','none',0,2)
    screenw=w-38
    if mode=='map':
        s+=group(paper('M 0 11 L 27 0 L 57 16 L 77 3 L 111 13 L 111 92 L 0 92 Z','#91ad8d','none',0)
            +line('M 0 72 Q 21 46 47 63 T 110 36','#b2c6ba',8)+line('M 3 12 L 78 85',CREAM,5)
            +path('M 61 38 C 50 39 49 49 57 58 L 61 64 L 66 57 Q 76 42 64 38 Z',CORAL)+circle(62,46,3,CREAM,'none',0),18,45,screenw/111)
    else:
        s+=rect(18,30,screenw,39,TEAL,'none',0,5)+line(f'M 26 53 L {w*.52:g} 53','#dce4c9',3)
        for j in range(3):
            s+=circle(28,87+j*30,7,[OCHRE,CORAL,MINT][j],INK,1)+line(f'M 45 {87+j*30} H {w-23}', '#78938a',3)
    s+=rect(w*.33,h-14,w*.34,3,'#a4b3a4','none',0,1.5)
    return group(s,x,y)


def rule(x,y,w=270,angle=0):
    s=rect(0,0,w,40,'#dfb568','#80623f',2,4)
    for i in range(int(w/6)-2):
        xx=8+i*6
        s+=line(f'M {xx} 2 v {15 if i%5==0 else 7}','#61563a',1.4)
        if i%10==0:s+=txt(xx,32,str(i//10),10,'#605438')
    s+=circle(w-16,27,4,CREAM,'#735f40',1.2)
    return group(s,x,y,1,angle)


def ticket(x,y,sc=1,angle=0):
    s=paper('M 3 1 H 168 Q 170 12 179 13 V 60 Q 170 61 168 73 H 3 Q 3 63 -5 62 V 13 Q 3 13 3 1 Z',CORAL)
    s+=line('M 123 6 V 67','#734f43',1.5)
    for n in range(8):s+=line(f'M {129+n*5} 22 V {53 if n%2 else 57}',INK,1+(n%3))
    s+=line('M 14 13 H 109 M 14 58 H 109','#f2cc9c',1.7)
    s+=txt(17,46,'ADMIT ONE',17,INK)
    return group(s,x,y,sc,angle)


def coin(x,y,r):
    s=ellipse(0,4,r,r*.77,'#927149')+ellipse(0,0,r,r*.77,'#d8ae65')+ellipse(0,0,r*.78,r*.56,'none','#936e40',1.3)
    s+=path('M 2 -12 L 5 -4 L 14 -4 L 7 2 L 9 10 L 1 5 L -7 10 L -5 2 L -11 -4 L -2 -4 Z','#edc887','#a9824d',1.2)
    return group(s,x,y)


def covered_handset():
    s=(palm('M 171 479 L 167 403 Q 163 381 149 360 L 119 302 Q 111 285 117 273 '
            'Q 123 262 133 268 L 170 307 L 163 145 Q 162 133 173 132 Q 184 130 189 142 L 210 200 '
            'L 247 132 Q 255 120 266 126 Q 277 131 270 145 L 256 192 L 289 160 '
            'Q 302 148 312 159 Q 317 167 306 182 L 286 214 Q 310 196 316 207 Q 322 214 313 231 '
            'L 288 285 Q 293 352 266 383 L 256 476 Z')+phone(151,104,145,247,'map'))
    s+=palm('M 158 335 Q 142 315 137 294 L 131 254 C 130 239 135 229 144 230 '
            'C 156 230 160 248 165 259 L 185 285 Q 203 303 213 320 Q 218 330 222 343')
    s+=nail('M 137 239 Q 139 233 145 237 Q 153 244 154 254 Q 154 259 148 260 Q 139 254 137 239 Z')
    s+=line('M 157 283 Q 161 278 167 280 M 170 320 Q 178 313 185 313',JOINT,1.8)
    s+=cuff('M 165 409 L 263 412 L 272 495 L 152 495 Z','M 170 422 L 258 425')
    return s


def key(x,y,sc=1,angle=0):
    s=paper('M 0 -8 L 95 -8 Q 104 -28 126 -27 Q 149 -25 150 -4 Q 153 18 131 24 Q 110 29 99 11 '
            'L 56 11 L 50 20 L 40 20 L 40 12 L 30 12 L 22 21 L 12 21 L 12 8 L 0 8 Z',OCHRE)
    s+=ellipse(128,-2,10,10,'#365354','#8d7049',1.7)+line('M 7 -3 H 95','#f6d79d',2)
    return group(s,x,y,sc,angle)


def stamp():
    base=paper('M 61 317 L 240 300 L 282 341 L 99 369 Z',CREAM)+line('M 113 340 L 166 335 M 117 348 L 208 340','#8c9b89',2)
    obj=group(paper('M -57 59 L 57 59 L 65 73 L 65 88 L -65 88 L -65 73 Z',TEAL)
              +rect(-60,86,122,12,'#343e39',INK,2,2)+paper('M -32 57 Q -23 41 -15 26 L -13 -5 Q -39 -10 -37 -32 '
                 'Q -36 -60 0 -62 Q 34 -62 39 -36 Q 42 -14 18 -7 L 19 27 L 33 53 Q 38 57 32 61 L -32 61 Z','#ad764e')
              +line('M -20 -46 Q 5 -61 23 -44','#d4a477',2),209,228)
    return base+grip(212,219,obj,.83,-10)


def dial():
    x,y=182,272
    s=rect(48,113,273,278,TEAL,INK,3,15)+rect(61,128,246,250,'none','#89a494',1.5,8)
    s+=circle(x,y,78,'#1b383d')+circle(x,y,62,'#6e8a86',CREAM,1.8)
    for i in range(19):
        a=(-148+i*16)*pi/180
        r1=84; r2=95 if i%3==0 else 90
        s+=line(f'M {x+sin(a)*r1:.2f} {y-cos(a)*r1:.2f} L {x+sin(a)*r2:.2f} {y-cos(a)*r2:.2f}',CREAM,1.8)
    knob=group(rect(-12,-54,24,98,'#d2b88a',INK,2.5,8)+rect(-4,-45,8,25,CORAL,'none',0,3),x,y,1,28)
    s+=circle(78,155,4,OCHRE)+circle(289,155,4,OCHRE)
    return s+pinch(207,228,knob,.88,16)


def door_lever():
    base=paper('M 46 89 L 198 76 L 199 432 L 44 452 Z','#bc8560')+line('M 58 103 L 56 425 M 179 90 L 181 399','#8a624b',2)
    base+=rect(79,174,69,148,'#d6ba87',INK,2.6,21)+circle(112,204,22,'#917b58')+circle(112,284,8,INK)
    lever=path('M 105 195 Q 118 188 131 196 L 240 226 Q 251 230 247 241 Q 243 252 231 249 L 116 218 Q 101 213 105 195 Z','url(#metal)',INK,2.6)
    return base+grip(204,232,lever,.72,-19)


def pour():
    cup=path('M 50 331 Q 83 317 119 328 L 112 416 Q 83 428 57 413 Z','#bdd1c4',INK,3)+ellipse(85,330,35,8,'#557c78')
    stream=path('M 151 255 C 134 246 116 258 108 278 Q 94 298 86 329 L 94 331 Q 107 303 119 283 Q 132 263 148 266 Z','#76b4ab','#3d7274',1.4)
    jug=group(paper('M -60 -83 L -31 -69 L 37 -77 L 61 41 Q 62 66 50 74 Q 8 91 -38 80 Q -50 77 -52 64 L -60 -55 L -80 -66 Z','#a2c1ae')
             +path('M 43 -53 C 87 -66 97 -43 94 -11 Q 92 23 59 34 L 55 18 Q 81 8 79 -20 Q 78 -42 47 -34 Z',OCHRE,INK,2.5)
             +path('M -47 2 Q -18 9 7 0 Q 27 -7 45 -2 L 55 52 Q 34 78 -38 67 Z','#5f9590','#4e7776',1.3)
             +line('M -49 -49 L -41 -6','#dce6cd',4),223,248,1, -29)
    return cup+stream+grip(290,194,jug,.74,-31)


def wristwatch():
    arm=palm('M 24 334 L 70 315 L 133 304 L 206 277 Q 221 267 227 246 L 240 222 Q 250 208 259 213 '
             'Q 270 220 260 236 L 254 251 L 306 219 Q 320 214 326 222 Q 331 230 321 240 L 291 260 '
             'L 333 244 Q 345 240 350 249 Q 354 258 342 266 L 311 282 L 340 274 Q 350 271 355 279 '
             'Q 358 288 346 296 L 319 311 L 336 308 Q 349 308 348 317 Q 347 325 333 332 L 270 359 '
             'Q 249 371 214 370 L 138 386 L 48 424 Z')
    arm+=cuff('M 25 324 L 100 300 L 133 394 L 51 431 Z','M 95 313 L 121 386')
    watch=group(rect(-24,-60,48,120,'#7c6248',INK,2,5)+rect(-18,-55,36,111,'none','#bd9e75',1.5,4)
                +circle(0,0,34,'#b59a67')+circle(0,0,27,CREAM)
                +''.join(line(f'M {23*sin(i*pi/6):g} {-23*cos(i*pi/6):g} l {-3*sin(i*pi/6):g} {3*cos(i*pi/6):g}',INK,1.5) for i in range(12))
                +line('M -10 -10 L 0 0 L 15 -8',TEAL,2.8)+circle(0,0,2.8,CORAL,INK,1),179,329,1,-17)
    return arm+watch+group(index_hand(),213,311,.76,-47)


def pan_map():
    sheet=paper('M 36 148 L 121 126 L 212 149 L 294 124 L 319 365 L 233 388 L 137 365 L 51 387 Z','#dfd9b1')
    sheet+=path('M 45 189 L 100 165 L 126 173 L 122 239 L 68 262 Z M 160 278 L 210 251 L 235 288 L 204 339 L 150 321 Z','#9db18b','none',0)
    sheet+=line('M 50 313 C 95 270 150 308 188 245 S 252 195 300 151','#8bb4ae',13)
    sheet+=line('M 43 190 L 117 247 L 177 227 L 250 267 L 311 224',CREAM,9)+line('M 111 154 L 141 292 L 233 346','#ba8c65',3)
    sheet+=line('M 120 129 L 137 363 M 213 154 L 233 383','#b5ad84',1.6)
    sheet+=circle(177,227,13,CORAL,INK,2)+circle(177,227,4,CREAM,'none',0)
    return sheet+group(index_hand(),178,227,.93,-9)


def ruler_work():
    sheet=paper('M 45 164 L 358 155 L 372 375 L 60 386 Z',CREAM)
    sheet+=line('M 79 298 L 281 266','#5e776c',2)+rule(68,260,263,-9)
    return sheet+group(index_hand(),198,259,.86,-37)


def tape_measure():
    tape=group(rect(-173,21,181,23,'#e0b665',INK,2,2)+path('M -176 16 L -171 16 L -170 43 L -177 43 Z',STEEL)
               +''.join(line(f'M {-166+i*8} 21 v {9 if i%4 else 15}',INK,1.2) for i in range(21)),266,269,1,-6)
    case=group(paper('M -64 -64 Q -37 -85 -2 -70 L 43 -45 Q 57 -37 57 -12 L 57 38 Q 55 62 33 70 L -49 71 Q -72 69 -74 43 L -74 -24 Q -74 -50 -64 -64 Z','#c8904e')
               +rect(-65,26,118,33,'#385a59',INK,2,10)+circle(-16,-12,41,'#2b4c4d')+circle(-16,-12,31,'#7e9a88')+circle(-16,-12,7,OCHRE),275,257)
    return tape+grip(310,256,case,.87,13)


def switch():
    plate=rect(75,138,188,215,'#527773',INK,3,15)+rect(86,150,166,190,'none','#91ac96',1.4,10)
    plate+=circle(100,165,4,OCHRE)+circle(239,325,4,OCHRE)
    plate+=rect(129,185,78,101,INK,'#bdbe9e',2,7)+path('M 134 206 L 199 197 L 198 257 L 134 270 Z',CREAM,INK,2)
    plate+=path('M 134 270 L 198 257 L 198 274 L 134 280 Z',OCHRE)
    return plate+group(index_hand(),171,222,.94,8)


def slider():
    s=rect(44,178,319,150,'#2e5556',INK,3,15)
    s+=rect(68,232,261,16,'#183336','#a8b9a2',1.5,7)
    for i in range(13):s+=line(f'M {76+i*20} 267 v {14 if i%3==0 else 6}',CREAM,1.7)
    s+=rect(160,214,47,52,'#c48d5a',INK,2.5,6)
    for i in range(4):s+=line(f'M {170+i*8} 224 v 29','#e4c68f',2)
    return s+group(index_hand(),181,229,.89,-17)


def pull_zip():
    s=paper('M 48 150 Q 145 156 224 210 L 267 373 L 87 405 Z','#608887')
    s+=paper('M 238 205 L 353 130 L 403 327 L 269 374 Z','#487170')
    s+=line('M 66 161 L 231 229 L 263 369 M 354 142 L 239 228',CREAM,2)
    for i in range(22):
        if i<12:
            s+=line(f'M {73+i*13} {165+i*5.5} l -2 7 M {347-i*9} {147+i*6.1} l 4 6','#caad75',3)
        else:s+=line(f'M {235+(i-12)*2.7} {236+(i-12)*12} l 13 -3','#d5b482',3)
    s+=path('M 218 211 L 243 205 L 259 226 L 243 246 L 224 240 Z','url(#metal)')
    s+=group(rect(-8,0,16,41,OCHRE,INK,2,5)+rect(-3,8,6,20,'#496968',INK,1,2),239,212,1,-23)
    return pinch(253,243,s,.81,-33)


def jar():
    s=path('M 117 218 L 258 217 L 258 246 Q 273 265 271 278 L 269 376 Q 268 394 248 398 L 127 398 Q 108 398 106 379 L 103 274 Q 104 262 117 246 Z','#aec4b5',INK,3)
    s+=path('M 111 300 Q 151 285 185 300 T 265 302 L 263 377 Q 246 388 127 386 L 113 379 Z','#ae7553','#78644c',1.4)
    s+=rect(103,201,172,44,OCHRE,INK,2.5,10)
    for i in range(17):s+=line(f'M {111+9*i} 209 v 23','#a17a46',1.7)
    s+=line('M 120 260 Q 115 281 119 313','#dce4cd',5)+rect(128,307,111,48,CREAM,'#9c9d7e',1.5,5)
    return pinch(183,214,s,1.0,-25)


def framed_photo():
    frame=group(rect(-142,-80,182,142,CREAM,INK,2.3,1)+rect(-134,-72,166,105,'#93b4a4',INK,1)
                +circle(-18,-49,12,'#ebc580','none',0)+paper('M -134 4 L -82 -44 L -43 -5 L -19 -25 L 32 11 L 32 33 L -134 33 Z','#517870',INK,1)
                +line('M -112 47 H -69','#ad9974',1.7),211,242,1.18,-10)
    return pinch(228,215,frame,.88,12)


def coin_drop():
    receive=group(open_hand(),111,326,1.01,-9)
    falling=coin(187,286,24)
    return receive+falling+group(pinch_back()+pinch_front(),217,201,.76,-23)


def stamp_envelope():
    env=group(paper('M -145 -68 H 70 V 74 H -145 Z',CREAM)+line('M -145 -68 L -40 11 L 70 -68 M -145 74 L -65 0 M 70 74 L -14 1','#b29c78',2)
              +rect(44,-54,17,22,'#87a899','#7b957d',1.2)+line('M -115 43 L -75 43','#83968b',2),209,253,1.08,-5)
    flap=group(paper('M -142 -65 L -31 -134 L 68 -65 Z','#cfae7c'),209,253,1.08,-5)
    return pinch(171,118,env+flap,.83,25)


def drawing(circle_mark=False):
    paper_sheet=paper('M 26 190 L 348 168 L 374 379 L 52 408 Z',CREAM)
    paper_sheet+=line('M 45 207 L 106 202 M 48 217 L 87 214','#b6a985',1.3)
    if circle_mark:
        paper_sheet+=line('M 190 289 C 174 251 121 253 112 292 C 101 331 138 351 168 335 C 182 328 191 314 191 300',TEAL,3.6)
        return paper_sheet+writing_hand(191,300,.98,6)
    paper_sheet+=line('M 70 331 L 192 278','#375a56',3.5)
    return paper_sheet+writing_hand(192,278,1,3)


def tap_phone():
    return group(phone(0,0,151,240),92,113,1.04,-7)+group(index_hand(),179,219,.91,13)


def button():
    s=paper('M 57 214 L 170 178 L 261 213 L 262 290 L 149 327 L 57 290 Z','#658682')
    s+=path('M 58 214 L 149 252 L 259 214 L 170 179 Z','#8ea69c')+line('M 149 253 L 149 325','#425b58',2)
    s+=ellipse(159,214,54,23,'#304d4b')+rect(112,194,94,20,'#a05246',INK,2,8)+ellipse(159,195,47,19,CORAL)
    return s+group(index_hand(),157,189,.94,-13)


def key_turn():
    s=rect(41,132,133,216,'#7e9891',INK,3,22)+rect(51,143,112,193,'none','#c2cbb0',1.5,16)
    s+=circle(107,227,35,'#c1a576',INK,2.3)+circle(107,227,25,'#a68960',INK,1.3)+path('M 100 224 Q 106 215 111 224 L 113 230 L 108 242 L 102 243 Z',INK,'none',0)
    s+=circle(108,159,3,INK)+circle(108,321,3,INK)
    obj=key(103,229,.88,-16)
    return s+pinch(211,195,obj,.96,12)


def lift_ticket():
    return pinch(213,222,ticket(71,220,1.15,-12),.93,8)


def pass_ticket():
    receive=group(open_hand(),77,311,.87,-16)
    return receive+pinch(261,187,ticket(135,222,1.02,-13),.73,-7)


def fine_pin():
    s=line('M 118 315 L 225 205','#385b60',3)+line('M 121 310 L 225 204','#b3c7b9',1.2)+ellipse(228,202,4,6,'none',STEEL,2)
    s+=path('M 230 199 C 241 170 210 147 186 164 C 161 182 180 204 195 188','none',CORAL,2)
    return pinch(200,231,s,.95,-1)


def loose_point():
    return group(index_hand(),80,224,1.10,3)


def palm_coin():
    return group(open_hand(),183,257,1.15,5)+coin(245,329,26)


def magnifier():
    obj=group(path('M 38 38 L 50 29 L 132 119 Q 136 126 127 132 L 119 134 Z','#8e6547')
              +circle(0,0,69,'#cfad73',INK,3)+circle(0,0,58,'#a3c3ba',INK,2.3)
              +path('M -48 -17 Q -35 -49 -2 -47 M -43 -2 Q -40 -12 -36 -19','none','#e0e6c9',4)
              +path('M -20 29 L -1 10 L 25 15','none','#71978a',2),146,199)
    return grip(246,291,obj,.79,2)


def screwdriver():
    slot=group(circle(0,0,29,'#88a197')+circle(0,0,19,'#a9b9a7')+line('M -9 0 H 9 M 0 -9 V 9',INK,3.4),108,322)
    obj=group(path('M -132 8 L -132 1 L -26 -5 L -25 6 Z','url(#metal)')+path('M -144 0 L -132 -2 L -131 8 L -145 7 Z',STEEL)
              +paper('M -29 -15 Q -15 -22 4 -22 H 69 Q 95 -21 98 -4 Q 101 14 78 20 H -10 Q -26 18 -30 10 Z',CORAL)
              +line('M -8 -10 H 69 M -9 9 H 71','#e0ab78',2.5),233,245,.98,-31)
    return slot+grip(259,233,obj,.89,-14)


def plug_in():
    outlet=rect(41,142,116,172,'#d5d2ad',INK,3,12)+rect(55,155,88,145,'none','#9caa96',1.5,8)
    outlet+=rect(82,184,8,18,INK,INK,1,1)+rect(112,183,8,18,INK,INK,1,1)+circle(102,231,5,INK)
    obj=group(paper('M -14 -31 L 62 -33 Q 82 -30 87 -6 V 18 Q 83 35 67 37 L -12 35 Z',TEAL)
              +path('M -45 -18 L -14 -17 L -14 -10 L -45 -11 Z M -46 10 L -13 10 L -13 17 L -46 17 Z',OCHRE)
              +line('M 89 7 C 128 -2 137 25 167 9',INK,11)+line('M 90 4 C 121 -2 133 16 146 13',STEEL,2),204,223,1,-6)
    return outlet+grip(232,220,obj,.86,-10)


def tweezers():
    tray=ellipse(125,333,61,21,'#5b807b')+ellipse(125,330,55,15,'#91a79a',INK,1.4)
    tray+=circle(113,325,9,CORAL)+circle(139,331,7,OCHRE)
    tool=path('M 121 284 L 213 185 Q 220 174 228 181 Q 233 186 226 194 L 127 287 L 123 284 L 206 194 Z','url(#metal)',INK,1.8)
    tool+=path('M 119 281 L 195 174 Q 200 168 207 173 L 214 179 L 122 286 Z','#98aea2',INK,1.7)
    tool+=circle(120,286,6,CORAL)
    return tray+pinch(206,193,tool,.95,-17)


def page_turn():
    s=paper('M 32 215 L 159 182 L 221 197 L 333 162 L 356 326 L 243 363 L 172 347 L 49 378 Z',TEAL)
    s+=paper('M 39 208 Q 100 172 157 180 L 220 195 Q 263 158 330 157 L 349 315 Q 285 320 241 349 L 174 334 Q 123 326 49 367 Z',CREAM)
    for k in range(6):s+=line(f'M {58+k} {224+k*16} Q {109+k} {202+k*16} {154+k} {211+k*16}', '#baac89',1.7)
    s+=path('M 220 195 Q 244 189 259 161 Q 278 142 305 140 L 280 287 Q 274 313 241 349 Z','#d9bb92',INK,1.7)
    s+=line('M 240 332 Q 258 302 264 281 L 289 159','#efdbb8',2.2)
    return pinch(288,154,s,.78,31)


def peel_label():
    box=paper('M 43 196 L 227 162 L 320 199 L 326 327 L 140 367 L 46 320 Z','#b39769')
    box+=path('M 45 197 L 139 234 L 321 199 L 227 163 Z','#cfb782',INK,2)
    box+=line('M 140 235 L 141 366 M 80 213 L 267 179','#886e4b',2)
    box+=paper('M 150 254 L 225 239 L 251 211 Q 266 198 279 201 L 266 259 L 250 280 L 152 299 Z',CREAM)
    box+=path('M 225 240 L 251 210 Q 264 199 278 201 Q 254 213 245 237 Z','#bfa47c',INK,1.8)
    box+=line('M 164 271 L 223 260 M 165 279 L 210 271','#638077',2.4)
    return pinch(263,204,box,.79,-10)


def card_terminal():
    terminal=group(paper('M -78 -88 Q -74 -98 -58 -100 H 53 Q 66 -98 69 -85 L 89 56 Q 91 72 74 83 '
                         'L -54 106 Q -72 107 -80 88 L -92 -53 Z',TEAL)
                   +rect(-60,-75,106,59,'#a7bd9f',INK,2.2,6)+line('M -47 -52 H 16 M -47 -41 H -3','#68877d',2.5)
                   +''.join(rect(-50+i*28,-2+j*23,18,12,[MINT,OCHRE,CORAL][j] if i==2 else '#76958b',INK,1,3) for i in range(3) for j in range(3))
                   +path('M -35 81 L 58 65 L 58 69 L -35 86 Z',INK),122,202,1, -9)
    card=group(rect(-75,-37,136,85,'#d4b980',INK,2.3,8)+rect(-75,-17,135,14,TEAL,INK,1)
               +line('M -62 17 H -20 M -62 28 H 1','#876e51',2),208,296,1.1,-14)
    return terminal+pinch(238,281,card,.81,15)


def slide_sample():
    s=group(rect(-104,-33,196,68,'#b2cebd','#527770',2.4,5)+rect(-98,-28,39,57,'#e6dec3','#8d9f89',1,2)
            +path('M -18 4 Q -8 -16 13 -13 Q 35 -11 39 2 Q 26 19 7 18 Q -6 18 -18 4 Z','#a76f59','#946c52',1.6)
            +rect(-25,-20,71,44,'none','#829e8e',1)+line('M -88 -13 H -69 M -88 -4 H -72','#8c9c87',1.5),
            189,249,1.19,-17)
    return pinch(269,227,s,.8,4)


def turn_wheel():
    x,y,r=177,272,93
    s=path('M 91 413 L 158 325 L 202 324 L 255 409 Z','#70918b')+ellipse(176,409,79,9,'#526c67')
    s+=circle(x,y,r,'none',INK,18)+circle(x,y,r,'none',CORAL,10)
    for i in range(6):
        a=i*pi/3; xx=x+(r-6)*cos(a); yy=y+(r-6)*sin(a)
        s+=line(f'M {x} {y} L {xx:g} {yy:g}',INK,9)+line(f'M {x} {y} L {xx:g} {yy:g}', '#a77d5b',4)
    s+=circle(x,y,23,OCHRE)+circle(x,y,9,STEEL)
    return grip(254,218,s,.70,-29)


def latch():
    s=paper('M 45 149 L 275 135 L 286 349 L 51 365 Z','#9d9275')+line('M 135 145 L 144 354 M 144 143 L 152 354','#635d4f',2)
    s+=rect(68,219,71,64,STEEL,INK,2.5,5)+rect(167,211,98,69,STEEL,INK,2.5,5)
    s+=rect(84,232,143,26,'#c4b58d',INK,2.3,7)+rect(106,225,22,43,'#728e85',INK,2,4)
    s+=path('M 201 239 L 210 238 L 214 208 L 224 205 L 227 196 L 211 191 L 202 201 Z',OCHRE)
    s+=circle(77,228,2,INK)+circle(253,268,2,INK)+circle(178,267,2,INK)
    return pinch(216,199,s,.87,7)


def calipers():
    s=ellipse(142,273,46,34,OCHRE)+ellipse(142,274,34,24,'#ab8651','#8d7047',1.6)
    s+=group(rect(0,0,267,21,'#9faea0',INK,2,3)
             +path('M 6 12 L 19 13 L 19 75 L 32 89 L 7 80 Z M 105 10 H 123 V 79 L 97 90 L 106 72 Z',STEEL,INK,2)
             +rect(105,-8,50,36,'#74918a',INK,2,3)+circle(131,0,7,OCHRE,INK,1.5)
             +''.join(line(f'M {13+i*6} 2 v {7 if i%5 else 12}',INK,1) for i in range(39)),79,203,1,-6)
    return pinch(218,181,s,.82,12)


def pinch_fold():
    obj=group(paper('M -108 42 L 4 -41 L 64 68 Z',CREAM)+path('M -108 42 L 4 -41 L -16 58 Z','#cfae7f',INK,1.5)
              +line('M -13 43 L 3 -30','#e8cda3',1.7),190,253,1.25,-3)
    return pinch(193,203,obj,.94,3)


def chalk():
    backdrop=group(paper('M -111 -65 L 138 -68 L 146 85 L -113 88 Z',TEAL)
                   +line('M -92 47 Q -58 11 -30 26 T 46 4','#e9e2c9',4),167,254,1, -6)
    stick=group(rect(-39,-5,91,13,'#e6dfcb','#7d8b7c',1.7,4)+line('M -32 -2 L 37 -2','#faf0d5',1.5),240,243,1,-25)
    return backdrop+pinch(262,233,stick,.88,-13)


def scan_ticket():
    s=ticket(49,291,1.22,-9)
    reader=group(paper('M -65 -38 L -21 -55 L 32 -32 L 31 -10 L 16 1 L 47 58 Q 51 70 34 75 L 18 78 L -19 18 L -55 -2 Z',TEAL)
                 +path('M -61 -34 L -20 -50 L -10 -30 L -52 -14 Z','#253e3e')
                 +line('M -49 -27 L -22 -40',CORAL,3.3),232,234,1.03,-31)
    return s+grip(257,263,reader,.79,5)


DEFS='''<defs>
 <linearGradient id="skin" x1="0" y1="0" x2="1" y2="1" gradientUnits="objectBoundingBox"><stop stop-color="#f0bd90"/><stop offset=".43" stop-color="#e5a47d"/><stop offset="1" stop-color="#c17e60"/></linearGradient>
 <linearGradient id="metal" x1="0" x2="1" y1="0" y2="1"><stop stop-color="#d8d6ba"/><stop offset=".42" stop-color="#9ab0a4"/><stop offset=".76" stop-color="#677f7e"/><stop offset="1" stop-color="#c6c8aa"/></linearGradient>
 <pattern id="fibre" width="15" height="13" patternUnits="userSpaceOnUse"><path d="M 1 2 l 2 -.7 M 9 7 l 2 -.8 M 4 11 l .8 -.3" fill="none" stroke="#ffedd0" stroke-width=".8" opacity=".20"/><path d="M 5 6 l 1 -.4 M 12 12 l 2 -.5" fill="none" stroke="#344a42" stroke-width=".7" opacity=".12"/></pattern>
</defs>'''

CATALOG = [
  ('hold-phone','Holding a phone with a map','phone mobile location navigate map grip',covered_handset),
  ('tap-phone','Tapping a touchscreen','phone touchscreen tap index finger select',tap_phone),
  ('press-button','Pressing a mechanical button','red button push control machine fingertip',button),
  ('draw-line','Drawing a straight pencil line','pencil draw straight line writing annotation',lambda:drawing(False)),
  ('draw-circle','Completing a pencil circle','pencil sketch circle draw diagram gesture',lambda:drawing(True)),
  ('turn-key','Turning a key in a lock','key lock unlock door pinch turn',key_turn),
  ('lift-ticket','Lifting a ticket by its edge','ticket admit theatre fare pinch collect',lift_ticket),
  ('pass-ticket','Passing a ticket to an open hand','ticket exchange handoff receiving pass customer',pass_ticket),
  ('pour-water','Pouring water from a jug','liquid jug pour water glass grip',pour),
  ('door-lever','Pulling a door lever','handle opening door lever grip pull',door_lever),
  ('needle-pinch','Pinching a threaded needle','needle thread sewing fine pinch precision',fine_pin),
  ('point','Pointing with an extended index finger','point direction indicate index gesture',loose_point),
  ('check-watch','Checking an analogue wristwatch','watch wrist time deadline point clock',wristwatch),
  ('steady-ruler','Steadying a ruler against paper','ruler measure align scale hand paper',ruler_work),
  ('extend-tape','Holding an extended tape measure','tape measure length tool grip scale',tape_measure),
  ('turn-dial','Turning a marked control dial','knob turn dial control instrument settings',dial),
  ('rocker-switch','Flicking a rocker switch','switch rocker electricity control on off',switch),
  ('push-slider','Moving a control slider','slider audio control fader finger adjust',slider),
  ('turn-page','Lifting the corner of a book page','book page turn paper reveal reading',page_turn),
  ('rubber-stamp','Holding a rubber stamp over paper','rubber stamp approve document mark ink',stamp),
  ('zip-pull','Pulling a brass zipper','zip zipper garment pull grip fastening',pull_zip),
  ('magnify','Holding a magnifying glass','magnifying glass inspect lens search detective',magnifier),
  ('drive-screw','Aligning a screwdriver with a screw','screwdriver screw tool fastener drive tighten',screwdriver),
  ('insert-plug','Guiding a plug towards a socket','plug socket connect power electricity grip',plug_in),
  ('drop-coin','Dropping a coin into another palm','coin cash money tip exchange receive',coin_drop),
  ('receive-coin','Holding a coin on an open palm','coin money change palm receive offer',palm_coin),
  ('use-tweezers','Lifting a bead with tweezers','tweezers bead pick precision tool sorting',tweezers),
  ('twist-jar','Gripping a ribbed jar lid','jar lid open twist grip container',jar),
  ('peel-label','Peeling a label from a parcel','label peel sticker parcel packaging adhesive',peel_label),
  ('insert-card','Inserting a card into a payment terminal','payment retail card terminal bank insert',card_terminal),
  ('scan-ticket','Scanning a ticket barcode','scanner ticket barcode reader admissions retail',scan_ticket),
  ('hold-photo','Holding a photographic print by its edge','photo print archive photograph image hold',framed_photo),
  ('trace-map','Tracing a route on a folded map','map route location navigation finger trace',pan_map),
  ('turn-wheel','Gripping a mechanical handwheel','wheel valve machinery rotate control',turn_wheel),
  ('open-envelope','Lifting an envelope flap','envelope post mail open letter paper',stamp_envelope),
  ('slide-sample','Holding a specimen slide','microscope slide specimen science glass handle',slide_sample),
  ('slide-latch','Opening a metal slide bolt','latch bolt lock slide door gate',latch),
  ('measure-calipers','Measuring a part with calipers','calipers measure diameter tool precision jaws',calipers),
  ('fold-paper','Pinching the crease in folded paper','fold crease paper origami triangle pinch',pinch_fold),
  ('chalk-mark','Marking a board with chalk','chalk blackboard mark draw line classroom',chalk),
]


# Mix approach directions in the catalogue; these selected props have no printed wording or numerals.
LEFT_ENTRY = {'press-button', 'slide-latch', 'use-tweezers', 'magnify', 'push-slider', 'rubber-stamp'}

def assets():
    for name,title,keywords,paint in CATALOG:
        art = paint()
        if name in LEFT_ENTRY:
            art = '<g transform="translate(512 0) scale(-1 1)">' + art + '</g>'
        svg=(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img">'
             f'<title>{escape(title)}</title>{DEFS}{art}</svg>')
        yield {'id':'hands-'+name,'title':title,'kind':'cutout','tags':keywords.split(), 'svg':svg}
