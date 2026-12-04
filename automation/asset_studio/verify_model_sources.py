"""Check the locked source notices, textures and material definitions before baking."""
import argparse
from hashlib import sha256
from pathlib import Path
import json
def verify(root,lock):
    packages=json.loads(lock.read_text())
    for name, pack in packages.items():
        if pack['license']!='CC0-1.0': raise ValueError('Unexpected licence for '+name)
        files={pack['license_notice']:pack['license_notice_sha256'],**pack['materials'],**pack['textures']}
        for rel,expected in files.items():
            path=(root/name/rel)
            if isinstance(expected,dict):
                expected=expected['sha256']
            if sha256(path.read_bytes()).hexdigest()!=expected:
                raise ValueError(f'Unexpected source contents for {name}/{rel}')
    print('Verified source files for',len(packages),'credited packs')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('root',type=Path);parser.add_argument('lock',type=Path)
    args=parser.parse_args();verify(args.root,args.lock)
