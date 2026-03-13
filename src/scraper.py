import requests
from bs4 import BeautifulSoup
import logging
from typing import Optional, Dict

logger = logging.getLogger(__name__)

class SpotifyScraper:
    """
    Modul Scraper Spotify.
    """

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

    def get_metadata(self, url: str) -> Optional[Dict]:
        try:
            print(f"[Scraping] {url}")
            response = requests.get(url, headers=self.headers, timeout=10)
            
            if response.status_code != 200:
                logger.error(f"Status: {response.status_code}")
                return None

            soup = BeautifulSoup(response.text, 'html.parser')

            tag_type = soup.find('meta', attrs={'property': 'og:type'})
            content_type = tag_type['content'] if tag_type else ""

            if "song" not in content_type.lower():
                tag_desc_temp = soup.find('meta', attrs={'property': 'og:description'})
                if tag_desc_temp and "Song" not in tag_desc_temp['content']:
                    logger.info("Bukan Link Lagu.")
                    return "bukan songs"

            tag_judul = soup.find('meta', attrs={'property': 'og:title'})
            judul = tag_judul['content'] if tag_judul else "Unknown Title"

            tag_image = soup.find('meta', attrs={'property': 'og:image'})
            image = tag_image['content'] if tag_image else ""

            tag_duration = soup.find('meta', attrs={'name': 'music:duration'})
            duration = int(tag_duration['content']) if tag_duration else 0

            tag_deskripsi = soup.find('meta', attrs={'property': 'og:description'})
            deskripsi = tag_deskripsi['content'] if tag_deskripsi else ""
            
            artis, album, jenis, tahun = "Unknown Artist", "Unknown Album", "Unknown Type", ""
            
            if " · " in deskripsi:
                parts = deskripsi.split(' · ')
                if len(parts) >= 1: artis = parts[0].strip()
                if len(parts) >= 2: album = parts[1].strip()
                if len(parts) >= 3: jenis = parts[2].strip()
                if len(parts) >= 4: tahun = parts[3].strip()

            if jenis.lower() != "song":
                logging.info(f"Tipe '{jenis}', bukan 'Song'.")
                return "bukan songs"

            metadata = {
                'title': judul,
                'artist': artis,
                'album': album,
                'type': jenis,
                'year': tahun,
                'cover_url': image,
                'duration': duration
            }

            print(f"[Metadata] Found: {judul} by {artis}")
            return metadata

        except Exception as e:
            logger.error(f"Scraper Error: {e}")
            return None

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    scraper = SpotifyScraper()
    
    # Ganti dengan URL playlist atau album untuk ngetes filternya
    data = scraper.get_metadata('https://open.spotify.com/track/03IQitvb5CosybyfgNas7v?si=09f5893724b04267')
    
    if data == "bukan songs":
        print(">>> HASIL: Perintah Dihentikan karena bukan link lagu.")
    elif data:
        print("\n--- DATA VALIDASI ---")
        for k, v in data.items():
            print(f"{k.upper():<10}: {v}")