from ytmusicapi import YTMusic

ytmusic = YTMusic()

judul = "I'd like to watch you sleeping"
artis = "Sal Priadi"
album = "MARKERS AND SUCH PENS FLASHDISKS"
jenis_konten = "Song"
tahun ="2024"
image = "https://i.scdn.co/image/ab67616d0000b273686acaaa87bfc6ebb42b3bd2"

queri_pencarian = f"{judul} {artis} {tahun}"

hasil = ytmusic.search(query=queri_pencarian, filter="songs",  limit=1)
top = hasil[0]
print(top)