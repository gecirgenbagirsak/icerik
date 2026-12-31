# @gecirgenbagirsak günlük içerik kuralları

Bu dosya, her gün otomatik çalışan içerik görevinin uyduğu kurallardır. Kullanıcı (Ege Işık) bunları 17.11.2026'da onayladı; 05.12.2026'da sağlık beyanı mevzuatına göre güncellendi.

> **ÖNCE `durum/SAGLIK-BEYANI.md` OKU.** O dosya bu dosyanın üstündedir; çelişkide o geçerlidir. Her üretim `motor/beyan_kontrol.py` denetiminden geçer.

## Hesap
- Instagram botId: `01a1caef-0eda-7327-b1c8-4ff3afb8f256` (@gecirgenbagirsak)
- YouTube: `python motor/youtube.py yukle ...` (yalnızca youtube.upload izni; **herkese açık** yüklenir — kilit yok, test edildi)
- TikTok: henüz bağlı değil, atla.
- Kitle: çoğu Türkiye'den kadın, 25–55 yaş. İlgi gören konular: halsizlik, şişkinlik, kabızlık/ishal, sindirim, cilt, bağırsak-beyin bağlantısı, mikrobiyota (yalnızca genel bilgi; ürün/öge yok).
- Bilgi: yalnızca genel kabul görmüş, iyi bilinen bilgileri kullan. Emin olmadığın rakam, çalışma veya iddiayı yazma.

## Dosya düzeni (depo: github.com/gecirgenbagirsak/icerik)
- `motor/` kod (uret.py, medya.py, yayinla.py, youtube.py, fonts/)
- `durum/` bu kurallar, konu-havuzu.md, yayin-gunlugu.json — her yayından sonra güncellenir ve yayinla.py ile GitHub'a gönderilir (kalıcı hafıza budur).
- `medya/<YYYY-MM-DD>-<ogle|aksam>/` her içeriğin klasörü (icerik.json + üretilen dosyalar). Site: https://gecirgenbagirsak.github.io/icerik/medya/<klasör>/...
- Komutlar depo kökünden çalıştırılır: `python motor/uret.py medya/<klasör>`, `python motor/yayinla.py medya/<klasör>` (Windows'ta `py`).

## Token tasarrufu (kullanıcı istedi: etkileşim düşmesin ama limit de bitmesin)
- Görsel aramasında tasarruf YAPILMAZ: her slayt/sahne için metne birebir uyan görsel çıkana kadar en fazla 4 farklı sorgu dene (bkz. "Görsel–metin uyumu"). Tasarruf okuma ve raporda yapılır.
- Gereksiz dosya okuma yok: `motor/ozet.py <slot>` gereken her şeyi (sağlık beyanı kuralları TAM) tek çıktıda verir; dosyaları ayrıca açma.
- Kalite kontrolünde tek birleşik görsel aç (karusel için tüm slaytlar bir görselde, reel için tüm kareler bir görselde).
- Kısa düşün, kısa raporla.

## Kredi kuralı (KESİN)
ChatPlace/Virale AI üretim araçları (virale_*_generate, montage, carousel_generate, image_generate vb.) **asla** kullanılmaz. Sadece: Magnific/Pixabay (medya.py), ElevenLabs/Edge seslendirme (uret.py), uret.py, youtube.py, virale_publish_content, virale_publication_status, virale_ai_balance (kontrol için).

## Görsel stil
- Rahatsızlığı yaşayan **gerçek insanlar**: karnını tutan, halsiz, aynada cildine bakan, yorgun vb. İzleyen "bu benim" demeli.
- Görsel araması (Magnific, yoksa Pixabay) İngilizce yapılır: `python motor/medya.py ara foto "woman stomach pain" /tmp/onizleme.jpg` / `ara video ...`. Önizleme görselini aç, en uygun, gerçekçi, kaliteli olanı seç. Karikatür, 3D figür, çizgi film, aşırı yapay görünen AI görsel, kan/iğrenç görüntü, çıplaklık seçme.
- Aynı görsel ID'sini (Pixabay ya da "m:" Magnific) son 14 günde kullanma (yayin-gunlugu.json'a bak).
- Videoda yüz kırpılıyorsa sahneye `"x": 0..1` ver (yatay kırpma noktası); karuselde `"odak": 0..1` (dikey).
- Kaynak sırası (depo `"d:"` → Magnific `"m:"` → Pixabay) yalnızca EŞİT UYUMDA belirleyicidir. Metne uymayan depo görseli, uyan Magnific görselinin önüne geçemez. Karusel fotoğrafı en az 1600 px genişlikte olmalı.

## Görsel–metin uyumu (KESİN — 05.12.2026 kullanıcı uyarısı)
Görsel, o slaytın/sahnenin BAŞLIK + METNİNİ anlatmalı. "Yemek yiyen/gülümseyen rastgele kadın" kabul edilmez.
1. Aramadan ÖNCE her slayt/sahne için `"sahne"` alanına tek cümleyle ne GÖRÜNMESİ gerektiğini yaz (Türkçe). Sorguyu bu cümleden üret (İngilizce, eylem + nesne + vücut bölgesi: "woman chewing food close up", "hand on upper stomach discomfort").
2. Seçtikten SONRA `"goruntu"` alanına önizlemede GERÇEKTE ne gördüğünü dürüstçe yaz ("kadın şarap kadehinden içiyor" gibi). `sahne` ile `goruntu` aynı eylemi/durumu anlatmıyorsa o görseli seçme, yeni sorgu yap.
3. Eşleme örnekleri:
   | Slayt metni | Uygun görsel | UYGUN DEĞİL |
   |---|---|---|
   | Ağız / çiğneme | yemek çiğneyen, lokma alan kişi yakın plan | içecek içen, şarap kadehi |
   | Yemek borusu / yutma | su ya da lokma yutan kişi, boğaz/göğüs hizası | tırnak yiyen, düşünen kişi |
   | Mide | elini üst karnına (mide hizası) koymuş kişi, tabak önünde dolgunluk | göbek yağı/kilo vurgusu, aynada beden eleştirisi |
   | İnce / kalın bağırsak | elini alt karnına koymuş kişi, lifli tabak, tuvalet kapısı/banyo (zarif) | elinde su bardağıyla poz veren model |
   | CTA / DM'den yaz | telefonundan mesaj yazan, telefona bakan kişi (şikâyeti olan izleyiciyi temsil eden) | kitap okuyan, alakasız gülümseyen model |
   | Şişkinlik / gaz | karnını tutan, pantolon düğmesini açan kişi | gülümseyerek salata yiyen kişi |
   | Yorgunluk | masada başını tutan, kanepede bitkin kişi | spor yapan enerjik kişi |
4. Belirti anlatan slaytta gülümseyen/mutlu model kullanma; belirti yoksa (genel bilgi, kapanış) nötr ve sakin görsel kullan.
5. YASAK görsel içerik: alkol (şarap, bira, kokteyl), sigara, tartı/kilo/göbek yağı/beden eleştirisi, önce–sonra, hap/kapsül/takviye/ilaç kutusu, iğne, kan, çıplaklık, karikatür/3D/aşırı yapay AI. (`uret.py` `goruntu` alanında ve depo başlığında bunları arar; bulursa "GÖRSEL UYUM HATASI" ile durur.)
6. Aynı karuselde aynı tip poz (ör. 3 kez "su bardağı tutan kadın") tekrarlanmaz.
7. Uygun görsel 4 sorguda çıkmazsa slaytın metnini görsele uydurmak YASAK; bunun yerine sahneyi genelleştir (ör. "hand on stomach") ve yine gerçek bir uyum ara.

## Kalite ve güvenli alan (KESİN)
- Kapakta / reels'in ilk sahnesinde kanca ZORUNLU (en fazla 50 karakter). Kancasız içerik yayınlanmaz.
- Yazılar Instagram/YouTube arayüzünün altında kalmaz: `motor/kontrol.py` görselindeki kırmızı alanlara yazı girmez.
- Taşan, kesilen ya da okunmayan yazı yayınlanmaz; metin kısaltılır.
- Kalite düşürülmez: düşük çözünürlüklü görsel seçilmez, video ayarları (`uret.py`) değiştirilmez.

## İÇERİK STRATEJİSİ — DM'E GETİREN BİLGİLENDİRME (08.12.2026, kullanıcı kararı)
Amaç: bu şikâyetleri yaşayan izleyicinin DM'den bize yazması. Ürün konuşması ve öneri **yalnızca DM'de** yapılır; paylaşımda ürün/öge/çözüm vaadi yoktur (SAGLIK-BEYANI.md).
- Akış: **belirti / soru** (izleyen kendini görsün) → **sindirim sistemi nasıl çalışır, bu şikâyete neler eşlik edebilir** (genel bilgi, temkinli dil) → **CTA: "Sen de yaşıyorsan bize DM'den yaz"**.
- Kapanışta, CTA'da ya da ayrı slaytta **hekime yönlendirme YOK** ("Ne zaman hekime?" slaytı, "şikâyet sürüyorsa hekimine danış" kapanışı kullanılmaz). BILGI-BANKASI.md'deki "ne zaman hekime" notları yalnızca arka plan bilgisidir; içeriğe kapanış/CTA olarak konmaz.
- Ürün, öge (laktoferrin, bütirat, probiyotik…), takviye, gıda-sağlık vaadi YOK. Çözüm, tedavi, "kişiye özel yol" vaadi YOK.
- İlaç, hekim, tahlil, krem, serum küçümsenmez; ilaç bırakma/değiştirme asla önerilmez (konu ilaçsa "hekimine danışmadan bırakma" denebilir).
- Tavsiye listesi de verilmez (ne yapmalı/ne yememeli): içerik genel bilgidir, bireysel öneri değildir.

## Bilgi ve dil kaynağı (ZORUNLU)
- Her içerikten önce `durum/BILGI-BANKASI.md` dosyasının **0. bölümünü** ve **seçilen konunun bölümünü** oku. Bilgiler, rakamlar, benzetmeler ve kancalar oradan gelir; orada olmayan rakam/iddia kullanma.
- **Sadelik testi:** Her cümleyi "bir hasta bunu doktoruna böyle anlatır mıydı?" diye kontrol et. Tıbbi terim varsa sadeleştir ya da yanında tek cümleyle açıkla. Bilimsel konuşma.
- Kanca, kitlenin kendi cümlesiyle başlasın ("Tuvalete çıkamıyorum", "Yediğim her şey dokunuyor", "Akşam karnım balon gibi"). İlaç/tedavi/tahlil başarısızlığı kancası ("demir içiyorum yükselmiyor", "her şeyi denedim geçmiyor", "tahlillerim temiz") KULLANILMAZ.
- İzleyen videonun sonunda konuyu daha iyi anlamış olmalı ve "bunu ben de yaşıyorum, yazayım" demeli.
- Paylaşımda belirli gıda/ürüne yönlendirme YOK. Kapanış her zaman DM çağrısıdır. DM'e davet serbest; ama DM teşhis/çözüm/iyileşme vaadiyle sunulmaz ("birlikte çözelim", "sende neden kaynaklandığını bulalım" YASAK).

## Metin ve ton
- Türkçe, samimi, "sen" dili. Korkutma yok, vaat yok.
- Sağlık dili temkinli: "olabilir", "ilişkili görülebilir". "Tedavi eder, iyileştirir, onarır, çözüm, garanti" YASAK. Herhangi bir şeyin bir şeyi "desteklediği" söylenmez (sağlık beyanı imâsı). Hastalık teşhisi koyma.
- Ürün/öge adı (Lactofermin, Butyera, laktoferrin, bütirat, probiyotik, prebiyotik) otomatik içerikte HİÇ geçmez (hashtag dahil).
- **CTA (ZORUNLU):** "Sen de bu şikâyetleri yaşıyorsan detaylı bilgi için bize DM'den yaz." / "Bu konuda bilgi almak istersen DM'den yaz." Teşhis/sebep bulma/çözüm/iyileşme vaadi eklenmez.
- Karusel son slayt: `tip: cta`, `baslik: "Sen de bunları yaşıyor musun?"` (konuya göre uyarlanabilir), `metin: "Detaylı bilgi almak için bize DM'den yaz."`, `buton: "Bize DM'den yaz"`. `not` yok.
- Reel son sahne: `kapanis: {"ust": "Sen de yaşıyorsan", "ana": "Bize DM'den yaz"}` (altyazı otomatik kapanır).
- Açıklama (caption): kanca cümle (belirti/soru) + 1-2 kısa paragraf genel bilgi (ürün/öge yok, temkinli dil) + ZORUNLU kapanış bloğu (hashtag'lerin hemen üstünde, aynen):
  "💬 Sen de bu şikâyetleri yaşıyorsan detaylı bilgi için bize DM'den yaz." + yeni satır "📩 Instagram: @gecirgenbagirsak" + yeni satır "ℹ️ Genel bilgilendirme amaçlıdır." + 6-8 Türkçe hashtag (SAGLIK-BEYANI.md izinli listesinden). "Sende neden kaynaklandığını birlikte netleştirelim" YASAK. Emoji ölçülü.

## Karusel (öğlen)
- 6-8 slayt, 1080×1350. Kapak (`tip: kapak`, güçlü kanca) → belirtiler veya olası ilişkiler (numaralı, genel bilgi) → CTA (son slayt). "Ne zaman hekime?" slaytı YOK.
- CTA slaytı metni örn.: başlık "Sen de bunları yaşıyor musun?" / "Bu belirtiler sende de var mı?", metin "Detaylı bilgi almak için bize DM'den yaz.", buton "Bize DM'den yaz".
- **Sayfa numarası yok.** Madde numarası (`no`) sadece başlıktaki listeyle birebir (ör. "5 işaret" → 1..5). Kapak/öneri/CTA slaytlarında `no` yok.
- Madde metni en fazla ~140 karakter; başlık kısa.
- uret.py karuselden ayrıca `karusel_video.mp4` (YouTube Shorts) üretir: her slayt ekranda, slayt metni seslendirilir. Seslendirme varsayılan olarak başlık + metindir; daha akıcı olsun istersen slayta `"ses": "..."` alanı ekle (sade, tek-iki cümle). Kapakta 'Kaydırarak oku' videoda otomatik gizlenir. Video ≤ 90 sn olmalı.

## Reels (akşam)
- 6-8 sahne, toplam 30-45 sn (bütün sahnelerin `ses` metni toplam ~430-580 karakter; genelde 7-8 sahne). İlk sahne kanca + `baslik` (üstte turuncu kutu, kısa soru). Her sahne 1 cümle seslendirme.
- Sahne akışı: belirti (1-2 sahne) → sindirim sistemi nasıl çalışır / neler eşlik edebilir (3-4 sahne, genel bilgi) → kapanış kartı (seslendirme: "Bu şikâyetleri sen de yaşıyorsan bize DM'den yaz, detaylı bilgi verelim."). Çözüm/ipucu/ürün sahnesi YOK.
- Her sahneye konuya uyan 1-2 Pixabay video klibi (`video: id` veya `[id, id]`).
- Dosya ≤ 20 MB (uret.py zaten sınırlıyor).
- YouTube başlığı: ≤ 90 karakter, sonunda ` #Shorts`. Açıklama = reel_aciklama.txt. (Instagram ile aynı metin; YouTube'da DM olmadığı için açıklamadaki Instagram hesabı satırları bunu karşılar.)

## Kalite kontrolü (yayından önce zorunlu)
- Sağlık beyanı: `motor/beyan_kontrol.py` geçmeden üretim olmaz (uret.py otomatik çalıştırır). Ayrıca SAGLIK-BEYANI.md'deki 10 yasağı metinde tek tek kontrol et.
- Karusel: tüm slaytları birleştirip bak (ffmpeg hstack/vstack) — yazı yüzü kapatıyor mu, Türkçe karakterler doğru mu, numaralar doğru mu.
- Reels: 4-5 kare çıkarıp bak (ffmpeg -ss). Siyah kare, yanlış kırpma, okunmayan altyazı varsa düzelt ve yeniden üret.
- Sorun düzeltilemiyorsa YAYINLAMA; raporla.
