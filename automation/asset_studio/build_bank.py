"""Materialise the approved inventory before the daily renderer needs it."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
from xml.etree import ElementTree

from PIL import Image

BASE = Path(__file__).resolve().parent
PACKS = {'people':'People and crowds', 'hands':'Hand actions', 'transport':'Transport',
         'places':'Locations', 'world':'Landscapes and nature', 'props':'Everyday and science props'}
LABELS = {'people':'people', 'hands':'hands', 'transport':'transport', 'places':'locations',
          'world':'environment', 'props':'props'}
STUDIO = 'What10Things studio'
REPO = 'https://github.com/What10Things/what10things'
DIR = 'automation/popup_books/production/assets/bank'
SAFE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')

def digest(path):
    with path.open('rb') as stream:
        return sha256(stream.read()).hexdigest()

def write_json(path, data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def source_module(pack):
    spec = importlib.util.spec_from_file_location('illustrations_'+pack, BASE/'packs'/pack/'build.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def prepare_inventory(selected, model_root, hero_dir):
    rows=[]
    vectors={}
    for pack,label in PACKS.items():
        for item in source_module(pack).assets():
            row = dict(id=item['id'], title=item['title'], category=LABELS[pack], family=label,
                       kind=item['kind'], tags=list(dict.fromkeys([*item['tags'], LABELS[pack]])),
                       source=STUDIO, license='Project artwork', origin='studio-vector',
                       source_url=REPO, width=512, height=512)
            if row['kind']=='scene': row.update(width=720,height=1280)
            row['path']=f"art/{row['category']}/{row['id']}.svg"
            svg=item['svg']
            element=ElementTree.fromstring(svg)
            if list(map(float,element.attrib['viewBox'].split())) != [0,0,row['width'],row['height']]:
                raise ValueError('Incorrect SVG viewport for '+row['id'])
            if re.search(r'<(?:script|foreignObject)\b|(?:href|src)=["\'](?:https?:|file:|//)',svg,re.I):
                raise ValueError('External or executable SVG resource: '+row['id'])
            vectors[row['id']]=svg
            rows.append(row)
    if hero_dir and (hero_dir/'plates.json').exists():
        for spec in json.loads((hero_dir/'plates.json').read_text()):
            src=hero_dir/(spec['id']+'.webp')
            with Image.open(src) as im:
                width,height=im.size
            kind=spec.get('kind','scene')
            if kind=='scene' and height*9 != width*16: raise ValueError('Hero plate is not 9:16: '+str(src))
            category='illustrated-settings' if kind=='scene' else 'painted-foregrounds'
            row = dict(id=spec['id'],title=spec['title'],category=category,family='Painted settings' if kind=='scene' else 'Painted foregrounds',
                       kind=kind,tags=spec['tags'],source=STUDIO,license='Project artwork',
                       origin='generated-painting',source_url=REPO,width=width,height=height,
                       path=f'art/{category}/'+src.name)
            rows.append(row)
    for item in selected:
        file=model_root/item['pack']/item['model_path']
        if digest(file)!=item['model_sha256']:
            raise ValueError('Unexpected source mesh '+str(file))
        row={k:item[k] for k in ('id','title','category','family','tags','source','license',
                                  'source_url','source_revision','model_path','pack','model_sha256')}
        row.update(kind='cutout',origin='model-render',width=1024,height=1024,
                   path=f"art/{row['category']}/{row['id']}.webp")
        rows.append(row)
    for row in rows:
        if not SAFE.fullmatch(row['id']) or not SAFE.fullmatch(row['category']) or not row['tags'] or not row['title'].strip():
            raise ValueError('Invalid inventory entry '+repr(row)[:300])
    ids=[r['id'] for r in rows]
    if len(ids)!=len(set(ids)):
        raise ValueError('Duplicate IDs: '+str([x for x,n in Counter(ids).items() if n>1]))
    return sorted(rows,key=lambda r:(r['category'],r['title'].casefold(),r['id'])),vectors

def render_model(args):
    row, src, dest, yaw, pitch = args
    from engine.model_plates import paint
    paint(src,dest,yaw=yaw,pitch=pitch,size=row['width'])
    return row['id']

def build(models, selection, hero_dir, dest, workers):
    selected=json.loads(selection.read_text()) if selection else []
    rows, vectors=prepare_inventory(selected,models,hero_dir)
    dest.mkdir(parents=True,exist_ok=True)
    # Write the complete approved list before rendering frames.
    write_json(dest/'inventory.json',{'version':1,'assets':rows})
    print('Planned',len(rows),'different assets',flush=True)
    chosen={x['id']:x for x in selected}
    jobs=[]
    for row in rows:
        out=dest/row['path'];out.parent.mkdir(parents=True,exist_ok=True)
        if row['origin']=='studio-vector':
            out.write_text(vectors[row['id']],encoding='utf-8')
        elif row['origin']=='generated-painting':
            shutil.copyfile(hero_dir/out.name,out)
        else:
            choice=chosen[row['id']]
            source=models/row['pack']/row['model_path']
            jobs.append((row,source,out,choice.get('yaw',32),choice.get('pitch',22)))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for idx,_ in enumerate(pool.map(render_model,jobs,chunksize=4),1):
            if idx%100==0: print('Rendered',idx,'/',len(jobs),'3D illustrations',flush=True)
    seen={}
    for row in rows:
        out=dest/row['path']; row['sha256']=digest(out)
        if row['sha256'] in seen:
            raise ValueError(f"Duplicate file artwork: {row['id']} and {seen[row['sha256']]}")
        seen[row['sha256']]=row['id']
        if out.suffix=='.webp':
            with Image.open(out) as im:
                if im.size!=(row['width'],row['height']): raise ValueError('Incorrect dimensions: '+str(out))
                if row['kind']=='cutout':
                    if im.mode!='RGBA' or im.getchannel('A').getextrema()!=(0,255): raise ValueError('Invalid alpha channel: '+str(out))
    categories=dict(sorted(Counter(r['category'] for r in rows).items()))
    write_json(dest/'index.json',{'version':1,'count':len(rows),'categories':categories,'assets':rows})
    (dest/'inventory.json').unlink()
    print('Verified',len(rows),'unique files.',categories,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--models',type=Path,required=True)
    parser.add_argument('--selection',type=Path)
    parser.add_argument('--hero-dir',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--workers',type=int,default=min(6,os.cpu_count() or 2))
    args=parser.parse_args()
    build(args.models,args.selection,args.hero_dir,args.out,args.workers)
