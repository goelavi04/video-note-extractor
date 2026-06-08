# transcriber.py
# Fetches the transcript from a YouTube video and returns text with timestamps

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound


def extract_video_id(url: str) -> str:
    # Handles both youtube.com/watch?v=ID and youtu.be/ID formats
    if "v=" in url:
        return url.split("v=")[1].split("&")[0]
    elif "youtu.be/" in url:
        return url.split("youtu.be/")[1].split("?")[0]
    else:
        raise ValueError("Invalid YouTube URL format")


def get_transcript(url: str) -> dict:
    video_id = extract_video_id(url)

    try:
        ytt = YouTubeTranscriptApi()
        transcript_data = ytt.fetch(video_id)
    except TranscriptsDisabled:
        raise ValueError("This video has transcripts disabled.")
    except NoTranscriptFound:
        raise ValueError("No transcript found for this video.")

    # Build full plain text for summarisation
    full_text = " ".join([entry.text for entry in transcript_data])

    # Build timestamped entries — each entry has start time + text
    timestamps = [
        {
            "start": entry.start,
            "text": entry.text
        }
        for entry in transcript_data
    ]

    return {
        "video_id": video_id,
        "full_text": full_text,
        "timestamps": timestamps
    }