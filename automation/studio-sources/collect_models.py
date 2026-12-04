"""Collect licensed OBJ source meshes from the artist's own published pack pages."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path, PurePosixPath
from urllib.parse import urljoin, urlparse
from urllib.request import Request, build_opener, HTTPCookieProcessor
from http.cookiejar import CookieJar
import json
import re
import zipfile

PACKS = """food-kit furniture-kit nature-kit city-kit-suburban city-kit-commercial city-kit-industrial city-kit-roads car-kit watercraft-kit train-kit space-kit water-park-kit building-kit survival-kit construction-kit conveyor-kit conveyor-kit-industrial coaster-kit race-kit tractor-kit mini-characters prototype-kit holiday-kit pirate-kit castle-kit graveyard-kit sports-pack camping-kit""".split()
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.hrefs.append(dict(attrs).get('href',''))

def fetch(opener, url):
    request = Request(url, headers={'User-Agent':'What10Things asset preparation/1.0'})
    with opener.open(request, timeout=50) as response:
        return response.read(160_000_001)

def run(pack):
    page = 'https://kenney.nl/assets/' + pack
    opener = build_opener(HTTPCookieProcessor(CookieJar()))
    html = fetch(opener, page).decode()
    parser=Links()
    parser.feed(html)
    if not any('creativecommons.org/publicdomain/zero/' in url for url in parser.hrefs):
        raise ValueError('no CC0 link')
    downloads=[urljoin(page,x) for x in parser.hrefs if '.zip' in x.lower()]
    if not downloads:
        ident=re.search(r"data-download-id=['\"]([0-9a-f]+)['\"]",html)
        if not ident:
            raise ValueError('No public download button')
        endpoint='https://kenney.nl/download-link/'+ident.group(1)
        downloads=[urljoin(page,json.loads(fetch(opener,endpoint))['url'])]
    download=next(x for x in downloads if urlparse(x).hostname == 'kenney.nl' or urlparse(x).hostname.endswith('.kenney.nl'))
    payload=fetch(opener,download)
    folder=Path('model-source')/pack
    folder.mkdir(parents=True,exist_ok=True)
    selected=0
    with zipfile.ZipFile(BytesIO(payload)) as archive:
        for entry in archive.infolist():
            name=PurePosixPath(entry.filename.replace('\\','/'))
            if name.is_absolute() or '..' in name.parts or entry.is_dir() or entry.file_size>35_000_000:
                continue
            suffix=name.suffix.lower()
            if not (suffix in {'.obj','.mtl'} or (suffix=='.png' and ('texture' in str(name).lower() or 'colormap' in str(name).lower())) or (suffix in {'.txt','.md'} and 'license' in name.name.lower())):
                continue
            path=folder/name
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(archive.read(entry))
            selected += suffix=='.obj'
    (folder/'provenance.json').write_text(json.dumps(dict(artist='Kenney',pack=pack,source=page,license='CC0-1.0',zip_sha256=sha256(payload).hexdigest(),model_count=selected),indent=2))
    return selected
def attempt(pack):
    try:
        count=run(pack)
        print(f'{pack}: {count} meshes',flush=True)
        return count
    except Exception as err:
        print(f'{pack}: unavailable ({type(err).__name__}: {getattr(err, 'code', '')})',flush=True)
        return 0
if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=3) as pool:
        total=sum(pool.map(attempt,PACKS))
    if total<650: raise SystemExit(f'Only {total} meshes available')
