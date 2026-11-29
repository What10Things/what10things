"""Persist each release step; ambiguous remote acceptance is never replayed."""
import hashlib,json,os
import re
import unicodedata
from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request,urlopen
from urllib.error import HTTPError

BASE="https://what10things.co.uk/what10things-video/"
def save(path,value):
    tmp=path.with_suffix(".tmp");tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2))
    os.replace(tmp,path)

def host(folder,slug):
    """Upload a content-addressed MP4 to the project's public media release."""
    path=folder/"episode.mp4"
    data=path.read_bytes()
    digest=hashlib.sha256(data).hexdigest()
    name=f"{slug}-{digest[:16]}.mp4"
    repo="What10Things/what10things"
    tag="paper-shorts-media-"+digest[:2]
    api="https://api.github.com/repos/"+repo
    headers={"Authorization":"Bearer "+os.environ["GH_MEDIA_TOKEN"],"Accept":"application/vnd.github+json"}
    def request(url,payload=None,content_type="application/json"):
        with urlopen(Request(url,data=payload,headers={**headers,"Content-Type":content_type}),timeout=120) as response:
            return json.load(response)
    try:release=request(api+"/releases/tags/"+tag)
    except HTTPError as exc:
        if exc.code!=404:raise
        release=request(api+"/releases",json.dumps({"tag_name":tag,"name":"What10Things video archive "+digest[:2],
                      "body":"Verified video files for social publishing.","make_latest":"false"}).encode())
    asset=next((a for a in release["assets"] if a["name"]==name),None)
    if not asset:
        asset=request(release["upload_url"].split("{")[0]+"?name="+name,data,"video/mp4")
    url=asset["browser_download_url"]
    with urlopen(Request(url,headers={"User-Agent":"What10Things-Media/1.0"}),timeout=90) as response:
        if hashlib.sha256(response.read(len(data)+1)).hexdigest()!=digest:
            raise ValueError("Public video bytes differ from the verified MP4")
    return url

def caption(plan):
    """Build visible TikTok hashtags from the verified episode subject and script."""
    subject = unicodedata.normalize("NFKD", plan["subject"]).encode("ascii", "ignore").decode()
    words = re.findall(r"[A-Za-z0-9]+", subject)
    topic = "".join(word[:1].upper() + word[1:] for word in words)
    tags = ["What10Things"]
    if len(words) > 5:
        topic = re.split(r"\s+(?:and|in|at|of)\s+", subject, maxsplit=1, flags=re.I)[0].replace(" ", "")
    if topic.isalnum() and len(topic) <= 40:
        tags.append(topic)
    evidence = " ".join([plan["subject"], plan["hook"]] + [scene["answer"] for scene in plan["scenes"]]).casefold()
    for pattern, tag in [(r"uefa cup", "UEFACup"), (r"\bfa cup", "FACup"),
                         (r"association football|wembley|old trafford|uefa cup|ibrox", "FootballHistory"),
                         (r"wrestling|wwe", "ProWrestling"), (r"rugby union", "RugbyUnion"),
                         (r"exoplanet|planet|orbit", "Astronomy"), (r"canal|narrowboat", "Waterways"),
                         (r"catwalk|fashion", "Fashion"), (r"sitcom|television", "Television")]:
        if re.search(pattern, evidence) and tag.casefold() not in {t.casefold() for t in tags}:
            tags.append(tag)
        if len(tags) == 4:
            break
    return plan["hook"] + " " + " ".join("#" + tag for tag in tags)


def submit(folder,plan,channel):
    receipt=folder/"buffer.json"
    if receipt.exists():return json.loads(receipt.read_text())
    hosted=folder/"host.json"
    if not hosted.exists():save(hosted,{"url":host(folder,plan["slug"])})
    body={"channelId":channel,"text":caption(plan),"schedulingType":"automatic","mode":"addToQueue",
          "metadata":{"tiktok":{"isAiGenerated":True}},"assets":[{"video":{"url":json.loads(hosted.read_text())["url"]}}]}
    query="mutation($input:CreatePostInput!){createPost(input:$input){... on PostActionSuccess{post{id dueAt status}} ... on MutationError{message}}}"
    req=Request("https://api.buffer.com",data=json.dumps({"query":query,"variables":{"input":body}}).encode(),
                headers={"Content-Type":"application/json","Authorization":"Bearer "+os.environ["BUFFER_ACCESS_TOKEN"]})
    save(receipt,{"status":"confirm_remote","channel":channel,"media":body["assets"][0]["video"]["url"]})
    with urlopen(req,timeout=40) as response:payload=json.load(response)
    result=(payload.get("data") or {}).get("createPost") or {}
    if result.get("post",{}).get("id"):
        save(receipt,{"status":"queued","post_id":result["post"]["id"],"channel":channel,"due_at":result["post"].get("dueAt"),"remote_status":result["post"].get("status")})
    elif result.get("message"):
        receipt.unlink()
        raise RuntimeError("Buffer declined submission: "+result["message"])
    else:raise RuntimeError("Check Buffer submission before retrying")
    return json.loads(receipt.read_text())

def refresh(folder):
    """Follow Buffer's receipt until the platform reports sent or error."""
    receipt=folder/"buffer.json"
    record=json.loads(receipt.read_text())
    if record.get("status")!="queued" or not os.getenv("BUFFER_ACCESS_TOKEN"):return
    if record.get("due_at") and record.get("remote_status")=="scheduled":
        if datetime.fromisoformat(record["due_at"].replace("Z","+00:00")) > datetime.now(timezone.utc):
            return
    query="query($input:PostInput!){post(input:$input){id status dueAt}}"
    body={"query":query,"variables":{"input":{"id":record["post_id"]}}}
    req=Request("https://api.buffer.com",data=json.dumps(body).encode(),
                headers={"Content-Type":"application/json","Authorization":"Bearer "+os.environ["BUFFER_ACCESS_TOKEN"]})
    with urlopen(req,timeout=30) as response:payload=json.load(response)
    post=(payload.get("data") or {}).get("post") or {}
    if post.get("id")!=record["post_id"]:raise ValueError("Buffer receipt could not be verified")
    record["remote_status"]=post["status"]
    record["due_at"]=post.get("dueAt")
    if post["status"]=="sent":record["status"]="sent"
    if post["status"]=="error":record["status"]="delivery_failed"
    save(receipt,record)
    print(f"{folder.name}: Buffer reports {post['status']}")
