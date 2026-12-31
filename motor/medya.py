"""Stok medya yardımcıları. Arama sırası:
  1) kendi stok depomuz (gizli GitHub deposu gecirgenbagirsak/stok-depo, Magnific'ten lisanslı) -> "d:123"
  2) Magnific (ücretli üyelik varken)                                                         -> "m:123"
  3) Pixabay (ücretsiz, her zaman)                                                            -> 123

Arama + önizleme kontak sayfası:
    py medya.py ara foto "woman stomach pain"
    py medya.py ara video "tired woman sofa"
Çıktı: önizleme görseli (numaralı) + aday ID listesi. Seçilen ID'ler icerik.json'a yazılır:
    Pixabay  -> "foto": 123456      / "video": 123456       (sayı)
    Magnific -> "foto": "m:123456"  / "video": "m:123456"   (m: önekli metin)
    Depo     -> "foto": "d:123456"  / "video": "d:123456"   (d: önekli metin)
uret.py dosyaları cache'e indirir.

Magnific: MAGNIFIC_API_KEY ortam değişkeni ya da Chatplace kökünde magnific-anahtar.txt.
Anahtar yoksa, üyelik bitmişse ya da günlük 100 indirme sınırı dolmuşsa Magnific o çalışmada
kapatılır (cache/magnific_kapali) ve arama Pixabay'e döner. Paylaşım hiçbir durumda durmaz.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

KOK = Path(__file__).resolve().parent.parent          # depo kökü
CACHE = KOK / "cache"
ANAHTAR_DOSYASI = KOK.parent / "pixabay-anahtar.txt"  # yerel bilgisayar; bulutta PIXABAY_KEY ortam değişkeni
M_ANAHTAR_DOSYASI = KOK.parent / "magnific-anahtar.txt"  # yerel; bulutta MAGNIFIC_API_KEY
M_KAPALI = CACHE / "magnific_kapali"
M_API = "https://api.magnific.com/v1"
DEPO = "gecirgenbagirsak/stok-depo"
GH_ANAHTAR_DOSYASI = KOK.parent / "github-token.txt"  # yerel; bulutta GH_TOKEN
UA = {"User-Agent": "icerik-motoru/1.0"}


class MagnificYok(RuntimeError):
    """Magnific bu çalışmada kullanılamıyor (anahtar yok / üyelik bitti / günlük sınır doldu)."""


def anahtar():
    if os.environ.get("PIXABAY_KEY"):
        return os.environ["PIXABAY_KEY"].strip()
    return ANAHTAR_DOSYASI.read_text(encoding="utf-8-sig").strip()


def _get(url, deneme=6, basliklar=None):
    import time
    for i in range(deneme):
        try:
            req = urllib.request.Request(url, headers={**UA, **(basliklar or {})})
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == deneme - 1 or basliklar:
                raise
            bekle = int(e.headers.get("Retry-After") or 0) or 5 * (i + 1)
            time.sleep(min(bekle, 60))


# ---------------------------------------------------------------- Pixabay
def api(tur, **params):
    base = "https://pixabay.com/api/videos/" if tur == "video" else "https://pixabay.com/api/"
    params = {"key": anahtar(), "safesearch": "true", **params}
    return json.loads(_get(base + "?" + urllib.parse.urlencode(params)))


def p_ara(tur, sorgu, adet=12, **ekstra):
    p = {"q": sorgu, "per_page": max(adet, 3)}
    if tur == "foto":
        p.update(image_type="photo")
    p.update(ekstra)
    sonuc = []
    for h in api(tur, **p).get("hits", [])[:adet]:
        if tur == "video":
            v = h["videos"]
            on = next((v[k]["thumbnail"] for k in ("medium", "small", "tiny") if v.get(k, {}).get("thumbnail")),
                      h.get("userImageURL"))
            bilgi = f"{h['duration']}s {v['large']['width'] or v['medium']['width']}px"
        else:
            on, bilgi = h["webformatURL"], ""
        sonuc.append({"id": h["id"], "onizleme": on, "bilgi": bilgi, "etiket": h.get("tags", "")})
    return sonuc


# ---------------------------------------------------------------- Magnific
def m_anahtar():
    if os.environ.get("MAGNIFIC_API_KEY"):
        return os.environ["MAGNIFIC_API_KEY"].strip()
    if M_ANAHTAR_DOSYASI.exists():
        return M_ANAHTAR_DOSYASI.read_text(encoding="utf-8-sig").strip() or None
    return None


def magnific_acik():
    if M_KAPALI.exists():
        import datetime
        if M_KAPALI.read_text(encoding="utf-8").split("|")[0] == datetime.date.today().isoformat():
            return False
        M_KAPALI.unlink()  # dünden kalma kapatma: bugün yeniden dene
    return bool(m_anahtar())


def magnific_kapat(sebep):
    import datetime
    CACHE.mkdir(exist_ok=True)
    M_KAPALI.write_text(f"{datetime.date.today().isoformat()}|{sebep}", encoding="utf-8")
    print(f"[medya] Magnific kapatıldı, Pixabay kullanılacak: {sebep}", file=sys.stderr)


def m_api(yol, params=None):
    url = f"{M_API}{yol}" + ("?" + urllib.parse.urlencode(params) if params else "")
    try:
        return json.loads(_get(url, deneme=1, basliklar={"x-magnific-api-key": m_anahtar(),
                                                          "Accept-Language": "en-US"}))
    except urllib.error.HTTPError as e:
        sebep = {401: "anahtar geçersiz", 403: "üyelik yok / premium indirme izni yok",
                 429: "günlük indirme sınırı doldu"}.get(e.code, f"HTTP {e.code}")
        if e.code in (401, 403, 429):
            magnific_kapat(sebep)
        raise MagnificYok(f"Magnific: {sebep}") from e


def _sure_sn(s):
    try:
        parca = [int(x) for x in str(s).split(":")]
    except ValueError:
        return 0
    sn = 0
    for x in parca:
        sn = sn * 60 + x
    return sn


def m_ara(tur, sorgu, adet=12):
    if tur == "foto":
        d = m_api("/resources", {"term": sorgu, "limit": adet, "order": "relevance",
                                 "filters[content_type][photo]": 1, "filters[ai-generated][excluded]": 1})
        return [{"id": f"m:{h['id']}", "onizleme": h["image"]["source"]["url"], "bilgi": "",
                 "etiket": h.get("title", "")} for h in d.get("data", [])[:adet]]
    d = m_api("/videos", {"term": sorgu, "order": "relevance", "filters[category]": "footage",
                          "filters[ai-generated][excluded]": 1})
    sonuc = []
    for h in d.get("data", [])[:adet]:
        resimler = h.get("thumbnails") or h.get("previews") or [{}]
        sonuc.append({"id": f"m:{h['id']}", "onizleme": resimler[0].get("url"),
                      "bilgi": f"{_sure_sn(h.get('duration'))}s {h.get('quality', '')}",
                      "etiket": h.get("name", ""),
                      "klip": ((h.get("previews") or [{}])[0]).get("url")})
    return sonuc


def m_indir(tur, mid):
    """Magnific indirme bağlantısını al. (url, uzantı) döner."""
    yol = "/resources" if tur == "foto" else "/videos"
    d = m_api(f"{yol}/{mid}/download", {"image_size": "original"} if tur == "foto" else None)["data"]
    return d["url"], Path(d.get("filename") or "").suffix.lower()


def diske_indir(url, hedef: Path):
    """Büyük dosyayı belleğe almadan diske yaz (Magnific videoları ham ProRes, 1 GB'a kadar)."""
    import shutil
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=600) as r, open(hedef, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    return hedef


def video_donustur(kaynak: Path, cikis: Path):
    """Ham videoyu kaliteyi koruyarak paylaşım boyutuna çevir: dikey -> 1080x1920, yatay -> 1920 px yükseklik
    (dikey kırpma noktası uret.py'de seçilir). En fazla 20 sn, sessiz, CRF 18 (görsel kayıpsız)."""
    import subprocess
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "json", str(kaynak)], capture_output=True, text=True, check=True)
    st = json.loads(r.stdout)["streams"][0]
    w, h = int(st["width"]), int(st["height"])
    vf = ("scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920" if h > w
          else f"scale=-2:{min(h, 1920)}:flags=lanczos")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(kaynak), "-t", "20", "-an",
                    "-vf", vf + ",fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                    "-movflags", "+faststart", str(cikis)], check=True)
    return cikis


# ---------------------------------------------------------------- stok depo (gizli GitHub deposu)
def gh_anahtar():
    if os.environ.get("GH_TOKEN"):
        return os.environ["GH_TOKEN"].strip()
    if GH_ANAHTAR_DOSYASI.exists():
        return GH_ANAHTAR_DOSYASI.read_text(encoding="utf-8-sig").strip()
    return None


def _gh_basliklar(kabul="application/vnd.github.raw"):
    return {"Authorization": f"Bearer {gh_anahtar()}", "Accept": kabul}


def depo_dosya_url(yol):
    return f"https://api.github.com/repos/{DEPO}/contents/{yol}"


_DIZIN = {}


def depo_yerel():
    """Depo diskte klonlanmışsa yolu (bulut rutinine kaynak olarak bağlanınca /home/user/stok-depo)."""
    for aday in (os.environ.get("STOK_DEPO_YOLU"), KOK.parent / "stok-depo", "/home/user/stok-depo"):
        if aday and (Path(aday) / "dizin.json").exists():
            return Path(aday)
    return None


def depo_dizin():
    """Depo dizinini (bir kez) oku: önce diskteki klondan, yoksa GitHub API'den; olmazsa boş liste."""
    if "d" not in _DIZIN:
        _DIZIN["d"] = []
        yerel = depo_yerel()
        if yerel:
            _DIZIN["d"] = json.loads((yerel / "dizin.json").read_text(encoding="utf-8"))
        elif gh_anahtar():
            try:
                _DIZIN["d"] = json.loads(_get(depo_dosya_url("dizin.json"), deneme=1, basliklar=_gh_basliklar()))
            except Exception as e:
                print(f"[medya] stok depo okunamadı ({e}), atlanıyor", file=sys.stderr)
    return _DIZIN["d"]


# Tek başına eşleşme sayılmayan genel kelimeler (yoksa "woman" geçen her depo görseli aday olur)
GENEL_KELIME = {"woman", "women", "man", "men", "person", "people", "young", "girl", "boy", "adult", "home",
                "the", "and", "with", "her", "his", "at", "in", "on", "photo", "close", "up", "portrait",
                "female", "male", "lady", "guy", "indoor", "indoors", "house", "room", "background"}


def depo_ara(tur, sorgu, adet=8):
    """Depo sonucu, sorgudaki anlamlı (genel olmayan) kelimelerin çoğunu içermeli (2 kelimede ikisi, 3'te 2, 4'te 3)."""
    import re
    kelimeler = {k for k in re.findall(r"\w+", sorgu.lower()) if len(k) > 2} - GENEL_KELIME
    if not kelimeler:
        return []
    esik = max(1, len(kelimeler) - len(kelimeler) // 3)
    puanli = []
    for x in depo_dizin():
        if x["tur"] != tur:
            continue
        metin = " ".join([x.get("baslik", ""), x.get("sorgu", ""), " ".join(x.get("etiket", []))]).lower()
        kelime_seti = set(re.findall(r"\w+", metin))
        puan = sum(1 for k in kelimeler if k in kelime_seti or any(w.startswith(k) for w in kelime_seti))
        if puan >= esik:
            puanli.append((puan, x))
    puanli.sort(key=lambda t: -t[0])
    sonuc = []
    for _, x in puanli[:adet]:
        bilgi = f"{x.get('sure', '')}s {'dikey' if x.get('dikey') else str(x.get('w', '')) + 'px'}" \
            if tur == "video" else f"{x.get('w', '')}px"
        yerel = depo_yerel()
        sonuc.append({"id": x["id"], "onizleme": depo_dosya_url(x["onizleme"]), "basliklar": _gh_basliklar(),
                      "yerel": str(yerel / x["onizleme"]) if yerel else None,
                      "bilgi": bilgi, "etiket": f"[depo] {x.get('baslik', '')}"})
    return sonuc


class _YonlendirmeYok(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def depo_indir(kimlik):
    """Release dosyasını indir (GitHub imzalı adrese yönlendirir; o adrese anahtarsız gidilir)."""
    x = next((x for x in depo_dizin() if x["id"] == kimlik), None)
    if not x:
        raise RuntimeError(f"Stok depoda bulunamadı: {kimlik}")
    adresler = [(f"https://api.github.com/repos/{DEPO}/releases/assets/{x['asset_id']}", "application/octet-stream")]
    son_hata = None
    for url, kabul in adresler:
        req = urllib.request.Request(url, headers={**UA, **_gh_basliklar(kabul)})
        try:
            with urllib.request.build_opener(_YonlendirmeYok).open(req, timeout=300) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                try:
                    return _get(e.headers["Location"])
                except Exception as e2:
                    son_hata = e2
            else:
                son_hata = e
        except Exception as e:
            son_hata = e
    raise MagnificYok(f"Stok depodan indirilemedi ({son_hata}); bu ID yerine başka görsel seç")


# ---------------------------------------------------------------- ortak
def ara(tur, sorgu, adet=12):
    """Önce kendi depomuz, sonra Magnific; az sonuç varsa Pixabay ile tamamla."""
    sonuc = depo_ara(tur, sorgu, 8)
    if magnific_acik() and len(sonuc) < adet:
        try:
            depodakiler = {h["id"][2:] for h in sonuc}
            sonuc += [h for h in m_ara(tur, sorgu, adet) if h["id"][2:] not in depodakiler][:adet - len(sonuc)]
        except Exception as e:  # ağ/servis hatasında paylaşım durmasın
            print(f"[medya] Magnific araması başarısız ({e}), Pixabay'e geçiliyor", file=sys.stderr)
    if len([h for h in sonuc if not _depo_mu(h["id"])]) < 4:
        sonuc += p_ara(tur, sorgu, max(adet - len(sonuc), 4))
    return sonuc


def kontak_sayfasi(hits, cikis):
    tw, th, cols = 360, 240, 4
    rows = max(1, (len(hits) + cols - 1) // cols)
    sheet = Image.new("RGB", (cols * tw, rows * (th + 40)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(str(Path(__file__).resolve().parent / "fonts" / "Poppins-SemiBold.ttf"), 20)
    for i, h in enumerate(hits):
        try:
            if h.get("yerel") and Path(h["yerel"]).exists():
                im = Image.open(h["yerel"]).convert("RGB")
            else:
                im = Image.open(BytesIO(_get(h["onizleme"], deneme=2, basliklar=h.get("basliklar")))).convert("RGB")
            im.thumbnail((tw, th))
        except Exception:
            im = Image.new("RGB", (tw, th), (60, 0, 0))
        x, y = (i % cols) * tw, (i // cols) * (th + 40)
        sheet.paste(im, (x + (tw - im.width) // 2, y))
        d.text((x + 6, y + th + 6), f"#{i} id={h['id']} {h['bilgi']}".strip(), font=f, fill=(255, 210, 90))
    sheet.save(cikis, quality=85)


def _magnific_mi(kimlik):
    return isinstance(kimlik, str) and kimlik.startswith("m:")


def _depo_mu(kimlik):
    return isinstance(kimlik, str) and kimlik.startswith("d:")


def indir_foto(pid):
    CACHE.mkdir(exist_ok=True)
    if _depo_mu(pid):
        yol = CACHE / f"foto_d{pid[2:]}.jpg"
        if not yol.exists():
            yol.write_bytes(depo_indir(pid))
        return yol
    if _magnific_mi(pid):
        mid = pid[2:]
        yol = CACHE / f"foto_m{mid}.jpg"
        if not yol.exists():
            url, _ = m_indir("foto", mid)
            im = Image.open(BytesIO(_get(url))).convert("RGB")
            if max(im.size) > 2560:
                im.thumbnail((2560, 2560), Image.LANCZOS)
            im.save(yol, quality=93)
        return yol
    yol = CACHE / f"foto_{pid}.jpg"
    if not yol.exists():
        hit = api("foto", id=pid)["hits"][0]
        url = hit.get("largeImageURL") or hit["webformatURL"]
        yol.write_bytes(_get(url))
    return yol


def indir_video(vid):
    CACHE.mkdir(exist_ok=True)
    if _depo_mu(vid):
        yol = CACHE / f"video_d{vid[2:]}.mp4"
        if not yol.exists():
            yol.write_bytes(depo_indir(vid))
        return yol
    if _magnific_mi(vid):
        mid = vid[2:]
        yol = CACHE / f"video_m{mid}.mp4"
        if not yol.exists():
            url, uzanti = m_indir("video", mid)
            ham = CACHE / f"_ham_m{mid}{uzanti or '.mov'}"
            try:
                video_donustur(diske_indir(url, ham), yol)
            finally:
                ham.unlink(missing_ok=True)
        return yol
    yol = CACHE / f"video_{vid}.mp4"
    if not yol.exists():
        v = api("video", id=vid)["hits"][0]["videos"]
        # Dikey kırpma için en yüksek çözünürlük (4K yataydan 9:16 kırpınca net kalır)
        secim = None
        for k in ("large", "medium", "small"):
            if v.get(k, {}).get("url") and v[k]["width"] >= 1280:
                secim = v[k]
                break
        if secim is None:
            secim = v["large"] if v["large"].get("url") else v["medium"]
        yol.write_bytes(_get(secim["url"]))
    return yol


# ---------------------------------------------------------------- hızlı önizleme + tekrar kontrolü
KLIP_DIZINI = CACHE / "onizleme_klipleri.json"


def _klip_dizini():
    try:
        return json.loads(KLIP_DIZINI.read_text(encoding="utf-8"))
    except Exception:
        return {}


def klipleri_kaydet(hits):
    """Aramada çıkan Magnific videolarının küçük önizleme klip adreslerini sakla (onizleme.py kullanır)."""
    yeni = {h["id"]: h["klip"] for h in hits if h.get("klip")}
    if yeni:
        CACHE.mkdir(exist_ok=True)
        KLIP_DIZINI.write_text(json.dumps({**_klip_dizini(), **yeni}), encoding="utf-8")


def onizleme_video(vid):
    """Kontrol için küçük klip. Magnific: aynı kadrajlı küçük önizleme (büyük ham dosya inmez).
    Adresi bilinmiyorsa ya da başka kaynaksa asıl klip."""
    if not _magnific_mi(vid):
        return indir_video(vid)
    asil = CACHE / f"video_m{vid[2:]}.mp4"
    yol = CACHE / f"klip_m{vid[2:]}.mp4"
    if asil.exists():
        return asil
    if not yol.exists():
        url = _klip_dizini().get(vid)
        if not url:
            return indir_video(vid)
        try:
            CACHE.mkdir(exist_ok=True)
            yol.write_bytes(_get(url, deneme=2))
        except Exception as e:
            print(f"[medya] küçük önizleme alınamadı ({e}), asıl klip indiriliyor", file=sys.stderr)
            yol.unlink(missing_ok=True)
            return indir_video(vid)
    return yol


def _kimlik_no(kimlik):
    """Depo (d:) ve Magnific (m:) aynı numarayı paylaşır; Pixabay ayrıdır."""
    k = str(kimlik)
    return "m" + k[2:] if k[:2] in ("d:", "m:") else "p" + k


def son_kullanilanlar(gun=14):
    """Son günlerde paylaşılan görsel ID'leri -> tarih (durum/yayin-gunlugu.json)."""
    import datetime
    sinir = (datetime.date.today() - datetime.timedelta(days=gun)).isoformat()
    try:
        d = json.loads((KOK / "durum" / "yayin-gunlugu.json").read_text(encoding="utf-8-sig"))
    except Exception as e:
        print(f"[medya] yayın günlüğü okunamadı ({e}), tekrar kontrolü yapılamadı", file=sys.stderr)
        return {}
    return {_kimlik_no(k): e["tarih"] for e in d if e.get("tarih", "") >= sinir for k in e.get("pixabay") or []}


if __name__ == "__main__":
    if sys.argv[1] == "ara":
        tur, sorgu = sys.argv[2], sys.argv[3]
        cikis = Path(sys.argv[4]) if len(sys.argv) > 4 else KOK / f"_onizleme_{tur}.jpg"
        hits = ara(tur, sorgu)
        klipleri_kaydet(hits)
        kullanilan = son_kullanilanlar()
        for h in hits:
            t = kullanilan.get(_kimlik_no(h["id"]))
            if t:
                h["bilgi"] += " KULLANILDI"
                h["etiket"] = f"[KULLANILDI {t}, SEÇME] {h['etiket']}"
        kontak_sayfasi(hits, cikis)
        kaynak = ", ".join(sorted({"depo" if _depo_mu(h["id"]) else "Magnific" if _magnific_mi(h["id"])
                                   else "Pixabay" for h in hits}))
        print(f"{len(hits)} sonuç ({kaynak}) -> {cikis}")
        for i, h in enumerate(hits):
            print(i, h["id"], h["etiket"])
