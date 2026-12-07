#!/usr/bin/env python3
"""Astral Age Sprint — procedural one-take constellation-silhouette pilot.
Original visuals + original synth audio, generated end to end by this program.
Vertical 540x960, 48s, 12fps -> video.mp4 (H.264 + AAC)."""
import math, random, subprocess, wave, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 540, 960, 12, 48
random.seed(1986)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

STARS = [(random.random(), random.random(), random.random()) for _ in range(260)]
CONST = [(0.18,0.16),(0.34,0.10),(0.52,0.18),(0.68,0.09),(0.84,0.20),(0.74,0.32),(0.55,0.30),(0.36,0.34),(0.20,0.28)]
CAPTIONS = ["THE SKY REMEMBERS", "SHE WALKS THE STAR ROAD", "THE SIGIL WAKES",
            "CHROME MOONS", "THE GATE HUMS OPEN", "EVERY STAR A DOOR",
            "SHE CARRIES THE DAWN", "ASTRAL AGE"]

def lerp(a, b, t): return a + (b - a) * t
def mix(c1, c2, t): return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))

PALETTES = [((10,4,38),(64,10,92),(255,110,199)), ((6,10,52),(20,60,120),(110,231,255)),
            ((24,4,54),(110,20,110),(255,209,102)), ((4,18,44),(10,90,90),(140,255,214))]

def background(t):
    seg = min(3, int(t * 4)); f = t * 4 - seg
    top = mix(PALETTES[seg][0], PALETTES[(seg+1) % 4][0], f)
    mid = mix(PALETTES[seg][1], PALETTES[(seg+1) % 4][1], f)
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        k = y / H
        c = mix(top, mid, min(1, k * 1.6)) if k < 0.62 else mix(mid, (2,2,10), (k-0.62)/0.38)
        for x in range(0, W, 4):
            for dx in range(4): px[x+dx, y] = c
    glow = Image.new("RGB", (W, H), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    accent = PALETTES[seg][2]
    for i, (gx, gy, r) in enumerate([(0.25,0.22,190),(0.78,0.36,150),(0.55,0.08,120)]):
        col = tuple(int(v * (0.20 - i*0.04)) for v in accent)
        gd.ellipse([gx*W-r, gy*H-r, gx*W+r, gy*H+r], fill=col)
    img = Image.blend(img, Image.blend(img, glow.filter(ImageFilter.GaussianBlur(60)), 0.85), 0.9)
    return img, accent

def traveller(d, cx, base, s, rim, orb_pulse):
    """Hooded traveller silhouette: cloak, hood, staff with glowing orb."""
    dark = (5, 3, 16)
    cloak = [(cx-0.34*s, base), (cx-0.26*s, base-0.95*s), (cx-0.13*s, base-1.28*s),
             (cx+0.13*s, base-1.28*s), (cx+0.27*s, base-0.92*s), (cx+0.36*s, base)]
    d.polygon(cloak, fill=dark)
    d.line(cloak[1:] + [cloak[0]], fill=rim, width=max(2, int(s*0.012)))
    hx, hy, hr = cx, base-1.42*s, 0.21*s
    d.pieslice([hx-hr, hy-hr, hx+hr, hy+hr*1.25], 180, 360, fill=dark)
    d.polygon([(hx-hr, hy), (hx+hr, hy), (hx+0.13*s, base-1.22*s), (hx-0.13*s, base-1.22*s)], fill=dark)
    d.arc([hx-hr, hy-hr, hx+hr, hy+hr*1.25], 180, 360, fill=rim, width=max(2, int(s*0.012)))
    # face void with two star eyes
    d.ellipse([hx-0.11*s, hy-0.05*s, hx+0.11*s, hy+0.20*s], fill=(0, 0, 4))
    for ex in (-0.05, 0.05):
        r = 0.016*s
        d.ellipse([hx+ex*s-r, hy+0.05*s-r, hx+ex*s+r, hy+0.05*s+r], fill=(255, 240, 200))
    # staff + orb
    sx = cx + 0.42*s
    d.line([(sx, base), (sx-0.06*s, base-1.62*s)], fill=(30, 20, 50), width=max(3, int(s*0.02)))
    ox, oy = sx-0.06*s, base-1.72*s
    for r, a in [(0.20, 40), (0.13, 90), (0.075, 255)]:
        rr = r*s*orb_pulse
        col = tuple(min(255, int(v*a/255)+30) for v in rim)
        d.ellipse([ox-rr, oy-rr, ox+rr, oy+rr], fill=col)
    d.ellipse([ox-0.03*s, oy-0.03*s, ox+0.03*s, oy+0.03*s], fill=(255,255,255))

def frame(fi):
    t = fi / (FPS * DUR)
    img, accent = background(t)
    d = ImageDraw.Draw(img, "RGBA")
    beat = min(7, int(t * 8)); bt = t * 8 - beat
    # stars (parallax drift = one continuous take)
    for sx, sy, sz in STARS:
        x = ((sx - t*0.03*(0.4+sz)) % 1.0) * W; y = sy * H * 0.78
        r = 0.6 + sz * 1.8; tw = 0.55 + 0.45 * math.sin(fi*0.35 + sx*40)
        c = tuple(int(v*tw) for v in (235, 240, 255))
        d.ellipse([x-r, y-r, x+r, y+r], fill=c)
    # chrome ring planet, grows across the take
    pr = lerp(58, 118, t); px_, py_ = W*0.72, H*lerp(0.30, 0.20, t)
    for i in range(int(pr), 0, -3):
        k = i / pr
        d.ellipse([px_-i, py_-i, px_+i, py_+i], fill=mix((18,10,60), accent, (1-k)*0.75))
    d.ellipse([px_-pr*0.55, py_-pr*0.8, px_-pr*0.1, py_-pr*0.35], fill=(255,255,255,60))
    ring_w = pr * 1.75
    for off, wd, al in [(0, 7, 200), (10, 3, 130), (-10, 3, 130)]:
        d.arc([px_-ring_w, py_-pr*0.34+off, px_+ring_w, py_+pr*0.34+off], 8, 172,
              fill=accent+(al,), width=wd)
    # constellation sigil draws itself beat by beat
    pts = [(x*W, y*H) for x, y in CONST]
    reveal = min(len(pts)-1, beat + bt)
    for i in range(len(pts)-1):
        if i < reveal:
            d.line([pts[i], pts[i+1]], fill=accent+(190,), width=2)
    for i, (x, y) in enumerate(pts):
        if i <= reveal:
            r = 4.5 + 2*math.sin(fi*0.4 + i)
            d.ellipse([x-r, y-r, x+r, y+r], fill=(255,246,220))
            d.line([(x-r*2.4, y), (x+r*2.4, y)], fill=accent+(160,), width=2)
            d.line([(x, y-r*2.4), (x, y+r*2.4)], fill=accent+(160,), width=2)
    # floating chrome pyramid
    cxp, cyp, ps = W*0.20, H*(0.52 - 0.03*math.sin(fi*0.11)), 52
    d.polygon([(cxp, cyp-ps), (cxp-ps*0.8, cyp+ps*0.6), (cxp, cyp+ps*0.25)], fill=(200,215,240))
    d.polygon([(cxp, cyp-ps), (cxp+ps*0.8, cyp+ps*0.6), (cxp, cyp+ps*0.25)], fill=(90,110,170))
    d.polygon([(cxp-ps*0.8, cyp+ps*0.6), (cxp+ps*0.8, cyp+ps*0.6), (cxp, cyp+ps*0.25)], fill=(40,50,100))
    # comet sweep in beats 2 and 6
    if beat in (2, 6):
        k = bt; hx, hy = lerp(-40, W+40, k), lerp(H*0.14, H*0.40, k)
        for j in range(26):
            a = max(0, 200 - j*8); x, y = hx - j*7, hy - j*3.4
            d.ellipse([x-2.4, y-2.4, x+2.4, y+2.4], fill=(255,255,255,a))
    # synthwave grid horizon
    hy0 = H * 0.80
    d.rectangle([0, hy0, W, H], fill=(4, 2, 18, 235))
    for i in range(9):
        y = hy0 + (i/8)**1.7 * (H-hy0)
        d.line([(0, y), (W, y)], fill=accent+(150,), width=2)
    for i in range(-8, 9):
        d.line([(W/2 + i*26, hy0), (W/2 + i*150, H)], fill=accent+(110,), width=2)
    d.line([(0, hy0), (W, hy0)], fill=accent+(255,), width=3)
    # traveller: enters large, remembered at the end (scale breathes with beats)
    scale = lerp(240, 285, t) * (1 + 0.03*math.sin(fi*0.16))
    traveller(d, W*0.46, H*0.965, scale, accent, 1 + 0.16*math.sin(fi*0.45))
    # title + caption
    title_a = 255 if beat in (0, 7) else 90
    f1 = font(SERIF, 64)
    for dx, col in [(3, accent+(title_a,)), (0, (245,248,255,title_a))]:
        d.text((W/2+dx, H*0.045), "ASTRAL AGE", font=f1, anchor="ma", fill=col)
    d.text((W/2, H*0.045+78), "O N E   M I N U T E   O F   S T A R   M A G I C",
           font=font(SANS, 17), anchor="ma", fill=accent+(title_a,))
    cap = CAPTIONS[beat]
    d.text((W/2+2, H*0.735+2), cap, font=font(SERIF, 30), anchor="ma", fill=(0,0,0,190))
    d.text((W/2, H*0.735), cap, font=font(SERIF, 30), anchor="ma", fill=(255,244,214,255))
    # vignette
    vig = Image.new("L", (W, H), 0); vd = ImageDraw.Draw(vig)
    vd.ellipse([-W*0.35, -H*0.18, W*1.35, H*1.18], fill=255)
    img = Image.composite(img, Image.new("RGB", (W, H), (0,0,6)),
                          vig.filter(ImageFilter.GaussianBlur(90)))
    return img

def audio(path):
    sr = 44100; n = sr * DUR; t = np.arange(n) / sr
    chords = [[110.0, 261.63, 329.63], [87.31, 220.0, 349.23],
              [130.81, 261.63, 392.0], [98.0, 246.94, 392.0]]
    out = np.zeros(n)
    for bar in range(8):
        ch = chords[bar % 4]; s0 = bar * 6 * sr; seg = t[:6*sr]
        env = np.minimum(1, seg/1.2) * np.minimum(1, (6-seg)/1.2)
        pad = sum(np.sin(2*np.pi*f*seg) + 0.4*np.sin(4*np.pi*f*seg) for f in ch) / 3
        arp = np.zeros(6*sr)
        notes = [ch[1]*2, ch[2]*2, ch[1]*3, ch[2]*2]
        for i in range(24):
            st = int(i * 0.25 * sr); ln = min(int(0.5 * sr), 6*sr - st)
            tt = np.arange(ln) / sr
            arp[st:st+ln] += np.sin(2*np.pi*notes[i % 4]*tt) * np.exp(-tt*6) * 0.5
        out[s0:s0+6*sr] += (pad * 0.35 + arp * 0.4) * env
    out *= 0.7 / max(1e-9, np.max(np.abs(out)))
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(struct.pack("<%dh" % n, *(out * 32767).astype(np.int16)))

if __name__ == "__main__":
    audio("/tmp/astral-audio.wav")
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", "/tmp/astral-audio.wav",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium",
           "-c:a", "aac", "-b:a", "128k", "-shortest", "video.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(FPS * DUR):
        p.stdin.write(frame(fi).tobytes())
        if fi % 96 == 0: print(f"frame {fi}/{FPS*DUR}", flush=True)
    p.stdin.close(); p.wait()
    print("video.mp4 done")
