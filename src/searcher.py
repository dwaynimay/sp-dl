import logging
from ytmusicapi import YTMusic
from typing import Optional

logger = logging.getLogger(__name__)

class YouTubeMusicSearcher:
    """
    Modul pencari lagu cerdas menggunakan ytmusicapi.
    Dilengkapi dengan filter 'songs', algoritma pencocokan durasi, 
    dan deteksi kata kunci negatif (Negative Keyword Filtering).
    """

    def __init__(self):
        self.ytmusic = YTMusic()
        self.batas_toleransi = 10
        
        self.negative_keywords = [
            'cover', 'live', 'remix', 'slowed', 'reverb', 
            'sped up', 'karaoke', 'instrumental', 'acoustic'
        ]

    def _is_clean_title(self, original_title: str, yt_title: str) -> bool:
        """
        Mengecek apakah judul dari YT Music mengandung kata-kata 'kotor' 
        yang tidak ada di judul asli Spotify.
        """
        original_lower = original_title.lower()
        yt_lower = yt_title.lower()

        for word in self.negative_keywords:
            if word in yt_lower and word not in original_lower:
                return False 
                
        return True

    def search_track(self, judul: str, artis: str, durasi_spotify: int = 0) -> Optional[str]:
        query = f"{judul} {artis}"
        print(f"[Searching] {query}")

        try:
            hasil_pencarian = self.ytmusic.search(query, filter="songs")
            
            if not hasil_pencarian:
                logger.info("Tidak ada di YT Music")
                return None

            video_id_fallback = hasil_pencarian[0]['videoId']

            if durasi_spotify == 0:
                return video_id_fallback

            for lagu in hasil_pencarian[:5]:
                durasi_yt = lagu.get('duration_seconds')
                yt_title = lagu.get('title', '')
                
                yt_artists = [a['name'].lower() for a in lagu.get('artists', [])]
                
                if durasi_yt:
                    selisih = abs(durasi_spotify - durasi_yt)
                    artist_match = any(artis.lower() in a for a in yt_artists)

                    if selisih <= self.batas_toleransi and self._is_clean_title(judul, yt_title) and artist_match:
                        video_id = lagu['videoId']
                        return video_id
                    
            return video_id_fallback

        except Exception as e:
            logger.error(f"Searcher Error: {e}")
            return None

# --- Blok Testing Mandiri ---
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    pencari = YouTubeMusicSearcher()
    
    print("\n--- Tes Algoritma ---")
    pencari.search_track(judul="We're Not Gonna Take It", artis="Twisted Sister", durasi_spotify=220)