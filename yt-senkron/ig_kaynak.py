"""Mağazanolsun ve @anahtarteslimeticaret Instagram'ındaki YENİ videoları YouTube kuyruğuna ekler (bulut, bilgisayar gerekmez).

Resmi Instagram Graph API (business_discovery) ile Mağazanolsun'un son paylaşımlarını okur.
Yeni video -> filtre (şehir toplantısı / geçmiş tarih / duyuru; yakın ileri tarihli seminer OLUR)
-> kuyrukta benzeri yoksa indir -> iki kanal için özgün kapak -> Release'e yükle -> kuyruk.json'un en önüne ekle.
Yüklemeyi yukle.py yapar.
"""
import datetime
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KOK)
sys.path.insert(0, os.path.join(KOK, "..", "ig-senkron"))
import ozgun as o
import senkron as s   # sehir_etkinligi, tarihli_icerik, kucuk (IG_TOKENS ortamdan)

KUYRUK = os.path.join(KOK, "kuyruk.json")
ISLENEN = os.path.join(KOK, "ig_islenen.json")
BASLANGIC = "2026-11-24"
HEDEFLER = ("gidersiz", "anahtar")
ANAHTAR_KAYNAK = "anahtarteslim-ig"     # kullanıcının @anahtarteslimeticaret'e elle attığı videolar
ANAHTAR_BASLANGIC = "2026-11-19"
KURU = os.environ.get("KURU", "").lower() == "true"   # dene: indirme/yükleme/yazma yok
TMP = tempfile.gettempdir()
REPO = os.environ.get("GITHUB_REPOSITORY", "gecirgenbagirsak/icerik")
AY = {a: i + 1 for i, a in enumerate("ocak şubat mart nisan mayıs haziran temmuz ağustos eylül ekim kasım aralık".split())}


def tarihler(metin, yuk):
    c = s.kucuk(metin)
    out = []
    for m in re.finditer(r"\b(\d{1,2})\s*(?:[-–]\s*\d{1,2}\s*)?(ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık)\b(?:\s+(20\d\d))?", c):
        g, a, y = int(m.group(1)), AY[m.group(2)], m.group(3)
        yil = int(y) if y else yuk.year + (1 if a < yuk.month - 1 else 0)
        try:
            out.append(datetime.date(yil, a, g))
        except ValueError:
            pass
    return out


def karar(metin, yuk):
    tl = tarihler(metin, yuk)
    if tl and min(tl) < datetime.date.today():
        return "gecmis-tarih"
    if tl and any((t - yuk).days > 100 for t in tl):
        return "belirsiz-tarih"
    if tl:
        return "ok"                      # yakın ileri tarihli resmi duyuru
    if s.sehir_etkinligi(metin):
        return "sehir-etkinligi"
    if s.tarihli_icerik(metin):
        return "tarihli/duyuru"
    return "ok"


def gh(url, data=None, method=None, tip=None):
    h = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"}
    if tip:
        h["Content-Type"] = tip
    return json.loads(urllib.request.urlopen(urllib.request.Request(url, data=data, method=method, headers=h),
                                             timeout=900).read() or b"{}")


def varlik_bul(rel_id, ad):
    """Release'teki aynı adlı dosyanın kimliği (yoksa None)."""
    for sayfa in range(1, 12):
        liste = gh(f"https://api.github.com/repos/{REPO}/releases/{rel_id}/assets?per_page=100&page={sayfa}")
        for v in liste or []:
            if v["name"] == ad:
                return v["id"]
        if not liste or len(liste) < 100:
            return None
    return None


def release_yukle(yol, ad, tip):
    rel = gh(f"https://api.github.com/repos/{REPO}/releases/tags/yt-senkron")
    with open(yol, "rb") as f:
        veri = f.read()
    url = f"https://uploads.github.com/repos/{REPO}/releases/{rel['id']}/assets?name={ad}"
    try:
        gh(url, veri, "POST", tip)
    except urllib.error.HTTPError as e:
        govde = e.read().decode("utf-8", "replace")
        if e.code != 422 or "already_exists" not in govde:
            print(f"[yükleme hatası] {ad}: {e.code} {govde[:300]}")
            raise
        # Önceki çalışma dosyayı yükleyip kuyruğu kaydedememiş: eskisini silip yenisini koy.
        eski = varlik_bul(rel["id"], ad)
        if eski is None:
            raise
        print("[üzerine yazılıyor]", ad)
        gh(f"https://api.github.com/repos/{REPO}/releases/assets/{eski}", method="DELETE")
        gh(url, veri, "POST", tip)


def baslik_cikar(caption):
    satir = next((l.strip() for l in (caption or "").splitlines() if len(l.strip()) > 10), "Mağazanolsun")
    satir = re.sub(r"#\S+", "", satir).strip(" “”\"")
    return satir[:90]


def video_bilgi(kaynak):
    """(süre sn, genişlik, yükseklik) — dosya ya da URL."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:format=duration", "-of", "csv=p=0", kaynak],
                       capture_output=True, text=True, timeout=120).stdout.split()
    g, y = (int(x) for x in r[0].split(",")[:2])
    return float(r[1]), g, y


def anahtar_karar(metin, yuk):
    """anahtarteslimeticaret (kullanıcının elle paylaştığı) videolar için filtre.
    Kural (2026-12-07, kullanıcı): şehir videoları gitmez. İlk 3 satırda şehir adı geçen her video
    (toplantı duyurusu ya da şehir hook'lu içerik) ve toplantı/seminer/masterclass duyuruları elenir.
    Altta duran Zoom/Salı 21:00 davetleri videoyu ELEMEZ (açıklamadan çıkarılır)."""
    ust = "\n".join(l for l in (metin or "").splitlines() if l.strip())
    ust = "\n".join(ust.splitlines()[:3])
    if s.sehir_etkinligi(ust):
        return "sehir-etkinligi"
    if any(t < datetime.date.today() for t in tarihler(ust, yuk)):
        return "gecmis-tarih"
    return "ok"


def zoom_satirlarini_at(cap):
    """Açıklamada eskiyebilecek tarih/saat/Zoom davet satırlarını çıkarır."""
    return "\n".join(l for l in (cap or "").splitlines() if not s.tarihli_icerik(l))


def isle(medya, kaynak_adi, baslangic, filtre, kuyruk, islenen, mevcut, aciklama_hazirla=lambda c: c, esik=0.6):
    eklenen = 0
    for m in sorted(medya, key=lambda x: x["timestamp"]):
        mid = m["id"]
        if m["timestamp"][:10] < baslangic or mid in islenen or m.get("media_type") != "VIDEO" or not m.get("media_url"):
            continue
        cap = m.get("caption") or ""
        yuk = datetime.date.fromisoformat(m["timestamp"][:10])
        k = filtre(cap, yuk)
        if k != "ok":
            if not KURU:
                islenen[mid] = k
            print(f"[elendi:{kaynak_adi}]", k, cap[:60].replace("\n", " "))
            continue
        baslik = baslik_cikar(cap)
        bnorm = o.tr_lower(baslik)
        if any(difflib.SequenceMatcher(None, bnorm, x).ratio() > esik for x in mevcut):
            if not KURU:
                islenen[mid] = "kuyrukta-benzeri-var"
            print(f"[zaten var:{kaynak_adi}]", baslik)
            continue
        vid = "ig" + mid
        mp4 = os.path.join(TMP, f"{vid}.mp4")
        if KURU:
            sure, g, y = video_bilgi(m["media_url"])
        else:
            urllib.request.urlretrieve(m["media_url"], mp4)
            sure, g, y = video_bilgi(mp4)
        short = y > g and sure <= 180          # dikey ve ≤3 dk -> Shorts, değilse uzun video
        acik = aciklama_hazirla(cap)
        oge = {
            "id": vid, "kaynak": kaynak_adi, "hedefler": list(HEDEFLER), "short": short, "sure": round(sure),
            "kaynak_tarih": m["timestamp"][:10].replace("-", ""),
            "baslik": {h: o.youtube_baslik(baslik, h, short) for h in HEDEFLER},
            "aciklama": {h: o.youtube_aciklama(baslik, acik, h, vid) for h in HEDEFLER},
            "etiketler": {h: o.youtube_etiketler([], h) for h in HEDEFLER},
        }
        if KURU:
            print(f"[KURU eklenecek:{kaynak_adi}] {'short' if short else 'UZUN'} {round(sure)}sn  {oge['baslik']['anahtar']}")
        else:
            release_yukle(mp4, vid + ".mp4", "video/mp4")
            for h in HEDEFLER:
                kp = os.path.join(TMP, f"{vid}_{h}.jpg")
                o.kapak(mp4, baslik, h, kp)
                release_yukle(kp, f"{vid}_{h}.jpg", "image/jpeg")
            islenen[mid] = "kuyruga-eklendi"
            print(f"[eklendi:{kaynak_adi}]", baslik)
        kuyruk.insert(0, oge)
        mevcut.append(bnorm)
        eklenen += 1
    return eklenen


def main():
    kuyruk = json.load(open(KUYRUK, encoding="utf-8"))
    islenen = json.load(open(ISLENEN, encoding="utf-8")) if os.path.exists(ISLENEN) else {}
    tok = s.TOK["kaynak"]
    mevcut = [o.tr_lower(o.baslik_temizle(b)) for k in kuyruk for b in k["baslik"].values()]
    # 1) Mağazanolsun (business_discovery)
    alan = "business_discovery.username(magazanolsun){media.limit(25){id,timestamp,media_type,media_product_type,media_url,caption}}"
    d = json.loads(urllib.request.urlopen("https://graph.facebook.com/v24.0/17841459038061731?" +
                                          urllib.parse.urlencode({"fields": alan, "access_token": tok}), timeout=60).read())
    n1 = isle(d["business_discovery"]["media"]["data"], "magazanolsun", BASLANGIC, karar, kuyruk, islenen, mevcut)
    # 2) anahtarteslimeticaret'in kendi paylaşımları (kullanıcı elle paylaşır) — EN ÖNCELİKLİ.
    #    Sonra işlendiği için kuyruğun en önüne girer; yukle.py de bu kaynağı ilk sıraya alır.
    d2 = json.loads(urllib.request.urlopen("https://graph.facebook.com/v24.0/17841459038061731/media?" +
                                           urllib.parse.urlencode({"fields": "id,timestamp,media_type,media_url,caption",
                                                                   "limit": "25", "access_token": tok}), timeout=60).read())
    # Kısa başlıklarda 0.6 eşiği alakasız YouTube videolarını "benzer" sayıyordu: yalnız Instagram kaynaklı
    # kuyruk öğeleriyle ve daha sıkı eşikle karşılaştır (asıl tekrar koruması ig_islenen.json).
    mevcut_ig = [o.tr_lower(o.baslik_temizle(b)) for k in kuyruk
                 if k.get("kaynak") in ("magazanolsun", ANAHTAR_KAYNAK) for b in k["baslik"].values()]
    n2 = isle(d2["data"], ANAHTAR_KAYNAK, ANAHTAR_BASLANGIC, anahtar_karar, kuyruk, islenen, mevcut_ig,
              zoom_satirlarini_at, esik=0.8)
    if KURU:
        print("KURU: dosyalara yazılmadı.")
    else:
        json.dump(kuyruk, open(KUYRUK, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(islenen, open(ISLENEN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Instagram'dan eklenen: magazanolsun", n1, "| anahtarteslimeticaret", n2)


if __name__ == "__main__":
    main()
