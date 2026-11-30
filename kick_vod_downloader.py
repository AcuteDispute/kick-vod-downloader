"""
Kick VOD Downloader
Paste a Kick.com VOD link, click Download, and the video is saved
to your Downloads folder.
"""

import os
import shutil
import sys
import threading
from pathlib import Path
from urllib.parse import urlparse

# A windowed exe has no console, so stdout/stderr can be None.
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

import tkinter as tk
from tkinter import messagebox, ttk

import yt_dlp

APP_NAME = "Kick VOD Downloader"
APP_AUTHOR = "AcuteDisputeYT"
APP_VERSION = "1.1.0"

BLACK = "#0d0d0d"
YELLOW = "#f5d400"
DARK_GRAY = "#1c1c1c"
YELLOW_PRESS = "#d4b600"

DOWNLOADS_DIR = Path.home() / "Downloads"


def find_ffmpeg():
    """Locate ffmpeg bundled with the app, beside it, or on PATH."""
    folders = []
    if getattr(sys, "frozen", False):
        folders.append(Path(getattr(sys, "_MEIPASS", "")))
        folders.append(Path(sys.executable).parent)
    folders.append(Path(__file__).resolve().parent)

    for folder in folders:
        if not folder:
            continue
        direct = folder / "ffmpeg.exe"
        if direct.is_file():
            return str(direct)
        matches = sorted(folder.glob("ffmpeg*.exe"))
        if matches:
            return str(matches[0])

    found = shutil.which("ffmpeg")
    if found:
        return found

    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def is_kick_url(url):
    host = (urlparse(url).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host == "kick.com" or host.endswith(".kick.com")


def download_vod(url, ui):
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        ui(
            "error",
            "ffmpeg was not found.\n\nReinstall KickVODDownloader.exe, or install ffmpeg and add it to PATH.",
        )
        return

    def hook(d):
        status = d.get("status")
        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            done = d.get("downloaded_bytes") or 0
            if total:
                ui("progress", done / total * 100)
            else:
                ui("pulse", None)
        elif status == "finished":
            ui("status", "Finishing up...")

    options = {
        "outtmpl": str(DOWNLOADS_DIR / "%(title)s.%(ext)s"),
        "format": "bv*+ba/best",
        "merge_output_format": "mp4",
        "ffmpeg_location": ffmpeg,
        "windowsfilenames": True,
        "progress_hooks": [hook],
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
    }

    try:
        DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([url])
        ui("done", "VOD downloaded to your Downloads folder.")
    except Exception as exc:
        ui("error", str(exc))


def main():
    root = tk.Tk()
    root.title(f"{APP_NAME} - by {APP_AUTHOR}")
    root.geometry("460x248")
    root.resizable(False, False)
    root.configure(bg=BLACK)

    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(
        "Yellow.Horizontal.TProgressbar",
        troughcolor=DARK_GRAY,
        background=YELLOW,
        bordercolor=BLACK,
        lightcolor=YELLOW,
        darkcolor=YELLOW,
    )

    tk.Label(
        root,
        text="Paste Kick VOD URL:",
        font=("Segoe UI", 10, "bold"),
        bg=BLACK,
        fg=YELLOW,
    ).pack(pady=(18, 6))

    url_entry = tk.Entry(
        root,
        font=("Segoe UI", 10),
        bg=DARK_GRAY,
        fg=YELLOW,
        insertbackground=YELLOW,
        relief="flat",
    )
    url_entry.pack(fill="x", padx=22, pady=4, ipady=5)
    url_entry.focus_set()

    progress = ttk.Progressbar(
        root,
        style="Yellow.Horizontal.TProgressbar",
        mode="determinate",
        maximum=100,
    )
    progress.pack(fill="x", padx=22, pady=(12, 4))

    status_var = tk.StringVar(value="Ready")
    tk.Label(
        root,
        textvariable=status_var,
        font=("Segoe UI", 9),
        bg=BLACK,
        fg="white",
    ).pack(pady=(2, 0))

    download_button = tk.Button(
        root,
        text="Download",
        width=15,
        font=("Segoe UI", 10, "bold"),
        bg=YELLOW,
        fg=BLACK,
        activebackground=YELLOW_PRESS,
        activeforeground=BLACK,
        relief="flat",
        cursor="hand2",
    )
    download_button.pack(pady=12)

    tk.Label(
        root,
        text=f"{APP_NAME} v{APP_VERSION}  \u2022  made by {APP_AUTHOR}",
        font=("Segoe UI", 8),
        bg=BLACK,
        fg="gray50",
    ).pack(side="bottom", pady=8)

    def ui(kind, payload):
        def apply():
            if kind == "progress":
                if progress["mode"] != "determinate":
                    progress.stop()
                    progress.config(mode="determinate")
                progress["value"] = payload
                status_var.set(f"Downloading... {payload:.0f}%")
            elif kind == "pulse":
                if progress["mode"] != "indeterminate":
                    progress.config(mode="indeterminate")
                    progress.start(12)
                status_var.set("Downloading...")
            elif kind == "status":
                status_var.set(payload)
            elif kind == "done":
                if progress["mode"] != "determinate":
                    progress.stop()
                    progress.config(mode="determinate")
                progress["value"] = 100
                status_var.set("Done! Saved to Downloads.")
                download_button.config(state="normal")
                messagebox.showinfo("Success", payload)
            elif kind == "error":
                progress.stop()
                progress.config(mode="determinate", value=0)
                status_var.set("Download failed")
                download_button.config(state="normal")
                messagebox.showerror("Download failed", payload)

        root.after(0, apply)

    def start_download():
        url = url_entry.get().strip()
        if not url:
            messagebox.showwarning("No URL", "Please paste a Kick VOD link first.")
            return
        if not is_kick_url(url):
            messagebox.showwarning(
                "Not a Kick link",
                "Paste a kick.com VOD link, like:\nhttps://kick.com/video/...",
            )
            return

        download_button.config(state="disabled")
        progress.config(mode="determinate", value=0)
        status_var.set("Starting...")
        threading.Thread(target=download_vod, args=(url, ui), daemon=True).start()

    download_button.config(command=start_download)
    root.bind("<Return>", lambda _event: start_download())
    root.mainloop()


if __name__ == "__main__":
    main()
