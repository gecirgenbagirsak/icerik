"""Ali IŞIK Zoom canlı yayın kaydı için özel YouTube kapağı (1920x1080)."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

FONT = "/home/user/icerik/motor/fonts/"
kesik_yol, hedef = sys.argv[1], sys.argv[2]
W, H = 1920, 1080
LACIVERT, LACIVERT2 = (6, 14, 34), (12, 36, 80)
TURKUAZ, ALTIN, KOYU = (0, 168, 150), (255, 196, 0), (10, 18, 40)
KIRMIZI = (232, 36, 52)


def f(ad, b):
    return ImageFont.truetype(FONT + ad, b)


def saydam(img, kutu, renk, r, cizgi=None):
    kat = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(kat).rounded_rectangle(kutu, radius=r, fill=renk, outline=cizgi, width=2 if cizgi else 0)
    img.alpha_composite(kat)


def radyal(merkez, r, renk, guc):
    yy, xx = np.mgrid[0:H, 0:W]
    m = np.clip(1 - np.hypot(xx - merkez[0], yy - merkez[1]) / r, 0, 1) ** 2 * guc
    return Image.new("RGB", (W, H), renk), Image.fromarray((m * 255).astype("uint8"))


# --- zemin
t = np.clip(0.6 * np.linspace(0, 1, W)[None, :] + 0.4 * np.linspace(0, 1, H)[:, None], 0, 1)[..., None]
img = Image.fromarray((np.array(LACIVERT) * (1 - t) + np.array(LACIVERT2) * t).astype("uint8"))
for mrk, r, renk, g in (((1400, 420), 820, TURKUAZ, 0.62), ((1420, 300), 420, (90, 200, 255), 0.25),
                         ((120, 1080), 760, ALTIN, 0.10)):
    k, m = radyal(mrk, r, renk, g)
    img = Image.composite(k, img, m)
d = ImageDraw.Draw(img, "RGBA")
for x in range(-H, W, 56):                               # ince çapraz desen
    d.line([(x, H), (x + H, 0)], fill=(255, 255, 255, 6), width=1)
# kişinin arkasında halka (marka vurgusu)
for r_, a in ((400, 90), (404, 40)):
    d.ellipse((1400 - r_, 560 - r_, 1400 + r_, 560 + r_), outline=ALTIN + (a,), width=6)
d.ellipse((1400 - 520, 560 - 520, 1400 + 520, 560 + 520), outline=(255, 255, 255, 18), width=2)

# --- kişi (dekupe) : büyüt, renk düzelt, ışık kenarı
kisi = Image.open(kesik_yol).convert("RGBA")
bb = kisi.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
kisi = kisi.crop(bb)
olcek = min(900 / kisi.height, 1020 / kisi.width)
kisi = kisi.resize((int(kisi.width * olcek), int(kisi.height * olcek)), Image.LANCZOS)
rgb, a = kisi.convert("RGB"), kisi.getchannel("A")
rgb = ImageEnhance.Contrast(rgb).enhance(1.10)
rgb = ImageEnhance.Color(rgb).enhance(0.92)            # mor ışık yansımasını yumuşat
arr = np.asarray(rgb, np.float32)
arr[..., 0] *= 1.04; arr[..., 2] *= 0.95                # sıcak ten
rgb = Image.fromarray(arr.clip(0, 255).astype("uint8")).filter(ImageFilter.UnsharpMask(2.5, 120, 2))
kisi = Image.merge("RGBA", (*rgb.split(), a))
kx = 1400 - kisi.width // 2
ky = H - kisi.height + 10
# gölge + altın kenar ışığı
golge = Image.new("RGBA", (W, H), (0, 0, 0, 0))
golge.paste(Image.new("RGBA", kisi.size, (0, 0, 0, 170)), (kx - 18, ky + 10), a)
img = img.convert("RGBA")
img.alpha_composite(golge.filter(ImageFilter.GaussianBlur(22)))
kenar = Image.new("RGBA", (W, H), (0, 0, 0, 0))
kenar.paste(Image.new("RGBA", kisi.size, (120, 230, 255, 120)), (kx, ky), a.filter(ImageFilter.MaxFilter(7)))
img.alpha_composite(kenar.filter(ImageFilter.GaussianBlur(14)))
img.alpha_composite(kisi, (kx, ky))
# alt kısımda kişiyi zemine bağlayan koyu geçiş
alt = np.zeros((H, W), np.float32)
alt += np.clip((np.arange(H) - 880) / 200, 0, 1)[:, None] * 0.75
img.alpha_composite(Image.fromarray(np.dstack([np.full((H, W, 3), LACIVERT, np.float32),
                                               alt * 255]).astype("uint8"), "RGBA"))
d = ImageDraw.Draw(img, "RGBA")

X = 92
# --- canlı yayın rozeti
rf = f("Poppins-Black.ttf", 34)
metin = "CANLI YAYIN KAYDI"
rw = d.textlength(metin, font=rf) + 104
d.rounded_rectangle((X, 72, X + rw, 136), radius=32, fill=KIRMIZI)
d.ellipse((X + 26, 92, X + 50, 116), fill=(255, 255, 255))
d.ellipse((X + 20, 86, X + 56, 122), outline=(255, 255, 255, 120), width=3)
d.text((X + 70, 104), metin, font=rf, fill=(255, 255, 255), anchor="lm")
zf = f("Poppins-SemiBold.ttf", 30)
d.text((X + rw + 26, 104), "ZOOM EĞİTİMİ", font=zf, fill=(255, 255, 255, 200), anchor="lm")

# --- başlık
b1 = f("Poppins-Black.ttf", 112)
d.text((X + 5, 196), "MAĞAZANI", font=b1, fill=(0, 0, 0, 150))
d.text((X, 190), "MAĞAZANI", font=b1, fill=(255, 255, 255))
d.text((X + 5, 316), "AÇTIN.", font=b1, fill=(0, 0, 0, 150))
d.text((X, 310), "AÇTIN.", font=b1, fill=(255, 255, 255))
b2 = f("Poppins-Black.ttf", 92)
for i, s in enumerate(("ŞİMDİ NE", "YAPMALISIN?")):
    y = 456 + i * 112
    w = d.textlength(s, font=b2)
    d.rounded_rectangle((X - 16, y + 8, X + w + 18, y + 108), radius=16, fill=ALTIN)
    d.text((X, y - 2), s, font=b2, fill=KOYU)

# --- alt bilgi çipi
cf = f("Poppins-SemiBold.ttf", 34)
cy = 712
cw = d.textlength("İlk 90 günün adım adım yol haritası", font=cf)
saydam(img, (X, cy, X + cw + 110, cy + 66), (255, 255, 255, 26), 33, (255, 255, 255, 70))
d = ImageDraw.Draw(img, "RGBA")
d.ellipse((X + 26, cy + 21, X + 50, cy + 45), fill=TURKUAZ)
d.text((X + 70, cy + 33), "İlk 90 günün adım adım yol haritası", font=cf, fill=(255, 255, 255), anchor="lm")

# --- CTA
by, bh = 852, 116
btn = f("Poppins-Black.ttf", 48)
bw = int(d.textlength("ŞİMDİ İZLE", font=btn)) + 176
gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(gl).rounded_rectangle((X + 6, by + 16, X + bw + 6, by + bh + 16), radius=bh // 2, fill=(0, 0, 0, 150))
img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(16)))
d = ImageDraw.Draw(img, "RGBA")
d.rounded_rectangle((X, by, X + bw, by + bh), radius=bh // 2, fill=ALTIN)
d.ellipse((X + 16, by + 16, X + bh - 16, by + bh - 16), fill=KOYU)
ox, oy = X + bh // 2, by + bh // 2
d.polygon([(ox - 12, oy - 19), (ox - 12, oy + 19), (ox + 20, oy)], fill=ALTIN)
d.text((X + bh + 8, oy), "ŞİMDİ İZLE", font=btn, fill=KOYU, anchor="lm")
gx = X + bw + 40
d.text((gx, by + 22), "80+ DAKİKA", font=f("Poppins-Black.ttf", 36), fill=(255, 255, 255))
d.text((gx, by + 66), "ücretsiz canlı eğitim", font=f("Poppins-SemiBold.ttf", 28), fill=(255, 255, 255, 190))

# --- isim plakası (sağ alt köşe YouTube süresine bırakıldı)
nx, ny = 1480, 770
nf = f("Poppins-Black.ttf", 46)
nw = d.textlength("ALİ IŞIK", font=nf)
saydam(img, (nx, ny, nx + nw + 64, ny + 112), (6, 14, 34, 230), 18, ALTIN + (255,))
d = ImageDraw.Draw(img, "RGBA")
d.rectangle((nx, ny + 22, nx + 8, ny + 90), fill=ALTIN)
d.text((nx + 34, ny + 12), "ALİ IŞIK", font=nf, fill=(255, 255, 255))
d.text((nx + 36, ny + 68), "Canlı Eğitim", font=f("Poppins-SemiBold.ttf", 26), fill=ALTIN)

# --- marka (sağ üst)
mf = f("Poppins-Black.ttf", 30)
mt = "GİDERSİZ E-TİCARET"
mw = d.textlength(mt, font=mf) + 28
d.rounded_rectangle((W - mw - 150, 72, W - 72, 136), radius=32, fill=(255, 255, 255))
d.rounded_rectangle((W - mw - 128, 82, W - mw - 84, 126), radius=12, fill=ALTIN)
d.polygon([(W - mw - 114, 93), (W - mw - 114, 115), (W - mw - 96, 104)], fill=KOYU)
d.text((W - mw - 72, 104), mt, font=mf, fill=KOYU, anchor="lm")

# --- gren + vinyet
son = np.asarray(img.convert("RGB"), np.float32)
son += np.random.default_rng(7).normal(0, 4, (H, W, 1))
vy = (np.linspace(-1, 1, H)[:, None] ** 2) * 0.5 + (np.linspace(-1, 1, W)[None, :] ** 2) * 0.35
son *= (1 - np.clip(vy - 0.25, 0, 1) * 0.35)[..., None]
Image.fromarray(son.clip(0, 255).astype("uint8")).save(hedef, "JPEG", quality=93, optimize=True,
                                                         progressive=True, subsampling=0)
print("kaydedildi", hedef)
