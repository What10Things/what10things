# What10Things paper shorts

The ARM runner checks the production queue daily at 09:17 UTC. Each run produces one episode or submits one waiting release. The original n8n research workflow supplies published ten-fact topics through the site API. Bootstrap topics and their hooks are in topics.json. The canal-lock and lunar episodes have authored source packs and bespoke animation. The remaining ideas draw on published site evidence and, where available, public-domain archive photographs. Unusable source packs or unillustrated topics are held.

The dialogue uses local Kokoro af_heart and bm_george on CPU. Complete turns are synthesized at conversational speed. Extra silence is inserted at identified full stops without stretching words. Speaker cutouts animate from the speech waveform. Renderer and source pack, timed script, WAV, MP4, and verification report are separate stages. Sampled encoded frames are checked for supported visual rules. Source traceability is not independent verification of every statement or photograph.

## Run

Use the existing self-hosted ARM64 runner with Python 3.10+, FFmpeg/ffprobe with libx264 and AAC, curl, and Open Sans/DejaVu and URW Base35 fonts. On Debian/Ubuntu the font packages are fonts-open-sans, fonts-dejavu and fonts-urw-base35. The curated Moon stage uses the distro fonts under /usr/share/fonts. Jobs, models and receipts persist under ~/.local/share/what10things-shorts or the explicit --root path.

    python -m pip install -r requirements.txt
    python worker.py --ideas
    python worker.py
    python worker.py --publish

One-time TikTok setup: connect the intended What10Things TikTok channel to Buffer and store BUFFER_ACCESS_TOKEN and BUFFER_TIKTOK_CHANNEL_ID in repository Actions secrets. The release job reuses FTP_USERNAME and FTP_PASSWORD from the existing website deployment. The media file is held on the website under its content hash. Buffer fetches it and queues an automatic TikTok video with AI disclosure. A queued receipt is acceptance by Buffer; it is not proof of a public TikTok post. Ambiguous submissions retain confirm_remote to prevent duplicates. Reconcile these in Buffer before changing a receipt. Other social channels require their own destination mapping.

Use the Actions workflow summary for status. Without a connected publisher up to five episodes are rendered locally. The worker does not create additional compute or purchase services. To change the schedule, edit .github/workflows/paper-shorts.yml.
