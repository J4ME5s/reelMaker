import os
import shutil
from moviepy import ImageClip, AudioFileClip, concatenate_videoclips, CompositeVideoClip
from playsound3 import playsound

# config parameters for video layout and timing
PANELS_DIR = "./panels"       
AUDIO_PATH = "background.mp3"   
OUTPUT_NAME = "comic_reel.mp4"  

TIMING = [1.8, 2.8, 2.8, 2.4, 3.5] 
TOTAL_DURATION = sum(TIMING)

WIDTH = 1080
HEIGHT = 1920

def process_panel(img_path, duration):
    # load raw image asset
    clip = ImageClip(img_path).with_duration(duration)
    
    # calculate scale factor to match target width
    scale = WIDTH / clip.w
    new_w = WIDTH
    new_h = int(clip.h * scale)
    
    # apply dimensions and center on canvas coordinate plane
    resized = clip.resized((new_w, new_h)).with_position("center")
    return CompositeVideoClip([resized], size=(WIDTH, HEIGHT))

def reset_workspace():
    # remove old video output if it exists
    print("Cleaning workspace...")
    if os.path.exists(OUTPUT_NAME):
        try:
            os.remove(OUTPUT_NAME)
        except Exception as e:
            print(f"Error removing {OUTPUT_NAME}: {e}")
            
    # clear all panels from target folder
    if os.path.exists(PANELS_DIR):
        for item in os.listdir(PANELS_DIR):
            path = os.path.join(PANELS_DIR, item)
            try:
                if os.path.isfile(path): os.remove(path)
                elif os.path.isdir(path): shutil.rmtree(path)
            except Exception as e:
                print(f"Error deleting {item}: {e}")
        print(f"Cleared contents of '{PANELS_DIR}'.")
    else:
        os.makedirs(PANELS_DIR)
        print(f"Created directory: {PANELS_DIR}")

def clear_cache():
    # clean up hidden temporary runtime tracks
    for f in os.listdir("."):
        if f.startswith("TEMP_MPY") or f.endswith(".tmp") or f.startswith("preview_"):
            try:
                if os.path.isdir(f): shutil.rmtree(f)
                else: os.remove(f)
            except Exception:
                pass

def get_audio_cue(max_len):
    # terminal prompt loop for audio timing selection
    while True:
        try:
            print(f"\nAudio length: {max_len:.1f}s | Required length: {TOTAL_DURATION:.1f}s")
            choice = input(f"Enter cue point in seconds (0 to {max_len - TOTAL_DURATION:.1f}) or 'q' to quit: ").strip().lower()
            
            if choice in ['q', 'quit', 'exit']:
                return "exit"
                
            start_time = float(choice)
            if 0 <= start_time <= (max_len - TOTAL_DURATION):
                return start_time
            print("[Error] Invalid timestamp range.")
        except ValueError:
            print("[Error] Please enter a valid number.")

def main():
    # verify workspace directories exist and contain files
    if not os.path.exists(PANELS_DIR) or not os.listdir(PANELS_DIR):
        print(f"[Notice] '{PANELS_DIR}' directory is empty.")
        if input("Type 'reset' to clean folders, or press enter to abort: ").strip().lower() == 'reset':
            reset_workspace()
        return

    if not os.path.exists(AUDIO_PATH):
        print(f"[Error] Missing audio file: {AUDIO_PATH}")
        return

    clear_cache()
    audio = AudioFileClip(AUDIO_PATH)
    total_audio_len = audio.duration

    confirmed = False
    timestamp = 0.0

    # process user preview selection loop
    while not confirmed:
        user_cue = get_audio_cue(total_audio_len)
        if user_cue == "exit":
            audio.close()
            clear_cache()
            return
            
        timestamp = user_cue
        print(f"Generating audio preview from {timestamp}s...")
        preview = audio.subclipped(timestamp, timestamp + TOTAL_DURATION)
        
        preview_path = "preview_clip.mp3"
        preview.write_audiofile(preview_path, logger=None)
        preview.close()

        print("Playing preview clip...")
        playsound(preview_path) 

        feedback = input("\nUse this audio cut? (y/n/q): ").strip().lower()
        if feedback == 'y':
            confirmed = True
        elif feedback in ['q', 'quit', 'exit']:
            audio.close()
            clear_cache()
            return
        else:
            os.remove(preview_path)

    # load and scale images based on file extensions
    print("\nProcessing panel images...")
    exts = ('.png', '.jpg', '.jpeg')
    images = [os.path.join(PANELS_DIR, i) for i in sorted(os.listdir(PANELS_DIR)) if i.lower().endswith(exts)]

    clips = []
    for i, img_path in enumerate(images):
        duration = TIMING[i] if i < len(TIMING) else 2.4
        clips.append(process_panel(img_path, duration))

    # combine video blocks and match with sliced audio
    print("Assembling timeline tracks...")
    video = concatenate_videoclips(clips, method="compose")
    sync_audio = audio.subclipped(timestamp, timestamp + TOTAL_DURATION)
    video = video.with_audio(sync_audio)

    # export final formatted media asset
    print(f"Compiling master video to {OUTPUT_NAME}...")
    video.write_videofile(
        OUTPUT_NAME, 
        fps=24, 
        codec="libx264", 
        audio_codec="aac",
        logger=None 
    )
    
    # close open file streams to clear memory leaks
    video.close()
    audio.close()
    sync_audio.close()
    for c in clips:
        c.close()
    
    if os.path.exists("preview_clip.mp3"):
        os.remove("preview_clip.mp3")

    print(f"\n[Success] Build complete: {OUTPUT_NAME}")

if __name__ == "__main__":
    main()