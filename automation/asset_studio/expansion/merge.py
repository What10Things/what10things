"""Verify and restore the second collection when the base collection is rebuilt."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import shutil

INDEX = Path(__file__).with_name('inventory.json')
ID = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')


def art_file(root, row):
    name = row['id']
    rel = Path(row['path'])
    if (not ID.fullmatch(name) or not ID.fullmatch(row['category'])
            or rel.parent != Path('art') / row['category'] or rel.stem != name
            or rel.suffix not in {'.svg', '.webp', '.png'}):
        raise ValueError(f'Unexpected asset path for {name}: {rel}')
    path = (root / rel).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f'Unexpected path outside asset directory: {path}')
    return path


def restore(current, rebuilt):
    entries = json.loads(INDEX.read_text())['assets']
    base = json.loads((rebuilt / 'index.json').read_text())
    if len(entries) < 1000 or not base['assets']:
        raise ValueError('The asset inventory is incomplete')
    by_id = {row['id']: row for row in base['assets']}
    hashes = {row['sha256'] for row in base['assets']}
    seen = set()
    additions = []
    for row in entries:
        name = row['id']
        if name in seen or row.get('collection') != 'expansion-02':
            raise ValueError(f'Unexpected second-collection entry: {name}')
        seen.add(name)
        src = art_file(current, row)
        if hashlib.sha256(src.read_bytes()).hexdigest() != row['sha256']:
            raise ValueError(f'Artwork digest mismatch: {name}')
        dst = art_file(rebuilt, row)
        if name in by_id:
            if by_id[name] != row:
                raise ValueError(f'Asset ID collision: {name}')
        else:
            if row['sha256'] in hashes:
                raise ValueError(f'Duplicate artwork: {name}')
            hashes.add(row['sha256'])
            additions.append(row)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src != dst:
            shutil.copyfile(src, dst)
    merged = base['assets'] + additions
    base.update(count=len(merged), categories=dict(sorted(Counter(r['category'] for r in merged).items())), assets=merged)
    (rebuilt/'index.json').write_text(json.dumps(base, ensure_ascii=False, indent=2)+'\n')
    return len(merged)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('current', type=Path)
    parser.add_argument('rebuilt', type=Path)
    args = parser.parse_args()
    print(f'Verified and assembled {restore(args.current, args.rebuilt)} entries.')
