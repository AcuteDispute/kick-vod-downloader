# Kick VOD Downloader

A tiny Windows app: paste a Kick.com VOD link, click **Download**, and it saves
straight to your Downloads folder. Made by **AcuteDisputeYT**.

This is the follow-up to [How To Save Kick VOD's - Easiest Method No Hassle (2023)](https://www.youtube.com/watch?v=q4618IknIuE). That video did well, so this remake comes with a program of its own: paste a link and the VOD downloads for you.

![status](https://img.shields.io/badge/platform-Windows-blue)

## Download

Grab the latest `KickVODDownloader.exe` from the [Releases](../../releases) page.
No installation needed — just run it.

The release exe already includes ffmpeg, which merges the video and audio into
one mp4. You do not need to install anything else.

## Usage

1. Open `KickVODDownloader.exe`
2. Paste a Kick VOD URL
3. Click Download
4. Find your video in your Downloads folder

## Building from source

```powershell
powershell -ExecutionPolicy Bypass -File .\build.ps1
```

That installs the Python packages, bundles yt-dlp and ffmpeg into one file, and
writes `dist\KickVODDownloader.exe`.

The finished exe will be in the `dist` folder.

## Notes

- This tool uses [yt-dlp](https://github.com/yt-dlp/yt-dlp) under the hood.
- Only download VODs you have the right to save (e.g. your own content, or
  content you have permission to archive). Respect Kick's Terms of Service.
- Antivirus software may flag the exe on first run — this is a known false
  positive with PyInstaller-built apps and affects many open-source tools
  built the same way.

## License

MIT — see [LICENSE](LICENSE).
