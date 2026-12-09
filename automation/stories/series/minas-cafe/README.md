# Mina’s café

Use the repository agents `skit-script`, `skit-assets`, `skit-director` and `skit-audio` for a new episode. Give each the same episode ID. The script agent supplies numbered lines. The asset agent resolves the series manifest and supplies recurring art. The director uses both to write a cue sheet and vocal intentions. The audio agent returns takes; the director conforms the picture to those takes.

The opening of *Karen sold tickets to my café* is the worked example. The shared set and cast live in set-v1.json and art_v1.py. Keep that version for related episodes; add versions deliberately when the series changes. opening.json combines the four handoffs for the sample. Cue fractions and caption word positions in this preview are estimates within the measured line durations.

To render the private preview, install Pillow and NumPy, and make FFmpeg and DejaVu Sans available. Supply the four previously approved mono PCM16, 24 kHz WAV files named till-01.wav through till-04.wav:

    python3 preview.py /path/to/takes preview.mp4

This command reuses supplied audio. It does not call a speech provider or publish. The existing daily paper-shorts workflow is separate.
