# What10Things paper shorts

The ARM runner checks every three hours at minute 17 UTC and fills a rolling reserve of five verified videos. Buffer publishes them on the five existing What10Things slots per UK calendar day. Each batch drains completed episodes first, reconciles receipts, then renders more if needed. The daily research task reads UK Google Trending Now and available TikTok organic search evidence. It writes ranked, sourced two-speaker scripts in daily/YYYY-MM-DD.json. The server uses the London date, compares canonical subjects and aliases with earlier batches and verified jobs, and checks source passages before recording. If there are too few eligible topics the run reports the shortfall. The Moon and canal-locks episodes predate trend selection.

The TikTok daily search terms workflow uses optional repository secrets TIKTOK_DISCOVERY_ACCESS_TOKEN and TIKTOK_DISCOVERY_BUSINESS_ID. These belong to the TikTok Discovery application and account. The token requires discovery.search.words and the account needs advanced access. The workflow logs only the returned terms and their retrieval time. The Dropbox archive task copies verified media releases to /What10Things/Videos every three hours, using the release filename and hash to reconcile missed transfers.

The dialogue uses local Kokoro af_heart and bm_george on CPU. Complete turns are synthesized at conversational speed. Extra silence is inserted at identified full stops without stretching words. Speaker cutouts animate from the speech waveform. Renderer and source pack, timed script, WAV, MP4, and verification report are separate stages. Sampled encoded frames are checked for supported visual rules. For site-derived episodes the worker retains upstream text matches and checks numerical support before generating speech. This is a conservative lexical check, not a general semantic fact-checker. Custom science scenes add physical invariants. Uncertain cases stay out of the publishing queue.

## Run

Use the existing self-hosted ARM64 runner with Python 3.10+, FFmpeg/ffprobe with libx264 and AAC, curl, and Open Sans/DejaVu and URW Base35 fonts. On Debian/Ubuntu the font packages are fonts-open-sans, fonts-dejavu and fonts-urw-base35. The curated Moon stage uses the distro fonts under /usr/share/fonts. Jobs, models and receipts persist under ~/.local/share/what10things-shorts or the explicit --root path.

    python -m pip install -r requirements.txt
    python worker.py --ideas
    python worker.py
    python worker.py --refill

One-time TikTok setup: connect the intended What10Things TikTok channel to Buffer and store BUFFER_ACCESS_TOKEN and BUFFER_TIKTOK_CHANNEL_ID in repository Actions secrets. The workflow token uploads content-addressed MP4s to public media releases in this repository. The worker checks the public HTTPS bytes before sending the URL to Buffer. Buffer fetches it and queues an automatic TikTok video with AI disclosure. A queued receipt records acceptance by Buffer. Subsequent cycles query that receipt for the remote sent or error status. Ambiguous submissions retain confirm_remote to prevent duplicates. Reconcile these in Buffer before changing a receipt. Other social channels require their own destination mapping.

Use the Actions workflow summary for status. Without a connected publisher up to five episodes are rendered locally. The worker does not create additional compute or purchase services. To change the schedule, edit .github/workflows/paper-shorts.yml.

## Optional production assets

Use [the video asset guide](video_assets/GUIDE.md) to choose a recipe for each brief. Set `opening_treatment` to `question-card` on a standard episode to display the first spoken question until the answer starts. Use a concise question that fits the title area. The clip and subtitle helpers are available for source-footage jobs.
