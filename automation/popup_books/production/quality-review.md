# Reviewing an encoded episode

Run from the repository root. Supply timing data only when it describes the exact layout and edit being inspected. The preview profile accepts short working cuts.

```bash
python3 automation/popup_books/production/review_video.py \
  automation/popup_books/episode.mp4 --edition tiktok \
  --timing automation/popup_books/timing.json --out review/full
python3 automation/popup_books/production/review_video.py \
  short.mp4 --edition shorts --out review/short
```

The tool writes a nine-frame contact sheet and a JSON report bound to the SHA-256 of the actual MP4. Preserve both with the draft. Exit 0 means the technical checks passed. Exit 1 means the master failed at least one check. Exit 2 means inspection failed. The report records automated measurements separately from the questions for the independent editorial pass.

Both editions must decode, have H.264 video and AAC audio, a 9:16 release canvas of at least 720 × 1280, and audio and video lengths within 0.5 seconds. The full edition measures 240–300 seconds. The Shorts edition measures at least 61 and under 180 seconds. A near-black or silent interval occupying 95% of the master fails technical review.

Shorter black intervals and pauses are timecoded for listening or viewing. Six seconds of nearly stationary upper-picture content triggers a direction check. A diagram can legitimately remain still while the narrator explains it. An unnecessary camera drift can also evade detection. Use the spoken cue and the shot's purpose to decide. The crop excludes the caption region to prevent text changes from masking a held shot. The duration and level thresholds are local editorial choices.

Review the actual master with audio. Read each caption at ordinary phone size. For the opening, identify the question and the physical evidence visible before five seconds. For the middle, match an individual spoken action to the image. For the ending, state exactly how the image settles the opening question. Inspect each flagged time range and record a concrete correction or reason for keeping it. After revising, rerender and review the resulting file hash; also review the shorter cut in its own sequence.

With exact timings supplied, the packet also reports words per programme minute. A full minute or more averaging over 180 words per minute prompts a pace and caption review. This threshold is a local editorial signal. The [EBU summary of the BBC subtitle guidelines](https://qc.ebu.io/references/12/) explains the reading-speed reference and the role of editorial judgement.

The decoded mix is measured in integrated LUFS and true peak. The book encoder's target is −16 LUFS. A programme beyond −24 to −11 LUFS or higher than −0.2 dBTP prompts a listening check. Open and close the edit at ordinary playback speed and listen for speech masked by a sound effect, a voice change mid-sentence or a last word clipped as the credits begin.

Technical references: [FFprobe](https://ffmpeg.org/ffprobe.html), [FFmpeg black detection](https://ffmpeg.org/ffmpeg-filters.html#blackdetect_002c-blackdetect_005fvulkan), [frozen picture](https://ffmpeg.org/ffmpeg-filters.html#freezedetect), [silence](https://ffmpeg.org/ffmpeg-filters.html#silencedetect), and [loudness and true peak](https://ffmpeg.org/ffmpeg-filters.html#ebur128-1).

A local English speech recogniser can independently transcribe the encoded mix and flag individual words to audition. This complements listening. Stage a local CTranslate2 [tiny.en model](https://huggingface.co/Systran/faster-whisper-tiny.en) and [faster-whisper](https://github.com/SYSTRAN/faster-whisper) in an isolated environment; version 1.2.1 was tested with CPU int8. The script loads an existing model directory offline and records both the model and master hashes. Provide a timing file remapped to the actual edit when analysing a Short. Names, numbers and accents can produce recognition errors; the output is advisory.

```bash
python3 automation/popup_books/production/check_transcript.py master.mp4 \
  --model /path/to/local/tiny.en --timing timing.json --out review/transcript.json
```
