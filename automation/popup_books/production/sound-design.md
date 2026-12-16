# Directing speech and sound

Use the existing two UK narrators. Give each line one thought that can be spoken in a breath. Put the short opening question on the first line. Break the answer at natural punctuation so the animation editor can cue an action from the spoken sentence. Read the alternate roles aloud and listen to the mix on a phone speaker. Check names, numbers, stresses, turn gaps, phrase endings and whether the question sounds genuinely interested. Rewrite troublesome phrasing and regenerate both the master and its timing file.

### Narration for new episodes

Use the authorised ElevenLabs workspace for both sides of the exchange. Before generation, check the live included balance, the exact model and voice quote, commercial rights and durable Infinity status. Apply the owner's current daily, audition, reserve and aggregate limits to the whole job including retries. Keep the spend ledger private. A render retry or Shorts edit uses stored audio and consumes zero credits. When access or performance cannot be verified, hold the episode and record the reason.

On first use, listen to a private loudness-matched opening exchange against the archived Piper reference. Give the questioner something happening on screen to react to. Have the explainer answer the other person directly. Listen for curiosity, intelligibility, changes of stress, and continuity across replies. Record the actual listening evidence before full generation. After a passing audition, commit the cast once to `production/narration-cast.json` with `provider` set to `ElevenLabs`, the provider's exact `model`, the actual `settings` object, `voices.questioner` and `voices.explainer` IDs, and a non-secret `audition_evidence` reference. Lock the same cast for subsequent episodes.

Generate each complete turn as the exact dialogue phrases joined by one space. Before spending, look up its `request_key` in the existing episode narration manifest and saved generation receipts. Compute the key with `request_key(text, model, voice, settings)` in `elevenlabs_takes.py`. Reuse a matching take. Recover any pending generation by its original ID before deciding on a retry. Save each original downloaded speech file under `episodes/<slug>/narration/takes/<full audio SHA-256>`. Use the actual provider generation receipt to record the ID, voice and model. Keep keys and signed download URLs out of Git.

Commit `narration/manifest.json` alongside the audio. It contains `provider` set to `ElevenLabs` and `turns` in dialogue order. Each turn records `request_key`, `audio_sha256`, `generation_id`, `voice_id`, `model_id`, and `phrases`. Each phrase records its exact `text` and measured `start_s` and `end_s` relative to the decoded take. Obtain phrase times from provider alignment or offline alignment against those same bytes and check them against playback. The CPU renderer verifies the saved audio, keeps natural pauses, times the foley and captions and writes the voice and take receipts to `timing.json`. The existing Short editor cuts this exact narrated master.

New episodes opt into the directed mix with this object in episode.json. A cue's line is an exact, unique string from dialogue. The offset starts at that line's measured beginning; verify the pictured action against the final timings.

```json
{
  "sound_design": {
    "version": 1,
    "delivery": "measured",
    "cues": [
      {
        "line": "The grass parks under the stand.",
        "effect": "rail",
        "offset_seconds": 0.15,
        "action": "In the paper model, the trays roll beneath the stand."
      }
    ]
  }
}
```

Choose conversational delivery by default. Use measured delivery for a technical explanation with several references to a diagram. Direct that pace in the actual ElevenLabs take. Compare the actual spoken word count and measured voice duration, and review the opening by ear. A script that runs long needs a cut and a fresh take.

Use an empty cues array when narration carries the scene. Available original effects are click, thud, chime, splash, rustle and rail. An optional cadence plays an original, quiet two-note G–C figure for a visibly resolved comparison. The existing optional opening_sound plays once at frame zero. Choose it to match an opening movement. Inside the episode, place each illustrative effect on the pictured action. Historic recordings or archive sound require media provenance, and these synthetic effects must never be described as location recordings.

The mixer sets a fixed cast and a fixed seed, gives sentence endings and speaker changes a little more room and leaves mastering headroom. The original turns, cues and duration remain in timing.json. sound_design.effects adds measured starts and durations for listening checks. Each effect finishes within its dialogue cue, so the existing whole-pair Shorts edit retains its sync. Earlier episodes continue through the original mixer.

Archived Piper builds use the pinned models. The daily build mixes the saved ElevenLabs takes and uses the existing FFmpeg loudnorm pass. The final listening check should include the opening, the first voice handover, each authored effect and the reveal. Compare the sound with the frame that caused it.

[Piper synthesis API](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/API_PYTHON.md) · [FFmpeg loudness normalisation](https://ffmpeg.org/ffmpeg-filters.html#loudnorm)
