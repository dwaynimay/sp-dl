import logging
import sys
import os
from src.scraper import SpotifyScraper
from src.searcher import YouTubeMusicSearcher
from src.downloader import AudioDownloader
from src.metadata_injector import MetadataInjector

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)
logger = logging.getLogger(__name__)

def run_app(spotify_url: str):
    scraper = SpotifyScraper()
    searcher = YouTubeMusicSearcher()
    downloader = AudioDownloader(output_dir="Music_Downloads")
    injector = MetadataInjector()

    print("\n" + "="*50)
    print("      SPOTIFY TO YT-MUSIC DOWNLOADER")
    print("="*50 + "\n")

    metadata = scraper.get_metadata(spotify_url)
    
    if metadata == "bukan songs":
        return
    
    if not metadata:
        logging.info("Gagal mengambil metadata dari Spotify.")
        return

    video_id = searcher.search_track(
        judul=metadata['title'],
        artis=metadata['artist'],
        durasi_spotify=metadata['duration']
    )

    if not video_id:
        logging.info("Lagu tidak ditemukan di YouTube Music.")
        return

    file_path = downloader.download(video_id, metadata['title'])
    
    if not file_path:
        logging.info("Gagal mengunduh lagu.")
        return

    file_name = f"{metadata['title']}.m4a"
    file_path = os.path.join("Music_Downloads", file_name)

    if os.path.exists(file_path):
        injector.inject_m4a(file_path, metadata)
    else:
        logging.info(f"Skip injeksi metadata.")

    print("\n" + "="*50)
    print(f"📂 Lokasi: {file_path}")
    print("="*50 + "\n")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        url_input = sys.argv[1]
    else:
        url_input = input("Masukkan URL Spotify: ").strip()

    if url_input:
        run_app(url_input)
    else:
        print("URL tidak boleh kosong!")