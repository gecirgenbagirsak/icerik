# "Üstte panel, altta insan" Reels şablonu
İş klasöründe: `ses.mp3`, `zaman.json` ({"cumle":[...],"kelime":[[[bas,bit,"kelime"],...],...]}; `motor/uret.py` içindeki `el_tts` üretir), `f/<klip>/0001.jpg...` (30 kare/sn, en az 1800x1920).
1. `node kare.js <iş> videolar/<x>.js bilgi` → `olay.json` (süre, efekt anları)
2. `python ses.py <iş>` → `miks.wav` (müzik ve efektler kodla üretilir)
3. `node kare.js <iş> videolar/<x>.js 0 0 1.0,12.5` → `test/` altında kontrol kareleri
4. `node kare.js <iş> videolar/<x>.js <baş> <son>` → `kare/` (3-4 parçayı paralel çalıştır), sonra ffmpeg ile birleştir
5. `node kapak.js ...` → kapak

Her videonun sahneleri `videolar/<x>.js` içinde: `CLIP` (alt görüntü), `PAN` (üst panel), `BIG` (tam ekran vurgu), `SES` (özel efekt). Ortak paneller `sahne.html` içinde: `liste`, `acik`, `akis`, `bildirim`, `cizgi`, `cta`.
Alttaki stok görüntü yerine konuşan kişinin videosu da konabilir.
