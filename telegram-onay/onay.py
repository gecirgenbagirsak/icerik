"""Telegram onayli paylasim: @anahtarteslimeticaret kalem adam serileri.

  gonder <senaryo.json>  (bilgisayarda) videoyu Paylas / Paylasma dugmeleriyle kullaniciya gonderir
  yukle <stok> <senaryo...>  (bilgisayarda) videolari sormadan siraya koyar; calis gunde birini sorar
  bak                    yalnizca gelen cevaplari isler, hicbir sey paylasmaz
  calis                  cevaplari isler; YAYIN=acik ise ONAYLI videoyu hemen paylasir
  dinle                  calis'i tekrarlar: cevap bekleyen video varken DINLE_DK dakika boyunca Telegram'i dinler

Kurallar: onaysiz video paylasilmaz. Yalnizca ONAY_CHAT_ID'den gelen cevap gecerlidir.
Onaylanan video HEMEN paylasilir; saat ve gunluk sayi siniri yok (kullanici karari, 2026-12-26).
12:00-12:32 ve 20:00-20:32 arasinda beklenir: o sirada diger hesabin bulut paylasimi ayni depoya yaziyor.
Yalnizca @anahtarteslimeticaret'e paylasir; @gidersizeticaret ve YouTube'a mevcut senkronlar tasir.

Depo HERKESE ACIK: gunluge kisi no, mesaj metni, dosya adresi yazma. Aciklama durum.json'a onaydan sonra girer.
Ortam: TELEGRAM_ONAY_TOKEN, ONAY_CHAT_ID, IG_TOKENS, YAYIN ("acik" degilse paylasim yok), GIT_KAYDET=1 (bulut)
"""
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import uuid

KLASOR = os.path.dirname(os.path.abspath(__file__))
DURUM = os.path.join(KLASOR, "durum.json")
KAYNAK_IG = "17841459038061731"      # @anahtarteslimeticaret
TR = datetime.timezone(datetime.timedelta(hours=3))
KUYRUK = os.path.join(KLASOR, "kuyruk.json")
SORMA = (10, 18)                     # TR saati: yeni video bu aralikta sorulur
EN_COK_DENEME = 3
GECICI = "yayin-gecici"
EN_COK_CEVAPSIZ = 3                  # bu kadar video cevap beklerken yenisi sorulmaz
YENIDEN_SOR = {"emre-hikaye-01": "sure-siniri"}   # nedeni duzeltilen "hata" videolari bir kez yeniden sorulur
HEMEN = ("emre-hikaye-01", "emre-hikaye-02", "hata-01")   # kullanici 26.12'de hemen gormek istedi: saat ve sira beklemeden sorulur
URETIM_DENEMESI = "hata-01"            # buluttan uretilen ilk video; altinda gunluk uretimi baslatma sorusu cikar
EVET = {"evet", "evet paylaş", "evet paylaşabilirsin", "paylaş", "paylas", "evet paylas", "onay", "onaylıyorum", "onayla"}
HAYIR = {"hayır", "hayir", "hayır paylaşma", "paylaşma", "paylasma", "hayir paylasma", "vazgeç", "vazgec", "iptal"}


def simdi():
    return datetime.datetime.now(TR)


# ---------- Telegram ----------
class TelegramHatasi(RuntimeError):
    pass


def telegram(yontem, alanlar=None, dosyalar=None):
    adres = f"https://api.telegram.org/bot{os.environ['TELEGRAM_ONAY_TOKEN'].strip()}/{yontem}"
    if dosyalar:
        sinir = uuid.uuid4().hex
        govde = b""
        for ad, deger in (alanlar or {}).items():
            deger = deger if isinstance(deger, str) else json.dumps(deger, ensure_ascii=False)
            govde += f'--{sinir}\r\nContent-Disposition: form-data; name="{ad}"\r\n\r\n{deger}\r\n'.encode()
        for ad, (dosya_adi, veri, tur) in dosyalar.items():
            govde += (f'--{sinir}\r\nContent-Disposition: form-data; name="{ad}"; filename="{dosya_adi}"\r\n'
                      f"Content-Type: {tur}\r\n\r\n").encode() + veri + b"\r\n"
        govde += f"--{sinir}--\r\n".encode()
        baslik = {"Content-Type": f"multipart/form-data; boundary={sinir}"}
    else:
        govde = json.dumps(alanlar or {}).encode()
        baslik = {"Content-Type": "application/json"}
    try:
        with urllib.request.urlopen(urllib.request.Request(adres, data=govde, headers=baslik), timeout=180) as r:
            return json.loads(r.read())["result"]
    except urllib.error.HTTPError as e:
        try:
            aciklama = json.loads(e.read()).get("description", "")
        except ValueError:
            aciklama = ""
        raise TelegramHatasi(f"{yontem} {e.code}: {aciklama}") from None


def telegram_indir(file_id):
    yol = telegram("getFile", {"file_id": file_id})["file_path"]
    adres = f"https://api.telegram.org/file/bot{os.environ['TELEGRAM_ONAY_TOKEN'].strip()}/{yol}"
    with urllib.request.urlopen(adres, timeout=300) as r:
        return r.read()


def yaz(metin, yanit=None):
    p = {"chat_id": os.environ["ONAY_CHAT_ID"].strip(), "text": metin}
    if yanit:
        p["reply_parameters"] = {"message_id": yanit, "allow_sending_without_reply": True}
    try:
        telegram("sendMessage", p)
    except (TelegramHatasi, OSError) as e:
        print("  bilgi mesaji gonderilemedi:", e if isinstance(e, TelegramHatasi) else type(e).__name__)


def dugmeler(kimlik, durum):
    p = {"text": "✅ Paylaş", "callback_data": f"e:{kimlik}"}
    h = {"text": "❌ Paylaşma", "callback_data": f"h:{kimlik}"}
    if durum == "onay":
        satir = [{"text": "✅ Onaylandı · Vazgeç", "callback_data": f"h:{kimlik}"}]
    elif durum == "ret":
        satir = [{"text": "❌ Paylaşılmayacak · Fikrimi değiştirdim, paylaş", "callback_data": f"e:{kimlik}"}]
    elif durum == "yayinda":
        satir = []
    else:
        satir = [p, h]
    return {"inline_keyboard": [satir] if satir else []}


# ---------- durum ----------
def oku():
    d = {"offset": 0, "videolar": {}}
    if os.path.exists(DURUM):
        with open(DURUM, encoding="utf-8") as f:
            d.update(json.load(f))
    return d


def kaydet(d):
    """Diske yazar; bulutta GitHub'a da gonderir. Gonderemezse hata verir, boylece kayitsiz paylasim olmaz."""
    yeni = json.dumps(d, ensure_ascii=False, indent=1)
    if os.path.exists(DURUM):
        with open(DURUM, encoding="utf-8") as f:
            if f.read() == yeni:
                return
    gecici = DURUM + ".tmp"
    with open(gecici, "w", encoding="utf-8") as f:
        f.write(yeni)
    os.replace(gecici, DURUM)
    if os.environ.get("GIT_KAYDET") != "1":
        return

    def git(*a, **k):
        return subprocess.run(["git", "-C", KLASOR, *a], **k)
    git("add", "durum.json", check=True)
    if git("diff", "--cached", "--quiet").returncode == 0:
        return
    git("commit", "-q", "-m", "telegram onay: durum", check=True)
    for _ in range(4):
        if git("push", "-q").returncode == 0:
            return
        git("pull", "-q", "--rebase", check=True)
    raise RuntimeError("durum GitHub'a kaydedilemedi")


# ---------- cevaplari isleme ----------
def sade(metin):
    s = (metin or "").replace("I", "ı").replace("İ", "i").lower()
    return " ".join(re.sub(r"[^a-zçğıöşü ]", " ", s).split())


def karar_ver(d, kimlik, evet):
    v = d["videolar"].get(kimlik)
    if not v:
        return
    if v["durum"] in ("yayinda", "yayinlaniyor", "kaldirildi"):
        yaz({"yayinda": "Bu video zaten paylaşıldı.", "yayinlaniyor": "Bu videonun paylaşımı başladı, durduramıyorum.",
             "kaldirildi": "Bu video sıradan çıkarıldı, paylaşılmayacak."}[v["durum"]], v["mesaj"])
        return
    yeni = "onay" if evet else "ret"
    if v["durum"] == yeni:
        return
    if not evet:
        v["durum"] = "ret"                           # once karar: dugme guncellenemese de vazgecme gecerli
        v.pop("onay", None)
    mesaj = {}
    try:
        mesaj = telegram("editMessageReplyMarkup", {
            "chat_id": os.environ["ONAY_CHAT_ID"].strip(), "message_id": v["mesaj"],
            "reply_markup": dugmeler(kimlik, yeni)})
    except TelegramHatasi as e:
        if evet and not v.get("aciklama"):
            raise                                    # aciklama alinamadan onay sayilmaz
        print("  dugme guncellenemedi:", e)
    if evet:
        if not v.get("aciklama"):
            aciklama = mesaj.get("caption", "")
            if ozet(aciklama.encode()) != v["aciklama_ozet"]:
                raise RuntimeError(f"{kimlik}: aciklama gonderilenle ayni degil")
            if os.environ.get("YAYIN") == "acik":
                v["aciklama"] = aciklama             # deneme onayinda herkese acik depoya yazma
        v["onay"] = simdi().isoformat(timespec="seconds")
        v.pop("hata_sayisi", None)                   # hatali videoda Paylas = yeniden dene
        v.pop("deneme_bildirildi", None)
        v["durum"] = "onay"
        v["deneme"] = os.environ.get("YAYIN") != "acik"
    print(f"  {kimlik}: {yeni}")
    if not evet:
        yaz("Tamam, bu video paylaşılmayacak.", v["mesaj"])
    elif os.environ.get("YAYIN") != "acik":
        yaz("Onayınızı aldım. Şu an deneme aşamasındayız, paylaşım kapalı; hiçbir şey yayınlanmayacak.", v["mesaj"])
    else:
        yaz("Onayınızı aldım, şimdi paylaşıyorum." if not mola(simdi()) else "Onayınızı aldım, birazdan paylaşıyorum.", v["mesaj"])


def uretim_dugmeleri(acik):
    ac = {"text": "✅ Beğendim, her gün üret", "callback_data": "u:ac"}
    kapat = {"text": "⏸ Üretimi durdur" if acik else "❌ Şimdilik başlatma", "callback_data": "u:kapat"}
    return {"inline_keyboard": [[kapat]] if acik else [[ac], [kapat]]}


def uretim_karari(d, ac, mesaj):
    """Gunluk uretim izni. Bulut gorevi her calismada durum.json'daki "uretim" alanina bakar. Paylasim onayindan ayridir."""
    yeni = "acik" if ac else "kapali"
    if d.get("uretim") == yeni:
        return
    d["uretim"] = yeni
    kaydet(d)
    print("  gunluk uretim:", yeni)
    try:
        telegram("editMessageReplyMarkup", {"chat_id": os.environ["ONAY_CHAT_ID"].strip(), "message_id": mesaj,
                                            "reply_markup": uretim_dugmeleri(ac)})
    except TelegramHatasi as e:
        print("  dugme guncellenemedi:", e)
    yaz("Günlük üretim başladı. Her yeni video yine burada size sorulacak, siz \"Paylaş\" demeden yayınlanmaz."
        if ac else "Tamam, günlük üretim kapalı. İstediğinizde üstteki düğmeyle başlatabilirsiniz.", mesaj)


def guncelleme_isle(d, g):
    sahip = os.environ["ONAY_CHAT_ID"].strip()
    if "callback_query" in g:
        c = g["callback_query"]
        try:
            telegram("answerCallbackQuery", {"callback_query_id": c["id"]})
        except TelegramHatasi:
            pass                                     # gec cevapta Telegram hata verir, onemsiz
        if str(c["from"]["id"]) != sahip or str(c.get("message", {}).get("chat", {}).get("id")) != sahip:
            print("  yabanci dugme basimi yok sayildi")
            return
        islem, _, kimlik = c.get("data", "").partition(":")
        if islem in ("e", "h"):
            karar_ver(d, kimlik, islem == "e")
        elif islem == "u" and kimlik in ("ac", "kapat"):
            uretim_karari(d, kimlik == "ac", c["message"].get("message_id"))
        return
    m = g.get("message")
    if not m:
        return
    if str(m.get("from", {}).get("id")) != sahip or str(m["chat"]["id"]) != sahip:
        print("  yabanci mesaj yok sayildi")
        return
    metin = m.get("text", "")
    if metin.startswith("/"):
        yaz("Merhaba! Hazırlanan videoları buraya göndereceğim. Siz \"Paylaş\" demeden hiçbiri paylaşılmaz.")
        return
    s = sade(metin)
    if s not in EVET and s not in HAYIR:
        yaz("Bunu onay olarak anlayamadım, hiçbir şey değiştirmedim. Videonun altındaki Paylaş ya da Paylaşma düğmesine basın.")
        return
    evet = s in EVET
    yanit = m.get("reply_to_message", {}).get("message_id")
    if yanit:
        adaylar = [k for k, v in d["videolar"].items() if v["mesaj"] == yanit]
    else:
        adaylar = [k for k, v in d["videolar"].items() if v["durum"] == "bekliyor"]
        if not evet and not adaylar:
            adaylar = [k for k, v in d["videolar"].items() if v["durum"] == "onay"]
    if len(adaylar) != 1:
        yaz("Hangi video için olduğunu anlayamadım. Videonun altındaki düğmeye basın ya da videoyu yanıtlayarak yazın."
            if adaylar or yanit else "Şu an cevap bekleyen video yok.")
        return
    karar_ver(d, adaylar[0], evet)


def bak(d):
    while True:
        gelen = telegram("getUpdates", {"offset": d["offset"], "timeout": 0,
                                        "allowed_updates": ["message", "callback_query"]})
        if not gelen:
            return
        for g in gelen:
            try:
                guncelleme_isle(d, g)
            except (TelegramHatasi, RuntimeError) as e:
                print("  cevap islenemedi:", e)
                yaz("Cevabınızı işlerken hata oldu, onay kaydedilmedi. Lütfen düğmeye tekrar basın.")
            d["offset"] = g["update_id"] + 1
        kaydet(d)


# ---------- paylasim ----------
def ozet(veri):
    return hashlib.sha256(veri).hexdigest()


def siradaki(d):
    """Paylasilacak videonun kimligi ya da None."""
    v = d["videolar"]
    for k, x in v.items():
        if x["durum"] == "yayinlaniyor":
            return k                                 # yarim kalan once tamamlanir
    onayli = [k for k, x in v.items() if x["durum"] == "onay"]
    return min(onayli, key=lambda k: v[k]["onay"], default=None)   # once onaylanan once cikar


def instagram():
    sys.path.insert(0, os.path.join(os.path.dirname(KLASOR), "ig-senkron"))
    import senkron                                   # yalnizca istek() ve hazir_bekle(); yayinla() HEDEF hesaba atar!
    return senkron, senkron.TOK["kaynak"]


def zaten_yayinda(s, tok, aciklama):
    son = s.istek(f"{KAYNAK_IG}/media", tok, {"fields": "id,caption", "limit": 25}).get("data", [])
    return next((m["id"] for m in son if (m.get("caption") or "").split() == aciklama.split()), None)


def bitir(d, kimlik, medya):
    v = d["videolar"][kimlik]
    v.update(durum="yayinda", yayin=simdi().isoformat(timespec="seconds"), medya=medya)
    kaydet(d)
    print(f"  {kimlik}: yayinda")
    try:
        telegram("editMessageReplyMarkup", {"chat_id": os.environ["ONAY_CHAT_ID"].strip(), "message_id": v["mesaj"],
                                            "reply_markup": dugmeler(kimlik, "yayinda")})
    except TelegramHatasi:
        pass
    yaz("Paylaşıldı: @anahtarteslimeticaret 🎉", v["mesaj"])


class YuklemeReddi(RuntimeError):
    pass


def dogrudan_yukle(s, tok, veri, alanlar):
    c = s.istek(f"{KAYNAK_IG}/media", tok, {**alanlar, "upload_type": "resumable"}, post=True)
    adres = c.get("uri") or f"https://rupload.facebook.com/ig-api-upload/v24.0/{c['id']}"
    try:
        with urllib.request.urlopen(urllib.request.Request(adres, data=veri, method="POST", headers={
                "Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(len(veri))}), timeout=600) as r:
            r.read()
    except urllib.error.HTTPError as e:
        raise YuklemeReddi(f"{e.code}: {e.read().decode(errors='replace').replace(tok, '***')}") from None
    s.hazir_bekle(c["id"], tok)
    return c["id"]


def gecici_sil():
    subprocess.run(["gh", "release", "delete", GECICI, "-R", os.environ["GITHUB_REPOSITORY"], "--yes", "--cleanup-tag"],
                   capture_output=True)


def baglantiyla_yukle(s, tok, veri, alanlar):
    """Instagram dogrudan yuklenen videoyu ~30 sn icinde isleyemezse reddediyor (olcum 2026-12-29); uzun videolar gecemiyor.
    Baglantiyla verilince arka planda isler. Video birkac dakika herkese acik durur, sonra silinir: yalnizca ONAYLI video
    icin cagrilir (kullanici izni, 2026-12-29)."""
    depo = os.environ["GITHUB_REPOSITORY"]
    gecici_sil()                                     # yarida kalmis calismadan kalan
    with tempfile.TemporaryDirectory() as k:
        yol = os.path.join(k, "video.mp4")
        with open(yol, "wb") as f:
            f.write(veri)
        try:
            subprocess.run(["gh", "release", "create", GECICI, yol, "-R", depo, "--target", "main", "--prerelease",
                            "--title", GECICI, "--notes", "Gecici dosya, birazdan silinir."], check=True, capture_output=True)
            c = s.istek(f"{KAYNAK_IG}/media", tok, {
                **alanlar, "video_url": f"https://github.com/{depo}/releases/download/{GECICI}/video.mp4"}, post=True)
            s.hazir_bekle(c["id"], tok)
        finally:
            gecici_sil()
    return c["id"]


def paylas(d, kimlik):
    s, tok = instagram()
    v = d["videolar"][kimlik]
    if v.get("konteyner"):                           # onceki calisma yarida kalmis
        kod = s.istek(v["konteyner"], tok, {"fields": "status_code"}).get("status_code")
        if kod == "PUBLISHED":
            return bitir(d, kimlik, zaten_yayinda(s, tok, v["aciklama"]) or "")
        if kod != "FINISHED":
            v.pop("konteyner")
    medya = zaten_yayinda(s, tok, v["aciklama"])
    if medya:
        return bitir(d, kimlik, medya)
    if not v.get("konteyner"):
        veri = telegram_indir(v["dosya"])
        if ozet(veri) != v["dosya_ozet"]:
            raise RuntimeError("indirilen video gonderilenle ayni degil")
        alanlar = {"media_type": "REELS", "thumb_offset": "0", "caption": v["aciklama"], "share_to_feed": "true"}
        try:
            v["konteyner"] = dogrudan_yukle(s, tok, veri, alanlar)
        except YuklemeReddi as e:
            print(f"  {kimlik}: dogrudan yukleme reddedildi ({str(e)[:200]}); baglantiyla deneniyor")
            v["konteyner"] = baglantiyla_yukle(s, tok, veri, alanlar)
    v["durum"] = "yayinlaniyor"
    kaydet(d)                                        # yayindan ONCE: cokerse ikinci kez paylasilmaz
    bitir(d, kimlik, s.istek(f"{KAYNAK_IG}/media_publish", tok, {"creation_id": v["konteyner"]}, post=True)["id"])


def deneme_onaylarini_sifirla(d):
    """Paylasim kapaliyken verilen onay gercek onay degildir: paylasim acilinca yeniden sorulur."""
    for k, v in d["videolar"].items():
        if v["durum"] != "onay" or not v.get("deneme", True):
            continue
        v["durum"] = "bekliyor"
        for a in ("onay", "deneme", "deneme_bildirildi", "aciklama"):
            v.pop(a, None)
        kaydet(d)
        try:
            telegram("editMessageReplyMarkup", {"chat_id": os.environ["ONAY_CHAT_ID"].strip(), "message_id": v["mesaj"],
                                                "reply_markup": dugmeler(k, "bekliyor")})
        except TelegramHatasi as e:
            print("  dugme guncellenemedi:", e)
        yaz("Paylaşım artık açık. Önceki cevabınız denemeydi, onu saymadım. Bunu gerçekten paylaşayım mı?", v["mesaj"])


def mola(an):
    return an.hour in (12, 20) and an.minute < 32


def dugme_yenile(kimlik, v):
    try:
        telegram("editMessageReplyMarkup", {"chat_id": os.environ["ONAY_CHAT_ID"].strip(), "message_id": v["mesaj"],
                                            "reply_markup": dugmeler(kimlik, v["durum"])})
    except TelegramHatasi as e:
        print("  dugme guncellenemedi:", e)


def yeniden_sor(d):
    for k, neden in YENIDEN_SOR.items():
        v = d["videolar"].get(k)
        if not v or v["durum"] != "hata" or v.get("yeniden") == neden:
            continue
        v.update(durum="bekliyor", yeniden=neden)
        for a in ("onay", "hata_sayisi", "konteyner"):
            v.pop(a, None)
        kaydet(d)
        dugme_yenile(k, v)
        yaz("Bu videonun paylaşılamama nedenini düzelttim. Hâlâ istiyorsanız Paylaş düğmesine tekrar basın.", v["mesaj"])


def calis():
    if not os.environ.get("TELEGRAM_ONAY_TOKEN", "").strip() or not os.environ.get("ONAY_CHAT_ID", "").strip():
        print("Bot anahtari henuz eklenmemis; bir sey yapilmadi.")
        return
    an = simdi()
    if mola(an):
        print("Bulut paylasim araligi; beklendi.")
        return
    d = oku()
    if os.environ.get("YAYIN") == "acik":
        deneme_onaylarini_sifirla(d)
    bak(d)
    if os.environ.get("YAYIN") == "acik":
        yeniden_sor(d)
        hemen_sor(d, an)
        sor(d, an)
    elif os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch":
        instagram_yetkisi()
    kimlik = siradaki(d)
    if not kimlik:
        print("Paylasilacak onayli video yok.")
        return
    v = d["videolar"][kimlik]
    if os.environ.get("YAYIN") != "acik":
        print(f"YAYIN KAPALI: {kimlik} paylasilacakti.")
        if not v.get("deneme_bildirildi"):
            v["deneme_bildirildi"] = True
            kaydet(d)
            yaz("Deneme: paylaşım açık olsaydı bu video şimdi yayınlanacaktı. Hiçbir şey paylaşılmadı.", v["mesaj"])
        return
    try:
        paylas(d, kimlik)
    except Exception as e:
        v["hata_sayisi"] = v.get("hata_sayisi", 0) + 1
        print(f"  {kimlik}: paylasilamadi ({v['hata_sayisi']}): {type(e).__name__} {str(e)[:300]}")
        if v["hata_sayisi"] >= EN_COK_DENEME:
            v["durum"] = "hata"
            yaz("Bu videoyu paylaşamadım, bekletiyorum. Tekrar denemek için videonun altındaki Paylaş düğmesine basın; yine olmazsa Merkez sohbetine yazın.", v["mesaj"])
            dugme_yenile(kimlik, v)
        kaydet(d)
        sys.exit(1)


def dinle():
    """GitHub zamanlayicisi saatlerce gecikiyor; cevap beklerken acik kalip dugmeye basilinca hemen davranir."""
    bitis, kendisi, hatali = time.time() + 60 * float(os.environ.get("DINLE_DK", "0")), ozet(open(__file__, "rb").read()), False
    ag_hatasi = 0
    while True:
        try:
            try:
                calis()
                bekle = 0
            except SystemExit:                       # paylasim hatasi: sayildi, 3. denemede video bekletilir
                hatali, bekle = True, 300
            d = oku()
            acik = any(x["durum"] in ("bekliyor", "onay", "yayinlaniyor") for x in d["videolar"].values()) or d.get("uretim") == "soruldu"
            if not acik or os.environ.get("YAYIN") != "acik" or time.time() + bekle > bitis:
                break
            if mola(simdi()):
                bekle = 60
            if bekle:
                time.sleep(bekle)
            else:                                    # cevap gelene kadar bekler; isleme calis() -> bak() yapar
                telegram("getUpdates", {"offset": d["offset"], "timeout": 50, "allowed_updates": ["message", "callback_query"]})
            ag_hatasi = 0
        except (OSError, TelegramHatasi) as e:
            ag_hatasi += 1
            print("  baglanti hatasi:", type(e).__name__)
            if ag_hatasi >= 10:
                raise
            time.sleep(30)
        if os.environ.get("GIT_KAYDET") == "1":      # siraya yeni video girmis ya da kod degismis olabilir
            subprocess.run(["git", "-C", KLASOR, "pull", "-q", "--rebase"], check=True)
            if ozet(open(__file__, "rb").read()) != kendisi:
                print("Kod guncellendi; yeni calisma devralacak.")
                break
    if hatali:
        sys.exit(1)


# ---------- gunluk soru ----------
def kuyruk_oku():
    if not os.path.exists(KUYRUK):
        return []
    with open(KUYRUK, encoding="utf-8") as f:
        return json.load(f)


def sor(d, an):
    """Gunde en fazla bir yeni video sorar. EN_COK_CEVAPSIZ video cevap beklerken yenisini gondermez."""
    v = d["videolar"]
    if not (SORMA[0] <= an.hour < SORMA[1]):
        return
    if sum(x["durum"] in ("bekliyor", "onay", "yayinlaniyor") for x in v.values()) >= EN_COK_CEVAPSIZ:
        return
    if any(x.get("gonderim", "")[:10] == an.date().isoformat() for x in v.values()):
        return
    k = next((k for k in kuyruk_oku() if k["kimlik"] not in v), None)
    if not k:
        print("Sirada yeni video yok.")
        return
    soru_gonder(d, k, an)


def hemen_sor(d, an):
    q = {k["kimlik"]: k for k in kuyruk_oku()}
    # "hemen": kullanici telefondan istedi, siradaki gunluk soruyu beklemez
    for kimlik in (*HEMEN, *(k for k in q if q[k].get("hemen") and k not in HEMEN)):
        if kimlik in q and kimlik not in d["videolar"]:
            soru_gonder(d, q[kimlik], an)
    if URETIM_DENEMESI in d["videolar"] and "uretim" not in d:
        d["uretim"] = "soruldu"
        kaydet(d)
        telegram("sendMessage", {"chat_id": os.environ["ONAY_CHAT_ID"].strip(), "reply_markup": uretim_dugmeleri(False),
                                 "reply_parameters": {"message_id": d["videolar"][URETIM_DENEMESI]["mesaj"], "allow_sending_without_reply": True},
                                 "text": "Bu videoyu bulut kendi başına üretti: senaryo, çizim, ses ve kapak.\n\n"
                                         "Beğendiyseniz her gün böyle bir video üretmeye başlayayım mı?\n\n"
                                         "Bu düğme yalnızca üretimi başlatır. Videoyu paylaşmak için videonun altındaki Paylaş düğmesine basın."})


def soru_gonder(d, k, an):
    v = d["videolar"]
    m = telegram("sendVideo", {"chat_id": os.environ["ONAY_CHAT_ID"].strip(), "video": k["dosya"], "caption": k["aciklama"],
                               "supports_streaming": True, "reply_markup": dugmeler(k["kimlik"], "bekliyor")})
    v[k["kimlik"]] = {"durum": "bekliyor", "mesaj": m["message_id"], "dosya": k["dosya"], "dosya_ozet": k["dosya_ozet"],
                      "aciklama_ozet": ozet(m.get("caption", "").encode()), "gonderim": an.isoformat(timespec="seconds")}
    kaydet(d)
    print(f"  {k['kimlik']}: soruldu")
    yaz("Bunu paylaşayım mı?", m["message_id"])


def instagram_yetkisi():
    s, tok = instagram()
    b = s.istek("debug_token", tok, {"input_token": tok}).get("data", {})
    ad = s.istek(KAYNAK_IG, tok, {"fields": "username"}).get("username")
    print("Instagram:", ad, "| anahtar gecerli:", b.get("is_valid"), "| paylasim yetkisi:",
          "instagram_content_publish" in b.get("scopes", []))


# ---------- gonderme (bilgisayarda) ----------
def hazirla(senaryo_yolu, stok):
    with open(senaryo_yolu, encoding="utf-8") as f:
        s = json.load(f)
    temel = os.path.join(stok, os.path.splitext(s["cikti"])[0])
    with open(temel + "_kapakli.mp4", "rb") as f:
        video = f.read()
    aciklama = s["aciklama"].strip()
    if len(video) > 19_000_000 or len(aciklama) > 1024:
        sys.exit("Video 19 MB'i ya da aciklama 1024 karakteri asiyor.")
    from io import BytesIO
    from PIL import Image
    kucuk = BytesIO()
    Image.open(temel + "_kapak.jpg").convert("RGB").resize((180, 320)).save(kucuk, "JPEG", quality=85)
    kimlik = os.path.splitext(os.path.basename(senaryo_yolu))[0]
    return kimlik, video, aciklama, {"video": (kimlik + ".mp4", video, "video/mp4"),
                                     "thumbnail": ("kapak.jpg", kucuk.getvalue(), "image/jpeg")}


def gonder(senaryo_yolu, stok):
    kimlik, video, aciklama, dosyalar = hazirla(senaryo_yolu, stok)
    d = oku()
    if kimlik in d["videolar"]:
        sys.exit(f"{kimlik} zaten gonderilmis: {d['videolar'][kimlik]['durum']}")
    m = telegram("sendVideo", {
        "chat_id": os.environ["ONAY_CHAT_ID"].strip(), "caption": aciklama, "width": "1080", "height": "1920",
        "supports_streaming": "true", "reply_markup": dugmeler(kimlik, "bekliyor")}, dosyalar)
    d["videolar"][kimlik] = {"durum": "bekliyor", "mesaj": m["message_id"], "dosya": m["video"]["file_id"],
                             "dosya_ozet": ozet(video), "aciklama_ozet": ozet(m.get("caption", "").encode()),
                             "gonderim": simdi().isoformat(timespec="seconds")}
    kaydet(d)
    yaz("Bunu paylaşayım mı?", m["message_id"])
    print(f"{kimlik} gonderildi. Aciklama ayni: {m.get('caption', '') == aciklama}, "
          f"video ayni: {ozet(telegram_indir(m['video']['file_id'])) == ozet(video)}")


def yukle(stok, senaryolar):
    """Videoyu sessizce Telegram'a yukler, mesaji hemen siler; dosya numarasi siraya yazilir."""
    d, q = oku(), kuyruk_oku()
    sohbet = os.environ["ONAY_CHAT_ID"].strip()
    for yol in senaryolar:
        kimlik, video, aciklama, dosyalar = hazirla(yol, stok)
        if kimlik in d["videolar"] or any(x["kimlik"] == kimlik for x in q):
            print(f"{kimlik}: zaten var")
            continue
        m = telegram("sendVideo", {"chat_id": sohbet, "width": "1080", "height": "1920", "supports_streaming": "true",
                                   "disable_notification": "true"}, dosyalar)
        telegram("deleteMessage", {"chat_id": sohbet, "message_id": m["message_id"]})
        no = m["video"]["file_id"]
        if ozet(telegram_indir(no)) != ozet(video):
            sys.exit(f"{kimlik}: Telegram'daki dosya farkli, siraya konmadi")
        q.append({"kimlik": kimlik, "dosya": no, "dosya_ozet": ozet(video), "aciklama": aciklama})
        with open(KUYRUK, "w", encoding="utf-8", newline="\n") as f:
            json.dump(q, f, ensure_ascii=False, indent=1)
        print(f"{kimlik}: siraya kondu, dosya ayni")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    komut = sys.argv[1] if len(sys.argv) > 1 else ""
    if komut == "calis":
        calis()
    elif komut == "dinle":
        dinle()
    elif komut == "bak":
        bak(oku())
    elif komut == "gonder" and len(sys.argv) == 4:
        gonder(sys.argv[2], sys.argv[3])
    elif komut == "yukle" and len(sys.argv) > 3:
        yukle(sys.argv[2], sys.argv[3:])
    else:
        sys.exit(__doc__)
