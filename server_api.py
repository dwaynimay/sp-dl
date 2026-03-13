from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import base64

# Import class dari modul sp-dl milikmu
from src.scraper import SpotifyScraper
from src.searcher import YouTubeMusicSearcher
from src.downloader import AudioDownloader
from src.metadata_injector import MetadataInjector

app = Flask(__name__)
CORS(app) # Mengizinkan request dari browser (WhatsApp Web)

@app.route('/download', methods=['POST'])
def download_song():
    data = request.json
    url = data.get('url')
    
    if not url:
        return jsonify({'error': 'URL Spotify tidak diberikan'}), 400

    scraper = SpotifyScraper()
    searcher = YouTubeMusicSearcher()
    downloader = AudioDownloader(output_dir="Music_Downloads")
    injector = MetadataInjector()

    print(f"\n[API] Menerima permintaan download: {url}")

    # Proses dari main.py milikmu
    metadata = scraper.get_metadata(url)
    if metadata == "bukan songs" or not metadata:
        return jsonify({'error': 'Bukan link lagu valid'}), 400

    video_id = searcher.search_track(metadata['title'], metadata['artist'], metadata['duration'])
    if not video_id:
        return jsonify({'error': 'Lagu tidak ditemukan di YT Music'}), 404

    file_path = downloader.download(video_id, metadata['title'])
    
    if file_path and os.path.exists(file_path):
        injector.inject_m4a(file_path, metadata)
        
        # Ubah file m4a menjadi base64 agar bisa dikirim lewat HTTP ke browser
        with open(file_path, "rb") as f:
            encoded_audio = base64.b64encode(f.read()).decode('utf-8')
        
        return jsonify({
            'success': True,
            'title': metadata['title'],
            'artist': metadata['artist'],
            'filename': os.path.basename(file_path),
            'mimetype': 'audio/mp4',
            'base64': encoded_audio
        })
        
    return jsonify({'error': 'Gagal mengunduh lagu'}), 500

if __name__ == '__main__':
    # Memaksa Flask berjalan di 127.0.0.1 agar klop dengan script WA
    app.run(host='127.0.0.1', port=5000)