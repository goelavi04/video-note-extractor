# summariser.py
# Sends transcript chunks to HuggingFace Inference API and builds the final summary

import os
import requests
from dotenv import load_dotenv

load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN")
API_URL = "https://router.huggingface.co/hf-inference/models/facebook/bart-large-cnn"

HEADERS = {
    "Authorization": f"Bearer {HF_TOKEN}"
}


def chunk_text(text: str, chunk_size: int = 800) -> list:
    # Split transcript into smaller chunks because BART has a token limit
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
    return chunks


def summarise_chunk(chunk: str) -> str:
    # Send one chunk to HuggingFace and get back a summary
    payload = {
        "inputs": chunk,
        "parameters": {
            "max_length": 150,
            "min_length": 40,
            "do_sample": False
        }
    }
    response = requests.post(API_URL, headers=HEADERS, json=payload)
    result = response.json()

    if isinstance(result, list) and "summary_text" in result[0]:
        return result[0]["summary_text"]
    else:
        raise ValueError(f"Unexpected response from HuggingFace: {result}")


def get_summary(full_text: str) -> dict:
    chunks = chunk_text(full_text)
    chunk_summaries = []

    for i, chunk in enumerate(chunks):
        print(f"Summarising chunk {i + 1} of {len(chunks)}...")
        summary = summarise_chunk(chunk)
        chunk_summaries.append(summary)

    # Combine all chunk summaries into one final summary
    combined = " ".join(chunk_summaries)

    # If combined summaries are long enough, summarise them again
    if len(combined.split()) > 800:
        print("Summarising combined chunks...")
        final_summary = summarise_chunk(combined)
    else:
        final_summary = combined

    return {
        "summary": final_summary,
        "chunk_count": len(chunks)
    }


def format_timestamp(seconds: float) -> str:
    # Convert raw seconds into HH:MM:SS format
    seconds = int(seconds)
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def get_highlights(timestamps: list, every_n_seconds: int = 60) -> list:
    # Pick one transcript entry every N seconds as a timestamped highlight
    highlights = []
    last_added = -every_n_seconds

    for entry in timestamps:
        if entry["start"] - last_added >= every_n_seconds:
            highlights.append({
                "timestamp": format_timestamp(entry["start"]),
                "seconds": int(entry["start"]),
                "text": entry["text"]
            })
            last_added = entry["start"]

    return highlights