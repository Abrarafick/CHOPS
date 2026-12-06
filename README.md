# 🌾 Chops – কৃষকের সহজ সাথী

> **One photo. The right farming decision.**
> A Bangla-first mobile web app that helps smallholder farmers identify crop diseases and soil problems from a photo, get weather-aware advice, and reach their local agriculture officer when the AI isn't sure.

**🔗 Live demo:** [https://bracc.vercel.app/](https://bracc.vercel.app/)

---

## 📖 About

Every season farmers ask the same question: *"What's wrong with my crop, and who can tell me?"*

**Chops** (চপস) is a pocket agronomist. A farmer takes a photo of a diseased leaf or dry soil, and the app walks through a transparent workflow, checking photo quality, crop and local weather, and matching against official agriculture guidance, before giving simple, step-by-step advice in Bangla.

Safety and honesty come first:

- ⚠️ **No invented chemicals.** Chops never makes up pesticide or medicine names or doses. For the right treatment it directs farmers to an agriculture officer.
- 📉 **Confidence threshold (70%).** If the AI is under 70% confident, it says so, asks for a clearer photo, or suggests showing the problem to an officer instead of guessing.
- 🏛️ **Official sources only.** Advice and alerts are matched against government and verified agriculture guidance (e.g. BARI / BRRI), not speculation.

## ✨ Features

| Feature | Description |
| --- | --- |
| 📸 **Scan crop or soil** | Take or upload a photo; the app auto-detects crop vs. soil |
| 🔍 **Disease & pest detection** | Result with confidence score, risk level, and urgency (e.g. "act within 3–5 days") |
| 🪜 **Step-by-step actions** | Simple, numbered "what to do now" instructions |
| 🌱 **Soil check** | Visual soil assessment, clearly stating what a photo *cannot* measure (pH, salinity, nutrients) |
| 🪪 **Soil card** | Farmers can enter their official soil card data for better advice |
| ⛈️ **Weather & alerts** | Hyperlocal weather, 7-day forecast, disease-risk warnings (e.g. late blight in potato), flood alerts |
| 💬 **Ask Chops** | Quick Q&A: *"What should I do now?"*, *"Medicine dose?"*, *"Should I irrigate?"* |
| 👨‍🌾 **Agriculture officer** | One-tap consent-based sharing of photo and field data with the local Upazila agriculture office, plus the national helpline **16123** |
| 🔊 **Voice support** | Listen to results, weather, and alerts in Bangla |
| 🕘 **Photo history** | Past scans and results saved per farmer |
| 🌐 **Bangla / English** | Bangla-first UI with a language toggle |

## 🔄 User Flow

```
Intro → Home → Scan → AI workflow → Result → Ask Chops / Officer
```

1. **Intro**: a short story screen introducing the problem and the app.
2. **Home**: greeting, local weather, risk alerts, shortcuts (disease, weather, soil, history).
3. **Scan**: capture or upload a crop/soil photo, with tips for a good photo.
4. **AI workflow**: image check → crop & weather check → official guide matching.
5. **Result**: diagnosis, confidence, risk, and actionable steps (or the uncertainty path if confidence < 70%).
6. **Follow-up**: ask Chops a question or send the case to the agriculture officer.

> 💡 In the demo, pick a different crop tab on the scan screen to see different results. Choose **Soil** for the soil workflow. **Jute** and **maize** fall below the 70% threshold to demonstrate the uncertainty path.

## 🛠️ Tech Stack

- **Frontend:** Static HTML pages (single-file simulator, no build step)
- **Hosting:** [Vercel](https://vercel.com/) (configured via `vercel.json`)
- **Design:** Mobile-first, simulated at **390 × 820** viewport

## 🔌 External APIs & AI Tools

<!-- TODO: List every external API / AI tool actually used in this project -->

| Tool / API | Used for |
| --- | --- |
| _e.g. Claude / Gemini / OpenAI_ | Crop and soil image analysis |
| _e.g. OpenWeatherMap_ | Weather and 7-day forecast |
| _e.g. Web Speech API / Google TTS_ | Bangla voice playback |
| _e.g. Vercel_ | Hosting |

> AI-assisted development tools (if any, e.g. Claude, ChatGPT, Copilot) used while building this project should be listed here too.

## 🚀 Getting Started

```bash
# Clone the repository
git clone https://github.com/Abrarafick/CHOPS.git
cd CHOPS

# No install or build step needed. Open the simulator directly:
# open Chops-Full-Working-App-Simulator.html in your browser

# Or serve it locally
npx serve .
```

Or simply visit the [live demo](https://bracc.vercel.app/).

## 📁 Project Structure

```
CHOPS/
├── assets/                                # Images (intro, header-field, header-soil, etc.)
├── video-project/                         # Pitch video project files
├── Chops-Full-Working-App-Simulator.html  # Working app demo (mobile simulator)
├── CHOPS-Pitch-Deck.html                  # Pitch deck
├── CHOPS-Pitch-Video.mp4                  # Pitch video
├── CHOPS-Subtitles.srt                    # Video subtitles
├── CHOPS-Voiceover-Script.md              # Video voiceover script
├── vercel.json                            # Vercel deployment config
├── LICENSE                                # MIT License
└── README.md
```

## 🎯 Design Principles

- **Bangla-first:** every screen, voice prompt, and message is written for rural Bangla-speaking farmers.
- **Low literacy friendly:** big buttons, short sentences, voice playback, icon-led navigation.
- **Honest AI:** shows uncertainty instead of faking confidence.
- **Human in the loop:** a real agriculture officer is always one tap away.
- **Privacy by consent:** photos and field data are shared only after the farmer explicitly agrees, and only with the local agriculture office.

## 🗺️ Roadmap

- [ ] Real AI model integration for disease and soil detection
- [ ] Live weather and official alert feeds
- [ ] SMS fallback for low-connectivity areas
- [ ] Offline mode
- [ ] More crops beyond the five main ones
- [ ] Verified local input-shop directory ("বিশ্বস্ত দোকান")

## 🤝 Contributing

Contributions, issues, and feature requests are welcome. Feel free to open an issue or submit a pull request.

## 📞 Support

For urgent crop problems in Bangladesh, call the national agriculture helpline: **16123**.

## 📄 License

This project is licensed under the [MIT License](LICENSE).

Copyright (c) 2026 Saharia Hassan Safin

---

<p align="center">Made by Alpha Nexus for Bangladeshi farmers</p>
