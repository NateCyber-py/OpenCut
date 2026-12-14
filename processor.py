import os, sys, subprocess
from faster_whisper import WhisperModel
from styles import get_style

FFMPEG_EXE = os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), "ffmpeg.exe")

def format_srt_time(seconds):
    hours = int(seconds / 3600)
    minutes = int((seconds % 3600) / 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"

def enhance_voice(input_path, temp_audio_path):
    cmd = [FFMPEG_EXE, "-y", "-i", input_path, "-af", "highpass=f=80,lowpass=f=12000,afftdn=nf=-25,loudnorm", "-c:v", "copy", temp_audio_path]
    subprocess.run(cmd, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
    return temp_audio_path

def extract_mp3(input_path, output_mp3_path):
    cmd = [FFMPEG_EXE, "-y", "-i", input_path, "-vn", "-ab", "192k", "-ar", "44100", output_mp3_path]
    subprocess.run(cmd, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
    return output_mp3_path

def burn_captions(video_path, output_path, style_choice, words_per_chunk, srt_only, status_callback):
    status_callback("Loading offline Whisper model...")
    model = WhisperModel("base", device="auto", compute_type="int8")
    status_callback("Transcribing speech...")
    segments, _ = model.transcribe(video_path, word_timestamps=True)
    base_name = os.path.splitext(output_path)[0]
    srt_path = f"{base_name}.srt" if srt_only else "temp_subs.srt"
    nl = chr(10)
    with open(srt_path, "w", encoding="utf-8") as f:
        idx = 1
        for seg in segments:
            words = seg.words
            for i in range(0, len(words), words_per_chunk):
                chunk = words[i:i + words_per_chunk]
                start = format_srt_time(chunk[0].start)
                end = format_srt_time(chunk[-1].end)
                caption_text = " ".join(w.word.strip() for w in chunk).upper()
                f.write(f"{idx}{nl}{start} --> {end}{nl}{caption_text}{nl}{nl}")
                idx += 1
    if srt_only:
        status_callback(f"Saved SRT: {os.path.basename(srt_path)}")
        return srt_path
    status_callback("Burning styled captions onto video...")
    chosen_style = get_style(style_choice)
    safe_srt = srt_path.replace("\\", "/").replace(":", "\\:")
    burn_cmd = [FFMPEG_EXE, "-y", "-i", video_path, "-vf", f"subtitles='{safe_srt}':force_style='{chosen_style}'", "-c:a", "copy", output_path]
    subprocess.run(burn_cmd, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
    if os.path.exists("temp_subs.srt"):
        os.remove("temp_subs.srt")
    return output_path
