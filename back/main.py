from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import yt_dlp
import os
import time
from fastapi import HTTPException
from services.youtube import get_video_name_and_thumbnail

app = FastAPI()

origins = [
    "http://localhost:3000",
    "https://ytmp3-front-1006689260318.europe-west1.run.app"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition", "Content-Type"],
)


@app.get("/api/video/meta")
def get_video_meta(video_id: str):
    try:
        title, thumbnail = get_video_name_and_thumbnail(video_id)
        return {"title": title, "thumbnail": thumbnail}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    

@app.get("/api/video/download")
def download_youtube(video_id: str = Query(...), format: str = Query("mp3")):
    url = f"https://www.youtube.com/watch?v={video_id}"
    
    video_title, _ = get_video_name_and_thumbnail(video_id)
    
    video_title = video_title.replace("/", "_").replace(".", "_")
    
    output_path = f"/tmp/{video_title}.{format}"

    ydl_opts = {
        "outtmpl": output_path,
        "format": "bestvideo+bestaudio/best" if format == "mp4" else "bestaudio/best",
    }

    if format == "mp3":
        ydl_opts.update({
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }]
        })

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
    except yt_dlp.utils.DownloadError as e:
        pass
    
    time.sleep(0.5)
    # Trouve le fichier téléchargé
    for f in os.listdir("/tmp"):
        if f.startswith(video_title):
            file_path = os.path.join("/tmp", f)
            return FileResponse(
                file_path,
                media_type=f"audio/{format}" if format == "mp3" else "video/mp4",
                filename=f
            )

    return {"error": "Download failed"}