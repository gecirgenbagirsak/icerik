"""Paylaşım öncesi görsel kalite kontrolü.

    py motor/kontrol.py medya/<klasör>  [çıkış.jpg]

Tek bir kontrol görseli üretir (varsayılan: geçici klasörde kontrol_<klasör>.jpg, GitHub'a gitmez):
  - reel.mp4 ve karusel_video.mp4'ten eşit aralıklı kareler; üzerlerinde KIRMIZI taralı alanlar
    Instagram/YouTube arayüzünün kapattığı bölgelerdir (üst, alt, sağ ikonlar).
  - karusel slaytları; kapakta profil ızgarasının (3:4) kestiği kenarlar kırmızı.
Kontrol: yazı kırmızı alana girmiş mi, taşmış/kesilmiş mi, yüz/konu kadrajda mı, kanca okunuyor mu.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from uret import FONT_B, GUVENLI_ALT, GUVENLI_SAG, GUVENLI_UST, sure  # noqa: E402

KIRMIZI = (230, 40, 40, 90)


def guvenli_alan(img):
    """1080x1920 kareye arayüzün kapattığı bölgeleri çiz."""
    img = img.convert("RGBA").resize((1080, 1920))
    k = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    d.rectangle([0, 0, 1080, GUVENLI_UST], fill=KIRMIZI)
    d.rectangle([0, GUVENLI_ALT, 1080, 1920], fill=KIRMIZI)
    d.rectangle([GUVENLI_SAG, 950, 1080, GUVENLI_ALT], fill=KIRMIZI)
    img.alpha_composite(k)
    return img.convert("RGB")


def izgara_kenari(img):
    """4:5 karusel kapağında profil ızgarasının (3:4) kestiği kenarları göster."""
    img = img.convert("RGBA")
    k = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    kes = int(img.width - img.height * 3 / 4) // 2
    if kes > 0:
        d.rectangle([0, 0, kes, img.height], fill=KIRMIZI)
        d.rectangle([img.width - kes, 0, img.width, img.height], fill=KIRMIZI)
    img.alpha_composite(k)
    return img.convert("RGB")


def kareler(video, adet, tmp):
    toplam = sure(video)
    sonuc = []
    for i in range(adet):
        t = 0.6 + (toplam - 1.2) * i / max(adet - 1, 1)
        p = Path(tmp) / f"{video.stem}_{i}.jpg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(video),
                        "-frames:v", "1", "-q:v", "3", str(p)], check=True)
        sonuc.append((Image.open(p).copy(), f"{video.stem} {t:.1f}s"))
    return sonuc


def pano(parcalar, cikis, gen=270):
    """Görselleri etiketleriyle tek satır satır panoya diz."""
    yuk = max(int(im.height * gen / im.width) for im, _ in parcalar) + 34
    cols = 6
    rows = (len(parcalar) + cols - 1) // cols
    p = Image.new("RGB", (cols * gen, rows * yuk), (25, 25, 25))
    d = ImageDraw.Draw(p)
    f = ImageFont.truetype(FONT_B, 18)
    for i, (im, etiket) in enumerate(parcalar):
        x, y = (i % cols) * gen, (i // cols) * yuk
        k = im.resize((gen, int(im.height * gen / im.width)))
        p.paste(k, (x, y))
        d.text((x + 4, y + k.height + 6), etiket, font=f, fill=(255, 210, 90))
    p.save(cikis, quality=88)


def main():
    klasor = Path(sys.argv[1]).resolve()
    cikis = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(tempfile.gettempdir()) / f"kontrol_{klasor.name}.jpg"
    parcalar = []
    with tempfile.TemporaryDirectory() as tmp:
        for ad, adet in (("reel.mp4", 12), ("karusel_video.mp4", 6)):
            v = klasor / ad
            if v.exists():
                parcalar += [(guvenli_alan(im), e) for im, e in kareler(v, adet, tmp)]
        for i, s in enumerate(sorted(klasor.glob("karusel_*.jpg"))):
            im = Image.open(s)
            parcalar.append((izgara_kenari(im) if i == 0 else im.convert("RGB"), s.stem))
    if not parcalar:
        raise SystemExit("Kontrol edilecek reel/karusel bulunamadı")
    pano(parcalar, cikis)
    print(f"kontrol görseli -> {cikis}")


if __name__ == "__main__":
    main()
