$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

python -m pip install -r requirements.txt pyinstaller

python -c "import imageio_ffmpeg, shutil; shutil.copy(imageio_ffmpeg.get_ffmpeg_exe(), 'ffmpeg.exe')"

Remove-Item -Recurse -Force build, dist -ErrorAction SilentlyContinue
Remove-Item -Force *.spec -ErrorAction SilentlyContinue

$python = (python -c "import sys; print(sys.executable)").Trim()
$pyi = Join-Path (Split-Path $python -Parent) "Scripts\pyinstaller.exe"
if (-not (Test-Path $pyi)) {
    throw "pyinstaller.exe was not found at $pyi"
}

& $pyi --noconfirm --onefile --windowed --name "KickVODDownloader" --version-file version_info.txt --collect-all yt_dlp --add-binary "ffmpeg.exe;." kick_vod_downloader.py

Write-Host ""
Write-Host "Finished: $PSScriptRoot\dist\KickVODDownloader.exe"
