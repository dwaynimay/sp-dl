import yt_dlp

videoID = "8P2p97pYCv8"
target_link = f"https://music.youtube.com/watch?v={videoID}"

ydl_opts = {
    'format': 'bestaudioo/best',
    'postprocessors': [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'm4a',
    }],

    'outtmpl': '%(title)s.%(ext)s',
    'quiet': False
}

yt_dlp.YoutubeDL(ydl_opts).download([target_link])