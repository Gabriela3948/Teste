"""Puts the filmed intro clip (with a caption) in front of the rendered map video and lays the music over both.
   python3 tools/intro.py out/trip2.mp4 viagem2.mp4"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
BEAT = 0.60372
INTRO = 6 * BEAT                 # length of the filmed intro, in beats of the music
CLIP_START = 0.25                # where to start inside intro/clip.mp4
LINES = [('Olha até onde a Global', 'ExtraBold', 74), ('chegou em 2026 pra fazer', 'ExtraBold', 74), ('cada evento acontecer', 'ExtraBold', 74)]
TEXT_Y = 300                     # top of the caption block (1080x1920 frame)
XFADE = 0.2

def caption(path):
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    y = TEXT_Y
    for text, weight, size in LINES:
        font = ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{weight}.otf', size)
        w = ImageDraw.Draw(im).textlength(text, font=font)
        x = (1080 - w) / 2
        ImageDraw.Draw(sh).text((x, y + 3), text, font=font, fill=(0, 0, 0, 215))
        ImageDraw.Draw(im).text((x, y), text, font=font, fill=(255, 255, 255, 255))
        y += int(size * 1.38)
    sh = sh.filter(ImageFilter.GaussianBlur(7))
    Image.alpha_composite(Image.alpha_composite(sh, sh), im).save(path)

def main(map_video=f'{BASE}/out/trip2.mp4', out=f'{BASE}/viagem2.mp4'):
    cap = f'{BASE}/out/caption.png'; caption(cap)
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', map_video]))
    total = INTRO + dur
    music = ['-i', f'{BASE}/assets/music.m4a']
    if total > 45.42:   # longer than the track: loop it on a whole number of beats (75) so the rhythm carries over
        loop = f'{BASE}/out/music_loop.wav'
        subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', f'{BASE}/assets/music.m4a', '-af',
                               'atrim=0:45.279,afade=t=in:d=0.006,afade=t=out:st=45.273:d=0.006', loop])
        music = ['-stream_loop', '-1', '-i', loop]
    L = INTRO + XFADE
    fc = (f"[0:v]trim={CLIP_START}:{CLIP_START + L},setpts=PTS-STARTPTS,fps=30,scale=1080:1920:flags=lanczos,eq=saturation=1.06,format=yuv420p[c];"
          f"[1:v]format=rgba,fade=t=in:st=0.12:d=0.3:alpha=1[t];[c][t]overlay=0:'12*(1-min(1,max(0,(t-0.12)/0.3)))'[i];"
          f"[2:v]fps=30,format=yuv420p[m];[i][m]xfade=transition=fade:duration={XFADE}:offset={INTRO}[v];"
          f"[3:a]afade=t=out:st={total - 2.2}:d=2.2[a]")
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', f'{BASE}/intro/clip.mp4', '-loop', '1', '-t', str(L), '-i', cap,
        '-i', map_video, *music, '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-t', f'{total:.3f}',
        '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-maxrate', '5M' if total > 60 else '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out])
    print('wrote', out, total)

if __name__ == '__main__':
    main(*sys.argv[1:])
