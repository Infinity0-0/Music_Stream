from flask import Flask, request, jsonify, send_from_directory, send_file
import yt_dlp
CACHE = {}
CACHE_EXPIRY = {}
import os
import time

import requests 







app = Flask(__name__, static_folder="public", static_url_path="")

app.config['TEMP_DIR'] = 'temp_audio'
app.config['MAX_CACHE_AGE'] = 86400  # 24 घंटे

# वैध YouTube URLs (टेस्टेड और काम करने वाले)
YT_TRENDING_URL = "https://www.youtube.com/watch?v=FZLadzn5i6Q&list=PLO7-VO1D0_6NmK47v6tpOcxurcxdW-hZa"
YT_NEW_RELEASES = "https://www.youtube.com/playlist?list=PL1gfuz7ZYcaM2Z7sCGOWORCF0CGmonzOv"

YT_UK_SONG = "https://www.youtube.com/playlist?list=PLV39yHOvhSuKX-Y3HAUuuNnbKK9GDNPP-&si=w5imrlMJLqr2T3vx"
YT_GLOBAL_SONG = "https://www.youtube.com/playlist?list=PL15B1E77BB5708555&si=8CpOt02DV2oJoJzN"
YT_ENGLISH_SONG = "https://www.youtube.com/playlist?list=PLPSCssPYXhWTTcpNZwYoEQWt8Wc8KO0NV&si=jIHcUAX7vwBNEW_0"
YT_POP_SONG = "https://www.youtube.com/playlist?list=PLmfcCDSUSykbw9ewtVgSDKazPDwoTBm8E&si=uYKh3BcCOdoLJhKV"


# yt-dlp कॉन्फ़िगरेशन
ydl_opts = {
    'ignoreerrors': True,
    'quiet': True,
    'extract_flat': 'in_playlist',
    'force_generic_extractor': False,
    'http_headers': {'User-Agent': 'Mozilla/5.0'}
}

def fetch_youtube_data(url):
    """YouTube से डेटा फ़ेच करें"""
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            data = ydl.extract_info(url, download=False)
            return [process_entry(entry) for entry in data.get('entries', []) if entry]
    except Exception as e:
        print(f"Error: {str(e)}")
        return []

def process_entry(entry):
    return {
        'id': entry.get('id', ''),
        'name': entry.get('title', 'Unknown'),
        'uploader': entry.get('uploader', 'Unknown'),
        'duration': entry.get('duration', 0),
        'thumbnail': f"https://img.youtube.com/vi/{entry.get('id', '')}/hqdefault.jpg"
    }

def get_fallback_data():
    """आपातकालीन डेटा"""
    return {
        'trending': [{
            'id': 'watch?v=FZLadzn5i6Q&list=PLO7-VO1D0_6NmK47v6tpOcxurcxdW-hZa',
            'title': 'Never Gonna Give You Up',
            'artist': 'Rick Astley',
            'duration': 213,
            'thumbnail': 'https://img.youtube.com/vi/dQw4w9WgXcQ/hqdefault.jpg'
        }],
        'new_releases': [{
            'id': 'kXYiU_JCYtU',
            'title': 'Latest Hits',
            'artist': 'Various Artists',
            'duration': 3600,
            'thumbnail': 'https://img.youtube.com/vi/kXYiU_JCYtU/hqdefault.jpg'
        }],
        
    
         'uk_song': [{
            'id': 'kXYiU_JCYtU',
            'title': 'padhai Hits',
            'artist': 'Various Artists',
            'duration': 3600,
            'thumbnail': 'https://img.youtube.com/vi/kXYiU_JCYtU/hqdefault.jpg'
        }],
         'global_song': [{
            'id': 'kXYiU_JCYtU',
            'title': 'Latest Hits',
            'artist': 'Various Artists',
            'duration': 3600,
            'thumbnail': 'https://img.youtube.com/vi/kXYiU_JCYtU/hqdefault.jpg'
        }],
         'english_song': [{
            'id': 'kXYiU_JCYtU',
            'title': 'Latest Hits',
            'artist': 'Various Artists',
            'duration': 3600,
            'thumbnail': 'https://img.youtube.com/vi/kXYiU_JCYtU/hqdefault.jpg'
        }],
         'pop_song': [{
            'id': 'kXYiU_JCYtU',
            'title': 'Latest Hits',
            'artist': 'Various Artists',
            'duration': 3600,
            'thumbnail': 'https://img.youtube.com/vi/kXYiU_JCYtU/hqdefault.jpg'
        }],
    }

def ensure_mp3(video_id):
    """MP3 कन्वर्जन"""
    os.makedirs(app.config['TEMP_DIR'], exist_ok=True)
    mp3_path = os.path.join(app.config['TEMP_DIR'], f'{video_id}.mp3')
    
    if not os.path.exists(mp3_path):
        try:
            ydl_audio_opts = {
                **ydl_opts,
                'format': 'bestaudio/best',
                'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3'}],
                'outtmpl': os.path.join(app.config['TEMP_DIR'], '%(id)s.%(ext)s')
            }
            with yt_dlp.YoutubeDL(ydl_audio_opts) as ydl:
                ydl.download([f'https://www.youtube.com/watch?v={video_id}'])
        except Exception as e:
            print(f"Download Error: {str(e)}")
            return None
    return mp3_path

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/homefeed')
def home_feed():
    try:
        result = {}
        for label, url in [
            ('trending', YT_TRENDING_URL),
            ('new_releases', YT_NEW_RELEASES),
            ('uk_song', YT_UK_SONG),
            ('global_song', YT_GLOBAL_SONG),
            ('english_song', YT_ENGLISH_SONG),
            ('pop_song', YT_POP_SONG)
        ]:
            result[label] = fetch_cached_data(label, url) or get_fallback_data().get(label, [])
            time.sleep(1)  # Avoid YouTube overload

        return jsonify(result)
    except Exception as e:
        return jsonify(get_fallback_data()), 200


def fetch_cached_data(label, url, ttl=1800):  # 1800 seconds = 30 minutes
    now = time.time()

    # ✅ Check if cache exists and is fresh
    if label in CACHE and (now - CACHE_EXPIRY.get(label, 0)) < ttl:
        return CACHE[label]

    # 🔁 Else fetch new data
    data = fetch_youtube_data(url)[:70]
    CACHE[label] = data
    CACHE_EXPIRY[label] = now
    return data

@app.route('/stream/<video_id>')
def stream_audio(video_id):
    try:
        mp3_path = ensure_mp3(video_id)
        return send_file(mp3_path, mimetype='audio/mpeg') if mp3_path else (jsonify({'error': 'Audio not found'}), 404)
    except Exception as e:
        return jsonify({'error': str(e)}), 500



YOUTUBE_API_KEY = "AIzaSyDOp4-5RwMqU64IftDRK2kD1q4JBd3ZD_8"

@app.route('/search')
def search():
    query = request.args.get('query', '').strip()
    if not query:
        return jsonify({'error': 'Invalid query'}), 400

    try:
        url = f"https://www.googleapis.com/youtube/v3/search?part=snippet&type=video&maxResults=10&q={query}&key={YOUTUBE_API_KEY}"
        res = requests.get(url)
        data = res.json()

        results = []
        for item in data.get('items', []):
            video_id = item['id']['videoId']
            snippet = item['snippet']
            results.append({
                'id': video_id,
                'name': snippet['title'],
                'uploader': snippet['channelTitle'],
                'duration': 0,  # Optional enhancement: get duration via another API call
                'thumbnail': snippet['thumbnails']['high']['url']
            })
        return jsonify(results)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    


if __name__ == '__main__':
    app.run(debug=True)