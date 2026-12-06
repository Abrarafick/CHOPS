import asyncio, json, os, wave
import numpy as np
import edge_tts
import miniaudio

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(OUT_DIR)
SR = 44100

SCENES = [
    {
        "id": "scene1",
        "title": "Opening",
        "target_dur": 15.0,
        "lines": [
            "Agriculture feeds our nation, yet millions of smallholder farmers still make critical crop decisions alone.",
            "Meet CHOPS, a Bangla AI-powered smart agriculture assistant built to put timely, trustworthy farming guidance right in every farmer's pocket."
        ]
    },
    {
        "id": "scene2",
        "title": "The Problem",
        "target_dur": 30.0,
        "lines": [
            "Every season, farmers face the same urgent challenge.",
            "When crops fall sick, reaching an agricultural expert takes days, and without proper guidance, identifying diseases early is hard.",
            "Delayed action damages harvests. Out of fear of losing their yield, many farmers apply unnecessary or incorrect chemicals, raising costs and harming soil and health.",
            "On top of that, unpredictable weather makes every spray and irrigation decision even riskier."
        ]
    },
    {
        "id": "scene3",
        "title": "UN SDG Alignment",
        "target_dur": 30.0,
        "lines": [
            "CHOPS is designed in direct alignment with three United Nations Sustainable Development Goal targets.",
            "First, SDG 2, Target 2.4: supporting sustainable food production systems and resilient agricultural practices through AI disease checks and weather advice.",
            "Second, SDG 12, Target 12.4: promoting sound chemical management by helping farmers avoid unnecessary pesticide use.",
            "And third, SDG 13, Target 13.1: strengthening resilience to extreme weather. These are our aligned targets, with Target 2.4 as our strongest focus."
        ]
    },
    {
        "id": "scene4",
        "title": "Our Solution",
        "target_dur": 45.0,
        "lines": [
            "Here is how CHOPS works in practice. A farmer opens the simple Bangla interface and captures or uploads a photo of a diseased leaf or an entire plant.",
            "Our AI workflow checks image clarity, analyzes the crop symptoms, and identifies the possible disease.",
            "Instead of inventing chemical doses, CHOPS displays clear disease information, localized treatment steps, and Bangla voice guidance.",
            "It also includes a 70 percent confidence safety gate that connects uncertain cases to a local agriculture officer.",
            "Alongside scanning, our weather advisory helps farmers prepare for rain, storms, and blight-friendly conditions."
        ]
    },
    {
        "id": "scene5",
        "title": "Business Model",
        "target_dur": 35.0,
        "lines": [
            "To keep CHOPS sustainable while remaining affordable for small-scale farmers, we propose four complementary revenue streams.",
            "First, a Freemium model, keeping basic disease detection and weather alerts free for farmers while offering advanced features through a premium tier.",
            "Second, B2B partnerships with agricultural organizations, NGOs, and cooperatives.",
            "Third, institutional services for agricultural research and development programs.",
            "And fourth, premium agricultural insights providing deeper crop health reports, ensuring smallholder farmers never face a paywall for essential protection."
        ]
    },
    {
        "id": "scene6",
        "title": "Closing",
        "target_dur": 25.0,
        "lines": [
            "By combining accessible Bangla design, voice guidance, and responsible AI guardrails, CHOPS turns every smartphone into a trusted farming companion.",
            "With CHOPS, we are bringing smarter agriculture closer to every farmer. Because healthier crops today mean a more sustainable tomorrow.",
            "CHOPS. Smarter Farming, Healthier Future."
        ]
    }
]

VOICE = "en-US-AndrewNeural"

async def synth_line(text, mp3_path):
    comm = edge_tts.Communicate(text, VOICE, rate="-3%")
    await comm.save(mp3_path)

def decode_mp3(mp3_path):
    dec = miniaudio.decode_file(mp3_path, output_format=miniaudio.SampleFormat.SIGNED16, nchannels=1, sample_rate=SR)
    return np.frombuffer(dec.samples, dtype=np.int16).astype(np.float32) / 32768.0

def fmt_srt_time(sec):
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    ms = int(round((sec - int(sec)) * 1000))
    if ms == 1000:
        s += 1
        ms = 0
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def generate_ambient_music(total_sec):
    n = int(total_sec * SR)
    t = np.linspace(0, total_sec, n, endpoint=False)
    # Warm, uplifting C-major / A-minor / F-major / G-major progression (4 sec per chord)
    chords = [
        [261.63, 329.63, 392.00],  # C
        [220.00, 261.63, 329.63],  # Am
        [174.61, 220.00, 261.63],  # F
        [196.00, 246.94, 293.66],  # G
    ]
    pad = np.zeros(n, dtype=np.float32)
    arp = np.zeros(n, dtype=np.float32)
    chord_len = 4.0
    num_chords = int(np.ceil(total_sec / chord_len))
    for ci in range(num_chords):
        s_idx = int(ci * chord_len * SR)
        e_idx = min(n, int((ci + 1) * chord_len * SR))
        if s_idx >= n:
            break
        seg_t = t[s_idx:e_idx] - ci * chord_len
        freqs = chords[ci % len(chords)]
        # Smooth pad envelope
        env = np.sin(np.pi * np.clip(seg_t / chord_len, 0, 1)) ** 0.45
        for f in freqs:
            pad[s_idx:e_idx] += (0.28 * np.sin(2 * np.pi * f * seg_t) + 0.06 * np.sin(4 * np.pi * f * seg_t)) * env
        # Gentle soft pluck every 0.5s
        for beat in range(8):
            bs = s_idx + int(beat * 0.5 * SR)
            be = min(e_idx, bs + int(0.8 * SR))
            if bs >= e_idx:
                break
            bt = np.arange(be - bs) / SR
            bf = freqs[beat % len(freqs)] * 2.0
            b_env = np.exp(-bt * 5.5) * (1 - np.exp(-bt * 80))
            arp[bs:be] += 0.14 * np.sin(2 * np.pi * bf * bt) * b_env
    # Gentle fade in & out
    fade_in = min(n, int(2.0 * SR))
    fade_out = min(n, int(3.0 * SR))
    music = pad * 0.35 + arp * 0.45
    music[:fade_in] *= np.linspace(0, 1, fade_in)
    music[-fade_out:] *= np.linspace(1, 0, fade_out)
    # Slight stereo widening
    left = music
    right = np.roll(music, int(0.012 * SR)) * 0.96
    return np.stack([left, right], axis=1)

async def main():
    tmp_dir = os.path.join(OUT_DIR, "tmp_tts")
    os.makedirs(tmp_dir, exist_ok=True)
    
    scene_meta = []
    subtitles = []
    voice_chunks = []
    cur_t = 0.0

    for sc in SCENES:
        sc_start = cur_t
        sc_audio = []
        # 0.45s breathing room at start of each scene
        lead_pad = np.zeros(int(0.45 * SR), dtype=np.float32)
        sc_audio.append(lead_pad)
        cur_t += 0.45

        for li, line in enumerate(sc["lines"]):
            mp3_p = os.path.join(tmp_dir, f"{sc['id']}_{li}.mp3")
            await synth_line(line, mp3_p)
            pcm = decode_mp3(mp3_p)
            dur = len(pcm) / SR
            subtitles.append({
                "start": cur_t,
                "end": cur_t + dur,
                "text": line
            })
            sc_audio.append(pcm)
            cur_t += dur
            gap = np.zeros(int(0.35 * SR), dtype=np.float32)
            sc_audio.append(gap)
            cur_t += 0.35

        spoken_dur = cur_t - sc_start
        target_dur = max(sc["target_dur"], spoken_dur + 0.6)
        tail_samples = int((target_dur - spoken_dur) * SR)
        if tail_samples > 0:
            sc_audio.append(np.zeros(tail_samples, dtype=np.float32))
            cur_t += tail_samples / SR

        sc_pcm = np.concatenate(sc_audio)
        voice_chunks.append(sc_pcm)
        scene_meta.append({
            "id": sc["id"],
            "title": sc["title"],
            "start": round(sc_start, 3),
            "end": round(cur_t, 3),
            "duration": round(cur_t - sc_start, 3)
        })
        print(f"{sc['id']} ({sc['title']}): {sc_start:.2f}s -> {cur_t:.2f}s (dur {cur_t - sc_start:.2f}s)")

    voice_mono = np.concatenate(voice_chunks)
    total_sec = len(voice_mono) / SR
    print(f"Total video duration: {total_sec:.2f}s")

    # Stereo voice + ducked ambient music
    voice_stereo = np.stack([voice_mono, voice_mono], axis=1) * 0.92
    music_stereo = generate_ambient_music(total_sec)
    # Compute smooth ducking envelope from voice energy
    abs_v = np.abs(voice_mono)
    win = int(0.25 * SR)
    kernel = np.ones(win, dtype=np.float32) / win
    env = np.convolve(abs_v, kernel, mode="same")
    duck = np.where(env > 0.015, 0.11, 0.22).astype(np.float32)
    mixed = voice_stereo + music_stereo * duck[:, None]
    mixed = np.clip(mixed, -0.98, 0.98)

    wav_path = os.path.join(OUT_DIR, "audio_master.wav")
    pcm16 = (mixed * 32767.0).astype(np.int16)
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm16.tobytes())

    # Write SRT
    srt_path = os.path.join(ROOT_DIR, "CHOPS-Subtitles.srt")
    with open(srt_path, "w", encoding="utf-8") as f:
        for i, sub in enumerate(subtitles, 1):
            f.write(f"{i}\n{fmt_srt_time(sub['start'])} --> {fmt_srt_time(sub['end'])}\n{sub['text']}\n\n")

    # Write timings.json
    meta = {
        "total_duration": round(total_sec, 3),
        "sample_rate": SR,
        "scenes": scene_meta,
        "subtitles": subtitles
    }
    with open(os.path.join(OUT_DIR, "timings.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print("Audio & SRT complete!")

if __name__ == "__main__":
    asyncio.run(main())
