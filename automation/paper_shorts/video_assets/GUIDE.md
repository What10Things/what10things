# On-demand video production assets

Choose by the material in the brief. Use the local recipe first. The pinned source provides the full specialist workflow when deeper direction is needed. Keep creative authoring in the existing agent session. Routine jobs use local media and existing workers.

For a paper-cutout explainer, read the [paper Shorts series brief](../../video_critique/briefs/what10things-paper-shorts.json). When the answer describes a physical change, keep a fixed reference in shot across that change. Screen the first answer muted and identify both the reference and the moving object.

## talking-head — Ghost Editor

Mark the best complete take of each line. Cut false starts at breath boundaries, preserve reaction pauses, and place captions below the speaker’s face. Check a frame at each cut. Use these editing rules with the local renderer.

[Local specialist guide](references/ghost-editor.md) · [Upstream files at this revision](https://github.com/kurbaitaev/ghost-editor/tree/a775c8a0717b2fa6be0ff510501360ffaea4b8a7)

## excerpt — Claude Shorts

Read the timed transcript. Select a complete question and answer, record start and end times, and check the seconds on either side. Supply a short opening question if the first line assumes missing context. Keep the edit decision with the source job.

[Local specialist guide](references/claude-shorts.md) · [Upstream files at this revision](https://github.com/AgriciDaniel/claude-shorts/tree/a369fad9d84287edbb8fa3ab515f268e770f683b)

## reference-motion — MotionClone

For an owned reference, mark each shot boundary, text entrance, easing and hold. Rebuild one editable title or transition with the series artwork. Compare first, middle and last frames before saving it as a reusable asset.

[Specialist workflow](https://github.com/kurshinator/motionclone/blob/c2bdab5af79bd330998133db71e01a5eff7484e5/docs/AGENT-WORKFLOW.md)

## vertical-hook — iart.ai Motion Skills

Use the first spoken question as the opening visual when it makes sense on its own. Keep it legible from the first frame, animate the accent only, and clear it when the answer begins. For paper shorts set opening_treatment to question-card.

[Local specialist guide](references/short-form-video.md) · [Upstream files at this revision](https://github.com/iart-ai/tiktok-video-skills/tree/88e7152fc2710fa16852d013959cfd988a8adc8b)

## 3d-insert — ThreeJS Skills

For a spatial explanation, define the camera, geometry and one labelled movement. Sample animation from frame number at fixed fps. Review an orbit or loop at the join and save the rendered insert for reuse. Daily workers consume the finished asset.

[Local specialist guide](references/threejs-animation.md) · [Upstream files at this revision](https://github.com/CloudAI-X/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95)

## source-media — yt-dlp

For a supported source you can reuse, fetch subtitles first. Use a private job directory and retain the source URL and timecodes with the edit decision.

    yt-dlp --no-playlist --skip-download --write-subs --sub-langs 'en.*' -o 'source.%(ext)s' -- "$SOURCE_URL"

If the clip itself is required, download the single video with `yt-dlp --no-playlist -o 'source.%(ext)s' -- "$SOURCE_URL"`. Pass URLs as process arguments. Use the local master directly when available.

## transcription — Whisper

Prefer the existing timed script or matching source subtitle track. For unscripted English audio without timings, use a local whisper.cpp installation and an available English model:

    ffmpeg -nostdin -i source.mp4 -vn -ar 16000 -ac 1 -c:a pcm_s16le speech.wav
    whisper-cli -m "$WHISPER_MODEL" -f speech.wav -l en -t 2 -osrt -of captions

Verify names, numbers and the cut boundaries against the audio. If the model is unavailable, report the missing dependency for this job.

## finish — FFmpeg

For a selected excerpt, use the source start time and clip duration recorded by the editor. This example fits the entire picture inside a vertical canvas and retains the original framing. It expects a source with audio.

    ffmpeg -nostdin -ss "$START" -i source.mp4 -t "$DURATION" -vf 'scale=720:1280:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1' -map 0:v:0 -map 0:a:0 -c:v libx264 -threads 2 -pix_fmt yuv420p -c:a aac -movflags +faststart preview.mp4
    ffprobe -v error -show_entries stream=codec_type,width,height:format=duration -of json preview.mp4

For generated paper shorts, use the worker's existing render and verification stages. For recurring skits, retain cast, set, voice and title treatment across episodes. Use the excerpt recipe for teasers and the reference-motion recipe for reusable series titles.

Run the bundled commands from this directory inside an existing job workspace. Both write a local file and replace the destination only after producing output.

    python prepare.py excerpt /path/source.mp4 /path/clip.mp4 --start 4.2 --duration 15
    python prepare.py transcribe /path/source.mp4 /path/captions.srt --model /path/ggml-base.en.bin

## Shot planning and recurring cast — AI Video Factory 0.6.0

Use this recipe when a visual demonstration, character reaction or product comparison needs deliberate timing. For ordinary captioned footage use the existing edit recipe.

1. Match recurring characters to the series' existing artwork, voice and set. Keep their asset IDs with the episode brief. See [character reuse](references/ai-video-factory/CHARACTER_GALLERY.md).
2. For each important beat, identify the subject, one visible action, the phrase it accompanies, what the viewer should see, and how long to hold it. See [shot intent](references/ai-video-factory/SHOT_INTENT.md).
3. Translate that direction into the current renderer's supported scene fields or a prepared insert. Keep a production note for direction the renderer cannot express. See [motion options in the upstream renderer](references/ai-video-factory/SCENE_MOTION.md).
4. Inspect the encoded frames around the reveal with the actual narration. Verify the payoff is visible before the cut and captions leave it readable.

Example café beat: Karen asks for the manager. Stay on the waitress as she turns her badge towards Karen. Reveal “Manager” on the turn, then hold the reaction before the next line. Reuse the café master, waitress and Karen assets across episodes.

Source: [Ersin Koç, AI Video Factory v0.6.0](https://github.com/ersinkoc/AI-Video-Factory/tree/v0.6.0). The bundled references describe the upstream Studio. Use the existing local audio and FFmpeg workflows for everyday production.

### Directing dialogue and reactions

For each exchange, write a short performance beat for each visible actor. Give the speaker an intention, a gesture tied to a word or object, and a resting pose. Give the listener a specific cue to register, a change of gaze or expression, and time to react before answering. A deliberate still hold can carry the punchline.

Stage motion from the support leg through the hips, torso and shoulders to the hand. Use different timing for the two arms. A hand carrying a bag or resting on a counter keeps its contact and follows its load. Let the eyes lead a head turn, the wrist follow a reach, and the gesture settle after the line. Choose a blink, brow change, lean or weight transfer when it serves the beat. Avoid cycling these motions on every line.

Show the stance when a weight change matters. Keep planted shoes fixed. When legs are hidden, communicate the transfer through shoulders and torso and preserve the foreground counter. At cuts, match hand position, eyeline and the direction of motion. Review the encoded exchange muted for readable acting, then with the actual voice track for emphasis and reaction timing.
