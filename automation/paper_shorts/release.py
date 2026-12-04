"""Persist each release step; ambiguous remote acceptance is never replayed."""
import hashlib,json,os
import subprocess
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
    workflow = Path(__file__).resolve().parents[1] / "n8n/W10-V01-tiktok-captions.json"
    nodes = json.loads(workflow.read_text())[0]["nodes"]
    logic = next(n["parameters"]["jsCode"] for n in nodes if n["name"] == "Build TikTok captions")
    # The ARM publisher runs the same trusted n8n Code node for every submission.
    # Provide only episode data over stdin and keep publishing credentials out of Node.
    adapter = "const p=JSON.parse(require('fs').readFileSync(0,'utf8')); const $input={all:()=>[{json:p}]};"
    program = adapter + "const rows=(()=>{" + logic + "})();process.stdout.write(rows[0].json.caption);"
    text = subprocess.run(["node", "-e", program], input=json.dumps(plan), env={"PATH":os.environ["PATH"]},
                          capture_output=True, text=True, timeout=10, check=True).stdout
    if plan.get("media_credits"):
        text += "\n\n" + plan["media_credits"]
        if len(text) > 2200:
            raise ValueError("TikTok caption with full archive credits exceeds Buffer’s 2,200-character limit")
    return text


def submit(folder,plan,channel, *, immediate=False, due_at=None):
    receipt=folder/"buffer.json"
    if receipt.exists():return json.loads(receipt.read_text())
    hosted=folder/"host.json"
    if not hosted.exists():save(hosted,{"url":host(folder,plan["slug"])})
    body={"channelId":channel,"text":caption(plan),"schedulingType":"automatic","mode":"shareNow" if immediate else "addToQueue",
          "metadata":{"tiktok":{"isAiGenerated":True}},"assets":[{"video":{"url":json.loads(hosted.read_text())["url"]}}]}
    if due_at is not None:
        body.update(mode="customScheduled", dueAt=due_at)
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
