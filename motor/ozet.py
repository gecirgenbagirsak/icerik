"""Günlük görevin okuması gerekenleri tek çıktıda verir (token tasarrufu).

    python motor/ozet.py ogle|aksam      -> bugünün durumu, konular, kurallar
    python motor/ozet.py konu <no>       -> BILGI-BANKASI.md'nin seçilen bölümü

Özet elle yazılmış bir kopya DEĞİLDİR: her çalışmada durum/ dosyalarından okunur, kural değişince o da değişir.
SAGLIK-BEYANI.md her zaman TAM yazılır. KURALLAR.md'den yalnızca bu slotla ilgisiz bölümler çıkarılır;
yeni eklenen bir bölüm kendiliğinden özete girer.
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

DURUM = Path(__file__).resolve().parent.parent / "durum"
BUGUN = datetime.now(timezone(timedelta(hours=3))).date()  # Türkiye saati

ATLA = {"ortak": ["Dosya düzeni", "Token tasarrufu"], "ogle": ["Reels (akşam)"], "aksam": ["Karusel (öğlen)"]}


def oku(ad):
    return (DURUM / ad).read_text(encoding="utf-8-sig").replace("\r\n", "\n")


def bolumler(metin):
    """[(başlık, bölüm metni)]; ilk öğe başlıksız giriş kısmı."""
    parca = re.split(r"(?m)^(?=## )", metin)
    return [(p.split("\n", 1)[0][3:].strip() if p.startswith("## ") else "", p.strip()) for p in parca]


def bolum(metin, baslangic):
    return next((p for b, p in bolumler(metin) if b.startswith(baslangic)), None)


def gunluk():
    return json.loads(oku("yayin-gunlugu.json"))


def konular(slot):
    havuz = oku("konu-havuzu.md")
    harf = "K" if slot == "ogle" else "R"
    acik = [s[2:].strip() for s in havuz.splitlines() if re.match(rf"- {harf}:", s)]
    uygun = [s for s in acik if "hekim" not in s.lower()]  # 08.12 kararı: hekime yönlendirme içeriği yok
    print("\n# KONU SEÇİMİ")
    print("Açık konular: " + (" | ".join(uygun) if uygun else "kalmadı; aynı çerçevede yeni genel bilgi konusu üret"))
    tekrar = bolum(havuz, "Daha önce işlenmiş")
    if tekrar:
        print(tekrar.replace(", hekime yönlendirme", ""))
    sinir = (BUGUN - timedelta(days=30)).isoformat()
    print("## Son 30 günde işlenenler (TEKRARLAMA)")
    for e in gunluk():
        if e.get("tarih", "") >= sinir and e.get("slot") != "test":
            print(f"{e['tarih'][5:]} {e['slot'][0]}: {re.split(r'[?:]', e.get('konu', ''))[0][:70]}")
    kapali = bolum(havuz, "KAPATILAN KONULAR")
    # Bu bölümün altına eklenen "✅ işlendi" satırları yukarıdaki listede zaten var
    print("\n".join(s for s in kapali.splitlines() if s.strip() and not s.startswith("- ✅")) if kapali else havuz)


def bilgi_giris():
    metin = oku("BILGI-BANKASI.md")
    sifir = bolum(metin, "0.")
    if not sifir:
        print(metin)
        return
    # Yalnızca eski kapanış notu (hekime yönlendirme) çıkarılır; yasak listesi TAM kalır
    sifir = re.sub(r"(?ms)^\*\*Kapanış \(her içerikte\):\*\*.*?(?=^\*\*|\Z)", "", sifir)
    sifir = sifir.replace(" ve şikâyet sürüyorsa hekime yönlendirmek", "")
    print("\n# BİLGİ BANKASI (giriş)\n" + sifir)
    print("Bölümler (konunu seçince: ozet.py konu <no>): "
          + " | ".join(b for b, _ in bolumler(metin) if re.match(r"[1-9]", b)))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "konu":
        b = bolum(oku("BILGI-BANKASI.md"), f"{a[1]}.")
        print(b or f"Bölüm bulunamadı: {a[1]}")
        print("\nNOT: 'Ne zaman hekime' ve 'Kapanış' satırları arka plan bilgisidir; içerikte kapanış yalnızca DM çağrısıdır.")
        return
    if len(a) != 1 or a[0] not in ("ogle", "aksam"):
        raise SystemExit("kullanım: python motor/ozet.py ogle|aksam   ya da   python motor/ozet.py konu <no>")
    slot = a[0]
    bugun = [e for e in gunluk() if e.get("tarih") == BUGUN.isoformat()]
    print(f"# BUGÜN {BUGUN.isoformat()} · slot {slot} · klasör medya/{BUGUN.isoformat()}-{slot}")
    ayni = [e for e in bugun if e.get("slot") == slot]
    if any(e.get("instagram") for e in ayni):
        print("DUR: bu slot bugün zaten paylaşılmış. Başka hiçbir şey yapma, raporla.")
        return
    if ayni:
        print("DİKKAT: bu slot için linksiz kayıt var (yarım kalmış olabilir):", json.dumps(ayni, ensure_ascii=False))
    for e in bugun:
        if e.get("slot") != slot:
            print(f"Bugün {e['slot']} konusu (aynısını seçme): {e.get('konu')}")
    print("Aşağıda geçen 'şu dosyayı oku' talimatları bu çıktıyla karşılandı; ayrıca yalnızca "
          "`ozet.py konu <no>` çalıştırılır.")
    konular(slot)
    print("\n" + oku("SAGLIK-BEYANI.md").strip())
    atla = ATLA["ortak"] + ATLA[slot]
    print("\n" + "\n\n".join(p for b, p in bolumler(oku("KURALLAR.md")) if not any(b.startswith(x) for x in atla)))
    bilgi_giris()
    print("\n=== ÖZET SONU ===")


if __name__ == "__main__":
    main()
