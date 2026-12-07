"""Tkinter GUI Implementation for Audio Converter Studio."""
import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from audio_converter.converter import AudioConverter, AudioFileInfo
from audio_converter.audio_utils import format_bytes

class AudioConverterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Audio Converter Studio")
        self.geometry("780x500")
        self.minsize(640, 420)
        
        self.converter = AudioConverter()
        self.files_list = []
        
        self._configure_theme()
        self._create_widgets()

    def _configure_theme(self):
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        
        style.configure("TFrame", background="#f5f5f7")
        style.configure("TLabelframe", background="#f5f5f7", font=("Helvetica", 9, "bold"))
        style.configure("TLabelframe.Label", background="#f5f5f7", foreground="#333333")
        style.configure("TButton", font=("Helvetica", 9), padding=5)
        style.configure("Accent.TButton", font=("Helvetica", 10, "bold"), padding=6)
        style.configure("TLabel", background="#f5f5f7", font=("Helvetica", 9))
        style.configure("Header.TLabel", font=("Helvetica", 16, "bold"), background="#f5f5f7", foreground="#1d1d1f")
        
        self.configure(background="#f5f5f7")

    def _create_widgets(self):
        header_frame = ttk.Frame(self, padding=(15, 10))
        header_frame.pack(fill=tk.X)
        ttk.Label(header_frame, text="Audio Converter Studio", style="Header.TLabel").pack(side=tk.LEFT)

        main_container = ttk.Frame(self, padding=15)
        main_container.pack(fill=tk.BOTH, expand=True)

        # Left Table Panel
        table_frame = ttk.Frame(main_container)
        table_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        columns = ("name", "format", "size", "duration", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="extended")
        self.tree.heading("name", text="File Name")
        self.tree.heading("format", text="Format")
        self.tree.heading("size", text="Size")
        self.tree.heading("duration", text="Duration")
        self.tree.heading("status", text="Status")
        
        self.tree.column("name", width=220)
        self.tree.column("format", width=60, anchor=tk.CENTER)
        self.tree.column("size", width=80, anchor=tk.E)
        self.tree.column("duration", width=80, anchor=tk.CENTER)
        self.tree.column("status", width=100, anchor=tk.CENTER)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Right Options Panel
        right_panel = ttk.Frame(main_container, width=240)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)

        btn_frame = ttk.LabelFrame(right_panel, text=" Input Files ", padding=10)
        btn_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(btn_frame, text="Add Files...", command=self.add_files).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="Remove Selected", command=self.remove_selected).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="Clear All", command=self.clear_files).pack(fill=tk.X, pady=2)

        settings_frame = ttk.LabelFrame(right_panel, text=" Output Settings ", padding=10)
        settings_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(settings_frame, text="Target Format:").pack(anchor=tk.W, pady=(2, 0))
        self.format_var = tk.StringVar(value="wav")
        format_combo = ttk.Combobox(settings_frame, textvariable=self.format_var, values=AudioConverter.SUPPORTED_FORMATS, state="readonly")
        format_combo.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(settings_frame, text="Sample Rate:").pack(anchor=tk.W, pady=(2, 0))
        self.sample_rate_var = tk.StringVar(value="Keep Original")
        sr_combo = ttk.Combobox(settings_frame, textvariable=self.sample_rate_var, values=["Keep Original", "22050 Hz", "44100 Hz", "48000 Hz"], state="readonly")
        sr_combo.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(settings_frame, text="Channels:").pack(anchor=tk.W, pady=(2, 0))
        self.channels_var = tk.StringVar(value="Keep Original")
        ch_combo = ttk.Combobox(settings_frame, textvariable=self.channels_var, values=["Keep Original", "Mono (1 ch)", "Stereo (2 ch)"], state="readonly")
        ch_combo.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(settings_frame, text="Output Directory:").pack(anchor=tk.W, pady=(2, 0))
        self.out_dir_var = tk.StringVar(value=os.path.expanduser("~"))
        out_dir_entry = ttk.Entry(settings_frame, textvariable=self.out_dir_var)
        out_dir_entry.pack(fill=tk.X, pady=(0, 2))
        ttk.Button(settings_frame, text="Browse...", command=self.browse_output_dir).pack(fill=tk.X, pady=(0, 4))

        self.convert_btn = ttk.Button(right_panel, text="Start Batch Conversion", style="Accent.TButton", command=self.start_conversion)
        self.convert_btn.pack(fill=tk.X, pady=(10, 5))

        progress_frame = ttk.Frame(self, padding=(15, 5, 15, 15))
        progress_frame.pack(fill=tk.X, side=tk.BOTTOM)

        self.progress_bar = ttk.Progressbar(progress_frame, mode="determinate")
        self.progress_bar.pack(fill=tk.X, pady=(0, 5))

        self.status_label = ttk.Label(progress_frame, text="Ready")
        self.status_label.pack(anchor=tk.W)

    def add_files(self):
        filetypes = [("Audio Files", "*.wav *.mp3 *.ogg *.flac *.m4a *.aiff"), ("All Files", "*.*")]
        paths = filedialog.askopenfilenames(title="Select Audio Files", filetypes=filetypes)
        for path in paths:
            if not any(f.filepath == path for f in self.files_list):
                info = AudioFileInfo.from_file(path)
                self.files_list.append(info)
                size_str = format_bytes(info.size_bytes)
                dur = f"{info.duration_sec:.1f}s" if info.duration_sec > 0 else "N/A"
                self.tree.insert("", tk.END, iid=path, values=(info.filename, info.format.upper(), size_str, dur, "Queued"))

    def remove_selected(self):
        selected = self.tree.selection()
        for item in selected:
            self.files_list = [f for f in self.files_list if f.filepath != item]
            self.tree.delete(item)

    def clear_files(self):
        self.files_list.clear()
        for item in self.tree.get_children():
            self.tree.delete(item)

    def browse_output_dir(self):
        directory = filedialog.askdirectory(title="Select Output Directory")
        if directory:
            self.out_dir_var.set(directory)

    def start_conversion(self):
        if not self.files_list:
            messagebox.showwarning("No Files", "Please add audio files to convert.")
            return

        out_dir = self.out_dir_var.get()
        if not os.path.isdir(out_dir):
            messagebox.showerror("Invalid Directory", "Selected output directory does not exist.")
            return

        self.convert_btn.config(state=tk.DISABLED)
        threading.Thread(target=self._run_conversion, daemon=True).start()

    def _run_conversion(self):
        target_fmt = self.format_var.get().lower()
        
        sr_val = self.sample_rate_var.get()
        sample_rate = None
        if "22050" in sr_val: sample_rate = 22050
        elif "44100" in sr_val: sample_rate = 44100
        elif "48000" in sr_val: sample_rate = 48000

        ch_val = self.channels_var.get()
        channels = None
        if "Mono" in ch_val: channels = 1
        elif "Stereo" in ch_val: channels = 2

        total = len(self.files_list)
        out_dir = self.out_dir_var.get()

        for idx, info in enumerate(self.files_list, start=1):
            self.tree.item(info.filepath, values=(info.filename, info.format.upper(), format_bytes(info.size_bytes), f"{info.duration_sec}s", "Converting..."))
            self.status_label.config(text=f"Converting ({idx}/{total}): {info.filename}")
            self.progress_bar["value"] = ((idx - 1) / total) * 100

            base_name = os.path.splitext(info.filename)[0]
            out_path = os.path.join(out_dir, f"{base_name}_converted.{target_fmt}")

            try:
                self.converter.convert(
                    input_path=info.filepath,
                    output_path=out_path,
                    target_format=target_fmt,
                    sample_rate=sample_rate,
                    channels=channels
                )
                self.tree.item(info.filepath, values=(info.filename, info.format.upper(), format_bytes(info.size_bytes), f"{info.duration_sec}s", "Completed"))
            except Exception as e:
                self.tree.item(info.filepath, values=(info.filename, info.format.upper(), format_bytes(info.size_bytes), f"{info.duration_sec}s", "Failed"))

        self.progress_bar["value"] = 100
        self.status_label.config(text="Batch conversion finished.")
        self.convert_btn.config(state=tk.NORMAL)
        messagebox.showinfo("Done", "Audio conversion process completed successfully!")
