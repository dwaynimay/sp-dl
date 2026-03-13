import logging
import sys
import os
from src.scraper import SpotifyScraper
from src.searcher import YouTubeMusicSearcher
from src.downloader import AudioDownloader
from src.metadata_injector import MetadataInjector

# Setup Logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

def process_single_url(spotify_url, scraper, searcher, downloader, injector):
    """Fungsi pembantu untuk memproses satu URL dari awal sampai akhir."""
    metadata = scraper.get_metadata(spotify_url)
    
    if metadata == "bukan songs" or not metadata:
        return False

    video_id = searcher.search_track(
        judul=metadata['title'],
        artis=metadata['artist'],
        durasi_spotify=metadata['duration']
    )

    if not video_id:
        return False

    file_path = downloader.download(video_id, metadata['title'])
    
    if file_path and os.path.exists(file_path):
        injector.inject_m4a(file_path, metadata)
        return True
    return False

def run_app(input_target: str):
    scraper = SpotifyScraper()
    searcher = YouTubeMusicSearcher()
    downloader = AudioDownloader(output_dir="Music_Downloads")
    injector = MetadataInjector()

    print("\n" + "="*50)
    print("      SPOTIFY TO YT-MUSIC BATCH DOWNLOADER")
    print("="*50 + "\n")

    # Cek apakah input adalah file .txt
    if input_target.endswith(".txt"):
        if not os.path.exists(input_target):
            logger.error(f"File {input_target} tidak ditemukan!")
            return

        with open(input_target, "r") as f:
            urls = [line.strip() for line in f if line.strip()]
        
        total = len(urls)
        logger.info(f"Memulai batch download untuk {total} lagu...")

        for index, url in enumerate(urls, 1):
            print(f"\n[{index}/{total}] Memproses...")
            success = process_single_url(url, scraper, searcher, downloader, injector)
            if success:
                print(f"--- Selesai ({index}/{total}) ---")
            else:
                print(f"--- Gagal ({index}/{total}) ---")
    else:
        # Jika hanya satu URL
        process_single_url(input_target, scraper, searcher, downloader, injector)

    print("\n" + "="*50)
    print("✅ SEMUA TUGAS SELESAI!")
    print("="*50 + "\n")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        target = sys.argv[1]
    else:
        target = input("URL or '.txt' path: ").strip()

    if target:
        run_app(target)