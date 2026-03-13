import requests
from bs4 import BeautifulSoup

url = 'https://open.spotify.com/playlist/37i9dQZF1E4spk5CR01gVt?si=qDsYkwwgTBaX2txm-oPvhQ'

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

response = requests.get(url, headers=headers)


# cek response status
# print(response.status_code)

# ambil mentahan untuk analisis
# with open ('mentahan.html', 'w', encoding='utf-8') as file_html:
#     file_html.write(response.text)


soup = BeautifulSoup(response.text, 'html.parser')


# Mencari semua tag meta yang propertinya dimulai dengan 'og:'
# all_og = soup.find_all('meta', property=lambda x: x and x.startswith('og:'))

# for tag in all_og:
#     print(f"{tag['property']}: {tag['content']}")


tag_tipe = soup.find('meta', attrs={'property': 'og:type'})
judul = tag_tipe['content']
print(judul)

tag_judul = soup.find('meta', attrs={'property': 'og:title'})
judul = tag_judul['content']
print(judul)

tag_deskripsi = soup.find('meta', attrs={'property': 'og:description'})
deskripsi = tag_deskripsi['content']
print(deskripsi)

tag_image = soup.find('meta', attrs={'property': 'og:image'})
image = tag_image['content']
print(image)

# split_deskripsi = deskripsi.split(' · ')
# artis = split_deskripsi[0]
# album = split_deskripsi[1]
# jenis_konten = split_deskripsi[2]
# tahun = split_deskripsi[3]
# print(artis)
# print(album)
# print(jenis_konten)
# print(tahun)

tag_duration = soup.find('meta', attrs={'name': 'music:duration'})
duration = tag_duration['content']
print(duration)