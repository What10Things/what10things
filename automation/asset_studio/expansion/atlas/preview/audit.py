"""Raster-audit every scene, produce a representative sheet and a digest report."""
import ctypes as c
import ctypes.util
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import build
def libfn(lib,name,restype,*args):
    fn=getattr(lib,name);fn.argtypes=list(args);fn.restype=restype;return fn
rs=c.CDLL(ctypes.util.find_library('rsvg-2'))
cr=c.CDLL(ctypes.util.find_library('cairo'))
go=c.CDLL(ctypes.util.find_library('gobject-2.0'))
ptr=c.c_void_p; ci=c.c_int; cd=c.c_double
handle=libfn(rs,'rsvg_handle_new_from_data',ptr,c.c_char_p,c.c_size_t,ptr)
render=libfn(rs,'rsvg_handle_render_cairo',ci,ptr,ptr)
release=libfn(go,'g_object_unref',None,ptr)
surface=libfn(cr,'cairo_image_surface_create',ptr,ci,ci,ci)
ctx=libfn(cr,'cairo_create',ptr,ptr);scale=libfn(cr,'cairo_scale',None,ptr,cd,cd)
getdata=libfn(cr,'cairo_image_surface_get_data',ptr,ptr)
flush=libfn(cr,'cairo_surface_flush',None,ptr)
close_ctx=libfn(cr,'cairo_destroy',None,ptr);close_surface=libfn(cr,'cairo_surface_destroy',None,ptr)
def raster(svg,w=216):
    h=w*16//9;payload=svg.encode();g=handle(payload,len(payload),None);sf=surface(0,w,h);ct=ctx(sf)
    scale(ct,w/720,h/1280)
    assert render(g,ct)
    flush(sf)
    im=Image.frombytes('RGBA',(w,h),c.string_at(getdata(sf),w*h*4),'raw','BGRA')
    close_ctx(ct);close_surface(sf);release(g)
    return im
select=['atlas-united-kingdom','atlas-fiji','atlas-alaska','atlas-antarctica','atlas-vatican-city','atlas-main-hawaiian-islands','atlas-saint-vincent-and-the-grenadines','atlas-lake-victoria','atlas-danube','atlas-brazil','atlas-mongolia','atlas-indonesia','atlas-russia','atlas-kiribati','atlas-lake-baikal','atlas-democratic-republic-of-the-congo','atlas-australia','atlas-united-states']
model=json.loads(gzip.decompress((root/'charts.json.gz').read_bytes()));charts={x['id']:x for x in model['charts']};seen=set();art=set();maps=set();sample={};total=0;rows=[]
for row in build.assets():
    id=row['id'];svg=row['svg'];chart=charts[id]
    assert re.fullmatch(r'atlas-[a-z0-9]+(?:-[a-z0-9]+)*',id) and id not in seen
    assert len(row['tags'])>=4 and row['source_revision']==build.SHA and row['license']=='Public domain'
    assert not re.search(r'<(?:script|foreignObject)\b|(?:href|src)=["\'](?:https?:|file:|//)',svg,re.I)
    xml=ET.fromstring(svg);assert xml.attrib['viewBox']=='0 0 720 1280'
    im=raster(svg);assert im.getchannel('A').getextrema()==(255,255)
    dig=sha256(im.tobytes()).hexdigest();assert dig not in art;art.add(dig)
    cartography=im.crop((12,76,204,278));map_hash=sha256(cartography.tobytes()).hexdigest()
    assert map_hash not in maps and len(cartography.getcolors(100000))>180;maps.add(map_hash)
    seen.add(id);total+=1
    rows.append({'id':id,'pixel_sha256_at_216':dig,'map_only_sha256':map_hash})
    if id in select:sample[id]=raster(svg,360).convert('RGB')
    if id in ('atlas-united-kingdom','atlas-fiji','atlas-antarctica'):
        assert len(chart['hero']) and chart['width_km']<7200
    if id=='atlas-fiji':assert 178<chart['position'][0]<=180 and 400<chart['width_km']<800
    if id=='atlas-united-kingdom':assert -5<chart['position'][0]<0 and 1100<chart['width_km']<1800
assert total==230 and len(sample)==len(select)
sheet=Image.new('RGB',(220*6,407*3),'#d9d5c6');draw=ImageDraw.Draw(sheet)
for i,id in enumerate(select):
    im=sample[id];im.save(root/'preview'/(id+'.jpg'),quality=91)
    x,y=i%6*220,i//6*407
    sheet.paste(im.resize((216,384),Image.Resampling.LANCZOS),(x,y))
    draw.text((x+2,y+387),charts[id]['title'],fill='#23423c')
sheet.save(root/'preview'/'contact.jpg',quality=93)
source=json.loads((root/'sources'/'provenance.json').read_text())
for fil in source['files']:
    assert sha256(gzip.decompress((root/'sources'/fil['file']).read_bytes())).hexdigest()==fil['sha256_uncompressed']
report={'count':total,'types':dict(Counter(c['type'] for c in charts.values())),'release':source['release'],'revision':build.SHA,'archive_files_verified':len(source['files']),'unique_scene_renders':len(art),'unique_map_crops':len(maps),'rows':rows}
(root/'preview'/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
print({k:v for k,v in report.items() if k!='rows'})
