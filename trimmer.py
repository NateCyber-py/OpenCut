import os, re, sys, subprocess

FFMPEG_EXE = os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), "ffmpeg.exe")

def remove_dead_air(input_path, temp_cut_path, silence_db="-35dB", min_silence=0.5):
    detect_cmd = [FFMPEG_EXE, "-i", input_path, "-af", f"silencedetect=noise={silence_db}:d={min_silence}", "-f", "null", "-"]
    result = subprocess.run(detect_cmd, stderr=subprocess.PIPE, text=True, creationflags=subprocess.CREATE_NO_WINDOW)
    stderr_log = result.stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d\.]+)", stderr_log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d\.]+)", stderr_log)]
    if not starts:
        return input_path
    keep_segments = []
    last_end = 0.0
    for i, s_start in enumerate(starts):
        if s_start > last_end + 0.05:
            keep_segments.append((last_end, s_start))
        last_end = ends[i] if i < len(ends) else None
        if last_end is None:
            return input_path
    keep_segments.append((last_end, None))
    semi = chr(59)
    filter_parts = []
    concat_inputs = ""
    for idx, (seg_start, seg_end) in enumerate(keep_segments):
        v_trim = f"trim=start={seg_start}:end={seg_end}" if seg_end is not None else f"trim=start={seg_start}"
        a_trim = f"atrim=start={seg_start}:end={seg_end}" if seg_end is not None else f"atrim=start={seg_start}"
        filter_parts.append(f"[0:v]{v_trim},setpts=PTS-STARTPTS[v{idx}]{semi}")
        filter_parts.append(f"[0:a]{a_trim},asetpts=PTS-STARTPTS[a{idx}]{semi}")
        concat_inputs += f"[v{idx}][a{idx}]"
    filter_complex = "".join(filter_parts) + f"{concat_inputs}concat=n={len(keep_segments)}:v=1:a=1[outv][outa]"
    cut_cmd = [FFMPEG_EXE, "-y", "-i", input_path, "-filter_complex", filter_complex, "-map", "[outv]", "-map", "[outa]", temp_cut_path]
    subprocess.run(cut_cmd, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
    return temp_cut_path
