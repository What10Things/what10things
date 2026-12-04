# Preview and release one daily episode

1. Use today's established London slug and deduplication checks. Branch from current main as `production-review/<slug>`. Commit the finished episode folder, including its storyboard and graphics, then push. Keep the production request pointer for the release step.
2. Read the latest **Review What10Things video** run for that branch. The ARM runner has up to five hours to synthesise, render and check the master. It uploads a seven-day checkpoint. A free standard Ubuntu runner builds and checks the Shorts edition from that exact file. If the edit job is interrupted, rerun failed jobs while the checkpoint is available. GitHub passes the successful master job’s artifact ID to the new attempt. After a confirmed self-hosted failure that prevents a master checkpoint, the producer can push one retry commit on the same preview branch with `[public-cpu-retry]` in its message. That attempt renders the master on standard `ubuntu-latest` in this public repository. Normal episodes use ARM. Look for `held-master` or `held-review` diagnostics for a quality failure. Repair creative defects on the same branch and push a fresh preview.
3. Download the successful `video-review-<run_id>-<run_attempt>` artifact. Review the actual `episode.mp4` and `short.mp4` alongside their independent `quality/master` and `quality/short` reports and contact sheets. Watch each opening at phone size with sound, the explanation, the payoff, every flagged interval and both sides of each Shorts splice. Check the source credit remains legible in every retained external shot. Use the creative review instructions in this directory. Record what was observable and its timestamp. Revise and render another preview if either cut fails editorial review. The daily production agent performs this review.
4. Read `preview.json` from the successful artifact. On main, carry over the exact reviewed production inputs. Add `automation/popup_books/episodes/<slug>/approval.json` using the schema below, and change `automation/popup_books/request.txt` to this slug in the same commit. The production workflow verifies the repository, completed preview run/attempt, branch, preview source against main, and artifact hashes. Both publishers consume the previously encoded media. The existing daily lock, Buffer receipts, channel IDs and scheduling still apply.
5. If a release job is retried, use the same approval and slug. Reconcile existing platform receipts before any retry of a submission. If the seven-day preview artifact expires before promotion, recreate the preview and assess the resulting encodes.

The two branches may have different Git commit IDs. Adding the approval and changing request.txt are expected. Changes to the selected episode, shared renderer, graphic bank, review code, Shorts editor or preview workflow require a fresh preview.

Approval schema (replace the example times and every placeholder with findings from the two actual encodes):

```json
{
  "decision": "release",
  "run_id": 12345,
  "run_attempt": 1,
  "head_sha": "<40-character preview commit from preview.json>",
  "master_sha256": "<preview.json files.episode.mp4>",
  "short_sha256": "<preview.json files.short.mp4>",
  "observations": {
    "master": {
      "hook": {"at_s": 0.5, "observed": "<what is visibly happening and what is promised>"},
      "explanation": {"at_s": 68.0, "observed": "<what the action demonstrates under the spoken line>"},
      "payoff": {"at_s": 239.0, "observed": "<how the image visibly answers the opening>"},
      "sound": "<what the reviewer heard in the encode>",
      "captions": "<phone-size caption clarity and placement>",
      "warning_disposition": "<what happened at any flagged time and why release is justified>"
    },
    "short": {
      "hook": {"at_s": 0.5, "observed": "<opening of the short>"},
      "explanation": {"at_s": 19.0, "observed": "<coherent causal step across the actual edit>"},
      "payoff": {"at_s": 75.0, "observed": "<visible resolution in the shorter cut>"},
      "sound": "<audio continuity across splices>",
      "captions": "<caption and credit visibility in the shorter cut>",
      "warning_disposition": "<actual disposition, if flagged>"
    }
  }
}
```
