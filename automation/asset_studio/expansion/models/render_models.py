"""Bake the selected second-collection meshes using the first collection's renderer."""
import argparse
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def bake(job):
    from engine.model_plates import paint
    row, src, out = job
    out.parent.mkdir(exist_ok=True,parents=True)
    paint(src,out,yaw=row['yaw'],pitch=row['pitch'],size=row['width'])
    row['sha256']=digest(out)
    return row

def main():
    args=argparse.ArgumentParser()
    for name in ['studio','curation','models','output','manifest']:
        args.add_argument('--'+name,required=True,type=Path)
    args.add_argument('--workers',default=5,type=int)
    a=args.parse_args()
    sys.path[:0]=[str(a.studio.resolve()),str(a.curation.resolve())]
    from select_new import select
    jobs=[]
    for data in select(a.models):
        row=data.copy()
        src=row.pop('file')
        provenance=json.loads((src.parent/'provenance.json').read_text())
        row.update(source=provenance['artist'],source_url=provenance['original_url'],source_revision=provenance['git_sha'],
                   license=provenance['license'],model_path=src.name,model_sha256=digest(src),
                   origin='model-render',kind='cutout',width=1024,height=1024,
                   yaw=row.get('yaw',32),pitch=row.get('pitch',22))
        row['path']=f"art/{row['category']}/{row['id']}.webp"
        jobs.append((row,src,a.output/row['path']))
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        rows=list(pool.map(bake,jobs,chunksize=3))
    a.manifest.write_text(json.dumps(rows,indent=1,ensure_ascii=False)+'\n')
    print(f'Baked {len(rows)} individually selected meshes.')
if __name__=='__main__':
    main()
