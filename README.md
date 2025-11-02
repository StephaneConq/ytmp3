# ytmp3 – YouTube to MP3/MP4

A simple full‑stack app to convert and download YouTube videos as MP3 or MP4.

- Backend: FastAPI + yt-dlp, with optional conversion via ffmpeg
- Frontend: React (Create React App)
- Deployment: Docker + Google Cloud Run (deploy scripts provided)

## Repository Structure

```
/ytmp3
├── back/                      # FastAPI backend
│   ├── main.py                # API routes
│   ├── services/youtube.py    # YouTube metadata helper (Data API v3)
│   ├── requirements.txt       # Python dependencies (includes yt-dlp, fastapi, httpx)
│   ├── pyproject.toml         # Project metadata
│   ├── Dockerfile             # Backend Docker image (with ffmpeg)
│   └── deploy.sh              # Example deploy to Cloud Run
├── front/                     # React frontend (CRA)
│   ├── src/App.js             # UI & download logic
│   ├── package.json           # Scripts & deps
│   ├── nginx.conf             # Nginx config (for containerized SPA)
│   └── deploy.sh              # Example deploy to Cloud Run
└── README.md                  # You are here
```

## Features

- Paste a YouTube URL and download audio as MP3 (default) or video as MP4
- Shows title and thumbnail fetched via YouTube Data API v3
- Clean, minimal interface with client‑side download

## Requirements

- Node.js 18+ and npm (for the frontend)
- Python 3.11+ (backend runs on 3.11 in Docker). Note: `back/pyproject.toml` targets Python ">=3.12"; if running locally, prefer Python 3.12 or adjust as needed.
- ffmpeg (only needed for local backend runs outside Docker; the Docker image already includes it)
- A Google Cloud project if you plan to deploy using the provided scripts

## Environment Variables

Backend (FastAPI):
- `YOUTUBE_API_KEY` (required) – A YouTube Data API v3 key used by `back/services/youtube.py`.

Frontend (React):
- `REACT_APP_API_URL` (required) – Base URL of the backend, e.g. `http://localhost:8080` or your Cloud Run URL.

## API

Base URL: `${REACT_APP_API_URL}` (e.g. `http://localhost:8080`)

- GET `/api/video/meta`
  - Query: `video_id` (string; the 11‑char YouTube video ID)
  - Response: `{ title: string, thumbnail?: string }`

- GET `/api/video/download`
  - Query: `video_id` (string), `format` ("mp3" | "mp4", default "mp3")
  - Response: File response (audio/mpeg for mp3 or video/mp4 for mp4)

See `back/main.py` for exact behavior and CORS configuration.

## Local Development

### 1) Start the Backend

Option A – Docker (recommended):

```
# From back/
cp .env.example .env   # if you have one; otherwise create .env with YOUTUBE_API_KEY
# Ensure .env contains: YOUTUBE_API_KEY=your_api_key

docker build -t ytmp3-back -f Dockerfile .
docker run --rm -p 8080:8080 --env-file .env ytmp3-back
```

Option B – Local Python environment:

```
# From back/
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export YOUTUBE_API_KEY=your_api_key
uvicorn main:app --reload --host 0.0.0.0 --port 8080
```

Notes:
- CORS in `back/main.py` allows `http://localhost:3000` by default. Adjust `origins` as needed.
- If ffmpeg is not found locally, install it (e.g., `brew install ffmpeg` on macOS).

### 2) Start the Frontend

```
# From front/
npm install
# Create .env with the backend URL, for example:
# REACT_APP_API_URL=http://localhost:8080
npm start
```

Open http://localhost:3000 and paste a YouTube URL. The app will fetch metadata and let you download MP3 (or MP4).

## Deployment (Google Cloud Run)

Both `back/deploy.sh` and `front/deploy.sh` show an example flow using Docker + Artifact Registry + Cloud Run.

High‑level steps:
- Make sure you are authenticated with gcloud and have enabled Cloud Run and Artifact Registry.
- Update variables in the scripts (`GCLOUD_PROJECT`, `REPO`, `SERVICE`, `REGION`, `IMAGE_TAG`).
- Build and push images.
- Deploy with Cloud Run.

Example (backend):
```
# From back/
export GCLOUD_PROJECT="your-project-id"
export REPO="ytmp3"
export SERVICE="ytmp3-back"
export REGION="europe"
export IMAGE_TAG="europe-west1-docker.pkg.dev/${GCLOUD_PROJECT}/${REPO}/${SERVICE}"

docker build -t $IMAGE_TAG -f ./Dockerfile --platform linux/x86_64 .
docker push $IMAGE_TAG

gcloud run deploy $SERVICE \
  --image=$IMAGE_TAG \
  --region=europe-west1 \
  --allow-unauthenticated \
  --project=$GCLOUD_PROJECT
```

After deploying the backend, set the frontend `REACT_APP_API_URL` to the Cloud Run URL of the backend and redeploy the frontend image.

For containerized frontend serving, `front/nginx.conf` provides an Nginx setup optimized for SPAs with gzip and caching.

## Troubleshooting

- Missing API key: Backend will return `400` with a message like "YouTube API key missing" if `YOUTUBE_API_KEY` is not set.
- Incorrect API base URL: If downloads fail on the frontend, ensure `REACT_APP_API_URL` is set and has no trailing slash (the app trims it anyway).
- CORS errors: Add your frontend origin to `origins` in `back/main.py` or configure a proxy.
- ffmpeg not found locally: Install ffmpeg or run the backend via Docker (image includes ffmpeg).

## Security and Usage Notes

- Respect YouTube Terms of Service and local laws when downloading content.
- Intended for personal use. Do not use it to distribute copyrighted material without permission.

## License

MIT – see LICENSE (add one if missing).
