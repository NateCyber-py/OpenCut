import os
import shutil
import threading
from tkinter import filedialog, messagebox
import customtkinter as ctk

from styles import CAPTION_STYLES
from trimmer import remove_dead_air
from processor import burn_captions, enhance_voice, extract_mp3

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("OpenCut — Free Local Creator Toolkit")
app.geometry("540x610")
app.resizable(False, False)

state = {"video_path": "", "output_path": ""}

ctk.CTkLabel(app, text="OPENCUT", font=("Arial Black", 26)).pack(pady=(16, 2))
ctk.CTkLabel(app, text="100% Offline • No Subscriptions • No Watermarks", text_color="gray").pack(pady=(0, 12))

file_label = ctk.CTkLabel(app, text="No input video selected", text_color="gray")
out_label = ctk.CTkLabel(app, text="Save As: (auto-fills when video is selected)", text_color="gray")

def pick_file():
    path = filedialog.askopenfilename(filetypes=[("Video Files", "*.mp4 *.mov *.mkv *.avi *.webm")])
    if path:
        state["video_path"] = path
        folder = os.path.dirname(path)
        name, _ = os.path.splitext(os.path.basename(path))
        default_out = os.path.join(folder, f"{name}_opencut.mp4")
        state["output_path"] = default_out
        file_label.configure(text=f"Input: {os.path.basename(path)}", text_color="white")
        out_label.configure(text=f"Save As: {os.path.basename(default_out)}", text_color="#7CFC00")

def pick_save_as():
    if not state["video_path"]:
        messagebox.showwarning("Select Video First", "Pick an input video before choosing where to save.")
        return
    initial_dir = os.path.dirname(state["output_path"] or state["video_path"])
    initial_name = os.path.basename(state["output_path"]) if state["output_path"] else "output_opencut.mp4"
    save_path = filedialog.asksaveasfilename(
        initialdir=initial_dir,
        initialfile=initial_name,
        defaultextension=".mp4",
        filetypes=[("MP4 Video", "*.mp4"), ("MOV Video", "*.mov"), ("MKV Video", "*.mkv")]
    )
    if save_path:
        state["output_path"] = save_path
        out_label.configure(text=f"Save As: {os.path.basename(save_path)}", text_color="#7CFC00")

io_frame = ctk.CTkFrame(app, fg_color="transparent")
io_frame.pack(pady=4)
ctk.CTkButton(io_frame, text="1. Select Video", command=pick_file, height=38, width=180).pack(side="left", padx=6)
ctk.CTkButton(io_frame, text="2. Save As...", command=pick_save_as, height=38, width=180, fg_color="#3b4252", hover_color="#4c566a").pack(side="left", padx=6)

file_label.pack(pady=(6, 0))
out_label.pack(pady=(2, 10))

opts = ctk.CTkFrame(app)
opts.pack(padx=28, pady=4, fill="x")

cut_silence_var = ctk.BooleanVar(value=True)
ctk.CTkCheckBox(opts, text="Auto-Cut Dead Air / Silence", variable=cut_silence_var).pack(anchor="w", padx=15, pady=(10, 2))

slider_row = ctk.CTkFrame(opts, fg_color="transparent")
slider_row.pack(fill="x", padx=28, pady=(0, 8))
silence_val_label = ctk.CTkLabel(slider_row, text="Pause threshold: 0.5s", text_color="gray", font=("Arial", 11))
silence_val_label.pack(side="left")
silence_slider = ctk.CTkSlider(slider_row, from_=0.2, to=1.5, number_of_steps=13, width=170, command=lambda v: silence_val_label.configure(text=f"Pause threshold: {v:.1f}s"))
silence_slider.set(0.5)
silence_slider.pack(side="right")

enhance_voice_var = ctk.BooleanVar(value=False)
ctk.CTkCheckBox(opts, text="Studio Voice Enhancer (Remove Fan/Room Noise)", variable=enhance_voice_var).pack(anchor="w", padx=15, pady=6)

add_captions_var = ctk.BooleanVar(value=True)
ctk.CTkCheckBox(opts, text="Generate Auto-Captions", variable=add_captions_var).pack(anchor="w", padx=15, pady=6)

srt_only_var = ctk.BooleanVar(value=False)
ctk.CTkCheckBox(opts, text="Export .SRT Subtitle File Only (Don't Burn)", variable=srt_only_var).pack(anchor="w", padx=32, pady=4)

mp3_only_var = ctk.BooleanVar(value=False)
ctk.CTkCheckBox(opts, text="Extract Clean .MP3 Audio Track Only", variable=mp3_only_var).pack(anchor="w", padx=15, pady=6)

style_row = ctk.CTkFrame(opts, fg_color="transparent")
style_row.pack(fill="x", padx=15, pady=6)
ctk.CTkLabel(style_row, text="Caption Style:").pack(side="left")
style_menu = ctk.CTkOptionMenu(style_row, values=list(CAPTION_STYLES.keys()), width=180)
style_menu.pack(side="right")

chunk_row = ctk.CTkFrame(opts, fg_color="transparent")
chunk_row.pack(fill="x", padx=15, pady=(4, 12))
ctk.CTkLabel(chunk_row, text="Words Per Caption:").pack(side="left")
chunk_menu = ctk.CTkOptionMenu(chunk_row, values=["1 Word (Viral Pop)", "3 Words (CapCut Classic)", "6 Words (Sentence)"], width=180)
chunk_menu.set("3 Words (CapCut Classic)")
chunk_menu.pack(side="right")

status_label = ctk.CTkLabel(app, text="Ready", text_color="#00d2ff")

def update_status(msg):
    app.after(0, lambda: status_label.configure(text=msg))

run_btn = ctk.CTkButton(app, text="EXPORT", height=45, width=340, fg_color="#1f8b4c", hover_color="#166938", font=("Arial Black", 15))

def run_pipeline():
    temp_files = []
    try:
        video_path = state["video_path"]
        final_output = state["output_path"]
        folder = os.path.dirname(final_output)
        base_name = os.path.splitext(os.path.basename(final_output))[0]

        if mp3_only_var.get():
            update_status("Extracting MP3 audio...")
            mp3_out = os.path.join(folder, f"{base_name}.mp3")
            extract_mp3(video_path, mp3_out)
            update_status("Done! MP3 saved.")
            app.after(0, lambda: messagebox.showinfo("Success", f"Saved MP3:\n{mp3_out}"))
            os.startfile(folder)
            return

        working_video = video_path

        if enhance_voice_var.get():
            update_status("Cleaning voice & removing background noise...")
            temp_voice = os.path.join(folder, f"{base_name}_temp_voice.mp4")
            temp_files.append(temp_voice)
            working_video = enhance_voice(working_video, temp_voice)

        if cut_silence_var.get():
            update_status("Cutting dead air / silence...")
            temp_cut = os.path.join(folder, f"{base_name}_temp_cut.mp4")
            temp_files.append(temp_cut)
            working_video = remove_dead_air(working_video, temp_cut, min_silence=round(silence_slider.get(), 1))

        if add_captions_var.get():
            words_num = int(chunk_menu.get().split()[0])
            result_file = burn_captions(working_video, final_output, style_menu.get(), words_num, srt_only_var.get(), update_status)
            saved_target = result_file
        else:
            if working_video != video_path:
                shutil.move(working_video, final_output)
            else:
                shutil.copy2(video_path, final_output)
            saved_target = final_output

        update_status("Done! Opening output folder...")
        os.startfile(folder)
        app.after(0, lambda: messagebox.showinfo("Success", f"Exported:\n{saved_target}"))
    except Exception as e:
        update_status("Error occurred")
        err_msg = str(e)
        app.after(0, lambda: messagebox.showerror("Error", err_msg))
    finally:
        for tf in temp_files:
            if os.path.exists(tf):
                try:
                    os.remove(tf)
                except OSError:
                    pass
        app.after(0, lambda: run_btn.configure(state="normal"))

def start_processing():
    if not state["video_path"]:
        messagebox.showwarning("No Video", "Pick an input video file first!")
        return
    if not any([cut_silence_var.get(), enhance_voice_var.get(), add_captions_var.get(), mp3_only_var.get()]):
        messagebox.showwarning("No Action", "Select at least one tool to run.")
        return

    run_btn.configure(state="disabled")
    threading.Thread(target=run_pipeline, daemon=True).start()

run_btn.configure(command=start_processing)
run_btn.pack(pady=14)
status_label.pack()

app.mainloop()
