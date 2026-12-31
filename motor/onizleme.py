"""Üretimden ÖNCE hızlı önizleme: seslendirme ve video üretmeden bütün hataları tek seferde gösterir.

    python motor/onizleme.py medya/<klasör> [çıkış.jpg]

- Kanca, sağlık beyanı, görsel uyum, yazı sığma ve süre kontrollerini birlikte yapar, hepsini tek listede yazar.
- Reels: her sahneden iki kare (gerçek kırpma "x", üst başlık, örnek altyazı, kırmızı arayüz alanları).
  Magnific kliplerinde büyük ham dosya İNMEZ, aynı kadrajdaki küçük önizleme klibi kullanılır
  (yalnızca bu kontrol görselinde; yayınlanan videoya girmez).
- Karusel: slaytların kendisi (video ve ses üretilmeden).
Çıktı geçici klasöre yazılır; medya/ klasörüne dosya eklemez, ElevenLabs kredisi harcamaz.
"""
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import medya  # noqa: E402
import uret  # noqa: E402
from kontrol import guvenli_alan, izgara_kenari, pano  # noqa: E402


def liste(x):
    return x if isinstance(x, list) else [x]


def kirp(img, x):
    """uret.py'deki video kırpmasının aynısı: 1080x1920'yi doldur, yatayda x noktasından, dikeyde üstten kes."""
    s = max(1080 / img.width, 1920 / img.height)
    img = img.resize((max(1080, round(img.width * s)), max(1920, round(img.height * s))))
    sol = int((img.width - 1080) * x)
    return img.crop((sol, 0, sol + 1080, 1920))


def kare(video, t, hedef):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(video),
                    "-frames:v", "1", "-q:v", "3", str(hedef)], check=True)
    return Image.open(hedef).convert("RGB")


def altyazilar(metin, dur):
    """Ses üretmeden, kelimeleri süreye eşit yayarak altyazı grupları."""
    k = metin.split()
    adim = dur / max(len(k), 1)
    return [t for _, _, t in uret.altyazi_gruplari([(i * adim, (i + 1) * adim, w) for i, w in enumerate(k)], dur)]


def sahne_kareleri(i, s, handle, tmp):
    """Bir sahnenin önizleme kareleri; (kareler, hatalar, notlar) döner."""
    kareler, hatalar, notlar = [], [], []
    dur = uret.sahne_suresi(s)
    katman_yolu = tmp / f"s{i}_katman.png"
    uret.sahne_katmani(katman_yolu, handle, s.get("baslik"), s.get("kapanis"))
    katman = Image.open(katman_yolu)
    gruplar = [] if s.get("kapanis") else altyazilar(s["ses"], dur)
    ay = []
    for j, g in enumerate(gruplar):  # hepsi çizilir: sığmayan altyazı üretimden önce yakalanır
        p = tmp / f"s{i}_ay{j}.png"
        uret.altyazi_png(g, p)
        ay.append((len(g), p))
    ornek = [ay[0][1], max(ay)[1]] if ay else [None, None]

    klipler = liste(s["video"])
    odak = s.get("x", 0.5)
    odaklar = odak if isinstance(odak, list) else [odak] * len(klipler)
    parca = dur / len(klipler)
    anlar = [(k, o, t) for k in range(len(klipler)) for o, t in
             ([(0, 0.1), (1, 0.8)] if len(klipler) == 1 else [(min(k, 1), 0.5)])]
    for k, o, oran in anlar:
        try:
            v = medya.onizleme_video(klipler[k])
            uzunluk = uret.sure(v)
            if o == 0 and uzunluk < parca + 0.5:
                notlar.append(f"sahne {i}: klip {uzunluk:.1f} sn, sahneden kısa; başa sarar")
            im = kirp(kare(v, (0.5 + parca * oran) % max(uzunluk - 0.2, 0.1), tmp / f"s{i}_{k}_{o}.jpg"), odaklar[k])
        except Exception as e:
            hatalar.append(f"sahne {i}: {klipler[k]} açılamadı ({str(e)[:120]}) — başka klip seç")
            continue
        im = im.convert("RGBA")
        im.alpha_composite(katman)
        if ornek[o]:
            im.alpha_composite(Image.open(ornek[o]))
        kareler.append((guvenli_alan(im), f"sahne {i} · {'bas' if o == 0 else 'son'} · {dur:.1f}sn"))
    return kareler, hatalar, notlar


def main():
    for akis in (sys.stdout, sys.stderr):
        try:
            akis.reconfigure(encoding="utf-8")
        except Exception:
            pass
    klasor = Path(sys.argv[1]).resolve()
    cikis = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(tempfile.gettempdir()) / f"onizleme_{klasor.name}.jpg"
    spec = json.loads((klasor / "icerik.json").read_text(encoding="utf-8"))
    handle = spec.get("hesap", "gecirgenbagirsak")
    hatalar, notlar, parcalar = [], [], []

    kontroller = [uret.kanca_kontrol]
    if handle == "gecirgenbagirsak":
        import beyan_kontrol
        kontroller += [beyan_kontrol.kontrol_et, uret.gorsel_uyum_kontrol]
    for f in kontroller:
        try:
            f(spec)
        except SystemExit as e:
            hatalar.append(str(e))

    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        if "reel" in spec:
            uyari = uret.sure_uyarisi(spec["reel"])
            if uyari:
                hatalar.append(uyari)
            print(f"reels tahmini süre: {uret.tahmini_sure(spec['reel']):.0f} sn")
            sahneler = spec["reel"]["sahneler"]
            medya.depo_dizin()  # iş parçacıklarından önce bir kez okunsun

            def is_yap(a):
                try:
                    return sahne_kareleri(a[0], a[1], handle, tmp)
                except uret.MetinTasti as e:
                    return [], [f"sahne {a[0]}: yazı sığmıyor, kısalt ({e})"], []
            with ThreadPoolExecutor(4) as h:
                for k, ht, nt in h.map(is_yap, enumerate(sahneler, 1)):
                    parcalar += k
                    hatalar += ht
                    notlar += nt
        if "karusel" in spec:
            try:
                uret.karusel(spec["karusel"], tmp, handle)
            except uret.MetinTasti as e:
                hatalar.append(str(e))
            except Exception as e:
                hatalar.append(f"karusel: görsel alınamadı ({str(e)[:160]})")
            for i, y in enumerate(sorted(tmp.glob("karusel_*.jpg"))):
                im = Image.open(y).convert("RGB")
                parcalar.append((izgara_kenari(im) if i == 0 else im, f"slayt {i + 1}"))
        if parcalar:
            pano(parcalar, cikis)
            print(f"önizleme görseli -> {cikis}")
    for n in notlar:
        print("not:", n)
    if hatalar:
        print("\nDÜZELTİLECEKLER (hepsini tek seferde düzelt):\n" + "\n".join(hatalar))
        sys.exit(1)
    print("ÖNİZLEME TEMİZ: yazı, süre ve beyan kontrolleri geçti. Görseli aç, kadraj ve uyumu kontrol et.")


if __name__ == "__main__":
    main()
