"""Build W1 'PDF'ten derse' reel frames (1080x1920, 30fps) and pipe to ffmpeg."""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO, OUT = sys.argv[1], sys.argv[2]
SCR = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
BORDO, AMBER, GROUND, CARD, TEXT, SEC = "#9C2F3A", "#F2B33D", "#F1E9DA", "#FBF6EC", "#2A2420", "#6E645A"
F = f"{REPO}/ios/KavisStudy/Resources/Fonts"
def font(n, s): return ImageFont.truetype(f"{F}/{n}.ttf", s)
SS = f"{REPO}/docs/screenshots/iphone-6.9"

def load(p): return Image.open(p).convert("RGB")
_p = Image.open(f"{SCR}/demo-pdf-sayfa1.png").convert("RGBA"); pdf = Image.new("RGB", _p.size, "white"); pdf.paste(_p, (0, 0), _p)
home, read = load(f"{SS}/01-ana-sayfa.png"), load(f"{SS}/02-okuma.png")
ozet, kart, test = load(f"{SS}/04-ders-ozeti.png"), load(f"{SS}/06-kartlar.png"), load(f"{SS}/05-test.png")
logo = Image.open(f"{REPO}/design/icon_star.png").convert("RGBA")

def rounded(img, r):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, *img.size], r, fill=255); return m

def phone(shot, y_off=0.0, w=700, h=1300):
    """Crop a window of the screenshot (scroll by y_off 0..1), round corners."""
    sw = shot.width; sh = int(sw * h / w)
    top = int((shot.height - sh) * y_off)
    win = shot.crop((0, top, sw, top + sh)).resize((w, h), Image.LANCZOS)
    return win, rounded(win, 56)

def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

def caption(d, text, y, size=64, color=TEXT, fnt="Poppins-SemiBold", box=None):
    f = font(fnt, size); bb = d.textbbox((0, 0), text, font=f); tw = bb[2] - bb[0]
    x = (W - tw) // 2
    if box:
        d.rounded_rectangle([x - 40, y - 22, x + tw + 40, y + (bb[3] - bb[1]) + 34], 60, fill=box)
    d.text((x, y - bb[1] + 6), text, font=f, fill=color)

def base(): return Image.new("RGB", (W, H), GROUND)

def paste_card(fr, img, mask, y, a=1.0, shadow=True):
    x = (W - img.width) // 2
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([x + 6, y + 18, x + img.width + 6, y + img.height + 18], 56, fill=(42, 36, 32, 50))
        fr.paste(sh.filter(ImageFilter.GaussianBlur(24)), (0, 0), sh.filter(ImageFilter.GaussianBlur(24)))
    if a < 1: mask = mask.point(lambda v: int(v * a))
    fr.paste(img, (x, y), mask)

frames = []
def scene(seconds, fn):
    n = int(seconds * FPS)
    for i in range(n): frames.append((fn, i / max(1, n - 1), i / FPS))

# 1: plain PDF (0-3.5s) slow zoom
def s1(t, s):
    fr = base(); d = ImageDraw.Draw(fr)
    z = 1 + 0.06 * t; pw = int(760 * z); ph = int(pw * pdf.height / pdf.width)
    p = pdf.resize((pw, ph), Image.LANCZOS); paste_card(fr, p, rounded(p, 18), 430 - int(30 * t))
    caption(d, "Hocanın PDF'i.", 170, 76, BORDO, "Poppins-Bold")
    caption(d, "Uzun, düz, sıkıcı.", 290, 52, SEC, "Poppins-Medium")
    return fr
# 2: upload (3.5-7s): PDF shrinks into card + "Yükle"
def s2(t, s):
    fr = base(); d = ImageDraw.Draw(fr)
    k = ease(t / 0.6)
    pw = int(760 * (1 - 0.55 * k)); ph = int(pw * pdf.height / pdf.width)
    p = pdf.resize((pw, ph), Image.LANCZOS); paste_card(fr, p, rounded(p, 18), int(400 + 300 * k))
    caption(d, "Kavis Study'ye yükle", 170, 70, CARD, "Poppins-Bold", box=BORDO)
    # progress bar
    bx, by, bw = 190, 1560, 700
    d.rounded_rectangle([bx, by, bx + bw, by + 26], 13, fill="#E0D4BE")
    d.rounded_rectangle([bx, by, bx + int(bw * ease(t)), by + 26], 13, fill=AMBER)
    caption(d, "Ders hazırlanıyor…" if t < 0.95 else "Hazır", 1620, 44, SEC, "Poppins-Medium")
    return fr
# 3: reading page scroll (7-13s)
def s3(t, s):
    fr = base(); d = ImageDraw.Draw(fr)
    img, m = phone(read, 0.05 + 0.5 * ease(t)); paste_card(fr, img, m, 470)
    caption(d, "Metin aynı.", 150, 78, BORDO, "Poppins-Bold")
    caption(d, "Okuması kolay.", 270, 64, TEXT, "Poppins-SemiBold")
    return fr
# 4: quick cuts (13-17.5s)
def s4(t, s):
    fr = base(); d = ImageDraw.Draw(fr)
    i = min(2, int(t * 3)); shot = [ozet, kart, test][i]; lab = ["Özet", "Flash kart", "Hocanın tarzında quiz"][i]
    lt = (t * 3) - i; img, m = phone(shot, 0.0); paste_card(fr, img, m, 470 + int(40 * (1 - ease(lt / 0.3))))
    caption(d, "Üstüne:", 150, 56, SEC, "Poppins-Medium")
    caption(d, lab, 250, 74, CARD, "Poppins-Bold", box=BORDO)
    return fr
# 5: end card (17.5-21.5s)
def s5(t, s):
    fr = Image.new("RGB", (W, H), BORDO); d = ImageDraw.Draw(fr)
    k = ease(t / 0.4); ls = int(300 * (0.85 + 0.15 * k)); L = logo.resize((ls, ls), Image.LANCZOS)
    fr.paste(L, ((W - ls) // 2, 470 + (300 - ls) // 2), L)
    caption(d, "Kavis Study", 860, 96, CARD, "Poppins-Bold")
    caption(d, "Always Improve More", 1000, 46, AMBER, "Poppins-Medium")
    caption(d, "3 gün ücretsiz · kart gerekmez", 1220, 50, BORDO, "Poppins-SemiBold", box=CARD)
    caption(d, "iPhone: App Store", 1400, 46, CARD, "Poppins-Medium")
    caption(d, "Web ve Android: kavis.study", 1475, 46, CARD, "Poppins-Medium")
    return fr

for sec, fn in [(3.5, s1), (3.5, s2), (6, s3), (4.5, s4), (4, s5)]: scene(sec, fn)

cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", f"{SCR}/w1_silent.mp4"]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for fn, t, s in frames: p.stdin.write(fn(t, s).tobytes())
p.stdin.close(); p.wait()
fn = dict(s1=s1, s3=s3, s4=s4, s5=s5)
for k, (f_, t) in {"s1": (s1, .5), "s3": (s3, .5), "s4": (s4, .5), "s5": (s5, 1)}.items(): f_(t, 0).save(f"{SCR}/prev_{k}.png")
print("frames", len(frames), len(frames) / FPS, "s")
