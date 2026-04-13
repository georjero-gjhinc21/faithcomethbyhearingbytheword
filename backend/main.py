from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import sqlite3
import json
import uuid
import subprocess
import re

app = FastAPI(title="Bible Voice Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    conn = sqlite3.connect("bible.db")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS audio_library (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            source TEXT NOT NULL,
            source_url TEXT,
            audio_url TEXT NOT NULL,
            duration INTEGER,
            thumbnail TEXT,
            added_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS playback_state (
            id TEXT PRIMARY KEY,
            audio_id TEXT,
            position REAL DEFAULT 0,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (audio_id) REFERENCES audio_library(id)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bookmarks (
            id TEXT PRIMARY KEY,
            audio_id TEXT,
            position REAL,
            label TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (audio_id) REFERENCES audio_library(id)
        )
    """)
    conn.commit()
    conn.close()


init_db()


class AudioItem(BaseModel):
    title: str
    source: str
    source_url: Optional[str] = None
    audio_url: str
    duration: Optional[int] = None
    thumbnail: Optional[str] = None


class PlaybackState(BaseModel):
    audio_id: str
    position: float = 0


class Bookmark(BaseModel):
    audio_id: str
    position: float
    label: Optional[str] = None


@app.get("/api/audio")
async def get_audio_library():
    conn = get_db()
    cursor = conn.execute("SELECT * FROM audio_library ORDER BY added_at DESC")
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results


@app.post("/api/audio")
async def add_audio(item: AudioItem):
    audio_id = str(uuid.uuid4())
    conn = get_db()
    conn.execute(
        """INSERT INTO audio_library (id, title, source, source_url, audio_url, duration, thumbnail)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            audio_id,
            item.title,
            item.source,
            item.source_url,
            item.audio_url,
            item.duration,
            item.thumbnail,
        ),
    )
    conn.commit()
    conn.close()
    return {"id": audio_id, "status": "added"}


@app.get("/api/audio/{audio_id}")
async def get_audio(audio_id: str):
    conn = get_db()
    cursor = conn.execute("SELECT * FROM audio_library WHERE id = ?", (audio_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(404, "Audio not found")
    return dict(row)


@app.get("/api/playback")
async def get_playback_state():
    conn = get_db()
    cursor = conn.execute(
        "SELECT * FROM playback_state ORDER BY updated_at DESC LIMIT 1"
    )
    row = cursor.fetchone()
    conn.close()
    if not row:
        return {"audio_id": None, "position": 0}
    return dict(row)


@app.post("/api/playback")
async def save_playback_state(state: PlaybackState):
    conn = get_db()
    conn.execute(
        """INSERT OR REPLACE INTO playback_state (id, audio_id, position, updated_at)
           VALUES ('main', ?, ?, CURRENT_TIMESTAMP)""",
        (state.audio_id, state.position),
    )
    conn.commit()
    conn.close()
    return {"status": "saved"}


@app.get("/api/bookmarks")
async def get_bookmarks(audio_id: str = None):
    conn = get_db()
    if audio_id:
        cursor = conn.execute(
            "SELECT * FROM bookmarks WHERE audio_id = ? ORDER BY created_at DESC",
            (audio_id,),
        )
    else:
        cursor = conn.execute("SELECT * FROM bookmarks ORDER BY created_at DESC")
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results


@app.post("/api/bookmarks")
async def add_bookmark(bookmark: Bookmark):
    bookmark_id = str(uuid.uuid4())
    conn = get_db()
    conn.execute(
        """INSERT INTO bookmarks (id, audio_id, position, label)
           VALUES (?, ?, ?, ?)""",
        (bookmark_id, bookmark.audio_id, bookmark.position, bookmark.label),
    )
    conn.commit()
    conn.close()
    return {"id": bookmark_id, "status": "bookmarked"}


@app.delete("/api/bookmarks/{bookmark_id}")
async def delete_bookmark(bookmark_id: str):
    conn = get_db()
    conn.execute("DELETE FROM bookmarks WHERE id = ?", (bookmark_id,))
    conn.commit()
    conn.close()
    return {"status": "deleted"}


@app.get("/api/search")
async def search_audio(q: str):
    conn = get_db()
    cursor = conn.execute(
        "SELECT * FROM audio_library WHERE title LIKE ? ORDER BY added_at DESC",
        (f"%{q}%",),
    )
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results


@app.get("/")
async def root():
    return {"message": "Bible Voice Assistant API - Free for all"}


@app.get("/api/extract/youtube")
async def extract_youtube_audio(url: str):
    """Extract audio from YouTube video"""
    try:
        result = subprocess.run(
            ["yt-dlp", "--dump-json", "--no-playlist", url],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode != 0:
            raise HTTPException(500, "Failed to extract audio")

        data = json.loads(result.stdout.split("\n")[0])
        return {
            "title": data.get("title"),
            "thumbnail": data.get("thumbnail"),
            "audio_url": data.get("url"),
            "duration": data.get("duration"),
            "source_url": url,
        }
    except Exception as e:
        raise HTTPException(500, str(e))


@app.get("/api/search/soundcloud")
async def search_soundcloud(q: str):
    """Search SoundCloud (returns embed URL - actual playback via frontend)"""
    return {
        "query": q,
        "message": "SoundCloud search requires API key. Use direct URL or embed.",
        "embed_url": f"https://w.soundcloud.com/player/?url=https%3A//api.soundcloud.com/search/sounds&q={q}&color=%23ff5500&auto_play=false&hide_related=false&show_comments=true&show_user=true&show_reposts=false&show_teaser=true",
    }


class AddFromURL(BaseModel):
    url: str
    title: Optional[str] = None


@app.post("/api/audio/from-url")
async def add_audio_from_url(data: AddFromURL):
    """Add audio from URL (YouTube, SoundCloud, direct)"""
    if "youtube.com" in data.url or "youtu.be" in data.url:
        try:
            result = subprocess.run(
                ["yt-dlp", "--dump-json", "--no-playlist", data.url],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode == 0:
                info = json.loads(result.stdout.split("\n")[0])
                audio_id = str(uuid.uuid4())
                conn = get_db()
                conn.execute(
                    """INSERT INTO audio_library (id, title, source, source_url, audio_url, duration, thumbnail)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (
                        audio_id,
                        data.title or info.get("title", "YouTube Audio"),
                        "youtube",
                        data.url,
                        info.get("url"),
                        info.get("duration"),
                        info.get("thumbnail"),
                    ),
                )
                conn.commit()
                conn.close()
                return {
                    "id": audio_id,
                    "status": "added",
                    "title": data.title or info.get("title"),
                }
        except Exception as e:
            raise HTTPException(500, f"Failed to extract: {e}")

    elif "soundcloud.com" in data.url:
        audio_id = str(uuid.uuid4())
        conn = get_db()
        conn.execute(
            """INSERT INTO audio_library (id, title, source, source_url, audio_url, duration, thumbnail)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                audio_id,
                data.title or "SoundCloud Audio",
                "soundcloud",
                data.url,
                data.url,
                None,
                None,
            ),
        )
        conn.commit()
        conn.close()
        return {"id": audio_id, "status": "added"}

    else:
        raise HTTPException(400, "Unsupported URL format")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
