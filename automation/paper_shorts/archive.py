"""Resolve public-domain topic photos. Keep the provenance with the storyboard."""
import io
import re
from urllib.parse import urlencode,urlparse
from urllib.request import Request,urlopen
import json
from PIL import Image,ImageOps

def fetch(url,limit):
    req=Request(url,headers={"User-Agent":"What10ThingsStudio/1.0 (what10things.co.uk)"})
    with urlopen(req,timeout=15) as response:
        data=response.read(limit+1)
        if len(data)>limit:raise ValueError("Asset too large")
        return data

def api(host,**params):
    return json.loads(fetch("https://"+host+"/w/api.php?"+urlencode(dict(action="query",format="json",**params)),3_000_000))

def illustrate(plan,folder):
    if plan.get("measurements"):return
    if plan["slug"]=="lunar-field-notes":return
    if all(s["kind"] in ("lock","orbit") for s in plan["scenes"]):return
    wiki_sources=[urlparse(s["source"]) for s in plan["scenes"]]
    pages={p.path.split("/wiki/")[-1] for p in wiki_sources if p.hostname in ("en.wikipedia.org","en.m.wikipedia.org") and "/wiki/" in p.path}
    if not pages:pages={plan["subject"]}
    import urllib.parse
    photos=[];seen=set()
    for page in sorted(pages)[:3]:
        files=api("en.wikipedia.org",prop="images",titles=urllib.parse.unquote(page),imlimit=50)
        for item in next(iter(files.get("query",{}).get("pages",{}).values()),{}).get("images",[]):
            name=item["title"]
            if name in seen or not re.search(r"\.jpe?g$",name,re.I):continue
            seen.add(name)
            # Require an image title identifying the actual subject.
            tokens={w for w in re.findall(r"[a-z]{4,}",plan["subject"].lower()) if w not in {"england","village","district","things","london"}}
            if not tokens.intersection(re.findall(r"[a-z]{4,}",name.lower())):continue
            meta=api("commons.wikimedia.org",titles=name,prop="imageinfo",iiprop="url|extmetadata",iiurlwidth=720)
            info=next(iter(meta["query"]["pages"].values())).get("imageinfo",[])
            if not info:continue
            rec=info[0];license_name=rec.get("extmetadata",{}).get("LicenseShortName",{}).get("value","").strip()
            if license_name not in ("Public domain","CC0"):continue
            url=rec.get("thumburl","")
            if urlparse(url).hostname!="upload.wikimedia.org":continue
            with Image.open(io.BytesIO(fetch(url,8_000_000))) as img:
                cropped=ImageOps.fit(img.convert("L"),(520,230))
                image=ImageOps.colorize(cropped,"#26343b","#f3e1bb")
                filename=f"archive-{len(photos)}.png";image.save(folder/filename)
            photos.append(dict(file=filename,source=rec["descriptionurl"],license=license_name,title=name))
            if len(photos)==4:break
        if len(photos)>=3:break
    if len(photos)<2 and sum(s["kind"]!="paper" for s in plan["scenes"])<4:
        raise ValueError("Too few verified illustrations for this topic")
    for i,s in enumerate(plan["scenes"]):
        if photos and s["kind"]=="paper":s["photo"]=photos[i%len(photos)]
