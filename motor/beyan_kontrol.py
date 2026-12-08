"""Sağlık beyanı denetimi (TİTCK — RG 20.04.2023/32169 Yönetmelik + Kılavuz; bkz. durum/SAGLIK-BEYANI.md).

icerik.json'daki TÜM metinleri (kapak, slayt, seslendirme, kapanış, açıklama, hashtag) tarar.
Yasak ifade ya da eksik zorunlu metin varsa "SAĞLIK BEYANI HATASI" ile durur.
Bu bir alt sınırdır: kuralların tamamı SAGLIK-BEYANI.md'dedir.

Kullanım:  python motor/beyan_kontrol.py medya/<klasör>      (uret.py bunu kendisi de çağırır)
"""
import json
import re
import sys
from pathlib import Path

# Türkçe -> düz harf (yazım farkıyla atlatmayı zorlaştırır)
_TR = str.maketrans({"ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u", "â": "a", "î": "i", "û": "u"})


def duzle(s):
    s = s.replace("İ", "i").replace("I", "ı").lower().replace("i̇", "i")
    return s.translate(_TR)


# Zorunlu/izinli güvenlik cümleleri: içlerindeki "tedavi", "ilaç" kelimeleri yasak sayılmaz.
IZINLI = [
    r"teshis ve tedavi yerine gecmez",
    r"tani ve tedavi icin hekim\w*\s+danis\w*",
    r"(kullandigin\s+)?(demir\s+)?ilac\w*\s+hekim\w*\s+danismadan\s+birakma(\s+ya\s+da\s+degistirme)?",
    r"antibiyotig\w*\s+hekim\w*\s+onerdigi\s+sekilde\s+kullan",
]

# (kategori, desen) — desenler duzle() edilmiş metinde aranır
YASAK = [
    ("Ürün/öge adı (izinli beyan yok)", r"laktofer|lactofer|lactofermin|butirat|butirik|butyera|butyrat|probiyoti|probiyotik|prebiyoti|takviye|kapsul|my ?guard|bentonit|zeolit|kurkumin|alkali su|canli su"),
    ("Tedavi/iyileştirme/çözüm vaadi", r"tedavi|iyilestir|iyilesir|iyilesme|\bsifa|\bonar(ir|an|ma|il|ici)|tamir|cozum|\bcare(si|siz)?\b|mucize|garanti|kesin sonuc|kurtul|detoks|arindir|yan etkisiz|%\s?100 dogal|guclendir|bagisikligi art|yok eder|kanitlanmis"),
    ("Sağlık beyanı imâsı ('destekler')", r"destekl|destek ol|dogal destek"),
    ("Kişiye özel teşhis/çözüm imâsı", r"birlikte (netlestir|bul|bak)|sana ozel|kisiye ozel|yol harita|sende hangi|sende ne(den|yden) kaynak|protokol"),
    ("İlaç/hekim/tahlil/tedavi küçümseme", r"sustur|gecistir|tahlil|krem\w* (sadece |yalnizca )?disari|ise yara(mi|ma)|ilac\w* gore|stresten dedi|serum|\bilac"),
    ("Tanıklık/övgü/onay", r"deneyim|kullanicimiz|kurtuldum|sizden gelen|tavsiye eder|oneriyor|onayli|eczane"),
    ("Kilo vaadi", r"kilo ver|zayifla|\d+\s*(kilo|kg)\b"),
    ("Kaygı/korku dili veya ciddi hastalık", r"kanser|olumcul|tehlikel|alarm"),
    ("Yanıltıcı neden-sonuç (serotonin/ruh hali)", r"serotonin|mutluluk maddesi|huzur maddesi"),
    ("'Geçirgen bağırsak' tanı/etiket kullanımı", r"(?<![@/\w])#?gecirgen ?bagirsak"),
    ("Yasak hashtag", r"#(dogal\w*|candida|mantar)"),
]

# 08.12.2026 kullanıcı kararı: kapanış hekime değil DM'e yönlendirir (SAGLIK-BEYANI.md 'ZORUNLU METİNLER').
ZORUNLU_ACIKLAMA = [
    ("DM çağrısı", r"\bdm\b"),
]


def metinler(spec):
    """(yer, metin) listesi."""
    out = []
    if "karusel" in spec:
        k = spec["karusel"]
        for i, s in enumerate(k.get("slides", []), 1):
            for alan in ("baslik", "alt", "metin", "ses", "buton", "not"):
                if s.get(alan):
                    out.append((f"karusel slayt {i} {alan}", str(s[alan])))
        if k.get("aciklama"):
            out.append(("karusel açıklama", k["aciklama"]))
    if "reel" in spec:
        r = spec["reel"]
        for i, s in enumerate(r.get("sahneler", []), 1):
            for alan in ("baslik", "ses"):
                if s.get(alan):
                    out.append((f"reel sahne {i} {alan}", str(s[alan])))
            for alan, v in (s.get("kapanis") or {}).items():
                out.append((f"reel sahne {i} kapanış {alan}", str(v)))
        if r.get("aciklama"):
            out.append(("reel açıklama", r["aciklama"]))
    for alan in ("youtube_baslik", "yt_baslik", "etiketler"):
        if spec.get(alan):
            out.append((alan, str(spec[alan])))
    return out


def denetle(spec):
    hatalar = []
    for yer, metin in metinler(spec):
        d = duzle(metin)
        for kalip in IZINLI:
            d = re.sub(kalip, " ", d)
        for kategori, desen in YASAK:
            for m in re.finditer(desen, d):
                a, b = max(0, m.start() - 25), min(len(d), m.end() + 25)
                hatalar.append(f"{yer}: {kategori} -> \"…{d[a:b].strip()}…\"")
                break
    # zorunlu metinler
    if "karusel" in spec:
        k = spec["karusel"]
        hatalar += _zorunlu("karusel açıklama", k.get("aciklama", ""))
        son = (k.get("slides") or [{}])[-1]
        cta_metni = duzle(" ".join(str(son.get(a, "")) for a in ("baslik", "metin", "buton")))
        if son.get("tip") != "cta" or not re.search(r"\bdm\b", cta_metni):
            hatalar.append("karusel son slayt: tip 'cta' olmalı ve DM çağrısı içermeli "
                           "(metin: \"Detaylı bilgi almak için bize DM'den yaz.\", buton: \"Bize DM'den yaz\")")
    if "reel" in spec:
        r = spec["reel"]
        hatalar += _zorunlu("reel açıklama", r.get("aciklama", ""))
        son = (r.get("sahneler") or [{}])[-1]
        if not son.get("kapanis") or not re.search(r"\bdm\b", duzle(son.get("ses", ""))):
            hatalar.append("reel son sahne: 'kapanis' kartı ve seslendirmede DM çağrısı olmalı "
                           "(\"Bu şikâyetleri sen de yaşıyorsan bize DM'den yaz, detaylı bilgi verelim.\")")
    return hatalar


def _zorunlu(yer, metin):
    d = duzle(metin)
    return [f"{yer}: zorunlu {ad} eksik (bkz. SAGLIK-BEYANI.md 'ZORUNLU METİNLER')"
            for ad, desen in ZORUNLU_ACIKLAMA if not re.search(desen, d)]


def kontrol_et(spec):
    hatalar = denetle(spec)
    if hatalar:
        raise SystemExit("SAĞLIK BEYANI HATASI (durum/SAGLIK-BEYANI.md'ye göre düzelt, kelime oyunu YASAK):\n- "
                         + "\n- ".join(hatalar))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if len(sys.argv) < 2:
        raise SystemExit("kullanım: python motor/beyan_kontrol.py medya/<klasör> [--rapor]")
    klasor = Path(sys.argv[1])
    spec = json.loads((klasor / "icerik.json").read_text(encoding="utf-8"))
    hatalar = denetle(spec)
    if "--rapor" in sys.argv:
        print(json.dumps({"klasor": str(klasor), "hata_sayisi": len(hatalar), "hatalar": hatalar}, ensure_ascii=False))
        return
    if hatalar:
        kontrol_et(spec)
    print("sağlık beyanı denetimi: TEMİZ")


if __name__ == "__main__":
    main()
