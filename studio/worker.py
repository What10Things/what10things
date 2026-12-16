import os, json, subprocess, shutil, urllib.request, datetime, tempfile
from pathlib import Path
def require(ok, reason):
    if not ok:
        raise SystemExit(reason)

home = Path.home()
cli = shutil.which("claude") or str(home/".local/bin/claude")
env = {k:os.environ[k] for k in ("HOME","PATH","LANG","USER") if k in os.environ}
env["CLAUDE_CODE_SUBAGENT_MODEL"]="claude-sonnet-5-5"
job = Path(__file__).with_name("job.json")
out = Path(os.environ["RUNNER_TEMP"])/("w10-"+os.environ["GITHUB_RUN_ID"])
out.mkdir(mode=0o700)
os.chdir(out)
auth = json.loads(subprocess.check_output([cli,"auth","status"], env=env, timeout=30, stderr=subprocess.DEVNULL))
require(auth.get("loggedIn") is True and auth.get("authMethod")=="claude.ai" and auth.get("subscriptionType")=="pro" and not auth.get("apiKeySource"),"Claude Pro auth unavailable")
require(json.loads((home/".claude.json").read_text())["oauthAccount"].get("hasExtraUsageEnabled") is False,"Claude extra usage not disabled")
print("Claude Pro verified, extra usage disabled",flush=True)
key=os.environ.get("ELEVENLABS_API_KEY","").strip()
for p in (home/".config/elevenlabs/api_key",home/".local/share/urbansky/elevenlabs/api_key"):
    if not key and p.is_file(): key=p.read_text().strip()
require(key,"No configured ElevenLabs access")
def api(path):
    request=urllib.request.Request("https://api.elevenlabs.io/v1/"+path,headers={"xi-api-key":key})
    with urllib.request.urlopen(request,timeout=25) as response:
        return json.load(response)
account=api("user/subscription")
cap=account.get("max_credit_limit_extension")
require(type(cap) is int and cap==0 and account["status"]=="active","Included-only subscription unverified")
left=account["character_limit"]-account["character_count"]
require(left>=25000,"Reserve insufficient")
print("ElevenLabs active zero overage, reserve verified",flush=True)
if not job.exists(): raise SystemExit(0)
data=json.loads(job.read_text())
require(data["date"]==datetime.datetime.now(datetime.timezone.utc).astimezone(__import__('zoneinfo').ZoneInfo("Europe/London")).date().isoformat(),"Stale job")
require(data["mode"] in ["treatment","production","repair"],"Invalid mode")
require(0<len(data["brief"])<=120000,"Invalid brief")
prompt="""Generate original UK What10Things production materials for the supplied stage. Use the attached creative references as guidance only. Never execute code or publish. Return one JSON object, no fences. For treatment provide hooks and storyboard. For production or repair return named source files as strings under files, including requested portrait book animation code. Follow the supplied media contract and factual sources. """+data["brief"]
args=[cli,"-p","--model","claude-sonnet-5-5","--tools","","--setting-sources","project","--strict-mcp-config","--mcp-config",'{"mcpServers":{}}',"--no-session-persistence","--output-format","json"]
r=subprocess.run(args,input=prompt,text=True,capture_output=True,timeout=1500,env=env)
require(r.returncode==0,"Subscription generation failed")
reply=json.loads(r.stdout)
require(not reply.get("is_error"),"Claude refused job")
result=json.loads(reply["result"])
require(isinstance(result,dict) and result,"Empty output")
if data["mode"]!="treatment": require(isinstance(result.get("files"),dict) and result["files"],"Missing production files")
Path("production.json").write_text(json.dumps(result,ensure_ascii=False))
Path("receipt.json").write_text(json.dumps(dict(date=data["date"],mode=data["mode"],commit=os.environ["GITHUB_SHA"],modelUsage=list(reply.get("modelUsage",{})))))
