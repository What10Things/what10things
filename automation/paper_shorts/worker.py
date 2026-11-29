"""Run from cron, n8n, or the ARM runner. All modes use the same local ledger."""
import argparse, fcntl, json, os, re, time
from pathlib import Path
from contextlib import nullcontext
from release import save,submit,refresh
from archive import illustrate
from evidence import retain
from trend_batch import candidates as daily_candidates

def produce(plan, job, root):
    import studio
    from sound import record
    if not (job/"script.json").exists():
        script=plan
        retain(script)
        if any(scene["kind"]=="paper" for scene in script["scenes"]):
            illustrate(script,job)
        save(job/"script.json",script)
    script=json.loads((job/"script.json").read_text())
    if not (job/"timed.json").exists():
        record(script,job,root/"models");save(job/"timed.json",script)
    script=json.loads((job/"timed.json").read_text())
    if script.get("autonomous") and not 65 <= script["scenes"][-1]["end"] <= 100:
        from autonomous import fit_dialogue
        script = fit_dialogue(script, script["scenes"][-1]["end"])
        if any(s["kind"] == "paper" for s in script["scenes"]):
            illustrate(script,job)
        (job/"timed.json").unlink()
        save(job/"script.json",script)
        record(script,job,root/"models")
        save(job/"timed.json",script)
        if not 65 <= script["scenes"][-1]["end"] <= 100:
            raise ValueError("Revised dialogue outside 65–100 seconds")
    studio.render(script,job)
    save(job/"checks.json",studio.check(script,job))

def run(root, publish, *, locked=False, reconcile=True):
    spool=root/"jobs";spool.mkdir(parents=True,exist_ok=True)
    with (nullcontext(None) if locked else (root/"worker.lock").open("a")) as lock:
        try:
            if lock is not None:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:return "Another worker owns this cycle"
        backlog=[]
        for folder in sorted(spool.iterdir()):
            if (folder/"checks.json").exists():
                if not (folder/"buffer.json").exists():backlog.append(folder)
                else:
                    try:
                        if reconcile:refresh(folder)
                    except (OSError,ValueError) as exc:print(f"Could not reconcile {folder.name}: {exc}")
                    status=json.loads((folder/"buffer.json").read_text())["status"]
                    if status in ("confirm_remote","delivery_failed"):
                        print(f"Check {status} Buffer receipt: {folder.name}")
        can_post=publish and all(os.getenv(k) for k in ("BUFFER_ACCESS_TOKEN","BUFFER_TIKTOK_CHANNEL_ID","GH_MEDIA_TOKEN"))
        if backlog and can_post:
            folder=backlog[0]
        else:
            if len(backlog)>=5:return "Five verified episodes await TikTok connection"
            candidates=daily_candidates(spool)
            if can_post and os.environ.get("W10_N8N_RESEARCH") == "1":
                ready = any(item.get("autonomous") and not (spool / slug / "retry.json").exists()
                            for slug, item in candidates.items())
                if not ready:
                    from autonomous import generate
                    try:
                        generate(root)
                    except ValueError as exc:
                        print(f"Autonomous research: {exc}", flush=True)
                    candidates = daily_candidates(spool)
            save(root/"ideas.json",list(candidates))
            folder=None
            for slug in candidates:
                if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",slug):continue
                job=spool/slug
                if (job/"checks.json").exists():continue
                hold=job/"retry.json"
                if hold.exists():
                    retry = json.loads(hold.read_text())
                    if retry["after"] > time.time() and retry["reason"] != "Autonomous episode outside 65–100 seconds":
                        continue
                job.mkdir(exist_ok=True)
                try:
                    produce(candidates[slug], job, root)
                except ValueError as exc:
                    save(hold,{"after":time.time()+7*86400,"reason":str(exc)})
                    print(f"Held {slug}: {exc}");continue
                except OSError as exc:
                    save(hold,{"after":time.time()+3600,"reason":str(exc)})
                    print(f"Temporary failure for {slug}: {exc}")
                    # Preserve retries without letting a single source block other topics.
                    if (job/"script.json").exists():raise
                    continue
                folder=job;break
            if folder is None:return "No eligible episode"
        if can_post:
            status=submit(folder,json.loads((folder/"script.json").read_text()),os.environ["BUFFER_TIKTOK_CHANNEL_ID"])
            return f"{folder.name}: {status}"
        return f"{folder.name}: verified MP4, awaiting TikTok publishing configuration"

def refill(root, target=5):
    """Maintain the next five channel slots; the Buffer schedule handles UK daylight saving."""
    required=("BUFFER_ACCESS_TOKEN","BUFFER_TIKTOK_CHANNEL_ID","GH_MEDIA_TOKEN")
    missing=[key for key in required if not os.getenv(key)]
    if missing:raise RuntimeError("Missing configuration: "+", ".join(missing))
    if os.environ["BUFFER_TIKTOK_CHANNEL_ID"]!="6b0b52da8541f09ecbda429f":
        raise ValueError("The configured destination is not the What10Things TikTok channel")
    root.mkdir(parents=True,exist_ok=True)
    with (root/"worker.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        queued=0
        for receipt in sorted((root/"jobs").glob("*/buffer.json")):
            record=json.loads(receipt.read_text())
            if record["status"]=="queued":
                refresh(receipt.parent)
                record=json.loads(receipt.read_text())
                if record["status"]=="queued" and record.get("remote_status") in ("scheduled","sending"):
                    queued+=1
        for _ in range(max(0,target-queued)):
            result=run(root,True,locked=True,reconcile=False)
            print(result,flush=True)
            if "'status': 'queued'" not in result:
                raise RuntimeError("Queue below target: "+result)
            queued+=1
        return f"{queued} verified videos accepted into the TikTok queue"

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--root",type=Path,default=Path.home()/".local/share/what10things-shorts")
    ap.add_argument("--refill",action="store_true");ap.add_argument("--publish",action="store_true");ap.add_argument("--ideas",action="store_true");args=ap.parse_args()
    print(json.dumps(list(daily_candidates(args.root/"jobs")),indent=2) if args.ideas else refill(args.root) if args.refill else run(args.root,args.publish))
