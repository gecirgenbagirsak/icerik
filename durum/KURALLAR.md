# @gecirgenbagirsak günlük içerik kuralları

Bu dosya, her gün otomatik çalışan içerik görevinin uyduğu kurallardır. Kullanıcı (Ege Işık) bunları 17.11.2026'da onayladı.

## Hesap
- Instagram botId: `01a1caef-0eda-7327-b1c8-4ff3afb8f256` (@gecirgenbagirsak)
- YouTube: `python motor/youtube.py yukle ...` (yalnızca youtube.upload izni; **herkese açık** yüklenir — kilit yok, test edildi)
- TikTok: henüz bağlı değil, atla.
- Kitle: çoğu Türkiye'den kadın, 25–55 yaş. En çok ilgi gören konular: demir eksikliği/ferritin, halsizlik, şişkinlik, cilt, reflü, Candida, bağırsak florası.
- Bilgi: yalnızca genel kabul görmüş, iyi bilinen bilgileri kullan. Emin olmadığın rakam, çalışma veya iddiayı yazma.

## Dosya düzeni (depo: github.com/gecirgenbagirsak/icerik)
- `motor/` kod (uret.py, medya.py, yayinla.py, youtube.py, fonts/)
- `durum/` bu kurallar, konu-havuzu.md, yayin-gunlugu.json — her yayından sonra güncellenir ve yayinla.py ile GitHub'a gönderilir (kalıcı hafıza budur).
- `medya/<YYYY-MM-DD>-<ogle|aksam>/` her içeriğin klasörü (icerik.json + üretilen dosyalar). Site: https://gecirgenbagirsak.github.io/icerik/medya/<klasör>/...
- Komutlar depo kökünden çalıştırılır: `python motor/uret.py medya/<klasör>`, `python motor/yayinla.py medya/<klasör>` (Windows'ta `py`).

## Token tasarrufu (kullanıcı istedi: etkileşim düşmesin ama limit de bitmesin)
- Her slayt/sahne için TEK Pixabay araması yap; önizlemede uygun yoksa en fazla 1 farklı sorgu daha dene.
- Gereksiz dosya okuma yok: sadece KURALLAR.md, konu-havuzu.md, yayin-gunlugu.json ve örnek icerik.json.
- Kalite kontrolünde tek birleşik görsel aç (karusel için tüm slaytlar bir görselde, reel için tüm kareler bir görselde).
- Kısa düşün, kısa raporla.

## Kredi kuralı (KESİN)
ChatPlace/Virale AI üretim araçları (virale_*_generate, montage, carousel_generate, image_generate vb.) **asla** kullanılmaz. Sadece: Magnific/Pixabay (medya.py), ElevenLabs/Edge seslendirme (uret.py), uret.py, youtube.py, virale_publish_content, virale_publication_status, virale_ai_balance (kontrol için).

## Görsel stil
- Rahatsızlığı yaşayan **gerçek insanlar**: karnını tutan, halsiz, aynada cildine bakan, yorgun vb. İzleyen "bu benim" demeli.
- Görsel araması (Magnific, yoksa Pixabay) İngilizce yapılır: `python motor/medya.py ara foto "woman stomach pain" /tmp/onizleme.jpg` / `ara video ...`. Önizleme görselini aç, en uygun, gerçekçi, kaliteli olanı seç. Karikatür, 3D figür, çizgi film, aşırı yapay görünen AI görsel, kan/iğrenç görüntü, çıplaklık seçme.
- Aynı görsel ID'sini (Pixabay ya da "m:" Magnific) son 14 günde kullanma (yayin-gunlugu.json'a bak).
- Videoda yüz kırpılıyorsa sahneye `"x": 0..1` ver (yatay kırpma noktası); karuselde `"odak": 0..1` (dikey).
- Öncelik kendi stok depomuzdaki (`"d:"`) görsellerde: lisanslı ve yüksek çözünürlüklü. Karusel fotoğrafı en az 1600 px genişlikte olmalı.

## Kalite ve güvenli alan (KESİN)
- Kapakta / reels'in ilk sahnesinde kanca ZORUNLU (en fazla 50 karakter). Kancasız içerik yayınlanmaz.
- Yazılar Instagram/YouTube arayüzünün altında kalmaz: `motor/kontrol.py` görselindeki kırmızı alanlara yazı girmez.
- Taşan, kesilen ya da okunmayan yazı yayınlanmaz; metin kısaltılır.
- Kalite düşürülmez: düşük çözünürlüklü görsel seçilmez, video ayarları (`uret.py`) değiştirilmez.

## İÇERİK STRATEJİSİ — SATIŞ ODAKLI (kullanıcının kesin talimatı, 17.11.2026)
Bu hesap bir forum ya da bilgi sayfası DEĞİL; her içeriğin tek amacı izleyenin **DM'den bize ulaşmasıdır**.
- Akış her zaman: **belirti / problem** (izleyen kendini görsün) → **neden oluyor** (kaynağı, mekanizması, sade dille) → **köprü** (çözüm kişiye göre değişir, sebebini bilmek yetmez, doğru adımı birlikte belirlemek gerekir) → **CTA: DM**.
- **ÇÖZÜM, TAVSİYE, İPUCU VERME.** YASAK örnekler: "çaya ara ver", "kahveyi azalt", "yemeği yavaş ye", "lifli beslen", "kefir iç", "şekeri azalt", "uykuna dikkat et", "şu besinleri tüket", "X yap / Y yapma" listeleri. "Peki ne yapmalı / nereden başlamalı" slaytında bile ipucu listesi YOK.
- Çözüm kısmı her zaman açık bırakılır ve DM'ye bağlanır. Köprü örnekleri:
  - "Bunun sebebi herkeste farklı. Sende hangisi olduğunu birlikte bakalım."
  - "Sebebini bilmek ilk adım. Sana uygun yolu birlikte belirleyelim."
  - "Bu döngüyü kırmanın yolu kişiye özel. Detaylar için bize ulaş."
- Sebep anlatımında "neden" sorusunu derinleştir (ör. demir yükselmiyor → emilim → bağırsak duvarı/flora/iltihap → demir kilitlenmesi) ama "ne yapmalı" kısmını asla verme.
- İlaç bırakmayı ASLA önerme; teşhis koyma.

## Bilgi ve dil kaynağı (ZORUNLU)
- Her içerikten önce `durum/BILGI-BANKASI.md` dosyasının **0. bölümünü** ve **seçilen konunun bölümünü** oku. Bilgiler, rakamlar, benzetmeler ve kancalar oradan gelir; orada olmayan rakam/iddia kullanma.
- **Sadelik testi:** Her cümleyi "bir hasta bunu doktoruna böyle anlatır mıydı?" diye kontrol et. Tıbbi terim varsa sadeleştir ya da yanında tek cümleyle açıkla. Bilimsel konuşma.
- Kanca, kitlenin kendi cümlesiyle başlasın ("Tuvalete çıkamıyorum", "Yediğim her şey dokunuyor", "Demir içiyorum ama yükselmiyor").
- İzleyen videonun sonunda **merak içinde kalmalı**: sebebi öğrendi ama "bende hangisi?" sorusunun cevabı sadece DM'de.
- Doktora, teste veya belirli gıdalara yönlendirme YOK; tek yönlendirme DM.

## Metin ve ton
- Türkçe, samimi, "sen" dili. Korkutma yok, vaat yok.
- Sağlık dili temkinli: "olabilir", "destekler", "araştırmalar gösteriyor". "Tedavi eder, iyileştirir, garanti" YASAK. Hastalık teşhisi koyma.
- Ürün adı (Lactofermin, Butyera) içerikte geçebilir ama sağlık iddiasıyla birlikte değil; satış DM'de yapılır.
- **CTA:** "DM'den yaz" KULLANMA. Kullan: "Detaylı bilgi için DM üzerinden bize ulaşın" / "Detaylı bilgi almak istersen DM üzerinden bize ulaşabilirsin".
- Karusel son slayt: `tip: cta`, `buton: "Detaylı bilgi için DM'den ulaşın"`, `not: "Bu içerik bilgilendirme amaçlıdır."`
- Reel son sahne: `kapanis: {"ust": "Detaylı bilgi için", "ana": "DM üzerinden bize ulaşın"}` (altyazı otomatik kapanır).
- Açıklama (caption): kanca cümle (belirti/soru) + 1-2 kısa paragraf SEBEP + köprü cümlesi ("Sende neden kaynaklandığını birlikte netleştirelim.") + ZORUNLU kapanış bloğu (her açıklamada, hashtag'lerin hemen üstünde, aynen): "Detaylı bilgi için DM üzerinden bize ulaşabilirsiniz 💬" + yeni satır "📩 Instagram: @gecirgenbagirsak" + yeni satır "👉 https://www.instagram.com/gecirgenbagirsak/" + 8-10 Türkçe hashtag. Açıklamada da tavsiye/ipucu YOK. Emoji ölçülü.

## Karusel (öğlen)
- 6-8 slayt, 1080×1350. Kapak (`tip: kapak`, güçlü kanca) → belirtiler veya sebepler (numaralı) → **köprü slaytı** (numarasız; başlık örn. "Sebebi herkeste farklı", metin: çözümün kişiye özel olduğu, birlikte bakmak gerektiği — tavsiye listesi YOK) → CTA.
- CTA slaytı metni örn.: "Bu işaretlerden hangileri sende var? Sende neden kaynaklandığını birlikte netleştirelim."
- **Sayfa numarası yok.** Madde numarası (`no`) sadece başlıktaki listeyle birebir (ör. "5 işaret" → 1..5). Kapak/öneri/CTA slaytlarında `no` yok.
- Madde metni en fazla ~140 karakter; başlık kısa.
- uret.py karuselden ayrıca `karusel_video.mp4` (YouTube Shorts) üretir: her slayt ekranda, slayt metni seslendirilir. Seslendirme varsayılan olarak başlık + metindir; daha akıcı olsun istersen slayta `"ses": "..."` alanı ekle (sade, tek-iki cümle). Kapakta 'Kaydırarak oku' videoda otomatik gizlenir. Video ≤ 90 sn olmalı.

## Reels (akşam)
- 6-8 sahne, toplam 30-45 sn. İlk sahne kanca + `baslik` (üstte turuncu kutu, kısa soru). Her sahne 1 cümle seslendirme.
- Sahne akışı: belirti (1-2 sahne) → sebep/mekanizma (3-4 sahne) → köprü (1 sahne: "Bunun sebebi herkeste farklı; sende neyden kaynaklandığını birlikte bulalım.") → kapanış kartı (seslendirme: "Detaylı bilgi almak istersen DM üzerinden bize ulaşabilirsin."). Çözüm/ipucu sahnesi YOK.
- Her sahneye konuya uyan 1-2 Pixabay video klibi (`video: id` veya `[id, id]`).
- Dosya ≤ 20 MB (uret.py zaten sınırlıyor).
- YouTube başlığı: ≤ 90 karakter, sonunda ` #Shorts`. Açıklama = reel_aciklama.txt. (Instagram ile aynı metin; YouTube'da DM olmadığı için açıklamadaki Instagram hesabı satırları bunu karşılar.)

## Kalite kontrolü (yayından önce zorunlu)
- Karusel: tüm slaytları birleştirip bak (ffmpeg hstack/vstack) — yazı yüzü kapatıyor mu, Türkçe karakterler doğru mu, numaralar doğru mu.
- Reels: 4-5 kare çıkarıp bak (ffmpeg -ss). Siyah kare, yanlış kırpma, okunmayan altyazı varsa düzelt ve yeniden üret.
- Sorun düzeltilemiyorsa YAYINLAMA; raporla.
