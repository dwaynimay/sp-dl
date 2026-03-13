import os
import logging
import requests
from mutagen.mp4 import MP4, MP4Cover
from typing import Dict

logger = logging.getLogger(__name__)

class MetadataInjector:
    """
    Modul untuk menyuntikkan metadata tingkat lanjut ke file M4A.
    Menggunakan standar iTunes MP4 Atoms.
    """

    def __init__(self):
        # Pemetaan Atom untuk mempermudah pembacaan kode
        self.ATOMS = {
            'title': '\xa9nam',
            'artist': '\xa9ART',
            'album': '\xa9alb',
            'year': '\xa9day',
            'album_artist': 'aART',
            'comment': '\xa9cmt'
        }

    def _sanitize_path(self, path: str) -> str:
        """Memastikan path file valid untuk sistem operasi."""
        return path.strip()

    def inject_m4a(self, file_path: str, metadata: Dict) -> bool:
        """
        Menyuntikkan metadata lengkap ke file .m4a
        """
        file_path = self._sanitize_path(file_path)
        
        if not os.path.exists(file_path):
            logger.error(f"File tidak ditemukan: {file_path}")
            return False

        try:
            print(f"[Metadata] Add to {os.path.basename(file_path)}")
            
            audio = MP4(file_path)
            
            audio.delete()

            audio[self.ATOMS['title']] = [metadata.get('title', 'Unknown Title')]
            audio[self.ATOMS['artist']] = [metadata.get('artist', 'Unknown Artist')]
            audio[self.ATOMS['album']] = [metadata.get('album', 'Unknown Album')]
            
            if metadata.get('year'):
                audio[self.ATOMS['year']] = [str(metadata['year'])]
            
            audio[self.ATOMS['album_artist']] = [metadata.get('artist', 'Unknown Artist')]
            
            audio[self.ATOMS['comment']] = ["Downloaded by SP-DL (Dwaynimay)"]


            cover_url = metadata.get('cover_url')
            if cover_url:
                try:
                    r = requests.get(cover_url, timeout=10)
                    if r.status_code == 200:

                        img_format = MP4Cover.FORMAT_JPEG
                        if cover_url.endswith('png'):
                            img_format = MP4Cover.FORMAT_PNG
                        
                        audio['covr'] = [MP4Cover(r.content, imageformat=img_format)]
                except Exception as e:
                    logger.warning(f"Gagal mengunduh cover: {e}")

            audio.save()
            return True

        except Exception as e:
            logging.error(e)
            return False

if __name__ == "__main__":
    # Test Block
    logging.basicConfig(level=logging.INFO)
    injector = MetadataInjector()
    # Pastikan file ini ada di foldermu untuk pengujian
    test_file = "Music_Downloads/Contoh_Lagu.m4a" 
    test_data = {
        'title': 'Test Song',
        'artist': 'Dwaynimay',
        'album': 'Parrot OS Session',
        'year': '2026',
        'cover_url': 'https://i.scdn.co/image/ab67616d0000b273686acaaa87bfc6ebb42b3bd2'
    }
    injector.inject_m4a(test_file, test_data)