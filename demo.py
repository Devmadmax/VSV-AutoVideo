"""Generate a short test pattern and verify both export sizes."""
from pathlib import Path
import json
import subprocess
import tempfile
from autovideo import render

with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    ff = ['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i']
    for i, pattern in enumerate(['testsrc', 'testsrc2']):
        subprocess.run(ff + [pattern+'=size=640x360', '-frames:v', '1',
                       str(folder / f'{i}.png')], check=True)
    for uhd, ext in [(False, 'mp3'), (True, 'wav')]:
        audio = folder / ('tone.' + ext)
        subprocess.run(ff + ['sine=frequency=330:duration=2', str(audio)], check=True)
        output = Path('demo-4k.mp4' if uhd else 'demo-hd.mp4')
        render(audio, folder, output, uhd)
        data = json.loads(subprocess.check_output(['ffprobe', '-v', 'error',
                          '-show_streams', '-of', 'json', str(output)]))
        video, sound = data['streams']
        assert video['width'] == (3840 if uhd else 1920)
        assert video['codec_name'] == 'h264' and sound['codec_name'] == 'aac'
        assert abs(float(video['duration']) - float(sound['duration'])) < .1
        print(output, video['width'], video['height'], video['duration'])
