"""Generate portrait locator plates from the included, preprojected Natural Earth data."""
import gzip
import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
SHA = 'f1890d9f152c896d250a77557a5751a93d494776'
SOURCE = 'Natural Earth'
LICENSE = 'Public domain'
SOURCE_URL = 'https://github.com/nvkelso/natural-earth-vector/tree/' + SHA
PALETTE = ('#d8daae','#d6c79c','#cbd3ad','#e0d7ad','#bdd0b1','#d8cda8')
INK = '#123e43'
HIGHLIGHT = '#e77957'
SANS = "DejaVu Sans, sans-serif"
SERIF = "DejaVu Serif, Georgia, serif"

def text(x,y,body,size,fill,family=SANS,**style):
    attrs=' '.join(f'{k.replace("_","-")}="{v}"' for k,v in style.items())
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{fill}" {attrs}>{escape(str(body))}</text>'

def path(d,fill,stroke='none',width=1):
    return f'<path d="{d}" fill="{fill}" fill-rule="evenodd" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'

def make_svg(chart,world):
    title=chart['title']
    v=[f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="1280" viewBox="0 0 720 1280" role="img"><title>{escape(title)} geographic locator</title>',
       '<desc>Made with Natural Earth, release 5.1.2. The regional view uses a Lambert azimuthal equal-area projection and the world locator uses Equal Earth. Administrative boundaries follow the historical source release.</desc>',
       '<defs><linearGradient id="night" x2=".85" y2="1" gradientUnits="objectBoundingBox"><stop stop-color="#184a4c"/><stop offset=".56" stop-color="#103c43"/><stop offset="1" stop-color="#102f38"/></linearGradient>',
       '<linearGradient id="water" x1="0" y1="0" x2="1" y2="1" gradientUnits="objectBoundingBox"><stop stop-color="#a2cfca"/><stop offset="1" stop-color="#72aaa9"/></linearGradient>',
       '<clipPath id="map"><rect x="0" y="0" width="652" height="680" rx="8"/></clipPath></defs>',
       '<rect width="720" height="1280" fill="url(#night)"/>',
       '<path d="M34 53H686" stroke="#5c8180" stroke-width="1"/>',
       '<path d="M34 53H92" stroke="#efac70" stroke-width="3"/>',
       text(38,88,chart['heading'].upper(),15,'#aed0c4',font_weight='bold',letter_spacing='1.65')]
    gcenter,gx,gy=chart['world']
    globe=world[str(gcenter)]
    v.extend(['<g transform="translate(532 101)">',path(globe[0],'#2b6264','#83aaa1',1),path(globe[1],'#9eb691'),
              f'<circle cx="{gx}" cy="{gy}" r="5.2" fill="none" stroke="#183f43" stroke-width="2.6"/>',
              f'<circle cx="{gx}" cy="{gy}" r="4" fill="#f69d69" stroke="#fff2d1" stroke-width="1.1"/></g>'])
    size,lines=chart['layout']
    if len(lines)==1:
        v.append(text(34,174,lines[0],size,'#fff0cf',SERIF,letter_spacing='-1.1'))
    else:
        for i,line in enumerate(lines):
            v.append(text(34,139+i*size*.99,line,size,'#fff0cf',SERIF,letter_spacing='-1.1'))
    if chart['focus']:
        v.append(text(38,220,chart['focus'],18,'#bad3c7'))
    v.extend(['<rect x="31" y="245" width="658" height="686" rx="11" fill="#15383c" stroke="#b1b297" stroke-width="1"/>',
              '<g transform="translate(34 248)" clip-path="url(#map)">',
              '<rect width="652" height="680" fill="url(#water)"/>'])
    for color,geometry in chart['land']:
        v.append(path(geometry,PALETTE[color], '#748675',1.2))
    if chart['hero'] and chart['type'] in ('country','region'):
        for shape in chart['hero']:v.append(path(shape,HIGHLIGHT,'#633f36',2.4))
    v.append('<g opacity=".29">'+path(chart['grid'],'none','#668e88',.78)+'</g>')
    if chart['lakes']:v.append(path(chart['lakes'],'#9dcac5','#6eaaa8',.7))
    if chart['rivers']:v.append(path(chart['rivers'],'none','#69a5a4',1.3))
    if chart['type']=='lake':
        for shape in chart['hero']:
            v.append(path(shape,'#2c8590','#fff0cf',5.2))
            v.append(path(shape,'#2c8590','#195866',2.3))
    if chart['type']=='river':
        for shape in chart['hero']:v.append(path(shape,'none','#fff4d5',7.4))
        for shape in chart['hero']:v.append(path(shape,'none','#9d4435',4.1))
    for x,y in chart['dots']:
        if chart['id']=='atlas-vatican-city':
            v.append(f'<circle cx="{x}" cy="{y}" r="8" fill="#fff1ce" stroke="#6d4037" stroke-width="2"/>')
        v.append(f'<circle cx="{x}" cy="{y}" r="2.8" fill="{HIGHLIGHT}" stroke="#633f36" stroke-width=".9"/>')
    for kind,name,x,y,anchor in chart['labels']:
        if kind=='water':
            v.append(text(x,y,name,18,'#2f6468',SERIF,font_style='italic',text_anchor=anchor))
        elif kind=='feature':
            v.append(text(x,y,name,16,'#613f37',SERIF,font_style='italic',text_anchor=anchor,stroke='#f5d5a8',stroke_width='2.4',stroke_linejoin='round'))
            v.append(text(x,y,name,16,'#613f37',SERIF,font_style='italic',text_anchor=anchor))
        elif kind=='city':
            dx=8 if anchor=='start' else -8
            v.append(f'<circle cx="{x}" cy="{y}" r="3.7" fill="#263c39" stroke="#f9ebc6" stroke-width="1.3"/>')
            # Two passes work on SVG engines without paint-order support.
            v.append(text(x+dx,y-7,name,16,'#28443f',stroke='#f5e5bf',stroke_width='3.6',stroke_linejoin='round',text_anchor=anchor))
            v.append(text(x+dx,y-7,name,16,'#28443f',text_anchor=anchor))
        else:
            v.append(text(x,y,name.upper(),16.6,'#455a50',text_anchor=anchor,letter_spacing='.5'))
    v.extend(['</g>','<rect x="34" y="248" width="652" height="680" rx="8" fill="none" stroke="#cfceb1" stroke-width="1"/>'])
    bar,dist=chart['scale']
    units=f'{int(dist*1000)} m' if dist<1 else f'{dist:g} km'
    v.extend([f'<path d="M38 959V966H{38+bar}V959" fill="none" stroke="#d5d5b8" stroke-width="2"/>',
              text(41+bar,967,units,15,'#c7d7be'),text(684,967,'Made with Natural Earth',15,'#aac2b7',text_anchor='end'),
              '</svg>'])
    return ''.join(v)

def assets():
    data=json.loads(gzip.decompress((ROOT/'charts.json.gz').read_bytes()))
    for chart in data['charts']:
        name=chart['title'];kind=chart['type']
        aliases={'Türkiye':['Turkey'],'Micronesia':['Federated States of Micronesia'],'United Kingdom':['UK','Britain'],'United States':['USA','US','United States of America'],'Main Hawaiian Islands':['Hawaii','Hawaiian archipelago'],'Côte d’Ivoire':['Ivory Coast'],'Czechia':['Czech Republic'],'Cabo Verde':['Cape Verde'],'Timor-Leste':['East Timor']}.get(name,[])
        categories={'country':['country locator','territory'],'region':['region locator'],'lake':['freshwater','lake'],'river':['river course','hydrology']}
        tags=['geography','atlas','map',chart['region'],name,*categories[kind],*aliases]
        if chart['focus']:tags.append(chart['focus'])
        yield {'id':chart['id'],'title':f'{name} — {chart["focus"] or ("river course" if kind=="river" else "geographic locator")}','kind':'scene',
               'tags':list(dict.fromkeys(t.lower() for t in tags)),'source':'Natural Earth contributors','license':LICENSE,'source_url':SOURCE_URL,'source_revision':SHA,'credit_line':'Made with Natural Earth.',
               'svg':make_svg(chart,data['world'])}
