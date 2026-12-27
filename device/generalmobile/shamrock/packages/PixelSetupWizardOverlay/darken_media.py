#!/usr/bin/env python3
"""Regenerate the dark, 30 fps setup-wizard media from the stock PixelSetupWizard APK.

The stock videos are white and 60 fps (the welcome one 1440x2960), which is beyond the
msm8952 hardware decoder, so it played in slow motion on the software codec.
Usage: darken_media.py <dir with the APK's res/raw/*.mp4 and placeholder.png> <overlay res dir>
"""
import glob, os, subprocess, sys
import numpy as np
from PIL import Image

BG = 31  # #1f1f1f


def darken(rgb):
    a = rgb.astype(np.float32)
    chroma = a.max(axis=2) - a.min(axis=2)
    grey = BG + (255 - a.mean(axis=2)) * 1.3          # white -> background, greys lift
    col = a - (1 - np.clip(chroma / 115, 0, 1))[..., None] * (255 - BG)  # un-mix from white
    w = np.clip((chroma - 12) / 40, 0, 1)[..., None]
    return np.clip(grey[..., None] * (1 - w) + col * w + 0.5, 0, 255).astype(np.uint8)


def video(src, dst):
    probe = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries',
                                     'stream=width,height', '-of', 'csv=p=0', src], text=True)
    w, h = map(int, probe.strip().split(',')[:2])
    if os.path.basename(src) == 'welcome_bg.mp4':
        w, h = 928, 1904  # the decoder's portrait limit is 1088x1920 at 30 fps
    elif os.path.basename(src).startswith('progress_'):
        w, h = 704, 704  # size on screen; lighter to decode while first boot is busy
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', 'fps=30,scale=%d:%d' % (w, h),
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (w, h),
                            '-r', '30', '-i', '-', '-an', '-c:v', 'libx264', '-profile:v', 'main', '-level', '4.0',
                            '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst],
                           stdin=subprocess.PIPE)
    while True:
        buf = dec.stdout.read(w * h * 3)
        if len(buf) < w * h * 3:
            break
        enc.stdin.write(darken(np.frombuffer(buf, np.uint8).reshape(h, w, 3)).tobytes())
    enc.stdin.close()
    if enc.wait() or dec.wait():
        sys.exit('ffmpeg failed on ' + src)


if __name__ == '__main__':
    src, res = sys.argv[1], sys.argv[2]
    for f in sorted(glob.glob(os.path.join(src, '*.mp4'))):
        video(f, os.path.join(res, 'raw', os.path.basename(f)))
    img = np.array(Image.open(os.path.join(src, 'placeholder.png')).convert('RGB'))
    Image.fromarray(darken(img)).save(os.path.join(res, 'drawable-nodpi', 'placeholder.png'))
