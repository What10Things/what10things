"""Turn a published ten-fact topic into a two-person shooting script."""
import json
import re
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
SITE = "https://what10things.co.uk"
SEEDS = json.loads((ROOT / "topics.json").read_text())
CRT = "https://canalrivertrust.org.uk/canals-and-rivers/how-does-a-canal-lock-work"
LOCK = [
 ("A boat going uphill?", "Could we get that narrowboat up there without lifting it with a crane?", "Yes. Change the height of the water underneath it. The boat will float up with the surface.", "low"),
 ("Two stretches of water", "Wait, why are the two stretches of canal at different heights?", "Canals cross changing ground levels. A lock connects one level stretch to the next.", "low"),
 ("A room for a boat", "So what are those two gates doing?", "They enclose a chamber. The water inside it can change height independently of the canal on either side.", "low"),
 ("Coming in", "Could the boat just sail straight in from the lower side?", "Once the levels match and the lower gates open, it can float into the chamber.", "enter"),
 ("Closing the gap", "What if we left the bottom gates open?", "Then the chamber would still be connected to the lower canal. Closing them lets the water level rise.", "close"),
 ("Where water enters", "But the top gate is shut. Where does the water come from?", "A smaller opening called a paddle lets water through from the upper level.", "start"),
 ("Gravity does the work", "Is there a pump pushing the boat up?", "In a simple gravity lock, water flows downhill into the chamber. The rising water carries the boat.", "rise"),
 ("Still floating", "Does the hull ever sit on a lifting platform?", "It keeps floating. Watch the hull and the waterline climb together.", "finish"),
 ("Opening the exit", "Why wait before opening the top gates?", "When the levels match, the water has stopped pushing harder on one side than the other.", "open"),
 ("The return journey", "And coming downhill?", "Reverse the journey. Water drains from the chamber to the lower canal, and the boat floats down with it.", "down"),
]

def get_json(path):
    with urlopen(Request(SITE + path, headers={"User-Agent":"What10Things-Video/1.0"}), timeout=30) as response:
        return json.load(response)

def ideas():
    urls = get_json("/api/topics?limit=500")["topics"]
    return dict(list(SEEDS.items()) + [(r["slug"],r["title"]) for r in urls if r["slug"] not in SEEDS])

def question(title, index):
    rules = [(r'open|built|founded|century|establish', "When did that happen?"),
             (r'runway|terminal|chapel|tower', "What would I actually see there?"),
             (r'located|situated|lies|location', "Where would I find it?"),
             (r'deep|high|height|size|long', "How big are we talking?"),
             (r'water|river|lake', "Where does the water fit into the story?")]
    for pattern, wording in rules:
        if re.search(pattern,title,re.I):
            return wording
    return ["What would surprise someone visiting?", "What's the story behind that?", "Can you give me an example?",
            "What else would I notice?", "How does that fit into the bigger picture?"][index%5]

def write(slug):
    from planets import NAMES,script as planetary_script
    if slug in NAMES:return planetary_script(slug)
    if slug=="lunar-field-notes":
        from moon import script
        return script()
    if slug=="canal-locks":
        return {"slug":slug,"subject":"Canal locks","hook":SEEDS[slug],"scenes":[
            dict(title=h,question=q,answer=a,kind="lock",value=v,source=CRT,evidence=a)
            for h,q,a,v in LOCK]}
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",slug):
        raise ValueError("Invalid topic slug")
    topic=get_json("/api/topics/"+slug)["topic"]
    import importlib.util
    spec=importlib.util.spec_from_file_location("youtube_plan", ROOT.parent/"youtube/plan.py")
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    module.build_plan(topic)
    if topic.get("status")!="published":
        raise ValueError("Topic is not published")
    subject=slug.replace("-"," ").title()
    scenes=[]
    for i,item in enumerate(topic["items"]):
        sources=[s["url"] for s in item["sources"] if urlparse(s.get("url","")).scheme=="https"]
        if not sources:
            raise ValueError("Missing source")
        body=" ".join(item["body"].split())
        sentences=re.split(r"(?<=[.!?])\s+(?=[A-Z])",body)
        answer=sentences[0]
        if len(answer.split())<8 and len(sentences)>1:
            answer+=" "+sentences[1]
        if not 6<=len(answer.split())<=54 or len(item["title"])>130:
            raise ValueError("No concise standalone answer")
        title=item["title"].rstrip(".")
        q=question(title,i)
        if i==0:
            q=f"What should I know about {subject} first?"
        year=re.search(r"\b(?:1[0-9]{3}|20[0-2][0-9])\b",answer)
        kind="year" if year else "paper"
        value=year[0] if year else title
        if "parallel" in answer.lower() and "runway" in answer.lower() and re.search(r"\b(two|2)\b",answer,re.I):
            kind,value="parallel","2"
        scenes.append(dict(title=title,question=q,answer=answer,kind=kind,value=value,
                           source=sources[0],evidence=body))
    return dict(slug=slug,subject=subject,hook=topic["title"],scenes=scenes)
