import yt_dlp

URL = input("Past URL:")
NAME = input("Input File Name:")

options = {
    'outtmpl': f'{NAME}.%(ext)s',
}

with yt_dlp.YoutubeDL(options) as ydl:
    ydl.download([URL])