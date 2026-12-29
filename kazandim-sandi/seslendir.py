"""Altyazı metnini ElevenLabs ile seslendirir, cümleleri sahnelere yayar: bolumler/<bölüm>/ses/
Kullanım: python3 seslendir.py <bölüm> [--yeniden]   (sonra: node render.js <bölüm>). Ses kimliği ve model motor/uret.py ile aynı."""
import base64, json, os, re, subprocess, sys, urllib.request
from pathlib import Path
D = Path(__file__).resolve().parent; AD = next((a for a in sys.argv[1:] if a[0] != "-"), "butik"); S = D / "bolumler" / AD / "ses"; S.mkdir(exist_ok=True)
SES = os.environ.get("ELEVENLABS_VOICE_ID") or "fg8pljYEn5ahwjyOQaro"  # Mustafa Silici
MODEL = os.environ.get("ELEVENLABS_MODEL") or "eleven_v4"
BIR = " bir iki üç dört beş altı yedi sekiz dokuz".split(" "); ON = " on yirmi otuz kırk elli altmış yetmiş seksen doksan".split(" ")

def yazi(n):
    if n == 0: return "sıfır"
    p = []
    if n >= 1000:
        b = n // 1000; p += ([] if b == 1 else [yazi(b)]) + ["bin"]; n %= 1000
    if n >= 100: p += ([] if n < 200 else [BIR[n // 100]]) + ["yüz"]; n %= 100
    return " ".join(x for x in p + [ON[n // 10], BIR[n % 10]] if x)

def oku(t):
    t = re.sub(r"(\d+),5\b", lambda m: yazi(int(m[1])) + " buçuk", t)
    t = re.sub(r"\d{1,3}(?:\.\d{3})+|\d+", lambda m: yazi(int(m[0].replace(".", ""))), t)
    return t.replace("Sanal POS", "Sanal pos").replace("Mağazanolsun’da", "Mağazan Olsun'da")

satir = json.loads(subprocess.check_output(["node", D / "render.js", AD, "metin"]))
metin = [oku(k[2]) for k in satir]
# sahne sonlarında nefes payı (cümle sırası sahne saniyesinden bulunur)
SAHNE_SONU = {7: .35, 10: .45, 20: .5, 27: .5, 37: .5, 38: .5, 45: .4, 46: .4, 50.5: .5, 56.4: 1.6, 62: 1.7, 78: .7, 86: .5, 89.2: .4, 92: 2.2}
tam = " ".join(metin); ham = S / "ham.json"
if "--yeniden" in sys.argv or not ham.exists() or json.loads(ham.read_text())["metin"] != tam:
    print(len(tam), "karakter seslendiriliyor")
    q = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{SES}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps({"text": tam, "model_id": MODEL, "language_code": "tr", "voice_settings": {"stability": .5, "similarity_boost": .75}}).encode(),
        headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
    try: d = json.loads(urllib.request.urlopen(q, timeout=110).read())
    except urllib.error.HTTPError as e: sys.exit(f"ElevenLabs {e.code}: {e.read().decode()[:400]}")
    (S / "ham.mp3").write_bytes(base64.b64decode(d["audio_base64"])); ham.write_text(json.dumps({"metin": tam, "al": d["alignment"]}, ensure_ascii=False))
al = json.loads(ham.read_text())["al"]; cs = "".join(al["characters"])
assert len(cs) == len(al["characters"]), "karakter hizası bozuk"
par, i = [], 0
for m in metin:
    i = cs.index(m, i); par.append([al["character_start_times_seconds"][i], al["character_end_times_seconds"][i + len(m) - 1]]); i += len(m)
sure = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", S / "ham.mp3"]))
# kesim noktaları cümle aralarının ortası; ek sessizlik oraya girer
kes = [0] + [(a[1] + b[0]) / 2 for a, b in zip(par, par[1:])] + [sure]
fil, es, v = [], [[0, 0]], 0
for k, (a, b) in enumerate(zip(kes, kes[1:])):
    ek = SAHNE_SONU.get(satir[k][1], 0); bas = v + par[k][0] - a
    if k: es.append([round(bas - .12, 3), satir[k][0]])
    fil.append(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={b-a-0.008:.4f}:d=0.008{f',apad=pad_dur={ek}' if ek else ''}[p{k}]"); v += b - a + ek
es.append([round(v, 3), 92])
subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", S / "ham.mp3", "-filter_complex",
    ";".join(fil) + ";" + "".join(f"[p{k}]" for k in range(len(fil))) + f"concat=n={len(fil)}:v=0:a=1,loudnorm=I=-15:TP=-1.5:LRA=9[o]", "-map", "[o]", "-ar", "48000", "-ac", "2", S / "ses.wav"])
(S / "zaman.json").write_text(json.dumps({"sure": round(v, 2), "eslesme": es}))
print("süre", round(v, 1), "sn")
for (v0, s0), (v1, s1), m in zip(es, es[1:], satir): print(f"{v0:6.2f}  sahne {s0:5.1f}  hız {(s1-s0)/(v1-v0):4.2f}  {m[2]}")
