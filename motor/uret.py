"""İçerik motoru v3: gerçek fotoğraf/video (Magnific, yoksa Pixabay) + yazı + Türkçe seslendirme
(ElevenLabs, kredi yoksa ücretsiz edge-tts). Ücretli servisler bitince ücretsiz düzen kendiliğinden devam eder.

Kullanım:  py uret.py <icerik-klasoru>      (klasörde icerik.json olmalı)
Hiçbir ChatPlace / Virale kredisi kullanmaz.

icerik.json:
  karusel.slides[]: tip (kapak|madde|cta), baslik, metin/alt, no, foto (Pixabay foto ID),
                    odak (0-1, kırpmada dikey odak; varsayılan 0.35), buton, not
  reel.sahneler[]:  ses (seslendirme + altyazı), video (Pixabay video ID ya da ID listesi),
                    baslik (opsiyonel üst başlık)
"""
import asyncio
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import medya  # noqa: E402

_F = Path(__file__).resolve().parent / "fonts"  # Poppins (OFL lisans) — Windows ve Linux'ta aynı görünüm
FONT_B = str(_F / "Poppins-SemiBold.ttf")
FONT_BL = str(_F / "Poppins-Black.ttf")
FONT_R = str(_F / "Poppins-Regular.ttf")

KOYU_YESIL = (14, 34, 28)
TURUNCU = (240, 158, 50)
BEYAZ = (255, 255, 255)
ACIK = (225, 236, 228)
SES = "tr-TR-EmelNeural"  # alternatif: tr-TR-AhmetNeural (ücretsiz Edge sesi, yedek)

# ElevenLabs (ücretli üyelik varken). Anahtar: ELEVENLABS_API_KEY ya da Chatplace kökünde elevenlabs-anahtar.txt.
# Kredi bir videonun tamamına yetmiyorsa o video baştan sona Edge ile üretilir (sesler karışmaz).
EL_SES = os.environ.get("ELEVENLABS_VOICE_ID") or "fg8pljYEn5ahwjyOQaro"  # ElevenLabs ses kimliği: Mustafa Silici - Voice Actor (Türkçe, erkek; kullanıcı seçti 2026-12-04)
EL_MODEL = os.environ.get("ELEVENLABS_MODEL") or "eleven_v4"  # Eleven v4: 1 karakter = 1 kredi (kullanıcı seçti 2026-12-04)
EL_ANAHTAR_DOSYASI = Path(__file__).resolve().parent.parent.parent / "elevenlabs-anahtar.txt"


# Güvenli alan (1080x1920 dikey video): Instagram/YouTube arayüzü üstte ~200 px, altta ~480 px ve
# sağ kenarda (beğen/yorum ikonları) ~140 px'i kapatır. Yazılar bu bölgelere girmez.
GUVENLI_UST, GUVENLI_ALT, GUVENLI_SAG = 200, 1440, 940
REEL_SURE = (30, 45)  # KURALLAR.md: reels toplam süresi (sn)
KONUSMA_HIZI = 14.3   # karakter/sn; 25-30.12.2026 reels'lerinden ölçüldü (14,0-14,6)
KANCA_MAX = 50  # kapak / ilk sahne kancası en fazla bu kadar karakter


class MetinTasti(ValueError):
    """Metin, yazı küçültülse bile ayrılan alana sığmıyor: metni kısalt."""


def font(path, size):
    return ImageFont.truetype(path, size)


def sigdir(draw, text, path, size, max_w, max_satir, min_size=None):
    """Metni en fazla max_satir satıra sığana kadar yazıyı küçült. (font, satırlar, oran) döner."""
    min_size = min_size or int(size * 0.72)
    boyut = size
    while True:
        f = font(path, boyut)
        lines = sar(draw, text, f, max_w)
        if len(lines) <= max_satir:
            return f, lines, boyut / size
        if boyut <= min_size:
            raise MetinTasti(f"Metin {max_satir} satıra sığmıyor, kısalt: {text[:60]}")
        boyut = max(min_size, int(boyut * 0.92))


def sar(draw, text, fnt, max_w):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(), ""
        for w in words:
            test = (cur + " " + w).strip()
            if draw.textlength(test, font=fnt) <= max_w:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def yaz(draw, xy, lines, fnt, fill, lh, align="left", max_w=0, stroke=0):
    x, y = xy
    for line in lines:
        lx = x + (max_w - draw.textlength(line, font=fnt)) / 2 if align == "center" else x
        draw.text((lx, y), line, font=fnt, fill=fill,
                  stroke_width=stroke, stroke_fill=(0, 0, 0) if stroke else None)
        y += lh
    return y


def kapla(img, W, H, odak=0.35):
    """Görseli W×H alanı dolduracak şekilde ölçekle ve kırp (odak: dikey kırpma noktası)."""
    s = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = (img.width - W) // 2
    y = int((img.height - H) * odak)
    return img.crop((x, y, x + W, y + H))


def gradyan(W, H, bas=0.38, renk=KOYU_YESIL, max_alpha=238):
    """Alt kısımda koyulaşan geçiş katmanı (yazı okunurluğu için)."""
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    y0 = int(H * bas)
    for y in range(y0, H):
        t = (y - y0) / (H - y0)
        a = int(max_alpha * min(1, t * 1.35) ** 1.3)
        d.line([(0, y), (W, y)], fill=(*renk, a))
    return g


def ust_golge(W, h=220):
    g = Image.new("RGBA", (W, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for y in range(h):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(120 * (1 - y / h))))
    return g


# ---------------------------------------------------------------- KARUSEL
def karusel(spec, out: Path, handle, pill=True, onek="karusel"):
    W, H, M = 1080, 1350, 80
    slides = spec["slides"]
    n = len(slides)
    for i, s in enumerate(slides, 1):
        kind = s.get("tip", "madde")
        foto = Image.open(medya.indir_foto(s["foto"])).convert("RGB")
        img = kapla(foto, W, H, s.get("odak", 0.35)).convert("RGBA")
        bas = 0.30 if kind in ("kapak", "cta") else 0.40
        img.alpha_composite(gradyan(W, H, bas))
        img.alpha_composite(ust_golge(W), (0, 0))
        d = ImageDraw.Draw(img)
        tw = W - 2 * M

        # Metin bloğunu alttan yukarı yerleştir; sığmazsa yazıyı adım adım küçült (taşma yok)
        alt_bosluk = 150 if (kind == "cta" and s.get("buton")) or kind == "kapak" else 120
        ust_sinir = 110 + (176 if s.get("no") else 50 if kind != "kapak" else 0)  # hesap adı + numara/çizgi
        for k in (1.0, 0.93, 0.86, 0.80, 0.74):
            parcalar = []  # (lines, font, renk, satır_yük, önce_boşluk)
            if kind == "kapak":
                fb = font(FONT_BL, int(104 * k))
                parcalar.append((sar(d, s["baslik"], fb, tw), fb, BEYAZ, int(112 * k), 0))
                if s.get("alt"):
                    fa = font(FONT_R, int(44 * max(k, 0.86)))
                    parcalar.append((sar(d, s["alt"], fa, tw), fa, ACIK, int(58 * max(k, 0.86)), 34))
            else:
                fb = font(FONT_BL, int((84 if kind != "cta" else 92) * k))
                parcalar.append((sar(d, s["baslik"], fb, tw), fb, BEYAZ, int(94 * k), 0))
                if s.get("metin"):
                    fm = font(FONT_R, int(42 * max(k, 0.86)))
                    parcalar.append((sar(d, s["metin"], fm, tw), fm, ACIK, int(58 * max(k, 0.86)), 30))
            toplam = sum(len(l) * lh + b for l, _, _, lh, b in parcalar)
            y = H - alt_bosluk - toplam - 20
            if y >= ust_sinir:
                break
        else:
            raise MetinTasti(f"Slayt {i} metni sığmıyor, başlığı/metni kısalt: {s['baslik'][:50]}")

        if s.get("no"):
            r = 58
            d.ellipse([M, y - 2 * r - 30, M + 2 * r, y - 30], fill=TURUNCU)
            nf = font(FONT_BL, 66)
            nt = str(s["no"])
            d.text((M + r - d.textlength(nt, font=nf) / 2, y - 2 * r - 30 + 14), nt, font=nf, fill=KOYU_YESIL)
        elif kind != "kapak":
            d.rectangle([M, y - 40, M + 110, y - 30], fill=TURUNCU)

        for lines, f, renk, lh, bosluk in parcalar:
            y += bosluk
            y = yaz(d, (M, y), lines, f, renk, lh)

        ff = font(FONT_B, 30)
        if kind == "kapak" and pill:
            pill = "Kaydırarak oku"
            tw_ = d.textlength(pill, font=ff)
            pw = tw_ + 100
            d.rounded_rectangle([M, H - 120, M + pw, H - 60], 30, fill=TURUNCU)
            d.text((M + 28, H - 113), pill, font=ff, fill=KOYU_YESIL)
            ax, ay = M + 28 + tw_ + 18, H - 90  # ok işareti çizimle (fontta → yok)
            d.line([(ax, ay), (ax + 26, ay)], fill=KOYU_YESIL, width=4)
            d.polygon([(ax + 32, ay), (ax + 20, ay - 9), (ax + 20, ay + 9)], fill=KOYU_YESIL)
        if kind == "cta" and s.get("buton"):
            # sade, çerçeveli kapanış satırı (dolu "buton" yerine)
            bf = font(FONT_B, 36)
            bw = d.textlength(s["buton"], font=bf) + 70
            d.rounded_rectangle([M, H - 140, M + bw, H - 66], 37, outline=TURUNCU, width=3)
            d.text((M + 35, H - 125), s["buton"], font=bf, fill=BEYAZ)

        # üst bilgi: sadece hesap adı (sayfa numarası yok; madde numaralarıyla karışıyordu)
        d.text((M, 46), "@" + handle, font=ff, fill=BEYAZ)
        if s.get("not"):
            nf2 = font(FONT_R, 24)
            d.text((W - M - d.textlength(s["not"], font=nf2), H - 44), s["not"], font=nf2, fill=ACIK)

        img.convert("RGB").save(out / f"{onek}_{i:02d}.jpg", quality=92)
    return n


# ---------------------------------------------------------------- REELS
def _bulut_ssl():
    """Bulut oturumunda giden HTTPS bir proxy'den geçer; proxy'nin CA sertifikasına güven."""
    import ssl
    import edge_tts.communicate as ec
    ca = "/root/.ccr/ca-bundle.crt"
    if os.path.exists(ca):
        ec._SSL_CTX = ssl.create_default_context(cafile=ca)
    return os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")


class SesHatasi(RuntimeError):
    """ElevenLabs bu video için kullanılamadı; video Edge ile baştan üretilir."""


_EL = {"kalan": None, "sorgulandi": False}


def el_anahtar():
    if os.environ.get("ELEVENLABS_API_KEY"):
        return os.environ["ELEVENLABS_API_KEY"].strip()
    if EL_ANAHTAR_DOSYASI.exists():
        return EL_ANAHTAR_DOSYASI.read_text(encoding="utf-8-sig").strip() or None
    return None


def _el_istek(yol, govde=None):
    import urllib.request
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1" + yol, method="POST" if govde else "GET",
        data=json.dumps(govde).encode() if govde else None,
        headers={"xi-api-key": el_anahtar(), "Content-Type": "application/json", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read())


def el_kalan():
    """Kalan ElevenLabs kredisi; öğrenilemezse None."""
    if not _EL["sorgulandi"]:
        _EL["sorgulandi"] = True
        try:
            a = _el_istek("/user/subscription")
            _EL["kalan"] = int(a["character_limit"]) - int(a["character_count"])
        except Exception as e:
            print(f"  [ses] ElevenLabs kredi bilgisi alınamadı: {e}")
    return _EL["kalan"]


def ses_motoru(metinler):
    """Bu videonun tüm metinleri için tek motor seç: 'eleven' ya da 'edge'."""
    if not el_anahtar():
        return "edge"
    gerek = sum(len(m) for m in metinler) + 50
    kalan = el_kalan()
    if kalan is not None and kalan < gerek:
        print(f"  [ses] ElevenLabs kredisi yetmiyor ({kalan} < {gerek}), Edge sesi kullanılıyor")
        return "edge"
    print(f"  [ses] ElevenLabs ({gerek} karakter, kalan {kalan})")
    return "eleven"


def el_tts(text, mp3):
    import base64
    try:
        d = _el_istek(f"/text-to-speech/{EL_SES}/with-timestamps?output_format=mp3_44100_128", {
            "text": text, "model_id": EL_MODEL,
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "speed": 1.05}})
    except Exception as e:
        _EL["kalan"] = 0  # bu çalışmada bir daha deneme
        raise SesHatasi(f"ElevenLabs: {e}") from e
    Path(mp3).write_bytes(base64.b64decode(d["audio_base64"]))
    al = d.get("normalized_alignment") or d["alignment"]
    words, cur, bas, bit = [], "", 0.0, 0.0
    for ch, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace():
            if cur:
                words.append((bas, bit, cur))
            cur = ""
            continue
        if not cur:
            bas = a
        cur += ch
        bit = b
    if cur:
        words.append((bas, bit, cur))
    # Edge gibi: noktalama altyazıda görünmesin (soru/ünlem kalsın)
    words = [(a, b, w.strip("\"'“”‘’.,;:…—–-")) for a, b, w in words]
    words = [x for x in words if x[2]]
    if _EL["kalan"] is not None:
        _EL["kalan"] -= len(text)
    if not words:
        raise SesHatasi("ElevenLabs zamanlama bilgisi boş")
    return words


async def tts(text, mp3, motor="edge"):
    """Seslendirme + kelime zamanlamaları (altyazı için)."""
    if motor == "eleven":
        return el_tts(text, mp3)
    import edge_tts
    proxy = _bulut_ssl()
    for deneme in range(4):
        try:
            words = []
            c = edge_tts.Communicate(text, SES, rate="+6%", boundary="WordBoundary", proxy=proxy)
            with open(mp3, "wb") as f:
                async for m in c.stream():
                    if m["type"] == "audio":
                        f.write(m["data"])
                    elif m["type"] == "WordBoundary":
                        words.append((m["offset"] / 1e7, (m["offset"] + m["duration"]) / 1e7, m["text"]))
            if words:
                return words
        except edge_tts.exceptions.NoAudioReceived:
            pass
        await asyncio.sleep(2 + deneme * 3)
    raise RuntimeError(f"Seslendirme alınamadı: {text[:40]}")


def sure(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                        str(path)], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def altyazi_gruplari(words, toplam, max_kelime=3, max_harf=20):
    """Kelimeleri 2-3'lük gruplara böl; her grup bir sonrakinin başına kadar ekranda kalır."""
    gruplar, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_kelime or len(" ".join(x[2] for x in cur + [w])) > max_harf):
            gruplar.append(cur)
            cur = []
        cur.append(w)
        if w[2].endswith((".", ",", "?", "!", ":")):
            gruplar.append(cur)
            cur = []
    if cur:
        gruplar.append(cur)
    sonuc = []
    for i, g in enumerate(gruplar):
        bas = g[0][0]
        bit = gruplar[i + 1][0][0] if i + 1 < len(gruplar) else toplam
        sonuc.append((bas, bit, " ".join(x[2] for x in g)))
    return sonuc


def altyazi_png(text, path, W=1080, H=1920):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(FONT_BL, 86)
    tr_buyuk = text.replace("i", "İ").replace("ı", "I").upper()  # Türkçe büyük harf
    kenar = W - GUVENLI_SAG  # sağdaki ikon alanı kadar soldan da boşluk: yazı ortalı kalır
    f, lines, k = sigdir(d, tr_buyuk, FONT_BL, 86, W - 2 * kenar, 2, 64)
    lh = int(100 * k)
    y = 1180 - len(lines) * lh / 2
    yaz(d, (kenar, y), lines, f, BEYAZ, lh, align="center", max_w=W - 2 * kenar, stroke=7)
    img.save(path)


def sahne_katmani(path, handle, baslik=None, kapanis=None, W=1080, H=1920):
    """Her sahnede sabit duran katman: alt gölge, hesap adı, opsiyonel üst başlık / kapanış kartı."""
    img = gradyan(W, H, 0.40 if kapanis else 0.45, (0, 0, 0), 200 if kapanis else 170)
    img.alpha_composite(ust_golge(W, 420), (0, 0))
    d = ImageDraw.Draw(img)
    hf = font(FONT_B, 38)
    d.text(((W - d.textlength("@" + handle, font=hf)) / 2, GUVENLI_ALT - 60), "@" + handle, font=hf, fill=BEYAZ)
    if kapanis:
        # Sade kapanış: küçük üst satır + ana mesaj, ince turuncu çizgi
        uf = font(FONT_R, 46)
        af, ana, k = sigdir(d, kapanis["ana"], FONT_BL, 68, W - 280, 3)
        y = 1250 - len(ana) * 80
        d.rectangle([(W - 90) / 2, y - 60, (W + 90) / 2, y - 52], fill=TURUNCU)
        ust = kapanis.get("ust", "")
        if ust:
            d.text(((W - d.textlength(ust, font=uf)) / 2, y), ust, font=uf, fill=ACIK)
            y += 72
        yaz(d, (140, y), ana, af, BEYAZ, 80, align="center", max_w=W - 280)
    if baslik:
        bf, lines, k = sigdir(d, baslik, FONT_BL, 70, W - 200, 3)
        lh = int(84 * k)
        bh = len(lines) * lh + 50
        d.rounded_rectangle([70, GUVENLI_UST + 50, W - 70, GUVENLI_UST + 50 + bh], 36, fill=(*TURUNCU, 255))
        yaz(d, (100, GUVENLI_UST + 70), lines, bf, KOYU_YESIL, lh, align="center", max_w=W - 200)
    img.save(path)


def reel(spec, out: Path, handle):
    motor = ses_motoru([s["ses"] for s in spec["sahneler"]])
    try:
        return _reel(spec, out, handle, motor)
    except SesHatasi as e:
        print(f"  [ses] {e} -> reels Edge sesiyle baştan üretiliyor")
        return _reel(spec, out, handle, "edge")


def _reel(spec, out: Path, handle, motor):
    tmp = out / "_tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(exist_ok=True)  # Drive kilidi yüzünden silinemediyse de devam et
    parcalar = []
    for i, s in enumerate(spec["sahneler"], 1):
        mp3 = tmp / f"s{i}.mp3"
        words = asyncio.run(tts(s["ses"], mp3, motor))
        dur = sure(mp3) + 0.25
        klipler = s["video"] if isinstance(s["video"], list) else [s["video"]]
        dosyalar = [medya.indir_video(v) for v in klipler]
        katman = tmp / f"s{i}_katman.png"
        sahne_katmani(katman, handle, s.get("baslik"), s.get("kapanis"))
        # kapanış sahnesinde altyazı yok (kart zaten mesajı veriyor)
        grup = [] if s.get("kapanis") else altyazi_gruplari(words, dur)
        ay_png = []
        for j, (a, b, t) in enumerate(grup):
            p = tmp / f"s{i}_ay{j}.png"
            altyazi_png(t, p)
            ay_png.append((p, a, b))

        args = ["ffmpeg", "-y", "-loglevel", "error"]
        for f in dosyalar:
            args += ["-stream_loop", "-1", "-ss", "0.5", "-i", str(f)]
        args += ["-i", str(mp3), "-i", str(katman)]
        for p, _, _ in ay_png:
            args += ["-i", str(p)]
        nk = len(dosyalar)
        parca = dur / nk
        odak = s.get("x", 0.5)  # yatay kırpma noktası (0 = sol, 1 = sağ)
        odaklar = odak if isinstance(odak, list) else [odak] * nk
        fc = []
        for k in range(nk):
            fc.append(f"[{k}:v]trim=0:{parca:.3f},setpts=PTS-STARTPTS,"
                      f"scale=1080:1920:force_original_aspect_ratio=increase,"
                      f"crop=1080:1920:(iw-1080)*{odaklar[k]}:0,setsar=1,fps=30,"
                      f"eq=saturation=1.08:contrast=1.04[k{k}]")
        fc.append("".join(f"[k{k}]" for k in range(nk)) + f"concat=n={nk}:v=1:a=0[v0]")
        fc.append(f"[v0][{nk + 1}:v]overlay=0:0[v1]")
        son = "v1"
        for j, (_, a, b) in enumerate(ay_png):
            yeni = f"v{j + 2}"
            fc.append(f"[{son}][{nk + 2 + j}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[{yeni}]")
            son = yeni
        mp4 = tmp / f"s{i}.mp4"
        args += ["-filter_complex", ";".join(fc), "-map", f"[{son}]", "-map", f"{nk}:a",
                 "-af", "apad", "-t", f"{dur:.3f}",
                 # ChatPlace video sınırı 20 MB -> bit hızını sınırla (~60 sn'ye kadar sığar)
                 "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "2500k",
                 "-bufsize", "5000k", "-pix_fmt", "yuv420p", "-r", "30",
                 "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2", str(mp4)]
        subprocess.run(args, check=True)
        parcalar.append(mp4)
        print(f"  sahne {i}: {dur:.1f} sn")

    liste = tmp / "liste.txt"
    liste.write_text("".join(f"file '{p.name}'\n" for p in parcalar), encoding="utf-8")
    final = out / "reel.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(liste),
                    "-c", "copy", "-movflags", "+faststart", str(final)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.2", "-i", str(final), "-frames:v", "1",
                    "-q:v", "2", str(out / "reel_kapak.jpg")], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    return final


CTA_SES = "Detaylı bilgi almak istersen DM üzerinden bize ulaşabilirsin."


def slayt_sesi(s):
    """Slaytın seslendirme metni: varsa 'ses' alanı, yoksa başlık + metin."""
    if s.get("ses"):
        return s["ses"]
    if s.get("tip") == "cta":
        return f"{s['baslik']} {CTA_SES}"
    parca = [s["baslik"].replace("\n", " ").rstrip(".?!:") + "."]
    ek = s.get("metin") or s.get("alt")
    if ek:
        parca.append(ek.replace("·", ",").replace("\n", " "))
    return " ".join(parca)


def karusel_video(spec, out: Path):
    motor = ses_motoru([slayt_sesi(s) for s in spec["slides"]])
    try:
        return _karusel_video(spec, out, motor)
    except SesHatasi as e:
        print(f"  [ses] {e} -> karusel videosu Edge sesiyle baştan üretiliyor")
        return _karusel_video(spec, out, "edge")


def _karusel_video(spec, out: Path, motor):
    """Karusel slaytlarından YouTube Shorts videosu: 9:16, bulanık arka plan, seslendirme, hafif yakınlaşma."""
    tmp = out / "_tmpk"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(exist_ok=True)  # Drive kilidi yüzünden silinemediyse de devam et
    slaytlar = sorted(out.glob("karusel_*.jpg"))
    handle = (json.loads((out / "icerik.json").read_text(encoding="utf-8")).get("hesap", "gecirgenbagirsak"))
    if spec["slides"] and spec["slides"][0].get("tip") == "kapak":
        karusel({"slides": spec["slides"][:1]}, tmp, handle, pill=False, onek="kapak")
        slaytlar[0] = tmp / "kapak_01.jpg"
    parcalar = []
    for i, (s, jpg) in enumerate(zip(spec["slides"], slaytlar), 1):
        mp3 = tmp / f"k{i}.mp3"
        asyncio.run(tts(slayt_sesi(s), mp3, motor))
        dur = max(sure(mp3) + 0.5, 3.0)
        kare = int(dur * 30)
        mp4 = tmp / f"k{i}.mp4"
        fc = (f"[0:v]split[a][b];"
              f"[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,"
              f"eq=brightness=-0.12[bg];"
              f"[b]scale=1080:-2,zoompan=z='min(zoom+0.0004,1.05)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
              f"d={kare}:s=1080x1350:fps=30,scale=928:1160:flags=lanczos[fg];"
              f"[bg][fg]overlay=76:{GUVENLI_UST},fade=in:0:8,format=yuv420p[v]")
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(jpg), "-i", str(mp3),
            "-filter_complex", fc, "-map", "[v]", "-map", "1:a", "-af", "apad", "-t", f"{dur:.3f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "2500k", "-bufsize", "5000k",
            "-r", "30", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2", str(mp4)], check=True)
        parcalar.append(mp4)
    liste = tmp / "liste.txt"
    liste.write_text("".join(f"file '{p.name}'\n" for p in parcalar), encoding="utf-8")
    final = out / "karusel_video.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(liste),
                    "-c", "copy", "-movflags", "+faststart", str(final)], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    return final


def kanca_kontrol(spec):
    """Kapakta / ilk sahnede kısa bir kanca olmalı; yoksa üretme."""
    hatalar = []
    if "karusel" in spec:
        ilk = spec["karusel"]["slides"][0]
        if ilk.get("tip") != "kapak" or not ilk.get("baslik"):
            hatalar.append("Karuselin ilk slaytı başlıklı bir 'kapak' olmalı (kanca).")
        elif len(ilk["baslik"]) > KANCA_MAX:
            hatalar.append(f"Kapak kancası {len(ilk['baslik'])} karakter, en fazla {KANCA_MAX}: {ilk['baslik']}")
    if "reel" in spec:
        ilk = spec["reel"]["sahneler"][0]
        if not ilk.get("baslik"):
            hatalar.append("Reels'in ilk sahnesinde 'baslik' (kanca) olmalı.")
        elif len(ilk["baslik"]) > KANCA_MAX:
            hatalar.append(f"Reels kancası {len(ilk['baslik'])} karakter, en fazla {KANCA_MAX}: {ilk['baslik']}")
    if hatalar:
        raise SystemExit("KANCA HATASI:\n- " + "\n- ".join(hatalar))


def sahne_suresi(s):
    """Sahnenin seslendirme üretilmeden tahmini süresi (sn)."""
    return len(s["ses"]) / KONUSMA_HIZI + 0.25


def tahmini_sure(spec):
    return sum(sahne_suresi(s) for s in spec["sahneler"])


def sure_uyarisi(spec):
    """Reels 30-45 sn dışında kalacaksa uyarı metni, değilse None (üretimi durdurmaz)."""
    t = tahmini_sure(spec)
    en_az, en_cok = REEL_SURE
    if t < en_az:
        ek = int((en_az + 3 - t) * KONUSMA_HIZI)
        return (f"SÜRE UYARISI: reels yaklaşık {t:.0f} sn olacak, en az {en_az} sn olmalı. "
                f"Seslendirmeye toplam ~{ek} karakter ekle (tercihen yeni bir genel bilgi sahnesi).")
    if t > en_cok:
        return (f"SÜRE UYARISI: reels yaklaşık {t:.0f} sn olacak, en çok {en_cok} sn olmalı. "
                f"Seslendirmeden ~{int((t - en_cok + 2) * KONUSMA_HIZI)} karakter çıkar.")
    return None


# Görselde istenmeyen içerik (goruntu açıklamasında ya da depo görsel başlığında geçerse üretim durur)
import re  # noqa: E402
GORSEL_YASAK = re.compile(
    r"\b(wine|beer|alcohol\w*|cocktail|champagne|vodka|whisk(e)?y|drunk|cigarette\w*|smok\w*|vape|"
    r"scale|weigh\w*|belly fat|fat on|overweight|obes\w*|slim\w*|before.?after|pill\w*|capsule\w*|supplement\w*|"
    r"syringe|injection|blood|nude|naked|şarap|bira|alkol\w*|kokteyl|sigara\w*|tartı\w*|kilo\w*|"
    r"göbek yağ\w*|zayıfla\w*|hap\w*|kapsül\w*|takviye\w*|iğne|kan)\b", re.I)


def gorsel_uyum_kontrol(spec):
    """Her slayt/sahnede "sahne" (ne görünmeli) ve "goruntu" (seçilen görselde gerçekte ne var) zorunlu;
    yasak içerik (alkol, sigara, tartı/kilo, hap, kan...) varsa üretme. Bkz. KURALLAR.md 'Görsel–metin uyumu'."""
    hatalar = []
    parcalar = []
    if "karusel" in spec:
        parcalar += [(f"karusel slayt {i}", s, "foto") for i, s in enumerate(spec["karusel"]["slides"], 1)]
    if "reel" in spec:
        parcalar += [(f"reel sahne {i}", s, "video") for i, s in enumerate(spec["reel"]["sahneler"], 1)]
    try:
        import medya
        depo = {x["id"]: x.get("baslik", "") for x in medya.depo_dizin()}
    except Exception:
        depo = {}
    for yer, s, alan in parcalar:
        for k in ("sahne", "goruntu"):
            if len(str(s.get(k, "")).strip()) < 10:
                hatalar.append(f"{yer}: '{k}' alanı eksik/çok kısa (sahne = bu slaytta ne görünmeli, "
                               f"goruntu = seçtiğin görselde gerçekte ne var)")
        m = GORSEL_YASAK.search(str(s.get("goruntu", "")))
        if m:
            hatalar.append(f"{yer}: görselde yasak içerik '{m.group(0)}' — başka görsel seç")
        kimlikler = s.get(alan) if isinstance(s.get(alan), list) else [s.get(alan)]
        for kim in kimlikler:
            m = GORSEL_YASAK.search(depo.get(kim, "") or "")
            if m:
                hatalar.append(f"{yer}: depo görseli {kim} başlığında yasak içerik '{m.group(0)}' "
                               f"({depo[kim][:60]}) — başka görsel seç")
    if hatalar:
        raise SystemExit("GÖRSEL UYUM HATASI:\n- " + "\n- ".join(hatalar))


def main():
    klasor = Path(sys.argv[1]).resolve()
    sadece_video = "--sadece-video" in sys.argv  # mevcut slaytlardan sadece YouTube videosunu üret
    spec = json.loads((klasor / "icerik.json").read_text(encoding="utf-8"))
    handle = spec.get("hesap", "gecirgenbagirsak")
    kanca_kontrol(spec)
    if handle == "gecirgenbagirsak":
        import beyan_kontrol  # TİTCK sağlık beyanı denetimi (durum/SAGLIK-BEYANI.md); ihlalde durur
        beyan_kontrol.kontrol_et(spec)
        gorsel_uyum_kontrol(spec)
    for eski in list(klasor.glob("karusel_*.png")):
        eski.unlink()
    if "karusel" in spec:
        if not sadece_video:
            n = karusel(spec["karusel"], klasor, handle)
            (klasor / "karusel_aciklama.txt").write_text(spec["karusel"]["aciklama"], encoding="utf-8")
            print(f"karusel: {n} slayt")
        if spec["karusel"].get("video", True):
            v = karusel_video(spec["karusel"], klasor)
            print(f"karusel_video: {v.name} {sure(v):.1f} sn, {v.stat().st_size / 1e6:.1f} MB")
        if sadece_video:
            return
    if "reel" in spec:
        if handle == "gecirgenbagirsak" and sure_uyarisi(spec["reel"]):
            print(sure_uyarisi(spec["reel"]))
        f = reel(spec["reel"], klasor, handle)
        (klasor / "reel_aciklama.txt").write_text(spec["reel"]["aciklama"], encoding="utf-8")
        print(f"reel: {f.name} {sure(f):.1f} sn, {f.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
