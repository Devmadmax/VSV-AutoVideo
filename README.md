# VSV-AutoVideo

Turn an MP3 or WAV and a folder of stills into a 16:9 music video locally.
Each image gets an equal share of the track, with alternating slow zooms and
straight cuts. Timing is based on track duration, without lyric detection.

## Quick start

Install Python 3.9+ and FFmpeg with ffprobe and libx264 on your PATH.
On macOS with Homebrew, run `brew install python ffmpeg`.
On Ubuntu, run `sudo apt install python3 ffmpeg`. On Windows install Python
and an FFmpeg build with libx264, then use `py` in place of `python3`.
No Python packages are required.

From this directory run

```sh
python3 demo.py
```

The demo creates two 2-second videos with test patterns and a quiet tone.
Move the demo files before running it again. Existing outputs are protected.

## Use your own media

Place JPG or PNG files in a folder called photos. Name them 001.jpg,
002.jpg and so on for alphabetical playback. Keep subjects near the center
because images are cropped to fill the frame.

```sh
python3 autovideo.py song.mp3 photos music.mp4
python3 autovideo.py song.wav photos music-4k.mp4 --4k
```

Both presets produce 30 fps H.264 video with AAC audio. The default is
1920 × 1080. The 4K preset is 3840 × 2160. Allow space for temporary clips
roughly the size of the finished video. Use media you have permission to share.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Released under the [MIT license](LICENSE).
