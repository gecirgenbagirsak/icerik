# "Üstte panel, altta insan" Reels şablonu
İş klasöründe: `ses.mp3`, `zaman.json` ({"cumle":[...],"kelime":[[[bas,bit,"kelime"],...],...]}; `motor/uret.py` içindeki `el_tts` üretir), `f/<klip>/0001.jpg...` (30 kare/sn, en az 1800x1920).
1. `python ses.py <iş>` → `miks.wav` (müzik ve efektler kodla üretilir)
2. `node kare.js <iş> 0 0 1.0,12.5` → `test/` altında kontrol kareleri
3. `node kare.js <iş> <bas> <son>` → `kare/` (4 parçayı paralel çalıştır), sonra ffmpeg ile birleştir
Sahneler `sahne.html` içinde: `CLIP` (alt görüntü), `PAN` (üst panel), `BIG` (tam ekran vurgu). Alttaki stok görüntü yerine konuşan kişinin videosu da konabilir.
