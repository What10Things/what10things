# What10Things YouTube Shorts

The owner authorised sending the existing fact/pop-up-book videos to YouTube
Shorts on 1 December 2026. The connected destination is the What10Things channel
`UCjHkHSi07huYEnSWxRItVaQ` through its existing Buffer connection.

## Publishing behaviour

- New successful production episodes receive a separate Shorts edition, up to
  175 seconds, at 19:00 Europe/London. The original opening and final complete
  question-and-answer pairs remain, along with editorially selected middle pairs.
- Eligible existing videos in `backfill.json` are sent at 13:00 Europe/London,
  one per day while the finite backlog remains. The improved London Christmas
  Lights edition was published on 1 December and its Buffer receipt is seeded.
  Its superseded earlier edit is excluded.
- The worker observes Buffer's free limits: no more than two YouTube posts per
  local day or eight pending posts. At most six backfill posts occupy the queue,
  leaving room for new episodes. The regular reconciliation job replenishes it.
- YouTube posts use automatic publishing, public visibility, Education category,
  AI disclosure and the general-audience setting. No paid APIs or extra hosting
  are used. A standard GitHub-hosted Ubuntu runner (free for this public
  repository) and the content-addressed GitHub media archive handle editing
  and hosting. Original daily book production continues on the ARM runner.

## Editorial handoff

Add `youtube_short` to each new `episode.json`:

```json
{
  "youtube_short": {
    "title": "An accurate title no longer than 100 characters",
    "pair_indices": [0, 2, 5],
    "description": "One or two unique sentences explaining the subject in natural language.",
    "hashtags": ["SpecificTopic", "RelatedSubject"]
  }
}
```

Pair zero means dialogue turns zero and one. The indices must be unique, in
source order, and include both the first and final Q&A pairs. Select a coherent
mini-story whose original timing stays below 175 seconds. The source renderer
now preserves `timing.json` with `episode.mp4` and `probe.json`; the editor cuts
only whole Q&A pairs and never accelerates narration or cuts off a spoken line.
Without an explicit selection, a structural fallback keeps the opening and
ending and admits whole middle pairs only when they fit. A story that cannot
retain its complete opening/ending within budget fails visibly for editorial
repair rather than publishing a truncated video.

Use the subject people would search for naturally in the title and first line
of the description. Keep the promise accurate. The publisher uses at most three
subject hashtags plus the channel/Shorts hashtags. Buffer does not expose
YouTube's separate hidden keyword-tag field or custom Shorts thumbnails. Buffer
organisation tags are internal labels and are not search metadata. The opening
visual, spoken hook and viewer retention remain part of the production brief.

## Recovery and inspection

Publishing receipts are stored in `state.json` on the `youtube-shorts-state`
branch. They are restored to a local work directory at the start of each run.
Each source has a stable key, prepared-media metadata and a Buffer receipt.
The worker durably saves submission intent to GitHub before calling Buffer,
reconciles ambiguous responses by media/title, and never blindly replays a
possibly accepted upload. Remote state conflicts or failures stop publishing.
Only public media/posting metadata is saved, never access tokens. The original
TikTok receipts are separate. Pre-migration queued workflow revisions retire
without publishing when they eventually start.

`youtube-shorts.yml` runs after successful book renders, on relevant changes,
four times daily for queue recovery, or by manual dispatch. It uploads a JSON
status artifact; `sent`, `queued`, `delivery_failed` and `confirm_remote` remain
distinct. Publishing errors are surfaced as failed workflow runs.

Local verification:

```bash
python3 -m unittest discover -s automation/youtube_shorts -p 'test_*.py' -v
```

References checked on 1 December 2026:
- https://support.google.com/youtube/answer/15424877
- https://support.buffer.com/en-us/articles/using-youtube-shorts-with-buffer-Jl8iR6jIck
- https://developers.buffer.com/reference.html
