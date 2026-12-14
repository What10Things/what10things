"""Synthesize a two-voice score and tie optional original foley to measured speech."""

from collections import Counter
import io
import json
import math
from pathlib import Path
import wave

import numpy as np

VOICE_NAMES = ("northern_english_male", "alba")
RATE = 22050
DELIVERY_LENGTH = {"conversational": .97, "measured": 1.16}
EFFECT_SECONDS = {"click": .09, "thud": .23, "chime": .49, "splash": .44, "rustle": .30, "rail": .68, "cadence": .60}


def validate_design(episode):
    design = episode["sound_design"]
    if not isinstance(design, dict) or type(design.get("version")) is not int or design["version"] != 1:
        raise ValueError("sound_design.version must be 1")
    if not isinstance(design.get("delivery", "conversational"), str) or design.get("delivery", "conversational") not in DELIVERY_LENGTH:
        raise ValueError("sound_design.delivery must be conversational or measured")
    if not isinstance(design.get("cues"), list):
        raise ValueError("sound_design.cues must be a list")
    dialogue = episode["dialogue"]
    if not isinstance(dialogue, list) or not dialogue or not all(
        isinstance(turn, list) and turn and all(isinstance(line, str) and line.strip() for line in turn)
        for turn in dialogue
    ):
        raise ValueError("dialogue must contain non-empty spoken lines")
    counts = Counter(line for turn in dialogue for line in turn)
    seen = set()
    for cue in design["cues"]:
        if not isinstance(cue, dict) or not isinstance(cue.get("line"), str) or counts[cue["line"]] != 1:
            raise ValueError("Each sound cue must match exactly one complete dialogue line")
        if cue["line"] in seen:
            raise ValueError("A dialogue line can carry only one effect")
        seen.add(cue["line"])
        if cue.get("effect") not in EFFECT_SECONDS or not isinstance(cue.get("action"), str) or not cue["action"].strip():
            raise ValueError("Each effect needs a supported name and its visible action")
        delta = cue.get("offset_seconds", 0)
        if type(delta) not in (int, float) or not math.isfinite(delta) or delta < 0:
            raise ValueError("Sound offsets must be finite and non-negative")
    opening = episode.get("opening_sound")
    if opening is not None and opening not in EFFECT_SECONDS:
        raise ValueError("Unsupported opening_sound")
    return design


def pause_seconds(line, end_of_turn):
    """The take already includes up to 45 ms of natural release."""
    ending = line.rstrip().rstrip('”’"\'').rstrip()
    if ending.endswith(("…", "...")):
        pause = .29
    elif ending.endswith(("?", "!")):
        pause = .21
    elif ending.endswith("."):
        pause = .165
    else:
        pause = .075
    return max(.24, pause) if end_of_turn else pause


def speech(voice, config, line):
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as target:
        voice.synthesize_wav(line, target, syn_config=config)
    buffer.seek(0)
    with wave.open(buffer, "rb") as input_wav:
        if (input_wav.getframerate(), input_wav.getsampwidth(), input_wav.getnchannels()) != (RATE, 2, 1):
            raise ValueError("Unexpected Piper voice format")
        samples = np.frombuffer(input_wav.readframes(input_wav.getnframes()), dtype="<i2").astype(np.float32)
    active = np.flatnonzero(np.abs(samples) > 65)
    if not len(active):
        raise ValueError(f"No speech produced for {line!r}")
    start = max(0, active[0] - round(.025 * RATE))
    end = min(len(samples), active[-1] + round(.045 * RATE) + 1)
    return samples[start:end]


def effect_samples(kind, rng):
    """Quiet illustrative Foley with soft edges. No recordings or music required."""
    t = np.arange(round(EFFECT_SECONDS[kind] * RATE)) / RATE
    noise = rng.normal(size=len(t))
    if kind == "cadence":
        # Two short felted notes, a rising fourth that settles as the evidence appears.
        samples = np.zeros_like(t)
        for onset, frequency, gain in ((0., 392., 1.), (.22, 523.25, .82)):
            note = np.maximum(t - onset, 0.)
            envelope = np.minimum(note / .009, 1.) * np.exp(-note / .08)
            samples += gain * envelope * (np.sin(2 * np.pi * frequency * note)
                                           + .15 * np.sin(4 * np.pi * frequency * note))
        return samples * (900 / np.max(np.abs(samples)))
    if kind == "rail":
        # A short, low rolling sound with a little wheel chatter.
        body = np.convolve(noise, np.ones(22) / 22, "same") * (0.6 + 0.4 * np.cos(2 * np.pi * 13 * t))
        body += .085 * np.sin(2 * np.pi * (86 * t + 10 * t ** 2))
        envelope = np.sin(np.pi * t / EFFECT_SECONDS[kind]) ** 2
    elif kind in {"splash", "rustle"}:
        window = 7 if kind == "splash" else 3
        body = np.convolve(noise, np.ones(window) / window, "same")
        envelope = np.sin(np.pi * t / EFFECT_SECONDS[kind]) ** 2 * np.exp(-2.8 * t)
    else:
        frequency = {"click": 820, "thud": 87, "chime": 680}[kind]
        body = np.sin(2 * np.pi * frequency * t) + .23 * np.sin(2 * np.pi * frequency * 2.5 * t)
        envelope = np.minimum(t / .006, 1) * np.exp(-6 * t / EFFECT_SECONDS[kind])
    samples = body * envelope
    return samples * (1350 / max(np.max(np.abs(samples)), .01))


def mix_foley(samples, design, opening, cues):
    rng = np.random.default_rng(43)
    timed = {line: (start, duration) for start, duration, _, line in cues}
    events = []
    if opening:
        events.append((0, len(samples) / RATE, opening, "Opening action"))
    for cue in design["cues"]:
        start, duration = timed[cue["line"]]
        offset = cue.get("offset_seconds", 0)
        if offset >= duration:
            raise ValueError(f"Sound offset falls outside spoken line: {cue['line']!r}")
        events.append((start + offset, duration - offset, cue["effect"], cue["action"]))
    receipt = []
    for start, available, kind, action in sorted(events):
        first = round(start * RATE)
        signal = effect_samples(kind, rng)
        count = min(len(signal), round(available * RATE), len(samples) - first)
        if count < 2:
            raise ValueError("Sound has no room in its cue")
        tail = min(round(.015 * RATE), count)
        signal[count - tail:count] *= np.linspace(1, 0, tail)
        samples[first:first + count] += signal[:count]
        receipt.append({"at": first / RATE, "duration": count / RATE, "effect": kind, "action": action})
    return receipt


def render(episode, model_dir, output_dir):
    import onnxruntime
    from piper import PiperVoice
    from piper.config import SynthesisConfig

    design = validate_design(episode)
    onnxruntime.set_seed(43)
    voices = [PiperVoice.load(model_dir / f"{name}.onnx") for name in VOICE_NAMES]
    # Preserve stable casting and leave headroom for effects before the renderer normalises the master.
    delivery = design.get("delivery", "conversational")
    config = SynthesisConfig(length_scale=DELIVERY_LENGTH[delivery], volume=.84)
    chunks = [np.zeros(round(.04 * RATE), dtype=np.float32)]
    position = len(chunks[0])
    turns, cues = [], []
    for index, lines in enumerate(episode["dialogue"]):
        turn_start = position / RATE
        for number, line in enumerate(lines):
            take = speech(voices[index % 2], config, line)
            cues.append([position / RATE, len(take) / RATE, index % 2, line])
            last = number == len(lines) - 1
            gap = np.zeros(round(pause_seconds(line, last) * RATE), dtype=np.float32)
            chunks.extend([take, gap])
            position += len(take) + len(gap)
        turns.append([turn_start, (position - len(gap)) / RATE])
    finish_mix(episode, design, chunks, turns, cues,
               {"delivery": delivery, "voices": list(VOICE_NAMES)}, output_dir)


def finish_mix(episode, design, chunks, turns, cues, metadata, output_dir):
    # Include just enough tail for the final word's release.
    chunks.append(np.zeros(round(.35 * RATE), dtype=np.float32))
    samples = np.concatenate(chunks)
    effects = mix_foley(samples, design, episode.get("opening_sound"), cues)
    peak = np.max(np.abs(samples))
    if peak > 32000:
        samples *= 32000 / peak
    with wave.open(str(output_dir / "mix.wav"), "wb") as out:
        out.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        out.writeframes(np.rint(samples).astype("<i2").tobytes())
    timing = {"turns": turns, "cues": cues, "duration": len(samples) / RATE,
              "sound_design": {"version": 1, **metadata, "effects": effects}}
    (output_dir / "timing.json").write_text(json.dumps(timing, indent=2) + "\n", encoding="utf-8")
    print(f"Mixed {len(cues)} lines and {len(effects)} action cues in {timing['duration']:.3f}s")
