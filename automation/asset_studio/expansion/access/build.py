"""Five original accessibility and everyday accessory cutouts, drawn at natural proportions."""

def path(d, fill="none", stroke="none", width=0):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'

def circle(x,y,r,fill,stroke="none",w=0):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'

def ellipse(x,y,rx,ry,fill,stroke="none",w=0,angle=0):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" transform="rotate({angle} {x} {y})"/>'

def group(parts,transform):
    return f'<g transform="{transform}">{"".join(parts)}</g>'

def grad(name,colours,vertical=False):
    axis='x2="0" y2="1"' if vertical else 'x2="1" y2="0"'
    stops=''.join(f'<stop offset="{i/(len(colours)-1):.3f}" stop-color="{col}"/>' for i,col in enumerate(colours))
    return f'<linearGradient id="{name}" {axis}>{stops}</linearGradient>'

ink="#3e504e"
highlight="#e6debc"
rubber="#374946"
metal="url(#metal)"
definitions=''.join([
    grad("metal",["#748882","#bac6b6","#e1ddc5","#8f9f95","#667c76"]),
    grad("white",["#c0c8bb","#f2efdc","#fcf8e6","#c3cabe"]),
    grad("wood",["#89694e","#bd966d","#dfb688","#ae8663"],True),
    grad("teal",["#627f77","#81998a","#9cae9c","#59766e"]),
    grad("shell",["#e1ccb0","#bfa48b","#95877a"],True),
    grad("fabric",["#bbd4cd","#8cb4b2","#719b9e"],True),
])

def cane():
    body=[
        # The cord emerges from the butt of the long grip.
        path("M0 13 C-5 -11 -18 -15 -22 -3 C-28 16 -18 39 -14 43 C-4 53 3 33 0 13Z","none",rubber,3.2),
        path("M-17 1 C-21 12 -18 27 -15 33","none","#84928a",1),
        path("M-3.4 64 L3.4 64 L2.6 425 Q0 428 -2.6 425Z","url(#white)",ink,1.3),
        *[path(f"M-2.6 {y} h5.2","none","#99a69e",1.9) for y in [160,247,334]],
        path("M-5 9 Q0 4 5.3 9 L5.9 18 L5.1 78 Q3.7 84 -3.8 82 L-5.4 77 L-5.6 17Z",rubber,ink,1.8),
        path("M-1.9 13 Q.5 11 2.1 13 M-2 22 V73","none","#849488",1.3),
        *[path(f"M-4.2 {v} l7.8 2.2","none","#657870",1.0) for v in range(20,75,6)],
        path("M-4 80 H4 V87 H-4Z","#9ba79e",ink,.8),
        path("M-2.7 418 H2.7 L3.4 427 H-3.4Z","#778b81",ink,.8),
        path("M-4 426 Q-9 428 -9 437 Q-9.4 447 -4 449 Q0 452 5.2 448 Q9.2 444 9 436 Q9 429 4.5 426Z","#d2d3bd",ink,1.7),
        path("M-4.6 429 Q-7.1 440 -3.6 446","none","#edefdc",1.5),
        path("M3.2 428 Q6.7 437 3.8 446","none","#a7b0a1",1.1),
    ]
    return group(body,"translate(391 48) rotate(36)")

def walking_stick():
    a=[
        path("M-7 54 Q-9 34 -13 21 Q-19 4 -34 4 Q-54 4 -58 22 Q-62 36 -52 42 Q-46 46 -40 42 Q-36 39 -38 35 Q-46 31 -44 23 Q-43 15 -34 15 Q-24 14 -20 27 L-11 62Z","url(#wood)","#6c624e",2.3),
        path("M-54 24 Q-53 9 -36 7 Q-23 5 -16 17","none","#e1c29b",2.0),
        path("M-12 53 L1 50 L1 62 L-10 65Z","#847458",ink,1.2),
        path("M-10 63 L1 60 L5 255 L-8 255Z",metal,ink,1.6),
        path("M-7 247 H4 L4 394 H-5Z",metal,ink,1.4),
        path("M-10.5 245 H6.2 V257 H-10.5Z","#65776c",ink,1.5),
        path("M-11 252 H6 M-5 70 L-3.8 225","none","#d4d6bc",1.2),
        *[circle(-.9,h,1.65,"#53675f") for h in (269,281,293,305,317)],
        circle(-.9,281,2.3,"#dbd8ba","#61756c",.8),
        path("M-6 387 L5 387 L7 393 L11 408 Q5 413 -10 412 L-12 408 L-8 395Z",rubber,ink,1.8),
        path("M-8 399 Q-.5 401 7 398 M-10 406 Q0 409 9 405","none","#718279",1.5),
    ]
    return group(a,"translate(205 54) rotate(-14)")

def crutch():
    a=[
        # Upper tube follows the forearm. The grip is a separate forward projection.
        path("M-13 117 L1 115 L13 224 L6 340 H-8 L-1 224Z",metal,ink,2.0),
        path("M-2 116 L7 222 L1 325","none","#d3d9c5",2),
        path("M-7 332 H5 L3 450 H-7Z",metal,ink,1.6),
        path("M-10.5 328 H7 L7 340 H-11Z","#637d72",ink,1.6),
        *[circle(-1,h,1.7,"#566a63") for h in (351,361,371,381,391)],
        circle(-1,361,2.3,"#ddd7b4","#61776c",1),
        path("M-8 445 H4 L7 451 L12 466 Q5 471 -13 468 L-12 462Z",rubber,ink,2),
        path("M-10 459 Q1 462 8 459 M-11 465 Q1 468 10 464","none","#73857a",1.6),
        path("M-11 97 L-13 60 L-1 59 L4 107 L6 126 Q0 131 -11 128Z",metal,ink,1.8),
        # Asymmetric opening and visible inner wall distinguish a forearm cuff.
        path("M-48 38 Q-38 19 -11 20 Q18 18 38 35 Q44 42 40 54 L33 72 Q29 83 19 83 L12 75 L19 57 Q23 51 18 49 Q3 39 -14 40 Q-32 40 -35 52 L-27 72 Q-22 80 -30 85 Q-38 85 -44 75 L-53 55 Q-56 49 -48 38Z","url(#teal)",ink,2.3),
        path("M-47 39 Q-22 16 10 26 Q26 30 34 39","none","#b3c2a8",2.4),
        path("M-32 77 Q-17 84 -5 83 L-4 102 L-17 103 L-27 89Z","#607e71",ink,1.5),
        path("M6 202 L66 179 Q74 175 80 183 L81 189 L15 217Z",metal,ink,2),
        path("M24 191 L68 174 Q80 169 84 180 Q89 191 78 195 L34 211 Q21 214 20 205 Q17 196 24 191Z",rubber,ink,2),
        *[path(f"M{x} {201-(x-28)*.4:.1f} l4 5.8","none","#72877b",1.3) for x in (29,38,47,56,65,74)],
        circle(6,208,4,"#a8b7a7",ink,1.1),
    ]
    return group(a,"translate(230 17) rotate(-8)")

def hearing_aid():
    return ''.join([
        # An uninterrupted fine acoustic tube links the earhook to a custom mould.
        path("M312 139 C337 103 379 102 383 144 C387 188 357 216 347 249 Q341 269 337 281","none","#779a99",7),
        path("M312 139 C337 103 379 102 383 144 C387 188 357 216 347 249 Q341 269 337 281","none","#d8e0cd",3.6),
        path("M141 345 C108 304 99 249 114 197 C130 136 169 98 213 91 C255 84 290 104 302 126 Q309 144 296 157 Q284 166 272 156 C246 137 230 133 207 151 C173 178 160 223 162 266 Q164 299 178 327 Q189 350 175 359 Q159 371 141 345Z","url(#shell)","#6e7266",3.2),
        path("M144 332 Q117 285 121 237 Q125 157 175 120 Q211 92 251 105","none","#e6d6b6",4.0),
        path("M133 293 Q152 288 168 301 M138 303 Q154 298 171 311","none","#817f6e",2.4),
        path("M142 320 Q156 312 172 319 Q188 350 174 358 Q160 370 144 344Z","#b7a48b","#777968",2.1),
        path("M137 207 Q140 194 145 182 Q149 175 153 181 Q157 187 150 205 Q144 219 138 215Z","#867f70","#706e60",1.4),
        *[ellipse(x,y,2.0,3.2,"#6b7268",angle=-25) for x,y in [(180,118),(187,114),(195,111),(204,107)]],
        path("M284 125 Q293 119 305 120 Q316 121 322 129 L319 136 Q311 130 303 134 L296 143Z","#bacdc2","#7f9d96",2.0),
        # Draw the shell as a translucent cup, with the sound bore separately visible.
        path("M312 288 Q311 276 324 269 Q341 263 349 273 Q357 285 349 299 Q363 304 369 317 Q379 340 365 356 Q356 367 343 365 Q331 364 324 354 Q316 344 307 343 L291 348 Q277 350 272 339 Q267 329 278 319 L295 309 Q299 292 312 288Z","#b6c8bb","#76988f",2.7).replace('/>',' fill-opacity=".58"/>'),
        path("M281 335 C305 319 318 326 323 310 C326 300 329 289 337 281","none","#548981",3.1),
        path("M330 276 Q342 270 347 279 M345 309 Q365 317 362 338","none","#dfddc4",3.3),
        ellipse(282,335,4.1,2.1,"#6f938a",angle=-28),
    ])

def mask():
    return ''.join([
        # Each elastic loop starts and ends at a separate welded corner.
        path("M117 175 C76 144 40 161 37 201 C28 263 56 322 113 342","none","#748a82",9),
        path("M117 175 C76 144 40 161 37 201 C28 263 56 322 113 342","none","#d7dbc8",5.2),
        path("M393 176 C437 142 471 165 473 203 C480 263 453 318 399 339","none","#748a82",9),
        path("M393 176 C437 142 471 165 473 203 C480 263 453 318 399 339","none","#d7dbc8",5.2),
        path("M106 162 Q172 163 216 151 Q250 141 282 150 Q325 162 400 160 L409 337 Q336 345 289 359 Q254 372 221 360 Q163 343 102 342Z","url(#fabric)","#597976",3.0),
        path("M108 163 Q179 162 217 152 Q250 142 282 151 Q342 164 399 161 L400 177 Q338 178 278 168 Q250 160 220 167 Q166 179 107 177Z","#cad9c8","#88a7a0",1.5),
        path("M170 170 Q220 166 243 158 Q257 155 276 160 Q296 163 318 166","none","#93a6a0",2.4),
        *[path(f"M110 {v} Q163 {v+1} 219 {v+11} Q251 {v+17} 285 {v+10} Q342 {v-1} 400 {v-5} L400 {v+3} Q337 {v+12} 285 {v+22} Q251 {v+30} 219 {v+23} Q154 {v+10} 109 {v+8}Z","#80a8a8","#729b9c",1.5)+
          path(f"M111 {v} Q165 {v-1} 219 {v+10} Q252 {v+18} 286 {v+9} Q351 {v-3} 398 {v-6}","none","#bed3c6",2.6) for v in (203,242,281)],
        path("M101 327 Q164 326 223 346 Q253 357 286 346 Q344 327 407 324 L409 337 Q339 345 288 360 Q254 372 220 360 Q164 342 102 342Z","#b7cec4","#81a19b",1.5),
        path("M105 163 L117 163 L113 338 L102 340Z M389 161 H400 L408 334 L396 335Z","#c4d4c8","#8aa6a0",1.5),
        *[circle(x(i),179+i*13,1.6,"#8da7a0") for x in (lambda j:111-j*.25,lambda j:395+j*.40) for i in range(12)],
    ])

ASSETS=[
    ("mobility-cane","Long white mobility cane with roller tip","white mobility cane long cane vision visual impairment handle hand loop wrist strap roller ball tip tactile accessibility",cane),
    ("walking-stick","Adjustable walking stick with a curved handle","walking stick cane walking aid mobility adjustable height adjustment holes ferrule curved crook handle",walking_stick),
    ("forearm-crutch","Single forearm crutch with cuff and handgrip","forearm crutch elbow crutch mobility walking aid cuff grip rubber ferrule adjustable shaft",crutch),
    ("hearing-aid","Behind-the-ear hearing aid with ear mould","hearing aid BTE behind ear earmould ear mold tube acoustic hearing device accessibility audiology",hearing_aid),
    ("pleated-face-covering","Pleated face covering with attached ear loops","face covering pleated face mask surgical style ear elastic loops nose wire accessibility clothing",mask),
]

def assets():
    for key,title,tags,draw in ASSETS:
        yield {"id":"access-"+key,"title":title,"kind":"cutout","tags":list(dict.fromkeys(tags.lower().split())),
               "svg":'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><defs>'+definitions+'</defs>'+draw()+'</svg>'}
