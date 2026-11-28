"""Keep a supporting source passage for each site's illustrated claim."""
import re
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
from archive import fetch

class Paragraphs(HTMLParser):
    def __init__(self):
        super().__init__();self.parts=[];self.current=None
    def handle_starttag(self,tag,attrs):
        if tag in ("li","p"):self.current=[]
    def handle_data(self,data):
        if self.current is not None:self.current.append(data)
    def handle_endtag(self,tag):
        if tag in ("li","p") and self.current:
            self.parts.append(" ".join("".join(self.current).split()));self.current=None

STOP=set("a an the on by to from in of and at with or for is it are which that as this those its has was have his her their also been can one some than more most".split())
def terms(text):
    return set(re.findall(r"[a-z]+|[0-9]+(?:\.[0-9]+)?",text.lower().replace(",","")))-STOP

def retain(plan):
    # Authored scientific source packs are curated with their artwork. Site derivatives
    # also need retrievable upstream evidence; a link back to our own site isn't enough.
    if plan.get("measurements"):return
    if plan["slug"] in ("canal-locks","lunar-field-notes"):return
    cache={}
    for scene in plan["scenes"]:
        url=scene["source"];parsed=urlparse(url);host=parsed.hostname or ""
        permitted=host.endswith((".gov.uk",".ac.uk",".gov",".wikipedia.org")) or host in {
            "www.nationaltrust.org.uk","www.english-heritage.org.uk","www.historicenvironment.scot",
            "www.lakedistrict.gov.uk","www.heathrow.com","www.royal.uk","canalrivertrust.org.uk",
            "whc.unesco.org","www.visitbritain.com","historicengland.org.uk"}
        if not permitted or parsed.port not in (None,443):raise ValueError("Source needs editorial corroboration")
        if url not in cache:
            page=Paragraphs();page.feed(fetch(url.replace("en.m.wikipedia.org","en.wikipedia.org"),4_000_000).decode("utf-8","replace"))
            cache[url]=[(p,terms(p)) for p in page.parts if 25<=len(p)<=1900]
        for claim in (scene["title"],scene["answer"]):
            tokens=terms(claim)
            numbers={word for word in tokens if word[0].isdigit()}
            matches=[(len(tokens&bag)/max(1,len(tokens)),passage) for passage,bag in cache[url] if numbers<=bag]
            score,passage=max(matches,default=(0,""))
            if score<.55:raise ValueError("Source text does not sufficiently match the claim")
            scene.setdefault("source_passages",[]).append({"text":passage,"overlap":round(score,3)})
