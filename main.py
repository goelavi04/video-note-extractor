# main.py
# FastAPI backend — receives YouTube URL, runs transcript + summary pipeline

import os
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from transcriber import get_transcript
from summariser import get_summary, get_highlights

app = FastAPI()


class VideoRequest(BaseModel):
    url: str


@app.post("/analyse")
async def analyse_video(request: VideoRequest):
    try:
        # Step 1 — fetch transcript and timestamps from YouTube
        transcript_data = get_transcript(request.url)

        # Step 2 — send full text to HuggingFace and get summary
        summary_data = get_summary(transcript_data["full_text"])

        # Step 3 — extract timestamped highlights
        highlights = get_highlights(transcript_data["timestamps"])

        return {
            "video_id": transcript_data["video_id"],
            "summary": summary_data["summary"],
            "chunk_count": summary_data["chunk_count"],
            "highlights": highlights
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Something went wrong: {str(e)}")


@app.get("/")
async def serve_frontend():
    return FileResponse("static/index.html")


# Mount static files last to avoid conflicting with API routes
app.mount("/static", StaticFiles(directory="static"), name="static")