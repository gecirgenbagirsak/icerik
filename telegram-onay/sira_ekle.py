"""Bulut oturumundan gelen tek kaydi kuyruk.json'a ekler: sira_ekle.py <kayit.json> <bolum>. Paylasim yapmaz."""
import json, os, re, sys

KLASOR = os.path.dirname(os.path.abspath(__file__))


def ekle(kuyruk, videolar, k, bolum):
    if set(k) - {"kimlik", "dosya", "dosya_ozet", "aciklama", "hemen"} or k.get("kimlik") != bolum \
            or not re.fullmatch(r"[a-z0-9-]{3,40}", bolum) or not re.fullmatch(r"[\w-]{20,200}", k["dosya"]) \
            or not re.fullmatch(r"[0-9a-f]{64}", k["dosya_ozet"]) or not 20 <= len(k["aciklama"]) <= 1024 \
            or k.get("hemen", True) is not True:
        sys.exit("kayit gecersiz")
    if bolum in videolar or any(x["kimlik"] == bolum for x in kuyruk):
        print(bolum, "zaten sirada ya da sorulmus")
        return kuyruk
    return kuyruk + [k]


if __name__ == "__main__":
    def oku(yol):
        with open(yol, encoding="utf-8") as f:
            return json.load(f)
    yol = os.path.join(KLASOR, "kuyruk.json")
    yeni = ekle(oku(yol), oku(os.path.join(KLASOR, "durum.json"))["videolar"], oku(sys.argv[1]), sys.argv[2])
    with open(yol, "w", encoding="utf-8", newline="\n") as f:
        json.dump(yeni, f, ensure_ascii=False, indent=1)
