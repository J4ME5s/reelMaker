import os
import yt_dlp

def fetch_youtube_audio(link, name_to_save="background"):
    print("Connecting to YouTube...")
    
    # config options for stripping high quality audio
    download_settings = {
        'format': 'bestaudio/best',
        'outtmpl': name_to_save,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'quiet': True,
    }

    try:
        # download the stream using config options
        with yt_dlp.YoutubeDL(download_settings) as downloader:
            downloader.download([link])
        
        # verify the post-processed file exists on disk
        final_mp3_path = f"{name_to_save}.mp3"
        if os.path.exists(final_mp3_path):
            print(f"[Success] Saved: {final_mp3_path}")
            return final_mp3_path
            
    except Exception as e:
        print(f"[Error] Download failed: {e}")
        return None

if __name__ == "__main__":
    user_url = input("Paste YouTube link here: ").strip()
    fetch_youtube_audio(user_url, name_to_save="background")