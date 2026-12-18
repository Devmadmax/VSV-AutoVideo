"""Render a folder of photos to a music track."""
import argparse
import math
from pathlib import Path
import subprocess
import tempfile


def render(audio, folder, output, uhd=False):
    images = sorted(p.resolve() for p in folder.iterdir()
                    if p.is_file() and p.suffix.lower() in {'.jpg', '.jpeg', '.png'})
    if not images or output.suffix.lower() != '.mp4' or output.exists():
        raise ValueError('Provide JPG or PNG images and a new .mp4 destination.')
    seconds = float(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
        '-of', 'csv=p=0', str(audio.resolve())]))
    total = math.ceil(seconds * 30)
    if total < len(images):
        raise ValueError('More pictures than video frames.')
    width, height = (3840, 2160) if uhd else (1920, 1080)
    ff = ['ffmpeg', '-nostdin', '-v', 'error', '-n']
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        entries = []
        for i, image in enumerate(images):
            # Round boundaries instead of accumulating per-slide rounding errors.
            frames = (i+1)*total//len(images) - i*total//len(images)
            progress = f'on/{max(1, frames-1)}'
            zoom = f'1.08-0.08*{progress}' if i % 2 else f'1+0.08*{progress}'
            effects = (
                f'scale={width}:{height}:force_original_aspect_ratio=increase,'
                f'crop={width}:{height},setsar=1,format=yuv444p,'
                f"zoompan=z='{zoom}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':"
                f'd={frames}:s={width}x{height}:fps=30,format=yuv420p')
            clip = root / f'{i}.mp4'
            subprocess.run(ff + ['-i', str(image), '-vf', effects, '-frames:v',
                           str(frames), '-an', '-c:v', 'libx264', '-preset',
                           'veryfast', '-crf', '18', str(clip)], check=True)
            entries.append(f'file {clip.name}\n')
        playlist = root / 'clips.txt'
        playlist.write_text(''.join(entries), encoding='ascii')
        subprocess.run(ff + ['-f', 'concat', '-i', str(playlist), '-i',
                       str(audio.resolve()), '-map', '0:v:0', '-map', '1:a:0',
                       '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                       '-movflags', '+faststart', str(output.absolute())], check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('audio', 'folder', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--4k', dest='uhd', action='store_true')
    try:
        render(**vars(parser.parse_args()))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
