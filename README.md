# NoteFlow — Video Note Extractor

> Extract structured, AI-generated notes and timestamped highlights from any YouTube video.

![NoteFlow Hero](screenshots/screenshot1.png)

---

## Overview

NoteFlow is an AI-powered application that takes any YouTube URL and returns a clean summary of the video alongside timestamped highlights — telling you exactly what was discussed at each point in the video. Instead of watching a full lecture or tutorial, paste the URL and get structured notes in seconds.

Built as **Project 07** of the AI Mastery Roadmap, this project demonstrates a complete end-to-end NLP pipeline: transcript extraction, text chunking, abstractive summarisation via a remote AI model, and timestamp extraction — all served through a FastAPI backend with a professional frontend.

---

## Screenshots

### Landing Page
![Landing Page](screenshots/screenshot1.png)

### AI Summary Output
![Summary Output](screenshots/screenshot2.png)

### Timestamped Highlights
![Timestamped Highlights](screenshots/screenshot3.png)

---

## Features

- Paste any YouTube URL and receive a structured AI-generated summary
- Timestamped highlights extracted at regular intervals throughout the video
- Handles videos of any length using a map-reduce chunking strategy
- Graceful error handling for videos with disabled or missing captions
- Real-time status updates in the UI during processing
- Professional, responsive frontend — no frameworks, plain HTML/CSS/JS

---

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Transcript Extraction | `youtube-transcript-api` | Fetches captions and timestamps directly from YouTube |
| Summarisation Model | `facebook/bart-large-cnn` | Abstractive summarisation via HuggingFace Inference API |
| Backend | `FastAPI` | REST API serving the pipeline and frontend |
| Frontend | HTML / CSS / JS | Professional UI with real-time status feedback |
| Environment | `python-dotenv` | Secure API key management via `.env` |

---

## Architecture

```
User pastes YouTube URL
        │
        ▼
┌─────────────────────┐
│   transcriber.py    │  ← Extracts video ID, fetches transcript
│  youtube-transcript │     via YouTubeTranscriptApi
│       -api          │     Returns: full_text + timestamps[]
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│   summariser.py     │  ← Splits text into 800-word chunks
│                     │     Sends each chunk to HuggingFace
│  facebook/          │     bart-large-cnn via Inference API
│  bart-large-cnn     │     Combines chunk summaries → final summary
│                     │     Extracts highlights every 60 seconds
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│     main.py         │  ← FastAPI endpoint: POST /analyse
│     FastAPI         │     Orchestrates transcriber + summariser
│                     │     Returns JSON: summary + highlights
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  static/index.html  │  ← Renders summary and timestamped
│  HTML / CSS / JS    │     highlights in the browser
└─────────────────────┘
```

---

## Key Concepts

### Abstractive Summarisation
Unlike extractive summarisation (which picks sentences directly from the source), BART performs **abstractive summarisation** — it reads the full text and rewrites it in its own words, producing a natural, condensed summary rather than a collage of original sentences.

### BART (Bidirectional and Auto-Regressive Transformer)
`facebook/bart-large-cnn` is a transformer model developed by Meta AI, fine-tuned on CNN and Daily Mail news articles for summarisation. It uses a **bidirectional encoder** (reads the full context) paired with an **autoregressive decoder** (generates the summary token by token). It is one of the most widely used open-source summarisation models.

### Map-Reduce Chunking
YouTube transcripts can be extremely long. BART has an input token limit (~1024 tokens), so feeding the entire transcript at once would fail. The solution is **map-reduce summarisation**:

1. **Map** — split the transcript into chunks of 800 words, summarise each independently
2. **Reduce** — combine all chunk summaries into a single final summary

This approach works for videos of any length.

### HuggingFace Inference API
Rather than downloading the BART model locally (which is ~1.6 GB), we call HuggingFace's **Inference API** — a hosted service that runs the model on HuggingFace's servers. We send text, they run BART, we receive the summary. This requires only a free HuggingFace API token and no local GPU or large disk usage.

### Timestamp Extraction
The `youtube-transcript-api` returns each caption entry with a `start` field (in seconds). We sample one entry every 60 seconds to build the highlights list — giving the user a navigable timeline of what was discussed throughout the video.

---

## Project Structure

```
video-note-extractor/
│
├── main.py              # FastAPI app — /analyse endpoint + static file serving
├── transcriber.py       # YouTube transcript fetcher and timestamp extractor
├── summariser.py        # Text chunker + HuggingFace BART summariser
│
├── static/
│   └── index.html       # Complete frontend (HTML + CSS + JS)
│
├── .env                 # API keys (not committed to GitHub)
├── .gitignore           # Excludes venv, .env, __pycache__
└── README.md            # This file
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- A free [HuggingFace account](https://huggingface.co) with an API token

### Installation

```bash
# Clone the repository
git clone https://github.com/goelavi04/video-note-extractor.git
cd video-note-extractor

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux

# Install dependencies
pip install fastapi uvicorn youtube-transcript-api huggingface-hub requests python-dotenv
```

### Configuration

Create a `.env` file in the root directory:

```
HF_TOKEN=hf_your_token_here
```

To get a free HuggingFace token:
1. Go to [huggingface.co](https://huggingface.co) → Settings → Access Tokens
2. Create a new token with **Read** permissions
3. Copy and paste it into your `.env` file

### Running the App

```bash
python -m uvicorn main:app --reload
```

Open your browser and navigate to:

```
http://localhost:8000
```

---

## Usage

1. Find any YouTube video that has captions enabled (lectures, tutorials, TED Talks, podcasts work well)
2. Copy the full YouTube URL
3. Paste it into the input field and click **Analyse**
4. Wait 20–60 seconds (depending on video length) for the summary and highlights to appear
5. Read the AI-generated summary and use the timestamped highlights to jump to specific sections

> **Note:** The video must have captions enabled. Videos with captions disabled will return an error message.

---

## Supported Video Types

| Type | Works | Notes |
|---|---|---|
| Lectures & tutorials | Yes | Best results — dense, structured content |
| TED Talks | Yes | Excellent — clear speech, good captions |
| Podcasts | Yes | Works well with auto-generated captions |
| Music videos | Limited | Lyrics-only transcripts produce poor summaries |
| Videos without captions | No | Returns a clear error message |

---

## API Reference

### `POST /analyse`

Analyses a YouTube video and returns a summary with timestamped highlights.

**Request body:**
```json
{
  "url": "https://www.youtube.com/watch?v=VIDEO_ID"
}
```

**Response:**
```json
{
  "video_id": "VIDEO_ID",
  "summary": "AI-generated summary of the video...",
  "chunk_count": 3,
  "highlights": [
    { "timestamp": "00:00", "seconds": 0, "text": "Introduction to the topic" },
    { "timestamp": "01:02", "seconds": 62, "text": "First key concept explained" }
  ]
}
```

**Error responses:**
- `400` — Invalid URL, transcripts disabled, or no transcript found
- `500` — Internal server error (HuggingFace API issue or unexpected failure)

---

## Dependencies

```
fastapi
uvicorn
youtube-transcript-api
huggingface-hub
requests
python-dotenv
```

---

## Known Limitations

- Processing time scales with video length — long videos (1+ hour) may take 2–3 minutes
- HuggingFace free tier has rate limits; very rapid successive requests may be throttled
- Summary quality depends on caption quality — auto-generated captions with errors produce noisier summaries
- Timestamps reflect caption entry points, not semantic section boundaries

---

## Author

**Aviral Goel** — [github.com/goelavi04](https://github.com/goelavi04)

## License

MIT License — free to use, modify, and distribute.