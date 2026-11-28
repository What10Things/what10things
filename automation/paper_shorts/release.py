"""Persist each release step; ambiguous remote acceptance is never replayed."""
import ftplib,hashlib,json,os,ssl
from pathlib import Path
from urllib.request import Request,urlopen

BASE="https://what10things.co.uk/what10things-video/"
def save(path,value):
    tmp=path.with_suffix(".tmp");tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2))
    os.replace(tmp,path)

def host(folder,slug):
    path=folder/"episode.mp4"
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    name=f"{slug}-{digest[:12]}.mp4"
    with ftplib.FTP_TLS(context=ssl.create_default_context(),timeout=45) as ftp:
        ftp.connect("mainbuyer.com");ftp.login(os.environ["FTP_USERNAME"],os.environ["FTP_PASSWORD"]);ftp.prot_p()
        try:ftp.cwd("what10things-video")
        except ftplib.error_perm:ftp.mkd("what10things-video");ftp.cwd("what10things-video")
        if name not in ftp.nlst():
            with path.open("rb") as f:ftp.storbinary("STOR "+name+".part",f)
            ftp.rename(name+".part",name)
    url=BASE+name
    with urlopen(url,timeout=60) as response:
        if hashlib.sha256(response.read(path.stat().st_size+1)).hexdigest()!=digest:raise ValueError("Hosted bytes differ from verified MP4")
    return url

def submit(folder,plan,channel):
    receipt=folder/"buffer.json"
    if receipt.exists():return json.loads(receipt.read_text())
    hosted=folder/"host.json"
    if not hosted.exists():save(hosted,{"url":host(folder,plan["slug"])})
    body={"channelId":channel,"text":plan["hook"]+" #What10Things","schedulingType":"automatic","mode":"addToQueue",
          "metadata":{"tiktok":{"isAiGenerated":True}},"assets":[{"video":{"url":json.loads(hosted.read_text())["url"]}}]}
    query="mutation($input:CreatePostInput!){createPost(input:$input){... on PostActionSuccess{post{id}} ... on MutationError{message}}}"
    req=Request("https://api.buffer.com",data=json.dumps({"query":query,"variables":{"input":body}}).encode(),
                headers={"Content-Type":"application/json","Authorization":"Bearer "+os.environ["BUFFER_ACCESS_TOKEN"]})
    save(receipt,{"status":"confirm_remote","channel":channel,"media":body["assets"][0]["video"]["url"]})
    with urlopen(req,timeout=40) as response:payload=json.load(response)
    result=(payload.get("data") or {}).get("createPost") or {}
    if result.get("post",{}).get("id"):
        save(receipt,{"status":"queued","post_id":result["post"]["id"],"channel":channel})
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
    query="query($input:PostInput!){post(input:$input){id status}}"
    body={"query":query,"variables":{"input":{"id":record["post_id"]}}}
    req=Request("https://api.buffer.com",data=json.dumps(body).encode(),
                headers={"Content-Type":"application/json","Authorization":"Bearer "+os.environ["BUFFER_ACCESS_TOKEN"]})
    with urlopen(req,timeout=30) as response:payload=json.load(response)
    post=(payload.get("data") or {}).get("post") or {}
    if post.get("id")!=record["post_id"]:raise ValueError("Buffer receipt could not be verified")
    record["remote_status"]=post["status"]
    if post["status"]=="sent":record["status"]="sent"
    if post["status"]=="error":record["status"]="delivery_failed"
    save(receipt,record)
    print(f"{folder.name}: Buffer reports {post['status']}")
