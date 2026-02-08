from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import yt_dlp, os, time, requests
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from typing import List

import django
from fastapi import APIRouter

import firebase_admin
from firebase_admin import auth, credentials

cred = credentials.ApplicationDefault()
firebase_admin.initialize_app(cred)



import os
import sys
import django




os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "galaxyproject.settings"
)

django.setup()


# ✅ Now import models AFTER Django is setup
from django.contrib.auth import get_user_model
from accounts.models import Playlist, PlaylistSong

User = get_user_model()


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For testing only, limit later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/")
def root():
    return {"status": "FastAPI + Django is running 🚀"}

TEMP_DIR = 'temp_audio'
CACHE = {}
CACHE_EXPIRY = {}

YOUTUBE_API_KEY = "AIzaSyDOp4-5RwMqU64IftDRK2kD1q4JBd3ZD_8"

YT_LINKS = {
    "trending": "https://www.youtube.com/watch?v=FZLadzn5i6Q&list=PLO7-VO1D0_6NmK47v6tpOcxurcxdW-hZa",
    "new_releases": "https://www.youtube.com/playlist?list=PL1gfuz7ZYcaM2Z7sCGOWORCF0CGmonzOv",
    "uk_song": "https://www.youtube.com/playlist?list=PLV39yHOvhSuKX-Y3HAUuuNnbKK9GDNPP-&si=w5imrlMJLqr2T3vx",
    "global_song": "https://www.youtube.com/playlist?list=PL15B1E77BB5708555&si=8CpOt02DV2oJoJzN",
    "english_song": "https://www.youtube.com/playlist?list=PLPSCssPYXhWTTcpNZwYoEQWt8Wc8KO0NV&si=jIHcUAX7vwBNEW_0",
    "pop_song": "https://www.youtube.com/playlist?list=PLmfcCDSUSykbw9ewtVgSDKazPDwoTBm8E&si=uYKh3BcCOdoLJhKV",
}

ydl_opts = {
    'ignoreerrors': True,
    'quiet': True,
    'extract_flat': 'in_playlist',
    'force_generic_extractor': False,
    'http_headers': {'User-Agent': 'Mozilla/5.0'}
}


def fetch_youtube_data(url):
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            data = ydl.extract_info(url, download=False)
            return [{
                'id': entry.get('id', ''),
                'name': entry.get('title', 'Unknown'),
                'uploader': entry.get('uploader', 'Unknown'),
                'duration': entry.get('duration', 0),
                'thumbnail': f"https://img.youtube.com/vi/{entry.get('id', '')}/hqdefault.jpg"
            } for entry in data.get('entries', []) if entry]
    except Exception as e:
        print(f"Error: {e}")
        return []


@app.get("/homefeed")
async def home_feed():
    try:
        result = {}
        for label, url in YT_LINKS.items():
            result[label] = fetch_cached(label, url)
            time.sleep(1)
        return result
    except Exception:
        return fallback_data()


def fetch_cached(label, url, ttl=1800):
    now = time.time()
    if label in CACHE and (now - CACHE_EXPIRY.get(label, 0)) < ttl:
        return CACHE[label]
    data = fetch_youtube_data(url)[:70]
    CACHE[label] = data
    CACHE_EXPIRY[label] = now
    return data


@app.get("/stream/{video_id}")
async def stream_audio(video_id: str):
    os.makedirs(TEMP_DIR, exist_ok=True)
    mp3_path = os.path.join(TEMP_DIR, f'{video_id}.mp3')

    if not os.path.exists(mp3_path):
        try:
            ydl_audio_opts = {
                **ydl_opts,
                'format': 'bestaudio/best',
                'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3'}],
                'outtmpl': os.path.join(TEMP_DIR, '%(id)s.%(ext)s')
            }
            with yt_dlp.YoutubeDL(ydl_audio_opts) as ydl:
                ydl.download([f'https://www.youtube.com/watch?v={video_id}'])
        except Exception as e:
            return JSONResponse(status_code=500, content={"error": str(e)})

    return FileResponse(mp3_path, media_type="audio/mpeg")


@app.get("/search")
async def search(query: str = ""):
    if not query:
        return JSONResponse(status_code=400, content={"error": "Invalid query"})
    try:
        url = f"https://www.googleapis.com/youtube/v3/search?part=snippet&type=video&maxResults=10&q={query}&key={YOUTUBE_API_KEY}"
        res = requests.get(url)
        data = res.json()
        return [{
            'id': item['id']['videoId'],
            'name': item['snippet']['title'],
            'uploader': item['snippet']['channelTitle'],
            'duration': 0,
            'thumbnail': item['snippet']['thumbnails']['high']['url']
        } for item in data.get('items', [])]
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})


def fallback_data():
    return {"trending": [], "new_releases": [], "uk_song": [], "global_song": [], "english_song": [], "pop_song": []}





# Dummy auth (use token auth or session later)
def get_user(user_id: int):
    return User.objects.get(id=user_id)

class PlaylistCreate(BaseModel):
    name: str

class SongAdd(BaseModel):
    playlist_id: int
    youtube_id: str
    name: str
    uploader: str
    thumbnail: str

@app.post("/api/create-playlist/")
def create_playlist(data: PlaylistCreate, user_id: int = 1):
    user = get_user(user_id)
    playlist = Playlist.objects.create(user=user, name=data.name)
    return {"id": playlist.id, "name": playlist.name}

@app.post("/api/add-song/")
def add_song(data: SongAdd):
    playlist = Playlist.objects.get(id=data.playlist_id)
    PlaylistSong.objects.create(
        playlist=playlist,
        youtube_id=data.youtube_id,
        name=data.name,
        uploader=data.uploader,
        thumbnail=data.thumbnail
    )
    return {"msg": "Song added."}

@app.get("/api/playlists/")
def list_playlists(user_id: int = 1):
    user = get_user(user_id)
    playlists = user.playlists.all()
    return [{"id": p.id, "name": p.name} for p in playlists]

@app.get("/api/playlist/{playlist_id}/songs/")
def get_playlist_songs(playlist_id: int):
    playlist = Playlist.objects.get(id=playlist_id)
    return [{
        "youtube_id": s.youtube_id,
        "name": s.name,
        "uploader": s.uploader,
        "thumbnail": s.thumbnail
    } for s in playlist.songs.all()]




class FirebaseLoginRequest(BaseModel):
    display_name: str
    email: str
    photo_url: str
    firebase_token: str

from fastapi.responses import JSONResponse
@app.post("/api/firebase-login/")
async def firebase_login(data: FirebaseLoginRequest):
    try:
        decoded_token = auth.verify_id_token(data.firebase_token)
        uid = decoded_token["uid"]

        user, created = User.objects.get_or_create(email=data.email, defaults={
            "display_name": None,  # ⛔ We assume new users don't have it
            "photo_url": data.photo_url,
            "firebase_uid": uid
        })

        # ✅ Show display name UI if it's empty
        display_required = not bool(user.display_name)

        return JSONResponse(content={
            "success": True,
            "uid": uid,
            "email": data.email,
            "display_name_required": display_required
        })

    except Exception as e:
        return JSONResponse(content={
            "success": False,
            "error": str(e)
        }, status_code=500)



