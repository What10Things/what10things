#!/usr/bin/python3
"""Bake clipped map geometry from the archived release using GDAL, pyproj and Pillow."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import gzip
import hashlib
import json
import math
from pathlib import Path
from types import SimpleNamespace
import re
import unicodedata

from osgeo import gdal, ogr, osr
from PIL import ImageFont
from pyproj import Geod, Proj

ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT = 652, 680
GEOD = Geod(ellps='WGS84')
GEOGRAPHIC = osr.SpatialReference()
GEOGRAPHIC.ImportFromEPSG(4326)
GEOGRAPHIC.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
# Spans narrower than a territory's entire global footprint are named on-screen.
FOCUS = {
    'USA':('Contiguous states',(-126,23,-65,51)), 'FRA':('Metropolitan France',(-6,41.1,10,52)),
    'NOR':('Mainland and coastal islands',(3,55,32,72)), 'PRT':('Mainland Portugal',(-11,36,-5,43)),
    'NLD':('European Netherlands',(3,49,8,55)), 'NZL':('Main islands',(165,-48,180,-33)),
    'AUS':('Mainland and Tasmania',(110,-45,155,-9)), 'ESP':('Peninsula and Balearic Islands',(-10,36,5,45)),
    'ECU':('Mainland Ecuador',(-82,-6,-74,2)), 'CHL':('South American mainland and coast',(-78,-58,-65,-16)),
    'FJI':('Main archipelago',(176,-20.5,184,-15.4)), 'KIR':('Gilbert Islands',(170,-3.5,177,4.5)),
    'SYC':('Inner islands',(54.7,-5,56.2,-3.5)), 'COK':('Southern island group',(-161,-23,-156,-18)),
    'PYF':('Society Islands',(-155,-18.1,-148,-15)), 'MUS':('Mauritius and nearby islets',(57,-21,58.2,-19)),
}
COUNTRY_NAMES={'USA':'United States','CHN':'China','TUR':'Türkiye','CZE':'Czechia','CIV':'Côte d’Ivoire','TLS':'Timor-Leste','CPV':'Cabo Verde','FSM':'Micronesia','COD':'Democratic Republic of the Congo','VCT':'Saint Vincent and the Grenadines'}
SUBREGIONS = {'FSM': 'Federated States of Micronesia'}
EXTRA = {'PSX','KOS','SAH','ATA','PRI','GUM','BMU','FRO','NCL','PYF','COK','NIU','ISR'}
SKIP = {'ALD','SXM','GGY','JEY','CYN','SOL','KAS','ATC'}
DETAILED_ISLANDS = {'FJI','KIR','FSM','MHL','TON','TUV','MDV','VUT','PLW','COK','PYF','SYC','BHS','SLB'}
PHYSICAL = [
 ('river','Amazon River','South America','Amazonas'), ('river','Danube','Europe','Danube'),
 ('river','Yangtze','Asia','Yangtze'), ('river','Mekong','Asia','Mekong'),
 ('river','Mississippi River','North America','Mississippi'), ('river','Niger River','Africa','Niger'),
 ('river','Indus River','Asia','Indus'), ('river','Congo River','Africa','Congo'),
 ('river','River Thames','Europe','Thames'),
 ('lake','Lake Baikal','Asia','Lake Baikal'), ('lake','Lake Victoria','Africa','Lake Victoria'),
 ('lake','Lake Superior','North America','Lake Superior'), ('lake','Lake Titicaca','South America','Lago Titicaca'),
 ('lake','Lake Malawi','Africa','Lake Malawi'), ('lake','Lake Geneva','Europe','Lake Geneva'),
]
LOCATIONS = {'alaska':('Alaska','USA',(-190,51,-129,73)),'hawaii':('Main Hawaiian Islands','USA',(-161.2,18.5,-154.5,22.5))}
LAND = ('#d8daae','#d6c79c','#cbd3ad','#e0d7ad','#bdd0b1','#d8cda8')
FONT_PATH='/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
LABEL_FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def read(stem):
    return json.loads(gzip.decompress((ROOT/'sources'/(stem+'.geojson.gz')).read_bytes()))['features']
def slug(name):
    chars=unicodedata.normalize('NFKD',name.replace('’','').replace("'",''))
    return re.sub(r'[^a-z0-9]+','-',chars.encode('ascii','ignore').decode().lower()).strip('-')
def compact(n):
    return str(int(round(n*10))) if abs(n)>1e8 else str(round(n,1)).removesuffix('.0')
def box(x0,y0,x1,y1):
    ring=ogr.Geometry(ogr.wkbLinearRing)
    for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)]:ring.AddPoint_2D(x,y)
    poly=ogr.Geometry(ogr.wkbPolygon);poly.AddGeometry(ring);return poly
def bounds(g):
    a,b,c,d=g.GetEnvelope();return a,c,b,d
def intersects(a,b):
    return a[0]<=b[2] and a[2]>=b[0] and a[1]<=b[3] and a[3]>=b[1]
def surrounds(a,b):
    return a[0]<=b[0] and a[1]<=b[1] and a[2]>=b[2] and a[3]>=b[3]
def pieces(g):
    typ=g.GetGeometryName()
    if typ in ('POLYGON','LINESTRING','LINEARRING'):yield g
    else:
        for i in range(g.GetGeometryCount()):yield from pieces(g.GetGeometryRef(i))
class Feature:
    def __init__(self,record):
        self.prop=record['properties']
        g=ogr.CreateGeometryFromJson(json.dumps(record['geometry']))
        self.parts=[(bounds(p),p.Clone()) for p in pieces(g)]
def focal_parts(feature,extent=None):
    if not extent:return feature.parts
    def match(b):
        x,y=(b[0]+b[2])/2,(b[1]+b[3])/2
        return any(extent[0]<=x+k<=extent[2] for k in (-360,0,360)) and extent[1]<=y<=extent[3]
    return [(b,g) for b,g in feature.parts if match(b)]
def points(g):
    if g.GetGeometryName() in ('LINESTRING','LINEARRING'):return g.GetPoints()
    return g.GetGeometryRef(0).GetPoints()
def longitude_mid(xs):
    values=sorted([(x+360)%360 for x in xs])
    gaps=[((values[(i+1)%len(values)]-v)%360,i) for i,v in enumerate(values)]
    size,i=max(gaps);return (values[i]+size/2)%360-180
def projection(lon,lat):
    return f'+proj=laea +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m +no_defs'
def transform(proj):
    crs=osr.SpatialReference();crs.ImportFromProj4(proj.srs)
    crs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    return osr.CoordinateTransformation(GEOGRAPHIC,crs)
def get_view(parts,identifier):
    coords=[p for _,g in parts for p in points(g)]
    lon=longitude_mid([p[0] for p in coords]);lat=(max(p[1] for p in coords)+min(p[1] for p in coords))/2
    if identifier=='ATA':lon,lat=0,-90
    if identifier=='RUS':lon,lat=98,67
    if identifier=='CAN':lon,lat=-99,64
    proj=Proj(projection(lon,lat))
    xx,yy=proj([p[0] for p in coords],[p[1] for p in coords])
    left,right,bottom,top=min(xx),max(xx),min(yy),max(yy)
    minimum=205000 if identifier=='VAT' else 2700
    scale=min(WIDTH*.77/max(right-left,1),HEIGHT*.78/max(top-bottom,1),WIDTH/minimum)
    return View(proj,scale,(left+right)/2,(bottom+top)/2,lon,lat)
class View:
    def __init__(self,proj,scale,cx,cy,lon,lat):
        self.proj,self.scale,self.cx,self.cy,self.lon,self.lat=proj,scale,cx,cy,lon,lat
        self.tx=transform(proj)
        self.world=(cx-WIDTH/(2*scale),cy-HEIGHT/(2*scale),cx+WIDTH/(2*scale),cy+HEIGHT/(2*scale))
        self.rect=box(*self.world)
        # A geodetic envelope is only a coarse candidate filter. Final clipping
        # always happens in the regional equal-area projection.
        a,b,c,d=self.world
        xy=[(a+(c-a)*s/12,b+(d-b)*t/12) for s in range(13) for t in range(13) if s in (0,12) or t in (0,12)]
        corners=[proj(x,y,inverse=True) for x,y in xy]
        west=min((x-lon+180)%360-180 for x,y in corners)-2
        east=max((x-lon+180)%360-180 for x,y in corners)+2
        low=max(-90,min(y for x,y in corners)-2);high=min(90,max(y for x,y in corners)+2)
        for pole in (-90,90):
            x,y=proj(lon,pole)
            if a<=x<=c and b<=y<=d:
                west,east=-180,180
                if pole<0:low=-90
                else:high=90
        self.windows=[]
        for shift in (-360,0,360):
            l=max(-180,lon+west+shift);r=min(180,lon+east+shift)
            if l<r:self.windows.append(((l,low,r,high),box(l,low,r,high)))
        self.km=WIDTH/scale/1000
    def pixel(self,x,y):
        return (x-self.cx)*self.scale+WIDTH/2,(self.cy-y)*self.scale+HEIGHT/2
    def project(self,x,y):
        return self.pixel(*self.proj(x,y))
    def invert(self,x,y):
        return self.proj((x-WIDTH/2)/self.scale+self.cx,(HEIGHT/2-y)/self.scale+self.cy,inverse=True)
    def clip(self,feature):
        results=[]
        for env,g in feature.parts:
            for win,clip in self.windows:
                if not intersects(win,env):continue
                if surrounds(win,env):
                    part=g.Clone()
                else:
                    part=g.Intersection(clip) if g.IsValid() else g.MakeValid().Intersection(clip)
                if part is None or part.IsEmpty():continue
                part.Transform(self.tx)
                if not intersects(self.world,bounds(part)):continue
                if not surrounds(self.world,bounds(part)):
                    if not part.IsValid():part=part.MakeValid()
                    part=part.Intersection(self.rect)
                if part is None or part.IsEmpty():continue
                for q in pieces(part):
                    if q.IsEmpty():continue
                    candidate=q.SimplifyPreserveTopology(.47/self.scale)
                    if candidate is not None and not candidate.IsEmpty():
                        results.extend(piece.Clone() for piece in pieces(candidate))
        return results

def paths(geoms,v,kind='polygon'):
    out=[]
    for g in geoms:
        if kind=='polygon':
            if g.GetGeometryName()!='POLYGON' or g.GetArea()*v.scale*v.scale<.22:continue
            rings=[g.GetGeometryRef(i) for i in range(g.GetGeometryCount())]
        else:
            if g.GetGeometryName() not in ('LINESTRING','LINEARRING') or g.Length()*v.scale<1:continue
            rings=[g]
        for ring in rings:
            coords=[v.pixel(x,y) for x,y,*_ in ring.GetPoints()]
            if kind=='polygon' and len(coords)>1:coords=coords[:-1]
            if len(coords)<(3 if kind=='polygon' else 2):continue
            out.append('M'+' '.join(compact(x)+','+compact(y) for x,y in coords)+('Z' if kind=='polygon' else ''))
    return ''.join(out)
def packed_geometry(feature,view,kind='polygon'):
    geoms=view.clip(feature)
    return paths(geoms,view,kind),geoms

def world_spec():
    land=[Feature(f) for f in read('world')]
    result={}
    for center in (0,180):
        proj=Proj(f'+proj=eqearth +lon_0={center} +datum=WGS84 +units=m')
        limit=proj(center+179.99999,0)[0]
        scale=144/(limit*2)
        def svgpos(lon,lat,edge=False):
            # Longitude at the antipodal meridian needs a signed approach.
            d=(lon-center+180)%360-180
            if edge:d=max(-179.999,min(179.999,lon-center))
            x,y=proj(center+d,lat)
            return compact(72+x*scale)+','+compact(38-y*scale)
        def path(points):
            return 'M'+' '.join(svgpos(x,y,True) for x,y in points)+'Z'
        cuts=[(-180,180,0)] if center==0 else [(0,180,0),(-180,0,360)]
        lines=[]
        for a,b,shift in cuts:
            win=box(a,-90,b,90)
            for f in land:
                for env,g in f.parts:
                    if not intersects((a,-90,b,90),env):continue
                    part=g.Intersection(win) if not surrounds((a,-90,b,90),env) else g
                    for piece in pieces(part):
                        if piece.GetGeometryName()!='POLYGON':continue
                        q=piece.SimplifyPreserveTopology(1.0)
                        for i in range(q.GetGeometryCount()):
                            ring=q.GetGeometryRef(i)
                            lines.append(path([(x+shift,y) for x,y,*_ in ring.GetPoints()[:-1]]))
        frame=path([(center-180,lat) for lat in range(-90,91,5)]+[(center+180,lat) for lat in range(90,-91,-5)])
        result[str(center)]=[frame,''.join(lines)]
    return result

def build_data():
    global LOW,HIGH,LAKES,RIVERS,CITIES,SEAS,PHYSICAL_LABELS
    LOW={f['properties']['ADM0_A3']:Feature(f) for f in read('admin0-50')}
    HIGH={f['properties']['ADM0_A3']:Feature(f) for f in read('admin0-10')}
    RIVERS=[Feature(f) for f in read('rivers')]
    LAKES=[Feature(f) for f in read('lakes')]
    CITIES=read('cities')
    PHYSICAL_LABELS=[]
    for raw in read('physical-labels'):
        p=raw['properties']
        if p['FEATURECLA'] not in ('Island','Range/mtn','Desert','Plateau','Delta','Island group'):continue
        name=p.get('NAME_EN') or p.get('NAME')
        if not name or len(name)>25:continue
        entry=Feature(raw)
        env,g=max(entry.parts,key=lambda pair:pair[1].GetArea())
        anchor=g.PointOnSurface()
        PHYSICAL_LABELS.append((p['SCALERANK'],p['FEATURECLA'],name,env,(anchor.GetX(),anchor.GetY())))
    SEAS=[Feature(f) for f in sorted(read('seas'),key=lambda e:-e['properties']['scalerank'])]
def specs():
    items=[]
    for code,f in LOW.items():
        p=f.prop
        if code in SKIP or not (code in EXTRA or p['TYPE'] in ('Sovereign country','Country','Sovereignty')):continue
        title=COUNTRY_NAMES.get(code,p['NAME_EN'])
        items.append((code,'country',title,p['CONTINENT'],code))
    for key,(name,code,_) in LOCATIONS.items():items.append((key,'region',name,'North America',code))
    for k,title,region,match in PHYSICAL:items.append((slug(title),k,title,region,match))
    return items
def get_target(spec):
    key,kind,title,region,match=spec
    subtitle=''
    if kind in ('country','region'):
        if kind=='region':
            extent=LOCATIONS[key][2]
        else:
            subtitle,extent=FOCUS.get(key,('',None))
        fine=HIGH.get(match,LOW[match])
        subject=focal_parts(fine,extent)
        if not subject:raise ValueError((key,'empty selected geometry'))
        initial=get_view(subject,key)
        use_high=initial.km<720 or key in DETAILED_ISLANDS
        collection=HIGH if use_high else LOW
        sub=focal_parts(collection.get(match,LOW[match]),extent)
        v=get_view(sub,key)
        targets=[collection.get(match,LOW[match])]
        return v,targets,collection,('Location within Italy' if key=='VAT' else subtitle)
    group=RIVERS if kind=='river' else LAKES
    targets=[f for f in group if f.prop.get('name')==match or f.prop.get('name_en')==match]
    if not targets:raise ValueError((key,match))
    sub=[row for f in targets for row in f.parts]
    v=get_view(sub,key)
    return v,targets,HIGH if v.km<720 else LOW,subtitle
def longest_point(geos,v):
    polys=[g for g in geos if g.GetGeometryName()=='POLYGON']
    if not polys:return 0,(0,0)
    big=max(polys,key=lambda g:g.GetArea())
    size=big.GetArea()*v.scale*v.scale
    p=big.PointOnSurface()
    return size,v.pixel(p.GetX(),p.GetY())
def collision(rect,placed,margin=5):
    a,b,c,d=rect
    return any(not (c+margin<x or a>z+margin or d+margin<y or b>w+margin) for x,y,z,w in placed)
def label_bounds(name,x,y,font,align):
    length=font.getlength(name)
    left=x if align=='start' else x-length/2 if align=='middle' else x-length
    return left,y-font.size,left+length,y+4
def inside(b):
    return 12<b[0] and b[2]<WIDTH-12 and 12<b[1] and b[3]<HEIGHT-12
def grid(v):
    degrees=math.degrees(WIDTH/v.scale/6371000)/4
    step=min((.002,.005,.01,.025,.05,.1,.25,.5,1,2,5,10,15,30,45,60),key=lambda x:abs(math.log(max(.0001,degrees)/x)))
    paths_=[]
    for mode in ('x','y'):
        seen=set()
        for ext,_ in v.windows:
            west,south,east,north=ext
            low,high=(west,east) if mode=='x' else (south,north)
            first=math.ceil(low/step)
            for index in range(first,math.floor(high/step)+1):
                fixed=index*step
                if mode=='x' and abs(fixed)==180:fixed=180
                if mode=='x' and fixed in seen:continue
                if mode=='x':seen.add(fixed)
                start,end=(south,north) if mode=='x' else (west,east)
                n=max(5,math.ceil((end-start)/min(1.8,max(step/3,.001))))
                xy=[v.project(fixed,start+(end-start)*j/n) if mode=='x' else v.project(start+(end-start)*j/n,fixed) for j in range(n+1)]
                trimmed=[]
                for x,y in xy:
                    if -WIDTH<x<2*WIDTH and -HEIGHT<y<2*HEIGHT:trimmed.append((x,y))
                    elif len(trimmed)>1:
                        paths_.append(curve(trimmed));trimmed=[]
                if len(trimmed)>1:paths_.append(curve(trimmed))
    return ''.join(paths_)
def curve(xy):
    g=ogr.Geometry(ogr.wkbLineString)
    for x,y in xy:g.AddPoint_2D(x,y)
    s=g.Simplify(.38)
    return 'M'+' '.join(compact(x)+','+compact(y) for x,y,*_ in s.GetPoints())
def make_chart(spec):
    key,kind,title,region,match=spec
    v,targets,collection,subtitle=get_target(spec)
    country=kind in ('country','region')
    lands=[];others=[];all_land=[];subject_land=[];hero=[];dots=[]
    for code,f in collection.items():
        path,geos=packed_geometry(f,v)
        if not path and not geos:continue
        if country and code==match and (key in FOCUS or key in LOCATIONS):
            extent=LOCATIONS[key][2] if key in LOCATIONS else FOCUS[key][1]
            chosen=focal_parts(f,extent); chosen_ids={id(g) for b,g in chosen}
            outside=[(b,g) for b,g in f.parts if id(g) not in chosen_ids]
            if outside:
                rest,_=packed_geometry(SimpleNamespace(parts=outside),v)
                if rest:lands.append([int(f.prop.get('MAPCOLOR7') or 0)%len(LAND),rest])
            path,geos=packed_geometry(SimpleNamespace(parts=chosen),v)
        all_land.extend(g for g in geos if g.GetGeometryName()=='POLYGON')
        if country and code==match:
            subject_land.extend(g for g in geos if g.GetGeometryName()=='POLYGON')
            # Join fragments cut on the source antimeridian before drawing ink edges.
            if geos and any(abs(abs(b[0])-180)<.0003 or abs(abs(b[2])-180)<.0003 for b,_ in f.parts):
                group=ogr.Geometry(ogr.wkbMultiPolygon)
                for g in geos:
                    if g.GetGeometryName()=='POLYGON':group.AddGeometry(g)
                if group.GetGeometryCount():
                    joined=group.UnionCascaded()
                    if joined is not None:
                        # Remove zero-width boundary slits leading to the pole or seam.
                        radius=.45/v.scale
                        joined=joined.Buffer(radius,3).Buffer(-radius,3).SimplifyPreserveTopology(radius)
                        path=paths(list(pieces(joined)),v)
            if path:hero.append(path)
            if key=='VAT':dots.append(v.project(f.prop['LABEL_X'],f.prop['LABEL_Y']))
            if key in DETAILED_ISLANDS:
                for g in geos:
                    area,xy=longest_point([g],v)
                    if 0<area<8 and inside((xy[0]-3,xy[1]-3,xy[0]+3,xy[1]+3)) and all(math.dist(xy,old)>10 for old in dots):
                        dots.append(xy)
            continue
        if path:
            lands.append([int(f.prop.get('MAPCOLOR7') or 0)%len(LAND),path])
            size,(x,y)=longest_point(geos,v)
            label=COUNTRY_NAMES.get(code,f.prop.get('NAME_EN',f.prop['NAME']))
            label={'Democratic Republic of the Congo':'DR Congo','Republic of the Congo':'Republic of the Congo','Central African Republic':'Central African Rep.'}.get(label,label)
            if size>5600 and len(label)<=24:others.append((size,label,x,y,max((g for g in geos if g.GetGeometryName()=='POLYGON'),key=lambda g:g.GetArea())))
    target_geoms=[]
    if not country:
        for f in targets:
            path,geo=packed_geometry(f,v,'line' if kind=='river' else 'polygon')
            if path:hero.append(path)
            target_geoms.extend(geo)
    if not hero and not dots:raise ValueError((key,'no visible subject'))
    lakes=[];rivers=[];lake_shapes=list(target_geoms) if kind=='lake' else []
    if v.km>52:
        rank_limit=3 if v.km>4300 else (4 if v.km>1800 else 6)
        for f in LAKES:
            if kind=='lake' and f in targets:continue
            if f.prop['scalerank']>rank_limit+1:continue
            path,geo=packed_geometry(f,v)
            if path:
                lakes.append(path);lake_shapes.extend(geo)
        for f in RIVERS:
            if f in targets or f.prop['scalerank']>rank_limit:continue
            path,_=packed_geometry(f,v,'line')
            if path:rivers.append(path)
    labels=[]; used=[]
    font=ImageFont.truetype(LABEL_FONT,17)
    city_font=ImageFont.truetype(LABEL_FONT,16)
    ranked=sorted(CITIES,key=lambda f:(f['properties']['adm0_a3']==match,f['properties']['adm0cap'],f['properties']['pop_max']),reverse=True)
    for f in ranked:
        p=f['properties']
        if country and p['adm0_a3']!=match:continue
        if kind=='region' and key=='alaska' and p['name'] not in ('Anchorage','Juneau','Fairbanks'):continue
        if len(p['name'])>25:continue
        x,y=v.project(*f['geometry']['coordinates'][:2]); text=' '.join(p['name'].split())
        if not (30<x<WIDTH-30 and 35<y<HEIGHT-35):continue
        if slug(text)==slug(title):continue
        if target_geoms:
            pt=ogr.Geometry(ogr.wkbPoint);pt.AddPoint_2D((x-WIDTH/2)/v.scale+v.cx,(HEIGHT/2-y)/v.scale+v.cy)
            close_metres=max(5000,min(20000,v.km*15)) if kind=='river' else max(6000,min(35000,v.km*42))
            if min(geom.Distance(pt) for geom in target_geoms)>close_metres:continue
        if any(math.dist((x,y),(old[2],old[3]))<115 for old in labels if old[0]=='city'):continue
        for align,dx in [('start',8),('end',-8)]:
            r=label_bounds(text,x+dx,y-7,city_font,align)
            if inside(r) and not collision(r,used):
                labels.append(['city',text,round(x,1),round(y,1),align]);used.append(r);break
        if sum(l[0]=='city' for l in labels)>=(1 if country and v.km<450 else 2):break
    if country and v.km>=80:
        physical_font=ImageFont.truetype(FONT_PATH,16)
        likes=[]
        for rank,label_type,name,env,anchor in PHYSICAL_LABELS:
            if slug(title) in slug(name) or slug(name) in slug(title):continue
            x,y=v.project(*anchor)
            if not 32<x<WIDTH-32 or not 32<y<HEIGHT-32:continue
            # Label polygons are a publisher's approximate placement guides.
            # Show only the name; no invented outlines or elevations.
            xx,yy=v.proj(*anchor);pt=ogr.Geometry(ogr.wkbPoint);pt.AddPoint_2D(xx,yy)
            margin=4/v.scale
            if not any(intersects(bounds(g),(xx-margin,yy-margin,xx+margin,yy+margin)) and g.Distance(pt)<=margin for g in subject_land):continue
            west=v.project(env[0],anchor[1]);east=v.project(env[2],anchor[1])
            span=math.dist(west,east)
            if span<(24 if key in DETAILED_ISLANDS else 95) or span>WIDTH*1.18:continue
            likes.append((rank,-min(span,WIDTH),name,x,y))
        for _,_,name,x,y in sorted(likes):
            for dy in (3,-13,18):
                r=label_bounds(name,x,y+dy,physical_font,'middle')
                if not inside(r) or collision(r,used,9):continue
                labels.append(['feature',name,round(x,1),round(y+dy,1),'middle']);used.append(r);break
            if sum(l[0]=='feature' for l in labels)>=2:break
    def relevance(row):
        area,_,_,_,poly=row
        if target_geoms:
            distance=min(g.Distance(poly) for g in target_geoms)
            return (distance*v.scale>2,round(distance*v.scale/15),-area)
        return (False,0,-area)
    for _,text,px,py,geo in sorted(others,key=relevance):
        offsets=((0,0),(-42,0),(42,0),(0,40),(0,-40),(-40,42),(42,40),(-58,-39),(55,-42),(0,81),(-60,72),(60,76),(0,-84))
        for dx,dy in offsets:
            x,y=px+dx,py+dy
            r=label_bounds(text.upper(),x,y,font,'middle')
            if not inside(r) or collision(r,used,14):continue
            footprint=box((r[0]-WIDTH/2)/v.scale+v.cx,(HEIGHT/2-r[3])/v.scale+v.cy,
                          (r[2]-WIDTH/2)/v.scale+v.cx,(HEIGHT/2-r[1])/v.scale+v.cy)
            if not geo.Contains(footprint) or any(intersects(bounds(g),bounds(footprint)) and g.Intersects(footprint) for g in lake_shapes):continue
            labels.append(['neighbor',text,round(x,1),round(y,1),'middle']);used.append(r);break
        if sum(l[0]=='neighbor' for l in labels)>=4:break
    ocean=marine_label(v,all_land,used) if v.km>=120 else None
    if ocean:labels.append(ocean)
    cx,cy=v.invert(WIDTH/2,HEIGHT/2)
    framecentre=180 if abs(cx)>120 else 0
    world=Proj(f'+proj=eqearth +lon_0={framecentre} +datum=WGS84 +units=m')
    s=144/(world(framecentre+179.99999,0)[0]*2);wx,wy=world(cx,cy)
    distance=GEOD.inv(*v.invert(40,HEIGHT-22),*v.invert(140,HEIGHT-22))[2]/1000
    nearest=max(x*10**p for x in (1,2,5) for p in range(-3,6) if x*10**p<=distance*1.2)
    bar=round(100*nearest/distance,1)
    base=region if region!='Seven seas (open ocean)' else 'Oceania'
    if kind=='river':heading=f'{base} / River course'
    elif kind=='lake':heading=f'{base} / Lake'
    else:heading=base
    if country:
        sub=LOW[match].prop['SUBREGION']
        if sub in ('Caribbean','Melanesia','Micronesia','Polynesia'):heading=sub
    if key in ('RUS','TUR','KAZ'):heading='Eurasia'
    if key=='ATA':heading='Polar region'
    title_spec=title_layout(title)
    return {'id':'atlas-'+slug(title),'title':title,'type':kind,'region':region,'heading':heading,'focus':subtitle,
     'long_name':SUBREGIONS.get(key,''),'layout':title_spec,'scale':[bar,nearest],'position':[round(cx,4),round(cy,4)],
     'projection':'Lambert azimuthal equal-area','world':[framecentre,round(72+wx*s,1),round(38-wy*s,1)],
     'land':lands,'grid':grid(v),'hero':hero,'dots':[[round(x,1),round(y,1)] for x,y in dots],
     'lakes':''.join(lakes),'rivers':''.join(rivers),'labels':labels,'width_km':round(v.km,1)}
def marine_label(v,land,used):
    font=ImageFont.truetype(FONT_PATH,18)
    pts=[]
    for x in (116,190,265,342,420,493,550):
        for y in (92,186,289,385,489,586):
            xx=(x-WIDTH/2)/v.scale+v.cx; yy=(HEIGHT/2-y)/v.scale+v.cy
            mark=ogr.Geometry(ogr.wkbPoint);mark.AddPoint_2D(xx,yy)
            if any(surrounds(bounds(g),(xx,yy,xx,yy)) and g.Contains(mark) for g in land):continue
            lon,lat=v.invert(x,y); geo=ogr.Geometry(ogr.wkbPoint);geo.AddPoint_2D(lon,lat)
            for f in SEAS:
                name=f.prop.get('name_en') or f.prop['name']
                if len(name)>25:continue
                if any(surrounds(b,(lon,lat,lon,lat)) and g.Contains(geo) for b,g in f.parts):
                    pts.append((name,x,y));break
    counts=Counter(row[0] for row in pts)
    for name,_ in counts.most_common():
        same=[(x,y) for s,x,y in pts if s==name]
        if len(same)<3:continue
        ordered=sorted(same,key=lambda p:sum(math.dist(p,q) for q in same))
        for x,y in ordered:
            rect=label_bounds(name,x,y,font,'middle')
            # Avoid a label crossing land when the center alone falls offshore.
            if not inside(rect) or collision(rect,used,16):continue
            poly=box((rect[0]-WIDTH/2)/v.scale+v.cx,(HEIGHT/2-rect[3])/v.scale+v.cy,
                     (rect[2]-WIDTH/2)/v.scale+v.cx,(HEIGHT/2-rect[1])/v.scale+v.cy)
            if any(intersects(bounds(poly),bounds(g)) and poly.Intersects(g) for g in land):continue
            return ['water',name,x,y,'middle']
    return None
def title_layout(title):
    for sz in (57,52,47):
        if ImageFont.truetype(FONT_PATH,sz).getlength(title)<=465:return [sz,[title]]
    for sz in (57,52,47,43,38):
        f=ImageFont.truetype(FONT_PATH,sz)
        if f.getlength(title)<=465:return [sz,[title]]
        words=title.split()
        choices=[(' '.join(words[:i]),' '.join(words[i:])) for i in range(1,len(words))]
        valid=[p for p in choices if max(f.getlength(t) for t in p)<=466]
        if valid:
            pair=min(valid,key=lambda p:abs(f.getlength(p[0])-f.getlength(p[1])))
            return [sz,list(pair)]
    raise ValueError(('Cannot typeset',title))
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--only',nargs='*')
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--output',default='charts.json.gz')
    args=parser.parse_args()
    # GDAL validity checks may describe repaired rings on stderr. Empty inputs
    # or absent subjects raise explicit exceptions before output is committed.
    gdal.PushErrorHandler('CPLQuietErrorHandler')
    build_data()
    jobs=specs()
    if args.only:jobs=[j for j in jobs if j[0] in args.only]
    charts=[]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for chart in pool.map(make_chart,jobs,chunksize=1):charts.append(chart)
    charts.sort(key=lambda k:k['id'])
    out={'world':world_spec(),'charts':charts}
    data=json.dumps(out,ensure_ascii=False,separators=(',',':')).encode()
    (ROOT/args.output).write_bytes(gzip.compress(data,8,mtime=0))
    print(len(charts),'charts,',round(len(data)/1024/1024,1),'MB raw')
if __name__=='__main__':main()
