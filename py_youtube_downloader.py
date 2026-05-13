from pathlib import Path
from typing import Optional

from pytube import YouTube


def get_desktop_path() -> Path:
    return Path.home() / "Desktop"


def resolve_output_path(output_path: Optional[str] = None) -> Path:
    if not output_path:
        return get_desktop_path()

    return Path(output_path).expanduser().resolve()


def download_video(url: str, output_path: Optional[str] = None) -> Path:
    destination = resolve_output_path(output_path)
    destination.mkdir(parents=True, exist_ok=True)

    yt = YouTube(url)
    video = yt.streams.get_highest_resolution()

    if video is None:
        raise RuntimeError("No progressive video stream was found for this URL.")

    print(f"Downloading: {yt.title}")
    file_path = Path(video.download(str(destination)))
    print(f"Download complete! Saved to: {file_path}")
    return file_path


def prompt_for_url() -> Optional[str]:
    url = input("Enter the YouTube video URL (or 'q' to quit): ").strip()

    if url.lower() == "q":
        return None

    return url


def main() -> None:
    print("YouTube Video Downloader")
    print("========================")
    print(f"Default save location: {get_desktop_path()}")

    while True:
        url = prompt_for_url()

        if url is None:
            break

        if not url:
            print("Please enter a URL.")
            continue

        output_path = input("Enter the output path (press Enter for desktop): ").strip()

        try:
            download_video(url, output_path or None)
        except Exception as error:
            print(f"Download failed: {error}")
        print()


if __name__ == "__main__":
    main()
