"""Orthographic studio-light renders for palette-textured CC0 source meshes."""
from ctypes import CDLL, c_int, c_void_p
from functools import lru_cache
from pathlib import Path
import math
import numpy as np
from PIL import Image

@lru_cache(maxsize=32)
def texture(path):
    with Image.open(path) as image:
        return np.array(image.convert('RGBA'))

def materials(model):
    result = {}
    references = [line[7:].strip() for line in model.read_text(errors='replace').splitlines() if line.startswith('mtllib ')]
    for ref in references:
        file = model.parent / ref
        if not file.is_file():
            raise ValueError(f'Missing {ref}')
        state = None
        for raw in file.read_text(errors='replace').splitlines():
            fields = raw.split()
            if not fields: continue
            if fields[0]=='newmtl':
                state = result.setdefault(' '.join(fields[1:]), {'rgb': (0.76,0.75,0.7)})
            elif state is not None and fields[0]=='Kd':
                state['rgb'] = tuple(float(x) for x in fields[1:4])
            elif state is not None and fields[0]=='map_Kd':
                parts = fields[1:]
                # Wavefront repeats diffuse maps by default. -clamp on extends the edge texels.
                if parts[:1] == ['-clamp']:
                    if len(parts) < 3 or parts[1].lower() not in ('on', 'off'):
                        raise ValueError(f'Invalid -clamp in {file}')
                    state['clamp'] = parts[1].lower() == 'on'
                    parts = parts[2:]
                path=file.parent/' '.join(parts).replace('\\','/')
                if not path.exists():
                    for parent in list(file.parents)[:4]:
                        matches=list(parent.glob('**/'+path.name))
                        if matches:
                            path=matches[0]; break
                if not path.is_file():
                    raise ValueError(f'Missing colour map {path.name}')
                state['map']=path
    return result

def normalize(v):
    return v/np.maximum(1e-10,np.linalg.norm(v,axis=-1,keepdims=True))

def read_model(file):
    vertices, normal, uv, triangles, mats=[],[],[],[],[]
    by_name=materials(file)
    name=''
    for line in file.read_text(errors='replace').splitlines():
        words=line.split()
        if not words: continue
        typ, values=words[0],words[1:]
        if typ=='v': vertices.append([float(k) for k in values[:3]])
        elif typ=='vt': uv.append([float(k) for k in values[:2]])
        elif typ=='vn': normal.append([float(k) for k in values[:3]])
        elif typ=='usemtl': name=' '.join(values)
        elif typ=='f':
            face=[]
            for node in values:
                values_by_index=node.split('/')
                indices=[]
                for j, length in enumerate([len(vertices), len(uv), len(normal)]):
                    token = values_by_index[j] if len(values_by_index)>j else ''
                    k = int(token) if token else 0
                    indices.append(k-1 if k>0 else (length+k if k<0 else -1))
                face.append(indices)
            for j in range(1,len(face)-1):
                triangles.append([face[0],face[j],face[j+1]])
                mats.append(name)
    if not vertices or not triangles:
        raise ValueError('Empty mesh')
    idx=np.asarray(triangles,dtype=np.int32)
    v=np.asarray(vertices)[idx[:,:,0]]
    face_n=normalize(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]))
    nn=np.repeat(face_n[:,None,:],3,axis=1)
    if normal:
        mask=idx[:,:,2]>=0
        nn[mask]=normalize(np.asarray(normal)[idx[:,:,2][mask]])
    rgb=np.ones(v.shape)*.78
    uv=np.asarray(uv)
    mat=np.asarray(mats)
    coordinates=np.zeros((len(v),3,2),dtype=np.float32)
    map_ids=np.full(len(v),-1,dtype=np.int32)
    texture_blocks=[]
    descriptors=[]
    map_lookup={}
    byte_offset=0
    for name in sorted(set(mats)):
        group=mat==name
        material=by_name.get(name,{'rgb':(.69,.75,.73)})
        rgb[group]=material['rgb']
        mapped=group & np.all(idx[:,:,1]>=0,axis=1)
        if 'map' not in material or not uv.size or not np.any(mapped):
            continue
        file_map=material['map']
        tx=texture(file_map)
        height,width=tx.shape[:2]
        coords=uv[idx[mapped,:,1]]
        # Kenney palette UVs select a colour swatch per face. Keeping that exact
        # lookup avoids sampling neighbouring swatches at UV seams.
        if file_map.stem.lower().startswith('colormap') and np.all(tx[:,:,3] == 255):
            center=coords.mean(axis=1)
            xx=np.clip((center[:,0]*width).astype(int),0,width-1)
            yy=np.clip(((1-center[:,1])*height).astype(int),0,height-1)
            rgb[mapped]=np.repeat((tx[yy,xx,:3]/255.)[:,None,:],3,axis=1)
        else:
            coordinates[mapped]=coords
            key=(file_map,material.get('clamp',False))
            if key not in map_lookup:
                map_lookup[key]=len(descriptors)
                descriptors.append((byte_offset,width,height,int(key[1])))
                block=tx.reshape(-1)
                texture_blocks.append(block)
                byte_offset+=len(block)
            map_ids[mapped]=map_lookup[key]
    atlas=np.concatenate(texture_blocks) if texture_blocks else np.zeros(1,dtype=np.uint8)
    return (v,nn,np.clip(rgb,0,1),coordinates,map_ids,
            np.asarray(descriptors,dtype=np.int32).reshape(-1,4),atlas)

def paint(file,output, yaw=32, pitch=22, size=1024):
    v,n,rgb,uv,map_ids,descriptors,atlas=read_model(file)
    nres=int(size*1.45)
    yaw,pitch=map(math.radians,(yaw,pitch))
    view=np.array([math.sin(yaw)*math.cos(pitch), math.sin(pitch), math.cos(yaw)*math.cos(pitch)])
    horizontal=normalize(np.array([view[2],0,-view[0]]))
    top=normalize(np.cross(view,horizontal))
    flat=np.stack([v@horizontal,-v@top,v@view],axis=-1)
    vmin=flat.reshape(-1,3).min(axis=0);vmax=flat.reshape(-1,3).max(axis=0)
    span=max((vmax-vmin)[:2])
    if span<1e-6: raise ValueError('Empty projected mesh')
    flat=(flat-(vmax+vmin)/2)/span
    # Some flat models have coincident triangles with opposite winding and normals.
    # Prefer the forward-facing copy while still drawing individual two-sided panels.
    front = np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]) @ view > 0
    flat[:,:,2] += front[:,None]*1e-5
    flat[:,:,:2]=flat[:,:,:2]*nres*.88+nres/2
    # A broad key at camera left, a cool fill, a warm rim and an ambient floor.
    light=normalize(np.array([-.55,.88,.72]))
    nl=np.clip(n@light,0,1); up=np.clip(n[:,:,1],-1,1)
    rim=np.clip(n@normalize(np.array([.9,.65,-.26])),0,1)**2
    illum=(.69+.31*nl+.07*up+.08*rim)[:,:,None]
    colour=(rgb**.95*illum)*np.array([1.015,1.008,1.022])
    colour+=np.maximum(0,-up)[:,:,None]*np.array([.009,.016,.022])
    # Preserve vertex-clamped lighting on the existing palette and solid pipeline.
    solid=map_ids<0
    colour[solid]=np.clip(colour[solid],0,1)
    vertices=np.ascontiguousarray(np.concatenate([flat, colour*255, uv],axis=-1),dtype=np.float32)
    result=np.zeros((nres,nres,4),np.uint8)
    lib=CDLL(str(Path(__file__).with_name('libraster.so')))
    lib.paint_uv.argtypes=[c_int,c_int,c_void_p,c_void_p,c_void_p,c_void_p,c_void_p]
    lib.paint_uv.restype=None
    lib.paint_uv(nres,len(vertices),vertices.ctypes.data,map_ids.ctypes.data,
                 descriptors.ctypes.data,atlas.ctypes.data,result.ctypes.data)
    image=Image.fromarray(result).resize((size,size),Image.Resampling.LANCZOS)
    if image.getchannel('A').getbbox() is None: raise ValueError('No visible geometry')
    image.save(output,format='WEBP',quality=95,method=3,alpha_quality=100)
    return len(vertices)
