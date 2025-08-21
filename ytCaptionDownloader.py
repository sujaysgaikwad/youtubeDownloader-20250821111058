import yt_dlp
import os
from sys import argv

# Minimal caption downloader script
# Usage: python ytCaptionDownloader.py "https://youtu.be/<id>"
#   or set env VIDEO_URL and run without argument.

url = argv[1] if len(argv) > 1 else os.environ.get("VIDEO_URL", "")
if not url:
    print("No URL provided (argument or VIDEO_URL env). Nothing to do.")
    exit(0)

output_dir = os.environ.get("OUTPUT_DIR", "D:/youtubedownloads" if os.name == 'nt' else "/downloads")
language_code = "en"
sub_format = "srt"
fixed_caption_name = "caption"

os.makedirs(output_dir, exist_ok=True)

def get_video_title(url):
    ydl_opts_info = {"quiet": True, "skip_download": True}
    with yt_dlp.YoutubeDL(ydl_opts_info) as ydl:
        info = ydl.extract_info(url, download=False)
        return info.get("title", "youtube_caption")

def convert_srt_to_txt_and_cleanup(srt_path, final_txt_name):
    txt_path = os.path.join(os.path.dirname(srt_path), final_txt_name + ".txt")
    with open(srt_path, 'r', encoding='utf-8') as srt_file:
        lines = srt_file.readlines()
    clean_lines = []
    for line in lines:
        line = line.strip()
        if not line or '-->' in line or line.isdigit():
            continue
        clean_lines.append(line)
    with open(txt_path, 'w', encoding='utf-8') as txt_file:
        txt_file.write('\n'.join(clean_lines))
    os.remove(srt_path)
    print(f"Captions saved to: {txt_path}")

def extract_and_process_captions(url):
    video_title = get_video_title(url)
    safe_title = "".join(c for c in video_title if c.isalnum() or c in " -_().").strip()
    srt_fixed_name = f"{fixed_caption_name}.{language_code}.{sub_format}"
    srt_fixed_path = os.path.join(output_dir, srt_fixed_name)
    ydl_opts = {
        'skip_download': True,
        'writesubtitles': True,
        'writeautomaticsub': True,
        'subtitleslangs': [language_code],
        'subtitlesformat': sub_format,
        'outtmpl': os.path.join(output_dir, f'{fixed_caption_name}.%(ext)s'),
        'quiet': True,
        'force_overwrites': True
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            ydl.download([url])
        except Exception as e:
            print("Failed to download captions:", e)
            return
    if os.path.exists(srt_fixed_path):
        convert_srt_to_txt_and_cleanup(srt_fixed_path, safe_title)
    else:
        print("No .srt file produced.")

if __name__ == "__main__":
    extract_and_process_captions(url)
