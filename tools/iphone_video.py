"""Record fresh JPEGs from the local iPhone camera. Never connects to motor control."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import time
from urllib.request import urlopen


def record(name, seconds):
    os.umask(0o077)
    folder = Path(__file__).resolve().parents[1] / '.arm-local'
    path = folder / (name + '.mp4')
    if path.exists():
        raise FileExistsError(path)
    fps = 8
    start = time.monotonic()
    stamps = []
    last = None
    with subprocess.Popen([
        'ffmpeg', '-loglevel', 'error', '-n', '-f', 'image2pipe', '-framerate', str(fps),
        '-vcodec', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart', '-an', str(path)
    ], stdin=subprocess.PIPE) as encoder:
        i = 0
        while i < fps * seconds:
            if last is None and time.monotonic() - start > 4:
                raise RuntimeError("iPhone not available")
            time.sleep(max(0, start + i / fps - time.monotonic()))
            try:
                with urlopen('http://127.0.0.1:8793/api/cameras/iphone', timeout=.35) as response:
                    stamp = int(response.headers.get('x-captured-at-unix-ns', '0'))
                    data = response.read()
                if abs(time.time_ns() - stamp) < 800_000_000 and data.startswith(b'\xff\xd8'):
                    last = stamp, data
            except OSError:
                pass
            if last is None:
                time.sleep(.1)
                continue
            if i == 0:
                start = time.monotonic()
            i += 1
            if time.time_ns() - last[0] > 1_000_000_000:
                raise RuntimeError('No recent iPhone frame')
            stamps.append(last[0])
            encoder.stdin.write(last[1])
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError('Video encoding failed')
    path.with_suffix('.timestamps.json').write_text(json.dumps(stamps))
    print(path.name, len(set(stamps)), 'distinct exposures in', len(stamps), 'frames')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('name')
    parser.add_argument('seconds', type=int, choices=range(1, 121))
    args = parser.parse_args()
    if not args.name.replace('-', '').isalnum():
        parser.error('Use a plain filename without an extension')
    record(args.name, args.seconds)
