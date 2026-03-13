import os
import re
import logging
import yt_dlp
from typing import Optional

logger = logging.getLogger(__name__)

class AudioDownloader:
    def __init__(self, output_dir: str = "Music_Downloads"):
        self.output_dir = output_dir
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def _sanitize_filename(self, name: str) -> str:
        clean_name = re.sub(r'[\\/*?:"<>|]', "", name)
        clean_name = " ".join(clean_name.split())
        return clean_name

    def _progress_hook(self, d: dict) -> None:
        if d['status'] == 'downloading':
            percent = d.get('_percent_str', '0.0%').strip()
            speed = d.get('_speed_str', 'N/A').strip()
            teks = f"\r[download] {percent} at {speed}"
            print(teks, end='', flush=True)
        elif d['status'] == 'finished':
            print("\n[Extract] FFmpeg Extraction", flush=True)

    def download(self, video_id: str, judul_spotify: str) -> Optional[str]:

        nama_bersih = self._sanitize_filename(judul_spotify)
        path_tanpa_ekstensi = os.path.join(self.output_dir, nama_bersih)
        final_path = f"{path_tanpa_ekstensi}.m4a"

        if os.path.exists(final_path):
            # logger.info("Finished!")
            return final_path

        url = f"https://music.youtube.com/watch?v={video_id}"

        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': f'{path_tanpa_ekstensi}.%(ext)s',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'm4a',
            }],
            'quiet': True,
            'no_warnings': True,
            'noprogress': True,
            'progress_hooks': [self._progress_hook],
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            # logger.info("Finished!")
            return final_path
            
        except Exception as e:
            logger.error(f"Error: {e}")
            return None

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    
    test_id = "8P2p97pYCv8" 
    judul_bermasalah = "Siapa? / Rindu: Beda <3" 
    
    mesin_unduh = AudioDownloader()
    path_hasil = mesin_unduh.download(test_id, judul_bermasalah)
    
    if path_hasil:
        print(f"\n[!] Berhasil! Nama file jadi: {os.path.basename(path_hasil)}")