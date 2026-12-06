"""render.py sheet | still <t> | frames  (chunked, RESUME-safe, piped to ffmpeg)"""
import sys, os, subprocess, math
import numpy as np
from PIL import Image
from multiprocessing import Pool
from engine import W, H, FPS, C0, Post, place, fog_tex
import story

TOTAL = round(story.DUR * FPS)
CH = 150
_built, _post, _fogc = {}, None, {}

def shot_at(t):
    for k, (a, b) in enumerate(story.SHOTS):
        if t < b: return k
    return len(story.SHOTS) - 1

def get(k):
    if k not in _built: _built[k] = story.BUILDERS[k]()
    return _built[k]

def fog_level(lv):
    key = round(lv, 2)
    if key not in _fogc:
        f = fog_tex().copy()
        f.putalpha(f.getchannel('A').point(lambda v: int(min(255, v * lv))))
        _fogc[key] = f
    return _fogc[key]

V = lambda v, t: v(t) if callable(v) else v

def frame(i):
    global _post
    if _post is None: _post = Post()
    t = i / FPS
    k = shot_at(t); S = get(k)
    cam = S['cam'](t); cam0 = S.get('cam0', C0)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    for e in S['els']:
        img = V(e['img'], t)
        place(out, img, V(e['x'], t), V(e['y'], t), e['p'], cam, cam0,
              V(e['a'], t), V(e['sc'], t), V(e['sx'], t))
    if S.get('fog'):
        f = fog_level(S['fog']); fx = int((t * 28) % 800)
        out.alpha_composite(f.crop((fx, 120, fx + W, 120 + H)))
    _post.rain(out, t, S.get('rain', 0))
    if S.get('dyn'): S['dyn'](out, t, cam)
    g = S['gain'](t) if S.get('gain') else 1.0
    return _post.finish(out, i, g)

def chunk(c):
    a, b = c * CH, min(TOTAL, (c + 1) * CH)
    seg = f'out/seg_{c:02d}.mp4'
    if os.path.exists(seg + '.done'): return c
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                          '-crf', '17', '-pix_fmt', 'yuv420p', '-g', '48', seg], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
    open(seg + '.done', 'w').close()
    return c

if __name__ == '__main__':
    mode = sys.argv[1]
    os.makedirs('out', exist_ok=True); os.makedirs('stills', exist_ok=True)
    if mode == 'still':
        t = float(sys.argv[2]); Image.fromarray(frame(round(t * FPS))).save(f'stills/t{t:05.1f}.jpg', quality=90)
    elif mode == 'sheet':
        ts = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else \
             [(a + b) / 2 for a, b in story.SHOTS]
        with Pool(2) as pool: ims = pool.map(frame, [round(t * FPS) for t in ts])
        cols = 4; tw, th = 640, 360; rows = math.ceil(len(ims) / cols)
        sheet = Image.new('RGB', (cols * tw, rows * th), (40, 0, 0))
        for n, a in enumerate(ims):
            sheet.paste(Image.fromarray(a).resize((tw - 4, th - 4)), ((n % cols) * tw + 2, (n // cols) * th + 2))
        sheet.save(sys.argv[3] if len(sys.argv) > 3 else 'stills/sheet.jpg', quality=88)
    elif mode == 'frames':
        n = math.ceil(TOTAL / CH)
        with Pool(2) as pool:
            for c in pool.imap_unordered(chunk, range(n)): print(f'chunk {c} done', flush=True)
        with open('out/list.txt', 'w') as f:
            for c in range(n): f.write(f"file 'seg_{c:02d}.mp4'\n")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'out/list.txt',
                        '-c', 'copy', 'out/picture.mp4'], check=True)
        print('picture done')
