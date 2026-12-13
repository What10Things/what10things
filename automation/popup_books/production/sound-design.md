# Directing speech and sound

Use the existing two UK narrators. Give each line one thought that can be spoken in a breath. Put the short opening question on the first line. Break the answer at natural punctuation so the animation editor can cue an action from the spoken sentence. Read the alternate roles aloud and listen to the mix on a phone speaker. Check names, numbers, stresses, turn gaps, phrase endings and whether the question sounds genuinely interested. Rewrite troublesome phrasing and regenerate both the master and its timing file.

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

Choose conversational delivery by default. Use measured delivery for a technical explanation with several references to a diagram. Piper synthesizes the original phrasing at that pace. Compare the actual spoken word count and measured voice duration, and review the opening by ear. A script that runs long needs a cut and a fresh take.

Use an empty cues array when narration carries the scene. Available original effects are click, thud, chime, splash, rustle and rail. An optional cadence plays an original, quiet two-note G–C figure for a visibly resolved comparison. The existing optional opening_sound plays once at frame zero. Choose it to match an opening movement. Inside the episode, place each illustrative effect on the pictured action. Historic recordings or archive sound require media provenance, and these synthetic effects must never be described as location recordings.

The mixer sets a fixed cast and a fixed seed, gives sentence endings and speaker changes a little more room and leaves mastering headroom. The original turns, cues and duration remain in timing.json. sound_design.effects adds measured starts and durations for listening checks. Each effect finishes within its dialogue cue, so the existing whole-pair Shorts edit retains its sync. Earlier episodes continue through the original mixer.

The pilot and the daily build use the hash-pinned models from render.sh and the existing FFmpeg loudnorm pass. The final listening check should include the opening, the first voice handover, each authored effect and the reveal. Compare the sound with the frame that caused it.

[Piper synthesis API](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/API_PYTHON.md) · [FFmpeg loudness normalisation](https://ffmpeg.org/ffmpeg-filters.html#loudnorm)
